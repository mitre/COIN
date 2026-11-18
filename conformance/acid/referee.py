"""Bounded synthetic referee. Authorization evidence is its authenticated ledger.

It uses the published checker for specified protocol observations, never a
clinical truth oracle. Both parties must consent to the exact immutable grant.
"""
from pathlib import Path
from datetime import datetime,timezone
import json,secrets,sqlite3,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine import analyze_trace,artifact_errors,message_digest,message_errors

class Referee:
    def __init__(self,agreement,consent_messages,timing_context=None):
        if artifact_errors(agreement):raise ValueError('Invalid referee agreement.')
        self.agreement=agreement;self.decisions=[];self.instance=secrets.token_hex(8)
        self.timing_context=timing_context or {'answer_interval_seconds':600}
        selected={'id':agreement['id'],'version':agreement['version']}
        self.consented=set()
        for message in consent_messages:
            for item in message['items']:
                value=item.get('data',{})
                if value.get('kind')=='assurance-consent' and value.get('agreement')==selected and value.get('participant')==message['sender']:
                    self.consented.add(message['sender'])
    def evaluate(self,message,events,enforce=True):
        a=self.agreement;required=set(a['participants'])|{a['referee']}
        instant=datetime.now(timezone.utc)
        if not required.issubset(self.consented):raise PermissionError('Every participant and referee must consent to this exact revision.')
        if not datetime.fromisoformat(a['valid_from'].replace('Z','+00:00'))<=instant<datetime.fromisoformat(a['valid_until'].replace('Z','+00:00')):raise PermissionError('Referee agreement is not currently valid.')
        if message['conversation_id'] not in a['conversation_ids'] or not {message['sender'],message['recipient']}.issubset(a['participants']):raise PermissionError('Attempt is outside referee scope.')
        if 'messages' not in a['content_classes']:raise PermissionError('This reference check requires message access; metadata permission alone is insufficient.')
        event={'id':'proposed:'+message['message_id'],'at':message['sent_at'],'kind':'receive','actor':message['recipient'],'message':message,'result':'accepted'}
        findings=analyze_trace({'version':'unified-draft-4',**self.timing_context,'events':events+[event]})
        relevant=[f for f in findings['violations'] if f['requirement'] in a['requirement_ids'] and f['event']==event['id']]
        violation=bool(message_errors(message) or relevant)
        can_block='gate' in a['modes'] and 'block-preacceptance' in a['powers']
        decision='block' if violation and enforce and can_block else 'allow'
        identity='urn:coin:test:action:'+self.instance+':'+str(len(self.decisions)+1)
        evidence_id=identity+':evidence'
        evidence={'id':evidence_id,'attempted_message':message,'considered_event_ids':[e['id'] for e in events],'checked_at':instant.isoformat()}
        if not (can_block and enforce):
            report={'kind':'assurance-report','id':identity+':report','version':'1','agreement':{'id':a['id'],'version':a['version']},'checkpoint':{'id':identity+':checkpoint','captured_at':instant.isoformat(),'positions':{a['referee']:message['message_id']}},'versions':{'base':'unified-draft-4'},'scope':'Authorized proposal/observed protocol evidence only; no enforcement power.','findings':[{'requirement':f['requirement'],'subjects':[message['message_id']],'result':'fail','evidence':[evidence_id],'limitations':['Bounded reference protocol check; substantive truth is not established.']} for f in relevant]}
            if artifact_errors(report):raise ValueError('Referee generated an invalid observation report.')
            self.decisions.append({'report':report,'evidence':evidence,'enforcement_authorized':False,'substantive_truth_established':False})
            return 'observe'
        action={'kind':'assurance-action','id':identity,'version':'1','agreement':{'id':a['id'],'version':a['version']},'for_message':{'message_id':message['message_id']},'received_digest':message_digest(message),'decision':decision,'requirement_ids':sorted({f['requirement'] for f in relevant}) or ['coin-http-json' if violation else 'coin-referee-enforcement'],'evidence':[evidence_id],'explanation':'Bounded observed protocol check; observer mode grants no blocking power.','decided_at':instant.isoformat()}
        if artifact_errors(action):raise ValueError('Referee generated an invalid action.')
        self.decisions.append({'action':action,'evidence':evidence,'findings':relevant,'enforcement_authorized':can_block,'substantive_truth_established':False})
        return decision
