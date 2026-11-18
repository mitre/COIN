"""Synthetic loopback receiver for destructive durability probes, not a COIN service.

Only this test executable exposes /test/* and crash injection. Never deploy it.
The same transport implementation is used by both roles: these are reference
experiments, not evidence of independent-vendor interoperability.
"""
from pathlib import Path
from datetime import datetime,timedelta,timezone
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import argparse,hashlib,json,os,secrets,sqlite3,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine import message_errors,message_digest

V='unified-draft-4'
PARTIES={r:'urn:coin:test:'+r for r in ('provider','payer','referee','auditor')}
TOKENS={'synthetic-'+r:identity for r,identity in PARTIES.items()}
MAX_BYTES=65536
# This test domain defines its own codes. They are not COIN Base values.
TIMING_REF={'id':'urn:coin:test:timing-policy','version':'1'}
PRIORITY_SYSTEM={'system':'urn:coin:test:priority','version':'1'}
PRIORITY_INTERVALS={'probe-a':600,'probe-b':1200}
TEST_TIMING_CONTEXT={'answer_interval_seconds':600,'default_timing_policy':TIMING_REF,'timing_policies':[{**TIMING_REF,'priority_rules':[{'priority':{**PRIORITY_SYSTEM,'code':code},'answer_interval_seconds':interval} for code,interval in PRIORITY_INTERVALS.items()]}]}
def answer_interval(item):
    selected=item.get('timing_policy',TIMING_REF)
    if (selected.get('id'),selected.get('version'))!=(TIMING_REF['id'],TIMING_REF['version']):raise ValueError('Unsupported timing policy.')
    priority=item.get('priority')
    if priority is None:return 600 # Explicit unprioritized-work agreement for this fixture.
    if {k:priority.get(k) for k in ('system','version')}!=PRIORITY_SYSTEM or priority.get('code') not in PRIORITY_INTERVALS:raise ValueError('Unsupported required domain priority.')
    return PRIORITY_INTERVALS[priority['code']]
def now():return datetime.now(timezone.utc).isoformat()
def encode(v):return json.dumps(v,separators=(',',':'),allow_nan=False).encode()
def strict(raw):
    def pairs(values):
        result={}
        for key,value in values:
            if key in result:raise ValueError('Duplicate JSON key.')
            result[key]=value
        return result
    def bad(value):raise ValueError('Non-finite JSON number: '+value)
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=bad)
def envelope(role,mid,conversation,recipient,items):
    return {'version':V,'message_id':role+':'+mid,'conversation_id':conversation,'sender':PARTIES[role],'recipient':recipient,'sent_at':now(),'subject':'Synthetic member 42','purpose':'protocol-acid-test','items':items}

class Store:
    def __init__(self,path,role):
        self.path=path;self.role=role;self.identity=PARTIES[role]
        with self.db() as db:
            db.executescript('''
            CREATE TABLE IF NOT EXISTS ledger(seq INTEGER PRIMARY KEY,mid TEXT UNIQUE,body TEXT,digest TEXT,direction TEXT);
            CREATE TABLE IF NOT EXISTS attempts(mid TEXT,digest TEXT,response TEXT,status INTEGER,PRIMARY KEY(mid,digest));
            CREATE TABLE IF NOT EXISTS jobs(mid TEXT PRIMARY KEY,done INTEGER DEFAULT 0,context TEXT,accepted_at TEXT);
            CREATE TABLE IF NOT EXISTS effects(mid TEXT,item TEXT,PRIMARY KEY(mid,item));
            CREATE TABLE IF NOT EXISTS duties(mid TEXT,item TEXT,conversation TEXT,owner TEXT,requester TEXT,state TEXT,due TEXT,PRIMARY KEY(mid,item));
            CREATE TABLE IF NOT EXISTS grants(principal TEXT PRIMARY KEY,allowed INTEGER);
            CREATE TABLE IF NOT EXISTS audit_grants(principal TEXT,target TEXT,PRIMARY KEY(principal,target));
            CREATE TABLE IF NOT EXISTS cursors(token TEXT PRIMARY KEY,principal TEXT,target TEXT,checkpoint TEXT,state TEXT,expires TEXT,consumed_by TEXT);
            CREATE TABLE IF NOT EXISTS gate_configs(conversation TEXT PRIMARY KEY,agreement TEXT,version TEXT,valid_until TEXT);
            CREATE TABLE IF NOT EXISTS clearances(id TEXT PRIMARY KEY,digest TEXT,agreement TEXT,version TEXT,decision TEXT);
            ''')
            for identity in PARTIES.values():db.execute('INSERT OR IGNORE INTO grants VALUES (?,1)',(identity,))
        self.recover()
    def db(self):
        db=sqlite3.connect(self.path,timeout=10);db.row_factory=sqlite3.Row
        db.execute('PRAGMA synchronous=FULL');return db
    def put(self,db,m,direction):
        db.execute('INSERT OR IGNORE INTO ledger(mid,body,digest,direction) VALUES (?,?,?,?)',(m['message_id'],encode(m).decode(),message_digest(m)['value'],direction))
    def audit_context(self,db,m,principal):
        item=next((x for x in m['items'] if x.get('audit')),None)
        if not item:return None
        audit=item['audit'];target=audit['target_conversation_id']
        if target==m['conversation_id']:raise PermissionError('Not authorized.')
        if not db.execute('SELECT 1 FROM audit_grants WHERE principal=? AND target=?',(principal,target)).fetchone():raise PermissionError('Not authorized.')
        reference={'message_id':m['message_id'],'item_id':item['item_id']}
        if 'continuation' in audit:
            cursor=db.execute('SELECT * FROM cursors WHERE token=?',(audit['continuation'],)).fetchone()
            if not cursor or cursor['principal']!=principal or cursor['target']!=target or cursor['checkpoint']!=json.dumps(audit.get('checkpoint'),sort_keys=True) or cursor['expires']<now() or cursor['consumed_by'] not in (None,m['message_id']):raise PermissionError('Not authorized.')
            state=json.loads(cursor['state']);state['answers'].append(reference)
            db.execute('UPDATE cursors SET consumed_by=? WHERE token=?',(m['message_id'],audit['continuation']))
            return state
        records=[json.loads(row['body']) for row in db.execute('SELECT body FROM ledger ORDER BY seq') if json.loads(row['body'])['conversation_id']==target]
        boundary=db.execute('SELECT COALESCE(MAX(seq),0) FROM ledger').fetchone()[0]
        cp={'id':self.role+':snapshot:'+str(boundary),'captured_at':now(),'positions':{self.identity:str(boundary)}}
        if 'checkpoint' in audit:raise PermissionError('Not authorized.') # This reference probe only resumes its retained cursor.
        return {'target':target,'checkpoint':cp,'records':records,'offset':0,'answers':[reference],'pages':[],'principal':principal}
    def receive(self,m,principal,failpoint=None,clearance=None):
        if m['sender']!=principal or m['recipient']!=self.identity:raise PermissionError('Not authorized.')
        role=next(k for k,v in PARTIES.items() if v==principal)
        if not m['message_id'].startswith(role+':'):raise PermissionError('Not authorized.')
        if m['subject']!='Synthetic member 42' or m['purpose']!='protocol-acid-test':raise PermissionError('Not authorized.')
        digest=message_digest(m);mid=m['message_id']
        with self.db() as db:
            db.execute('BEGIN IMMEDIATE')
            if not db.execute('SELECT allowed FROM grants WHERE principal=?',(principal,)).fetchone()['allowed']:raise PermissionError('Not authorized.')
            gate=db.execute('SELECT * FROM gate_configs WHERE conversation=?',(m['conversation_id'],)).fetchone()
            if gate:
                action=db.execute('SELECT * FROM clearances WHERE id=?',(clearance,)).fetchone()
                if not action or action['decision']!='allow' or action['digest']!=digest['value'] or action['agreement']!=gate['agreement'] or action['version']!=gate['version'] or gate['valid_until']<=now():raise PermissionError('Required authenticated referee clearance is absent.')
            retained=db.execute('SELECT * FROM attempts WHERE mid=? AND digest=?',(mid,digest['value'])).fetchone()
            if retained:return retained['status'],json.loads(retained['response'])
            previous=db.execute('SELECT digest FROM ledger WHERE mid=?',(mid,)).fetchone()
            problem=message_errors(m)
            for item in ([] if problem else m['items']):
                if item['type']=='REQUEST':
                    try:answer_interval(item)
                    except ValueError as error:problem.append(str(error))
                if item.get('query',{}).get('language') not in (None,'sql'):problem.append('Unsupported required query language.')
                if item['type']=='SUPPLY':
                    for answer in item.get('answers',[]):
                        q=db.execute('SELECT body FROM ledger WHERE mid=?',(answer['message_id'],)).fetchone()
                        if q:
                            original=json.loads(q['body'])
                            if original['sender']!=m['recipient'] or original['recipient']!=m['sender'] or original['conversation_id']!=m['conversation_id']:problem.append('Answer crosses its authenticated conversation or parties.')
                if item['type']=='RECEIPT':
                    prior=db.execute('SELECT body FROM ledger WHERE mid=?',(item['for_message']['message_id'],)).fetchone()
                    if prior:
                        original=json.loads(prior['body'])
                        if original['sender']!=m['recipient'] or original['recipient']!=m['sender'] or original['conversation_id']!=m['conversation_id']:problem.append('Receipt does not come from the intended recipient in this conversation.')
                        elif item['result']=='accepted' and item['received_digest']!=message_digest(original):problem.append('Receipt confirms a different attempted body.')
            if previous and previous['digest']!=digest['value']:problem.append('Message ID already identifies different content.')
            context=None if problem else self.audit_context(db,m,principal)
            rejected=bool(problem)
            receipt=None
            if rejected or any(i['type']!='RECEIPT' for i in m['items']):
                item={'item_id':'R','type':'RECEIPT','for_message':{'message_id':mid},'received_digest':digest,'result':'rejected' if rejected else 'accepted'}
                if rejected:item['reason']='; '.join(problem)
                receipt=envelope(self.role,'receipt:'+hashlib.sha256((mid+digest['value']+item['result']).encode()).hexdigest()[:24],m['conversation_id'],m['sender'],[item])
            response={'receipt':receipt,'messages':[]} if not rejected else {'error':{'code':'required-meaning','message':'Required meaning rejected.'},'receipt':receipt}
            status=422 if rejected else 202 if receipt else 200
            db.execute('INSERT INTO attempts VALUES (?,?,?,?)',(mid,digest['value'],encode(response).decode(),status))
            if not rejected:
                self.put(db,m,'inbound')
                if receipt:self.put(db,receipt,'outbound')
                db.execute('INSERT OR IGNORE INTO jobs(mid,context,accepted_at) VALUES (?,?,?)',(mid,json.dumps(context),now()))
            if failpoint=='before-commit':os._exit(85)
        if failpoint=='after-commit':os._exit(86)
        self.recover()
        if failpoint=='after-effects':os._exit(87)
        with self.db() as db:
            row=db.execute('SELECT * FROM attempts WHERE mid=? AND digest=?',(mid,digest['value'])).fetchone()
            return row['status'],json.loads(row['response'])
    def answer_effect(self,db,m,accepted_at=None):
        for item in m['items']:
            if item['type']=='REQUEST':
                db.execute('INSERT OR IGNORE INTO duties VALUES (?,?,?,?,?,?,?)',(m['message_id'],item['item_id'],m['conversation_id'],m['recipient'],m['sender'],'open',(datetime.fromisoformat(accepted_at or now())+timedelta(seconds=answer_interval(item))).isoformat()))
            elif item['type']=='SUPPLY':
                for ref in item.get('answers',[]):
                    db.execute('UPDATE duties SET state=? WHERE mid=? AND item=? AND conversation=? AND owner=? AND requester=?',('open' if item['completeness']=='partial' else 'answered',ref['message_id'],ref['item_id'],m['conversation_id'],m['sender'],m['recipient']))
            elif item['type']=='RECEIPT' and item['result']=='accepted':
                outbound=db.execute('SELECT body,digest FROM ledger WHERE mid=?',(item['for_message']['message_id'],)).fetchone()
                if outbound and outbound['digest']==item['received_digest']['value']:
                    original=json.loads(outbound['body'])
                    if original['sender']==m['recipient'] and original['recipient']==m['sender'] and original['conversation_id']==m['conversation_id']:
                        self.answer_effect(db,original)
    def recover(self):
        with self.db() as db:
            db.execute('BEGIN IMMEDIATE')
            jobs=db.execute('SELECT jobs.*,ledger.body,ledger.digest FROM jobs JOIN ledger USING(mid) WHERE done=0').fetchall()
            for job in jobs:
                m=json.loads(job['body']);self.answer_effect(db,m,job['accepted_at'])
                for item in m['items']:db.execute('INSERT OR IGNORE INTO effects VALUES (?,?)',(m['message_id'],item['item_id']))
                state=json.loads(job['context'])
                if state is not None:
                    page=state['records'][state['offset']:state['offset']+2];state['offset']+=len(page)
                    last=state['offset']>=len(state['records']);reply_id='audit:'+hashlib.sha256(m['message_id'].encode()).hexdigest()[:24]
                    state['pages'].append(self.role+':'+reply_id)
                    page_info={'number':len(state['pages']),'last':last}
                    if last:page_info['delivered_pages']=state['pages']
                    else:
                        token=secrets.token_hex(24);page_info['continuation']=token
                        db.execute('INSERT INTO cursors VALUES (?,?,?,?,?,?,NULL)',(token,state['principal'],state['target'],json.dumps(state['checkpoint'],sort_keys=True),json.dumps(state),(datetime.now(timezone.utc)+timedelta(minutes=10)).isoformat()))
                    history={'kind':'audit-history','id':'urn:coin:test:'+reply_id,'version':'1','target_conversation_id':state['target'],'checkpoint':state['checkpoint'],'custodians':[self.identity],'messages':page,'page':page_info}
                    supply={'item_id':'S','type':'SUPPLY','answers':state['answers'],'completeness':'unavailable' if last else 'partial','text':'Authorized local custody only; other custodians and private Activity Records are unavailable.','data':history,'sources':[{'origin':'Synthetic durable local ledger'}],'coverage':{'locations':[self.identity],'period':'Beginning through '+state['checkpoint']['id'],'method':'Retained checkpoint ledger export.','gaps':['Shared-history completeness is not established.']}}
                    items=[supply]
                    if last:items.append({'item_id':'W','type':'STATUS','for_items':state['answers'],'state':'completed','text':'This local export is finished with explicit shared-history limitations; no further collection is promised.'})
                    if not last:items.append({'item_id':'W','type':'STATUS','for_items':state['answers'],'state':'waiting','text':'The next retained page is available.','next_step':'Process authorized continuation or report final inability at the checkpoint.','timing_policy':TIMING_REF,'resumption_event':'Authorized continuation request.','fallback':'Report final inability and retain the cursor expiry limitation.'})
                    reply=envelope(self.role,reply_id,m['conversation_id'],m['sender'],items)
                    self.put(db,reply,'outbound')
                    response=json.loads(db.execute('SELECT response FROM attempts WHERE mid=? AND digest=?',(m['message_id'],job['digest'])).fetchone()[0]);response['messages']=[reply]
                    db.execute('UPDATE attempts SET response=? WHERE mid=? AND digest=?',(encode(response).decode(),m['message_id'],job['digest']))
                db.execute('UPDATE jobs SET done=1 WHERE mid=?',(m['message_id'],))
    def record_outbound(self,m):
        if m['sender']!=self.identity:raise ValueError('Wrong outbox actor.')
        with self.db() as db:self.put(db,m,'outbound')
    def snapshot(self):
        with self.db() as db:return {name:[dict(r) for r in db.execute('SELECT * FROM '+name)] for name in ('ledger','attempts','jobs','effects','duties','grants')}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--role',required=True,choices=list(PARTIES));parser.add_argument('--db',required=True,type=Path);parser.add_argument('--ready',required=True,type=Path)
    args=parser.parse_args();store=Store(args.db,args.role);control=secrets.token_hex(24)
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def reply(self,status,value):
            raw=encode(value);self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(raw)));self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(raw)
        def do_POST(self):
            try:
                length=int(self.headers.get('Content-Length','0'))
                if length>MAX_BYTES:return self.reply(413,{'error':{'code':'too-large','message':'Message exceeds the synthetic limit.'}})
                principal=TOKENS.get(self.headers.get('Authorization','').removeprefix('Bearer '))
                if self.path.startswith('/test/'):
                    if self.headers.get('X-Test-Control')!=control:raise PermissionError()
                    data=strict(self.rfile.read(length))
                    if self.path=='/test/outbox':store.record_outbound(data);return self.reply(200,{'recorded':True})
                    if self.path=='/test/snapshot':return self.reply(200,store.snapshot())
                    if self.path=='/test/grant-audit':
                        with store.db() as db:db.execute('INSERT OR IGNORE INTO audit_grants VALUES (?,?)',(data['principal'],data['target']))
                        return self.reply(200,{'granted':True})
                    if self.path=='/test/revoke':
                        with store.db() as db:db.execute('UPDATE grants SET allowed=0 WHERE principal=?',(data['principal'],))
                        return self.reply(200,{'revoked':True})
                    if self.path=='/test/configure-gate':
                        with store.db() as db:db.execute('INSERT OR REPLACE INTO gate_configs VALUES (?,?,?,?)',(data['conversation'],data['agreement'],data['version'],data['valid_until']))
                        return self.reply(200,{'configured':True})
                    if self.path=='/test/clearance':
                        with store.db() as db:db.execute('INSERT OR IGNORE INTO clearances VALUES (?,?,?,?,?)',(data['id'],data['received_digest']['value'],data['agreement']['id'],data['agreement']['version'],data['decision']))
                        return self.reply(200,{'recorded':True})
                    return self.reply(404,{'error':{'code':'not-found','message':'Not found.'}})
                if self.path!='/coin/v1/messages':return self.reply(404,{'error':{'code':'not-found','message':'Not found.'}})
                if not principal:return self.reply(401,{'error':{'code':'unauthorized','message':'Not authorized.'}})
                data=strict(self.rfile.read(length));failpoint=self.headers.get('X-Test-Crash') if self.headers.get('X-Test-Control')==control else None
                status,response=store.receive(data,principal,failpoint,self.headers.get('Coin-Assurance-Action'));self.reply(status,response)
            except PermissionError:self.reply(403,{'error':{'code':'forbidden','message':'Not authorized.'}})
            except (ValueError,KeyError,TypeError,UnicodeError):self.reply(400,{'error':{'code':'invalid-message','message':'Invalid message.'}})
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    temporary=args.ready.with_suffix('.tmp')
    temporary.write_text(json.dumps({'port':server.server_port,'control':control}),encoding='utf-8')
    temporary.replace(args.ready)
    server.serve_forever()

if __name__=='__main__':main()
