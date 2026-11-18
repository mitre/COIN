from pathlib import Path
from copy import deepcopy
import itertools,json,sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine import ROOT,analyze_trace,message_digest,message_errors
from test_engine import message,receive,trace,A,B,AT

class Boundaries(unittest.TestCase):
    def test_earlier_checkpoint_is_within_accepted_handoff_deadline(self):
        q=message('q',A,B,[{'item_id':'Q','type':'REQUEST','text':'Supply the record.'}])
        handoff={'id':'h','at':AT,'actor':'urn:test:C','kind':'handoff','owner':'urn:test:C','for_items':[{'message_id':'q','item_id':'Q'}],'accepted':True,'due_at':'2026-11-15T15:00:00Z'}
        status=message('s',B,A,[{'item_id':'W','type':'STATUS','for_items':[{'message_id':'q','item_id':'Q'}],'state':'waiting','text':'Review remains pending.','owner':'urn:test:C','next_step':'Report the intermediate checkpoint.','due_at':'2026-11-15T14:30:00Z'}])
        result=analyze_trace(trace([receive('q',q),handoff,receive('s',status)]))
        self.assertEqual(result['violations'],[])

    def test_answer_party_conversation_and_completeness_cross_product(self):
        for right_recipient,right_conversation,completeness in itertools.product((True,False),(True,False),('partial','complete','unavailable')):
            with self.subTest(recipient=right_recipient,conversation=right_conversation,completeness=completeness):
                q=message('q',A,B,[{'item_id':'Q','type':'REQUEST','text':'Supply the scoped record.'}])
                s=message('s',B,A if right_recipient else 'urn:test:C',[{'item_id':'S','type':'SUPPLY','answers':[{'message_id':'q','item_id':'Q'}],'completeness':completeness,'text':'Explicit scoped response and limitations.'}])
                if not right_conversation:s['conversation_id']='urn:test:other'
                result=analyze_trace(trace([receive('q',q),receive('s',s)]))
                valid=right_recipient and right_conversation
                self.assertEqual(bool(result['violations']),not valid)
                self.assertEqual(result['obligations'][0]['state'],'answered' if valid and completeness!='partial' else 'open')

    def test_receipt_cannot_acknowledge_changed_body_or_wrong_conversation(self):
        q=message('q',A,B,[{'item_id':'Q','type':'REQUEST','text':'Original need.'}])
        changed=deepcopy(q);changed['items'][0]['text']='Changed need.'
        for wrong_digest in (True,False):
            receipt=message('r',B,A,[{'item_id':'R','type':'RECEIPT','for_message':{'message_id':'q'},'result':'accepted','received_digest':message_digest(changed if wrong_digest else q)}])
            if not wrong_digest:receipt['conversation_id']='urn:test:other'
            result=analyze_trace(trace([receive('q',q),receive('r',receipt)]))
            self.assertTrue(result['violations'])
            self.assertIn('coin-receipts',{x['requirement'] for x in result['unresolved']})

    def test_jcs_identity_preserves_types_and_ignores_key_order(self):
        self.assertEqual(message_digest({'x':1,'y':'a'}),message_digest({'y':'a','x':1}))
        self.assertNotEqual(message_digest({'x':True}),message_digest({'x':1}))
        self.assertNotEqual(message_digest({'x':[1,2]}),message_digest({'x':[2,1]}))

    def test_noncanonical_numeric_payload_is_rejected_without_rounding(self):
        for value in (9007199254740992,float('nan'),float('inf')):
            m=message('m',A,B,[{'item_id':'S','type':'SUPPLY','data':{'exact_value':value}}])
            self.assertTrue(message_errors(m))

    def test_all_boolean_operators_against_completion_oracle(self):
        from test_engine import CriteriaLogic
        builder=CriteriaLogic()
        for op in ('all','any','not'):
            c=builder.criteria(op)
            if op=='not':c['expressions'][0]['operands']=['a']
            for a,b in itertools.product(('satisfied','not-satisfied','unresolved'),repeat=2):
                values=[a] if op=='not' else [a,b]
                possible=[[True,False] if x=='unresolved' else [x=='satisfied'] for x in values]
                outcomes=[all(v) if op=='all' else any(v) if op=='any' else not v[0] for v in itertools.product(*possible)]
                expected='satisfied' if all(outcomes) else 'not-satisfied' if not any(outcomes) else 'unresolved'
                from engine import evaluate_criteria
                self.assertEqual(evaluate_criteria(c,{'a':a,'b':b},'r'),expected)

if __name__=='__main__':unittest.main()
