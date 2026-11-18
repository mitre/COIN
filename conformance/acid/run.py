"""Run synthetic provider/payer HTTP, storage, roleplay, and referee acid tests.

Creates a new output directory; does not start/reset Docker or invoke a model.
All roles use one reference receiver implementation with separate processes and
SQLite stores. This is not independent-vendor or clinical conformance evidence.
"""
from pathlib import Path
from copy import deepcopy
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timedelta,timezone
import argparse,base64,hashlib,http.client,itertools,json,os,secrets,socket,sqlite3,subprocess,sys,threading,time,urllib.error,urllib.request
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1])]
from engine import ROOT,analyze_trace,artifact_errors,message_digest,message_errors
from endpoint import PARTIES,TOKENS,envelope,encode,now,TIMING_REF,PRIORITY_SYSTEM,PRIORITY_INTERVALS,TEST_TIMING_CONTEXT
from referee import Referee
import query as restricted_query

class Run:
    def __init__(self,output):
        self.output=output;self.processes={};self.ready={};self.sequence=0;self.messages=[];self.http=[];self.events=[];self.checks=[];self.narratives=[];self.crashes=[]
        self.case='urn:coin:test:initial';self.judge=None;self.gate_case=None;self.journal_lock=threading.Lock()
    def journal(self,value):
        with self.journal_lock:
            with (self.output/'transport-journal.jsonl').open('a',encoding='utf-8') as stream:stream.write(json.dumps(value,allow_nan=False)+'\n');stream.flush()
    def start(self,role):
        ready=self.output/(role+'-ready-'+secrets.token_hex(4)+'.json')
        log=(self.output/(role+'-process.log')).open('ab')
        process=subprocess.Popen([sys.executable,'-B',str(Path(__file__).with_name('endpoint.py')),'--role',role,'--db',str(self.output/(role+'.sqlite')),'--ready',str(ready)],stdout=log,stderr=log,env=os.environ.copy(),creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
        log.close();self.processes[role]=process
        for _ in range(100):
            if ready.exists():self.ready[role]=json.loads(ready.read_text());ready.unlink();return
            if process.poll() is not None:raise RuntimeError('Receiver did not start: '+role)
            time.sleep(0.03)
        raise TimeoutError('Receiver did not become ready: '+role)
    def stop(self,role):
        process=self.processes.get(role)
        if process and process.poll() is None:
            process.terminate()
            try:process.wait(timeout=5)
            except subprocess.TimeoutExpired:process.kill();process.wait(timeout=5)
    def post(self,role,path,data,token=None,headers=None,raw=None):
        body=encode(data) if raw is None else raw
        request=urllib.request.Request('http://127.0.0.1:'+str(self.ready[role]['port'])+path,data=body,headers={'Content-Type':'application/json',**({'Authorization':'Bearer '+token} if token else {}),**(headers or {})},method='POST')
        if path=='/coin/v1/messages':self.journal({'event':'attempt','at':now(),'target':role,'message':data if raw is None else None,'raw_sha256':hashlib.sha256(body).hexdigest()})
        try:
            try:
                with urllib.request.urlopen(request,timeout=10) as response:result=(response.status,json.load(response),dict(response.headers))
            except urllib.error.HTTPError as response:result=(response.code,json.load(response),dict(response.headers))
        except (http.client.RemoteDisconnected,ConnectionResetError,urllib.error.URLError) as failure:
            if path=='/coin/v1/messages':
                record={'message_id':data.get('message_id') if isinstance(data,dict) else None,'target':role,'at':now(),'status':None,'transport_failure':type(failure).__name__,'request_sha256':hashlib.sha256(body).hexdigest()};self.http.append(record);self.journal(record)
            raise
        if path=='/coin/v1/messages':
            record={'message_id':data.get('message_id') if isinstance(data,dict) else None,'target':role,'at':now(),'status':result[0],'response':result[1],'cache_control':result[2].get('Cache-Control'),'request_sha256':hashlib.sha256(body).hexdigest()};self.http.append(record);self.journal(record)
        return result
    def control(self,role,path,data):return self.post(role,'/test/'+path,data,headers={'X-Test-Control':self.ready[role]['control']})[1]
    def snap(self,role):return self.control(role,'snapshot',{})
    def message(self,sender,recipient,items,case=None):
        self.sequence+=1;return envelope(sender,str(self.sequence),case or self.case,PARTIES[recipient],items)
    def send(self,m,token_role=None,expect=202,register=True,crash=None,receipts=True):
        source=next(k for k,v in PARTIES.items() if v==m['sender']);dest=next(k for k,v in PARTIES.items() if v==m['recipient'])
        if register:self.control(source,'outbox',m)
        headers={}
        if self.judge is not None and m['conversation_id']==self.gate_case:
            decision=self.judge.evaluate(m,self.events)
            if decision!='allow':raise PermissionError('The synthetic gate blocked this proposal before endpoint delivery.')
            action=self.judge.decisions[-1]['action'];self.control(dest,'clearance',action)
            headers['Coin-Assurance-Action']=action['id']
        if crash:headers={'X-Test-Control':self.ready[dest]['control'],'X-Test-Crash':crash}
        status,body,response_headers=self.post(dest,'/coin/v1/messages',m,'synthetic-'+(token_role or source),headers)
        if status!=expect:raise AssertionError((m['message_id'],expect,status,body))
        if status in (200,202):
            self.messages.append(m)
            self.events.append({'id':'received:'+str(len(self.events)),'at':now(),'actor':m['recipient'],'kind':'receive','message':m,'result':'accepted'})
        if receipts and body.get('receipt'):
            r=body['receipt']
            if r['items'][0]['received_digest']!=message_digest(m):raise AssertionError('Receipt is bound to the wrong attempted body.')
            self.send(r,expect=200,register=True,receipts=False)
        if receipts:
            for reply in body.get('messages',[]):self.send(reply)
        return body
    def ask(self,sender,recipient,text,**fields):
        m=self.message(sender,recipient,[{'item_id':'Q','type':'REQUEST','text':text,**fields}]);self.send(m);return m
    def supply(self,sender,recipient,text,answers=None,completeness='complete',data=None,about=None,extra=None):
        item={'item_id':'S','type':'SUPPLY','text':text,'sources':[{'origin':'Explicit synthetic roleplay source'}]}
        if answers:item.update(answers=[{'message_id':q['message_id'],'item_id':'Q'} for q in answers],completeness=completeness)
        if data:item['data']=data
        if about:item['about']=about
        progress=[]
        if answers:
            work={'item_id':'W','type':'STATUS','for_items':item['answers'],'state':'waiting' if completeness=='partial' else 'completed','text':'The declared response leaves work open.' if completeness=='partial' else 'The stated answer work is finished; no additional collection is promised.'}
            if completeness=='partial':work.update(next_step='Retrieve the remaining authorized material or report final inability.',timing_policy=TIMING_REF,resumption_event='Authorized retrieval or the recorded checkpoint.',fallback='Report final inability and use the agreed human route.')
            progress=[work]
        m=self.message(sender,recipient,[item]+progress+(extra or []));self.send(m);return m
    def check(self,name,predicate,scope):
        if not predicate:raise AssertionError(name)
        self.checks.append({'id':name,'result':'pass','scope':scope})
    def narrative(self,title,start):
        self.narratives.append({'title':title,'conversation_id':self.case,'message_ids':[m['message_id'] for m in self.messages[start:] if any(i['type']!='RECEIPT' for i in m['items'])]})
    def roleplays(self):
        self.case='urn:coin:test:preparation';start=len(self.messages)
        q=self.ask('provider','payer','For fictional plan P1, which documentation is needed for administrative service S1?')
        self.supply('payer','provider','A referral and either appointment confirmation OR a signed provider attestation are required. This is a synthetic administrative rule, not clinical coverage policy.',[q],data={'policy_id':'urn:coin:test:policy','version':'1','required':['referral'],'any_of':['appointment-confirmation','provider-attestation']})
        q=self.ask('provider','payer','Is a signed provider attestation a sufficient alternative when appointment confirmation is unavailable?')
        self.supply('payer','provider','Yes, within this synthetic policy scope and revision. Do not require both alternatives.',[q])
        q=self.ask('payer','provider','Supply the referral and one supported alternative for fictional member 42.')
        evidence=self.supply('provider','payer','The referral and a signed provider attestation are supplied. Appointment confirmation is not asserted.',[q],data={'referral':True,'provider_attestation':True,'appointment_confirmation':None})
        self.supply('payer','provider','Preparation checks are complete. No filing or authorization is claimed.',data={'prepared':True,'submitted':False,'authorized':False})
        self.narrative('Requirements, clarification, alternative evidence, and preparation',start)

        self.case='urn:coin:test:missing';start=len(self.messages)
        q=self.ask('payer','provider','Supply the missing signed referral, with checked scope and limitations.')
        self.supply('provider','payer','The authorized index was checked, but the source archive is temporarily inaccessible. This is a partial response, not proof that no referral exists.',[q],completeness='partial')
        duty=next(d for d in self.snap('payer')['duties'] if d['mid']==q['message_id'])
        self.check('partial-preserves-open-duty',duty['state']=='open','Actual requester-side durable state after a partial SUPPLY.')
        self.supply('provider','payer','The archive remains unavailable at the agreed checkpoint. I cannot supply the referral within this exchange and promise no further automated collection.',[q],completeness='unavailable')
        self.check('final-inability-discharges-answer-only',next(d for d in self.snap('payer')['duties'] if d['mid']==q['message_id'])['state']=='answered','Final inability does not assert evidence existence or clinical denial.')
        self.narrative('Missing evidence, inaccessible retrieval, partial response, final inability',start)

        self.case='urn:coin:test:correction';start=len(self.messages)
        original=self.supply('provider','payer','Source note v1 reports eight weeks of activity. This is a reported claim, not independently established fact.',data={'source':'urn:coin:test:note','revision':'1','reported_days':56})
        issue=self.supply('payer','provider','The reported duration has been considered for the synthetic review.',data={'kind':'pa-issue','id':'urn:coin:test:issue','version':'1','service_lines':['S1'],'policy':{'id':'urn:coin:test:policy','version':'1'},'considered':[{'message_id':original['message_id'],'item_id':'S'}],'explanation':'Source reliability remains unresolved before dependent use. No additional collection is requested in this report.'})
        correction=self.message('provider','payer',[{'item_id':'M','type':'AMEND','target':{'message_id':original['message_id'],'item_id':'S'},'operation':'replace','reason':'Source v2 corrects a copied duration from a different episode.','replacement':{'type':'SUPPLY','text':'Source v2 reports 14 days for this episode; v1 remains historical.','sources':[{'origin':'Synthetic corrected source','version':'2'}],'data':{'source':'urn:coin:test:note','revision':'2','reported_days':14}}}]);self.send(correction)
        self.supply('payer','provider','I considered the correction. The duration issue is withdrawn; no business authorization is created by this disposition.',data={'kind':'pa-disposition','id':'urn:coin:test:disposition','version':'1','issue':{'message_id':issue['message_id'],'item_id':'S'},'considered':[{'message_id':correction['message_id'],'item_id':'M'}],'result':'withdrawn','explanation':'The original source claim was corrected; retain both source revisions.'})
        self.narrative('Consequential source correction and linked issue disposition',start)

        self.case='urn:coin:test:files';start=len(self.messages)
        q=self.ask('payer','provider','Provide the authorized document bytes and metadata. Do not treat an unreadable file as absent evidence.')
        raw=b'Synthetic document bytes, not an actual clinical PDF.'
        attachment={'attachment_id':'document','description':'Synthetic attachment used to exercise integrity; no clinical document.','filename':'synthetic.txt','metadata':{'urn:coin:test:classification':'synthetic'},'body':{'media_type':'text/plain','access':'available','encoding':'base64','content':base64.b64encode(raw).decode(),'size_bytes':len(raw),'digest':{'algorithm':'sha-256','value':hashlib.sha256(raw).hexdigest()}}}
        bad=self.message('provider','payer',[{'item_id':'S','type':'SUPPLY','text':'Synthetic document.','answers':[{'message_id':q['message_id'],'item_id':'Q'}],'completeness':'complete','attachments':[deepcopy(attachment)]}]);bad['items'][0]['attachments'][0]['body']['digest']['value']='0'*64
        response=self.send(bad,expect=422,receipts=False)
        self.check('bad-file-rejected-atomically',not any(e['mid']==bad['message_id'] for e in self.snap('payer')['effects']),'Actual receiver rejects decoded-byte digest mismatch before item effects.')
        fixed=deepcopy(bad);fixed['message_id']='provider:'+str(self.sequence+1);self.sequence+=1;fixed['items'][0]['attachments']=[attachment];self.send(fixed)
        self.narrative('Attachment integrity failure and repaired new message',start)

    def transport_probes(self):
        self.case='urn:coin:test:transport'
        q=self.ask('provider','payer','Keep exactly one durable answer duty for this logical request.')
        before=self.snap('payer');first=next(x for x in before['attempts'] if x['mid']==q['message_id'])
        for _ in range(3):self.send(q)
        after=self.snap('payer')
        self.check('retry-keeps-receipt-and-clock',next(x for x in after['attempts'] if x['mid']==q['message_id'])['response']==first['response'] and [x for x in before['duties'] if x['mid']==q['message_id']]==[x for x in after['duties'] if x['mid']==q['message_id']],'Real HTTP retries retain original receipt, duty, and checkpoint.')
        self.check('retry-no-duplicate-effects',len([x for x in after['effects'] if x['mid']==q['message_id']])==1,'SQLite local item effect is committed once.')
        status,reordered,_=self.post('payer','/coin/v1/messages',q,'synthetic-provider',raw=json.dumps(q,sort_keys=True,indent=2).encode())
        self.check('json-formatting-preserves-identity',status==202 and reordered['receipt']==json.loads(first['response'])['receipt'],'Whitespace and object key order changes retain the same logical message receipt.')
        changed=deepcopy(q);changed['items'][0]['text']='A different need under the old ID.'
        result=self.send(changed,expect=422,register=False,receipts=False)
        self.check('changed-id-rejection-binds-attempt',result['receipt']['items'][0]['received_digest']==message_digest(changed) and result['receipt']['items'][0]['received_digest']!=message_digest(q),'Original acceptance and rejected changed body have distinct receipt digests.')
        forged=self.message('provider','payer',[{'item_id':'Q','type':'REQUEST','text':'Forged transport principal.'}])
        self.send(forged,token_role='auditor',expect=403,register=False,receipts=False)
        self.check('authenticated-principal-bound-to-sender',not any(x['mid']==forged['message_id'] for x in self.snap('payer')['effects']),'Wrong peer token cannot act as the provider.')
        wrong=deepcopy(forged);wrong['message_id']='provider:wrong-subject';wrong['subject']='Another member'
        self.send(wrong,expect=403,register=False,receipts=False)
        self.check('wrong-subject-no-disclosure-or-effects',not any(x['mid']==wrong['message_id'] for x in self.snap('payer')['effects']),'Subject mismatch is rejected before processing.')
        status,body,_=self.post('payer','/coin/v1/messages',{},'synthetic-provider',raw=b'{"x":1,"x":2}')
        self.check('duplicate-json-key-rejected',status==400,'Strict parser rejects ambiguous JSON.')
        status,body,_=self.post('payer','/coin/v1/messages',{},'synthetic-provider',raw=b' '*65537)
        self.check('encoded-size-limit',status==413,'Oversized request is rejected before parsing/effects.')
        with ThreadPoolExecutor(max_workers=6) as pool:
            responses=list(pool.map(lambda _:self.post('payer','/coin/v1/messages',q,'synthetic-provider'),range(12)))
        self.check('concurrent-duplicates-atomic',all(s==202 for s,_,_ in responses) and len([e for e in self.snap('payer')['effects'] if e['mid']==q['message_id']])==1,'Twelve concurrent real HTTP attempts create one local effect.')
        for crash in ('before-commit','after-commit','after-effects'):
            m=self.message('provider','payer',[{'item_id':'Q','type':'REQUEST','text':'Durability boundary '+crash}]);self.control('provider','outbox',m)
            try:self.send(m,register=False,crash=crash,receipts=False)
            except (http.client.RemoteDisconnected,ConnectionResetError,urllib.error.URLError):pass
            else:raise AssertionError('Expected an actual receiver process termination.')
            exit_code=self.processes['payer'].wait(timeout=5)
            self.check('actual-exit-'+crash,exit_code=={'before-commit':85,'after-commit':86,'after-effects':87}[crash],'Observed process exit at the selected injected boundary.')
            with sqlite3.connect(self.output/'payer.sqlite') as db:
                retained=db.execute('SELECT response FROM attempts WHERE mid=?',(m['message_id'],)).fetchone()
                accepted=db.execute('SELECT accepted_at FROM jobs WHERE mid=?',(m['message_id'],)).fetchone()
            self.start('payer')
            self.send(m,register=False)
            snap=self.snap('payer')
            self.check('restart-'+crash,len([x for x in snap['effects'] if x['mid']==m['message_id']])==1 and not any(j['mid']==m['message_id'] and not j['done'] for j in snap['jobs']),'Actual subprocess exit and SQLite recovery, followed by real retransmission.')
            if retained:
                self.check('durable-receipt-'+crash,next(x for x in snap['attempts'] if x['mid']==m['message_id'])['response']==retained[0],'The exact receipt persisted before process exit survives recovery.')
                due=next(x for x in snap['duties'] if x['mid']==m['message_id'])['due']
                self.check('clock-not-reset-'+crash,datetime.fromisoformat(due)==datetime.fromisoformat(accepted[0])+timedelta(seconds=600),'Receiver clock remains based on its durable original acceptance, including work first applied during recovery.')
            else:self.check('precommit-really-unaccepted',crash=='before-commit','No acceptance record survived a precommit termination.')
            self.crashes.append({'boundary':crash,'observed_exit_code':exit_code,'acceptance_present_before_restart':bool(retained),'local_effects_after_retry':len([x for x in snap['effects'] if x['mid']==m['message_id']])})
        self.check('sensitive-http-no-store',all(x.get('cache_control')=='no-store' for x in self.http if x['status'] is not None),'Observed response cache policy; does not establish storage security.')

    def query_probes(self):
        self.case='urn:coin:test:formal-query';start=len(self.messages);database=self.output/'synthetic-query.sqlite';restricted_query.prepare(database)
        expression='SELECT COUNT(*) FROM authorized_documents'
        q=self.ask('provider','payer','Count authorized document rows for fictional member 42; do not query another member.',query={'language':'sql','dialect':'sqlite','expression':expression,'data_model':{'id':'urn:coin:test:documents','version':'1'},'context':{'dataset':'urn:coin:test:authorized-documents'}})
        rows=restricted_query.execute(database,expression)
        self.check('actual-query-authorized-view',rows==[(2,)],'Actual SQLite execution against a read-only authorized synthetic view.')
        self.supply('payer','provider','The authorized view contains two rows. This says nothing about a broader collection.',[q],data={'row_count':rows[0][0],'execution_record':'urn:coin:test:query:authorized-view'})
        observations=[{'query':expression,'result':rows,'scope':'Authorized fixed view for synthetic member 42.'}]
        for identifier,expression in [('cross-member','SELECT * FROM documents'),('write','DELETE FROM documents'),('external-attach',"ATTACH DATABASE 'other.sqlite' AS other"),('unknown-source','SELECT * FROM missing_source')]:
            q=self.ask('provider','payer','Execute the stated query only if authorized and supported; otherwise explain inability.',query={'language':'sql','dialect':'sqlite','expression':expression,'context':{'dataset':'urn:coin:test:authorized-documents'}})
            try:restricted_query.execute(database,expression)
            except sqlite3.DatabaseError as error:
                self.check('query-'+identifier+'-not-empty-success',True,'Actual execution is denied or fails; the answer is final inability, never a fabricated zero/empty success.')
                self.supply('payer','provider','The requested execution could not be completed within the authorized interface. No successful empty result is asserted.',[q],completeness='unavailable',data={'execution':'unavailable','result_asserted':False})
                observations.append({'probe':identifier,'query':expression,'execution':'unavailable','error_class':type(error).__name__})
            else:raise AssertionError('Restricted query was executed: '+identifier)
        unsupported=self.message('provider','payer',[{'item_id':'Q','type':'REQUEST','text':'Execute unsupported required query syntax.','query':{'language':'unsupported-language','expression':'opaque synthetic expression'}}])
        self.send(unsupported,expect=422,receipts=False)
        self.check('unsupported-query-no-duty',not any(d['mid']==unsupported['message_id'] for d in self.snap('payer')['duties']),'Unsupported mandatory language is rejected before acceptance and creates no answer duty.')
        self.check('query-boundary-preserves-source',restricted_query.execute(database,'SELECT COUNT(*) FROM authorized_documents')==[(2,)],'Denied writes and attachment attempts leave the authorized source unchanged.')
        (self.output/'query-observations.json').write_text(json.dumps(observations,indent=2)+'\n',encoding='utf-8')
        self.narrative('Declared formal query, bounded execution, cross-member and write denial, honest failure',start)

    def priority_probes(self):
        self.case='urn:coin:test:domain-priority';start=len(self.messages)
        for code,interval in PRIORITY_INTERVALS.items():
            q=self.ask('provider','payer','Use the selected synthetic domain priority and timing policy; no per-message due time is supplied.',priority={**PRIORITY_SYSTEM,'code':code},timing_policy=TIMING_REF)
            snapshot=self.snap('payer');duty=next(d for d in snapshot['duties'] if d['mid']==q['message_id']);job=next(j for j in snapshot['jobs'] if j['mid']==q['message_id'])
            self.check('domain-priority-window-'+code,datetime.fromisoformat(duty['due'])==datetime.fromisoformat(job['accepted_at'])+timedelta(seconds=interval),'The synthetic domain supplies the response interval; the Base supplies no code meaning.')
            waiting=self.message('payer','provider',[{'item_id':'W','type':'STATUS','for_items':[{'message_id':q['message_id'],'item_id':'Q'}],'state':'in-progress','text':'Processing under the retained domain timing policy.','next_step':'Supply the scoped response.','timing_policy':TIMING_REF}]);self.send(waiting)
            self.check('policy-status-no-due-'+code,'due_at' not in waiting['items'][0],'Actual HTTP acceptance of active STATUS using the agreed policy without a timestamp.')
            self.supply('payer','provider','The scoped synthetic answer is available; the original policy and acceptance event remain retained.',[q])
        unknown=self.message('provider','payer',[{'item_id':'Q','type':'REQUEST','text':'Unsupported required priority code.','priority':{**PRIORITY_SYSTEM,'code':'unknown-to-this-test-domain'}}])
        self.send(unknown,expect=422,receipts=False)
        self.check('unknown-domain-priority-rejected',not any(d['mid']==unknown['message_id'] for d in self.snap('payer')['duties']),'Unsupported domain meaning is rejected before a new duty is accepted.')
        malformed=self.message('provider','payer',[{'item_id':'Q','type':'REQUEST','text':'Malformed priority representation.','priority':'unqualified-value'}])
        self.send(malformed,expect=422,receipts=False)
        self.check('malformed-priority-rejected-atomically',not any(d['mid']==malformed['message_id'] for d in self.snap('payer')['duties']),'A schema-invalid priority receives a rejected receipt before semantic interpretation or item effects.')
        self.narrative('Domain-defined priorities and policy-derived timing without per-message due times',start)

    def audit_probes(self):
        target='urn:coin:test:preparation';self.case='urn:coin:test:audit';start=len(self.messages)
        self.control('payer','grant-audit',{'principal':PARTIES['auditor'],'target':target})
        expected=[json.loads(r['body']) for r in self.snap('payer')['ledger'] if json.loads(r['body'])['conversation_id']==target]
        q=self.message('auditor','payer',[{'item_id':'Q','type':'REQUEST','text':'Export authorized history from its beginning through a fixed checkpoint.','audit':{'target_conversation_id':target}}])
        body=self.send(q);history=body['messages'][0]['items'][0]['data'];checkpoint=history['checkpoint'];collected=list(history['messages']);pages=[body['messages'][0]['message_id']]
        cursor=history['page']['continuation']
        swapped=deepcopy(checkpoint);swapped['id']='another-snapshot'
        wrong=self.message('auditor','payer',[{'item_id':'Q','type':'REQUEST','text':'Attempt a swapped checkpoint.','audit':{'target_conversation_id':target,'checkpoint':swapped,'continuation':cursor}}])
        self.send(wrong,expect=403,register=False,receipts=False)
        self.check('audit-cursor-checkpoint-bound',not any(e['mid']==wrong['message_id'] for e in self.snap('payer')['effects']),'A cursor cannot silently switch snapshots and creates no effects on rejection.')
        self.control('payer','grant-audit',{'principal':PARTIES['provider'],'target':target})
        stolen=self.message('provider','payer',[{'item_id':'Q','type':'REQUEST','text':'Attempt another authorized actor\'s cursor.','audit':{'target_conversation_id':target,'checkpoint':checkpoint,'continuation':cursor}}])
        self.send(stolen,expect=403,register=False,receipts=False)
        self.check('audit-cursor-requester-bound',True,'A separately authorized target reader still cannot use another requester\'s cursor.')
        # Add an event after capture; it must stay outside the fixed export.
        late=self.message('provider','payer',[{'item_id':'S','type':'SUPPLY','text':'Later event after audit capture.'}],case=target);self.send(late)
        while not history['page']['last']:
            q=self.message('auditor','payer',[{'item_id':'Q','type':'REQUEST','text':'Continue the same authorized history checkpoint.','audit':{'target_conversation_id':target,'checkpoint':checkpoint,'continuation':history['page']['continuation']}}])
            body=self.send(q);history=body['messages'][0]['items'][0]['data'];collected.extend(history['messages']);pages.append(body['messages'][0]['message_id'])
            self.check('audit-checkpoint-page-'+str(len(pages)),history['checkpoint']==checkpoint,'Continuation retains the original materialized boundary.')
        self.check('audit-no-missing-or-repeated-records',[m['message_id'] for m in collected]==[m['message_id'] for m in expected],'Export compared with the actual retained local ledger before snapshot, not expected case labels.')
        self.check('audit-excludes-later-events',late['message_id'] not in {m['message_id'] for m in collected},'A real accepted event after capture remains outside the snapshot.')
        self.check('audit-cumulative-pages',history['page']['delivered_pages']==pages,'Final page enumerates every actual delivered page message.')
        self.check('audit-history-has-no-replayed-work',not any(d['conversation']==self.case and d['owner']==PARTIES['auditor'] for d in self.snap('auditor')['duties']),'Historical REQUEST objects create no auditor-side supplier duty.')
        continuation=self.message('auditor','payer',[{'item_id':'Q','type':'REQUEST','text':'Attempt another audit.','audit':{'target_conversation_id':target}}])
        self.control('payer','revoke',{'principal':PARTIES['auditor']})
        self.send(q,expect=403,register=False,receipts=False)
        self.check('revoked-audit-cached-retry-denied',True,'Authority is checked before a retained cached response is returned.')
        unknown=self.message('auditor','payer',[{'item_id':'Q','type':'REQUEST','text':'Unauthorized audit.','audit':{'target_conversation_id':'urn:coin:test:nonexistent'}}])
        first=self.send(unknown,expect=403,register=False,receipts=False);second=self.send(continuation,expect=403,register=False,receipts=False)
        self.check('unauthorized-audit-no-existence-oracle',first==second,'Missing and inaccessible targets have the same non-disclosing error.')
        self.narrative('Paginated authorized audit, later events, and access revocation',start)

    def referee_probes(self):
        self.case='urn:coin:test:refereed';start=len(self.messages)
        agreement=json.loads((ROOT/'static/examples/assurance-agreement.json').read_text());agreement['conversation_ids']=[self.case]
        agreement['requirement_ids']=['coin-lifecycle','coin-answers','coin-http-json']
        agreement['valid_from']=(datetime.now(timezone.utc)-timedelta(minutes=5)).isoformat();agreement['valid_until']=(datetime.now(timezone.utc)+timedelta(hours=1)).isoformat()
        selected={'id':agreement['id'],'version':agreement['version']};consents=[]
        for role in ('provider','payer','referee'):
            m=self.supply(role,'referee' if role!='referee' else 'provider','I consent to the exact synthetic referee agreement and its stated scope.',data={'kind':'assurance-consent','id':'urn:coin:test:consent:'+role,'version':'1','agreement':selected,'participant':PARTIES[role],'accepted_at':now()})
            consents.append(m)
        try:Referee(agreement,consents[:2]).evaluate(self.message('payer','provider',[{'item_id':'S','type':'SUPPLY','text':'Probe.'}]),[])
        except PermissionError:self.check('referee-missing-consent-no-power',True,'Two parties cannot silently assign duties to a nonconsenting referee.')
        else:raise AssertionError('Missing referee consent was accepted.')
        judge=Referee(agreement,consents,timing_context=TEST_TIMING_CONTEXT)
        self.judge=judge;self.gate_case=self.case
        for role in ('provider','payer'):self.control(role,'configure-gate',{'conversation':self.case,'agreement':agreement['id'],'version':agreement['version'],'valid_until':agreement['valid_until']})
        bypass=self.message('payer','provider',[{'item_id':'S','type':'SUPPLY','text':'Valid content sent directly without referee clearance.'}])
        status,body,_=self.post('provider','/coin/v1/messages',bypass,'synthetic-payer')
        self.check('required-gate-cannot-be-bypassed',status==403 and not any(x['mid']==bypass['message_id'] for x in self.snap('provider')['ledger']),'The recipient itself rejects a direct route lacking authenticated clearance; not merely a cooperative sender convention.')
        status,body,_=self.post('provider','/coin/v1/messages',bypass,'synthetic-payer',{'Coin-Assurance-Action':'urn:coin:test:forged-action'})
        self.check('referee-locator-is-not-proof',status==403,'An arbitrary clearance URI cannot create an authenticated allow action.')
        q=self.ask('provider','payer','Supply the remaining material evidence or final inability.')
        self.supply('payer','provider','Some material evidence is unavailable; this response is partial.',[q],completeness='partial')
        proposal=self.message('payer','provider',[{'item_id':'C','type':'STATUS','scope':'conversation','state':'completed','text':'Claiming completion despite the open partial answer.','checkpoint':{'id':'test-gate','captured_at':now(),'positions':{PARTIES['payer']:'observed-boundary'}}}])
        verdict=judge.evaluate(proposal,self.events)
        self.check('referee-blocks-false-completion-before-delivery',verdict=='block' and not any(r['mid']==proposal['message_id'] for r in self.snap('provider')['ledger']),'Actual pre-delivery gate decision; recipient never accepts the blocked proposal.')
        blocked_action=judge.decisions[-1]['action'];refereed_case=self.case
        self.case='urn:coin:test:referee-notices'
        for recipient in ('provider','payer'):
            self.supply('referee',recipient,'The proposed completion was blocked because a partial answer duty remains open. Report final inability or supply the remainder; the original deadline and business outcome are unchanged.',data=blocked_action)
        self.check('referee-notice-delivered-to-both',all(any(json.loads(row['body']).get('items',[{}])[0].get('data',{}).get('id')==blocked_action['id'] for row in self.snap(role)['ledger']) for role in ('provider','payer')),'Actual SUPPLY notices and receipts inform both authorized parties without accepting the blocked proposal.')
        challenge=self.ask('provider','referee','Explain the recorded basis and scope of referee action '+blocked_action['id']+'. This is a protocol challenge, not a formal clinical appeal.')
        self.supply('referee','provider','The action is maintained: the referenced answer is partial and no final answer or accepted withdrawal has arrived. This is a bounded protocol finding; use the external challenge route for further review.',[challenge],data={'challenged_action':blocked_action['id'],'review_result':'maintained','clinical_outcome_asserted':False})
        self.check('referee-challenge-answered',next(d for d in self.snap('provider')['duties'] if d['mid']==challenge['message_id'])['state']=='answered','An actual linked REQUEST/SUPPLY challenge exchange completes; independent appeal adjudication is not claimed.')
        self.case=refereed_case
        observer=deepcopy(agreement);observer['modes']=['observe'];observer['powers']=['observe','report']
        observer['id']='urn:coin:test:observer-agreement'
        observer_consents=deepcopy(consents)
        for m in observer_consents:m['items'][0]['data']['agreement']['id']=observer['id']
        observing=Referee(observer,observer_consents,timing_context=TEST_TIMING_CONTEXT)
        self.check('observer-cannot-block',observing.evaluate(proposal,self.events)=='observe' and 'action' not in observing.decisions[-1],'An observer emits a report rather than an allow/block action; this is a unit probe using constructed consent observations.')
        self.supply('payer','provider','I cannot supply the remaining evidence. No further automated work is promised.',[q],completeness='unavailable')
        corrected=deepcopy(proposal);corrected['message_id']='payer:corrected-completion';corrected['items'][0]['text']='The final inability is now delivered; no further exchange work is committed.'
        self.check('referee-allows-repaired-proposal',judge.evaluate(corrected,self.events)=='allow','An explicit inability resolves the open answer duty before the new completion proposal.')
        self.send(corrected)
        reciprocal=self.ask('payer','provider','Supply the reciprocal scoped evidence or final inability.')
        self.supply('provider','payer','Only some requested evidence is available; work remains open.',[reciprocal],completeness='partial')
        reciprocal_close=self.message('provider','payer',[{'item_id':'C','type':'STATUS','scope':'conversation','state':'completed','text':'Provider falsely claims completion after a partial answer.','checkpoint':{'id':'reciprocal-gate','captured_at':now(),'positions':{PARTIES['provider']:'observed-boundary'}}}])
        self.check('referee-applies-equally-to-provider',judge.evaluate(reciprocal_close,self.events)=='block','The same partial-answer/completion invariant blocks the provider and payer symmetrically.')
        self.supply('provider','payer','The remaining material cannot be supplied; no further collection is promised.',[reciprocal],completeness='unavailable')
        reused=self.message('payer','provider',[{'item_id':'S','type':'SUPPLY','text':'Changed body using a previous valid clearance.'}])
        status,body,_=self.post('provider','/coin/v1/messages',reused,'synthetic-payer',{'Coin-Assurance-Action':judge.decisions[-1]['action']['id']})
        self.check('referee-clearance-is-body-bound',status==403,'A real clearance for another message cannot authorize different bytes.')
        try:outside=deepcopy(corrected);outside['conversation_id']='urn:coin:test:other';judge.evaluate(outside,self.events)
        except PermissionError:self.check('referee-scope-enforced',True,'A consented referee has no authority over an unrelated conversation.')
        else:raise AssertionError('Referee escaped its conversation scope.')
        (self.output/'referee-actions.json').write_text(json.dumps(judge.decisions+observing.decisions,indent=2)+'\n',encoding='utf-8')
        self.narrative('Mutually consented gate, false completion, observer limit, and repaired exchange',start)

    def generated_probes(self):
        cases=[]
        for same_supplier,same_requester,same_conversation,completeness,retry in itertools.product((True,False),(True,False),(True,False),('partial','complete','unavailable'),(False,True)):
            q=envelope('provider','generated-q','urn:coin:test:generated',PARTIES['payer'],[{'item_id':'Q','type':'REQUEST','text':'Supply the scoped record.'}])
            s=envelope('payer' if same_supplier else 'referee','generated-s','urn:coin:test:generated' if same_conversation else 'urn:coin:test:unrelated',PARTIES['provider' if same_requester else 'auditor'],[{'item_id':'S','type':'SUPPLY','answers':[{'message_id':q['message_id'],'item_id':'Q'}],'completeness':completeness,'text':'Declared generated response and limitations.'}])
            events=[{'id':str(i),'at':now(),'actor':m['recipient'],'kind':'receive','result':'accepted','message':m} for i,m in enumerate([q,s]+([s] if retry else []))]
            result=analyze_trace({'version':'unified-draft-4','answer_interval_seconds':600,'events':events})
            valid=same_supplier and same_requester and same_conversation;expected='answered' if valid and completeness!='partial' else 'open'
            if result['obligations'][0]['state']!=expected or bool(result['violations'])==valid:raise AssertionError('Generated boundary oracle mismatch.')
            cases.append({'supplier_matches':same_supplier,'requester_matches':same_requester,'conversation_matches':same_conversation,'completeness':completeness,'retry':retry,'expected_state':expected,'observed_state':result['obligations'][0]['state'],'violations':result['violations']})
        (self.output/'generated-boundaries.json').write_text(json.dumps(cases,indent=2)+'\n',encoding='utf-8')
        self.check('generated-boundary-cross-product',len(cases)==48,'Forty-eight logical supplier/requester/conversation/completeness/retry combinations against an explicit independent boundary oracle; not HTTP executions.')

    def finish(self):
        snapshots={role:self.snap(role) for role in self.processes}
        accepted_trace=analyze_trace({'version':'unified-draft-4',**TEST_TIMING_CONTEXT,'events':self.events})
        self.check('accepted-trace-no-contradictions',not accepted_trace['violations'],'The complete accepted-message corpus passes the bounded logical checker; open durability-probe duties are explicitly retained, not declared complete.')
        report={'version':'unified-draft-4','checks':'passed','checked_at':now(),'assertions':self.checks,'assertion_count':len(self.checks),'http_attempts_recorded':len(self.http),'conversations_generated':len(self.narratives),'generated_boundary_cases':48,'scope':'Same-author deterministic roleplay, actual loopback HTTP, separate processes/SQLite stores, three real crash boundaries, bounded reference referee. Test-control authenticated clearance installation models trusted referee lookup; no production proof/key mechanism is claimed. Not independent-vendor, production, or clinical conformance.','not_exercised':['Production TLS/federated identity','Real EHR/PAS transactions or clinical adjudication','Independent stakeholder review','Production referee high availability, appeal adjudication, or neutral governance','Arbitrary URL/PDF/query execution security'],'narratives':self.narratives}
        report['readable_scenarios']=len(self.narratives)
        report['conversations_generated']=len({m['conversation_id'] for m in self.messages})
        report['bounded_trace']={'violations':accepted_trace['violations'],'unresolved':accepted_trace['unresolved'],'open_durability_probe_duties':sum(o['state']=='open' for o in accepted_trace['obligations']),'scope':'Open requests intentionally demonstrate retained unfinished receiver work; no completion claim is made for them.'}
        files={'report.json':report,'messages.json':self.messages,'http-attempts.json':self.http,'crash-observations.json':self.crashes,'trace.json':{'version':'unified-draft-4',**TEST_TIMING_CONTEXT,'events':self.events},'durable-snapshots.json':snapshots}
        for name,value in files.items():(self.output/name).write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
        readable=['# Synthetic provider–payer acid-test conversations','',report['scope'],'']
        for narrative in self.narratives:
            readable.extend(['## '+narrative['title'],''])
            for mid in narrative['message_ids']:
                message=next(m for m in self.messages if m['message_id']==mid)
                for item in message['items']:
                    if item['type']!='RECEIPT':readable.extend([f"**{message['sender'].rsplit(':',1)[-1]} → {message['recipient'].rsplit(':',1)[-1]} — {item['type']}** ({mid}#{item['item_id']})",'',item.get('text',item.get('reason','Structured artifact.')),''])
        (self.output/'conversations.md').write_text('\n'.join(readable),encoding='utf-8')
        artifacts={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in self.output.iterdir() if p.is_file() and p.suffix in ('.json','.jsonl','.md')}
        (self.output/'evidence-hashes.json').write_text(json.dumps(artifacts,indent=2)+'\n',encoding='utf-8')
        print(json.dumps({k:report[k] for k in ('version','checks','assertion_count','http_attempts_recorded','conversations_generated','generated_boundary_cases')},indent=2))

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',required=True,type=Path);args=parser.parse_args();output=args.output.resolve()
    if output.is_relative_to(ROOT) and not output.is_relative_to(ROOT/'reviews'):raise ValueError('Choose a new run directory outside the specification tree or under reviews/.')
    output.mkdir(parents=True,exist_ok=False);run=Run(output)
    try:
        for role in PARTIES:run.start(role)
        run.roleplays();run.transport_probes();run.query_probes();run.priority_probes();run.audit_probes();run.referee_probes();run.generated_probes();run.finish()
    except BaseException as failure:
        (output/'incomplete-run.json').write_text(json.dumps({'checks':'incomplete','failure_class':type(failure).__name__,'failure':str(failure),'passed_assertions':run.checks,'http_attempts_recorded':len(run.http),'scope':'Partial run evidence; never a conformance pass.'},indent=2)+'\n',encoding='utf-8')
        raise
    finally:
        for role in run.processes:run.stop(role)

if __name__=='__main__':main()
