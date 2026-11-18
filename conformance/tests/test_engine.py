from copy import deepcopy
from pathlib import Path
import itertools
import json
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine import ROOT, analyze_trace, artifact_errors, criteria_errors, evaluate_criteria, message_errors, message_digest
from check import load, evaluate_vector

V='unified-draft-4'
A='urn:test:A';B='urn:test:B'
AT='2026-11-15T14:00:00Z'

def message(mid,sender,recipient,items):
    for item in items:
        if item.get('type')=='STATUS' and item.get('scope')=='conversation':item.setdefault('checkpoint',{'id':'test','captured_at':AT,'positions':{sender:'test-position'}})
        if item.get('type')=='STATUS' and item.get('state')=='waiting':
            item.setdefault('resumption_event','Review returns.');item.setdefault('fallback','Escalate to the recorded owner.')
    return {'version':V,'message_id':mid,'conversation_id':'urn:test:conversation','sender':sender,'recipient':recipient,'sent_at':AT,'subject':'Synthetic test','purpose':'conformance','items':items}
def receive(eid,m):return {'id':eid,'at':AT,'actor':m['recipient'],'kind':'receive','message':m,'result':'accepted'}
def trace(events):return {'version':V,'answer_interval_seconds':600,'events':events}

class RecordedBehavior(unittest.TestCase):
    def test_all_published_vectors(self):
        for vector in load(ROOT/'static/conformance/vectors.json')['vectors']:
            with self.subTest(vector=vector['id']):evaluate_vector(vector)

    def test_unavailable_answer_and_completion_are_order_independent(self):
        q=message('q',A,B,[{'item_id':'Q','type':'REQUEST','text':'Which records exist?'}])
        answer={'item_id':'S','type':'SUPPLY','answers':[{'message_id':'q','item_id':'Q'}],'completeness':'unavailable','text':'The authorized archive is unavailable.'}
        complete={'item_id':'C','type':'STATUS','scope':'conversation','state':'completed','text':'No further retrieval or reporting work is promised.'}
        for items in ([answer,complete],[complete,answer]):
            result=analyze_trace(trace([receive('q',q),receive('a',message('a',B,A,items))]))
            self.assertEqual(result['violations'],[])
            self.assertEqual(result['obligations'][0]['state'],'answered')
            self.assertEqual(result['obligations'][0]['answer_completeness'],'unavailable')

    def test_missing_receipt_is_unresolved_not_substantive_nonresponse(self):
        q=message('q',A,B,[{'item_id':'Q','type':'REQUEST','text':'What is known?'}])
        result=analyze_trace(trace([receive('q',q)]))
        self.assertEqual(result['violations'],[])
        self.assertIn('coin-receipts',{x['requirement'] for x in result['unresolved']})

    def test_real_receipt_clears_delivery_uncertainty_without_answering(self):
        q=message('q',A,B,[{'item_id':'Q','type':'REQUEST','text':'What is known?'}])
        receipt=message('r',B,A,[{'item_id':'R','type':'RECEIPT','for_message':{'message_id':'q'},'result':'accepted','received_digest':message_digest(q)}])
        result=analyze_trace(trace([receive('q',q),receive('r',receipt)]))
        self.assertEqual(result['violations'],[])
        self.assertNotIn('coin-receipts',{x['requirement'] for x in result['unresolved']})
        self.assertEqual(result['obligations'][0]['state'],'open')

    def test_historical_query_inside_audit_does_not_create_work(self):
        m=message('audit',A,B,[{'item_id':'S','type':'SUPPLY','data':{'kind':'audit-history','id':'urn:test:audit','version':'1','target_conversation_id':'old','checkpoint':{'id':'p1','captured_at':AT,'positions':{'urn:test:A':'end'}},'custodians':[A],'messages':[{'message_id':'old-q','items':[{'type':'REQUEST','query':{'language':'sql','expression':'SELECT 1'}}]}]}}])
        result=analyze_trace(trace([receive('audit',m)]))
        self.assertEqual(result['violations'],[])
        self.assertEqual(result['obligations'],[])

    def test_unknown_applicability_cannot_be_a_definite_finding(self):
        value=load(ROOT/'static/examples/artifacts.json')[2]
        value['findings'][0]['state']='not-satisfied'
        self.assertTrue(artifact_errors(value))

    def test_binding_requires_timezone_and_real_parameter_types(self):
        value=load(ROOT/'static/examples/formal-query.json')
        value['sent_at']='2026-11-15T14:00:00'
        self.assertTrue(message_errors(value))
        value=load(ROOT/'static/examples/formal-query.json')
        value['items'][0]['query']['parameters']['1']['value']=True
        self.assertTrue(message_errors(value))

    def test_missing_event_does_not_prove_item_effect(self):
        result=analyze_trace(trace([{'id':'effect','at':AT,'actor':B,'kind':'effect','for_event':'unobserved','item_id':'Q'}]))
        self.assertEqual(result['violations'],[])
        self.assertIn('coin-references',{x['requirement'] for x in result['unresolved']})

    def test_old_revision_answer_is_retained_without_discharging_revised_need(self):
        q=message('q',A,B,[{'item_id':'Q','type':'REQUEST','text':'Supply the primary record.'}])
        revision=message('change',A,B,[{'item_id':'M','type':'AMEND','target':{'message_id':'q','item_id':'Q'},'operation':'replace','reason':'Corrected scope.','replacement':{'type':'REQUEST','text':'Supply the archive record.'}}])
        answer=message('s',B,A,[{'item_id':'S','type':'SUPPLY','text':'The primary record is available.','answers':[{'message_id':'q','item_id':'Q'}],'completeness':'complete'}])
        result=analyze_trace(trace([receive('q',q),receive('change',revision),receive('s',answer)]))
        self.assertEqual(result['violations'],[])
        self.assertEqual(result['obligations'][0]['state'],'open')
        self.assertIn('coin-answers',{x['requirement'] for x in result['unresolved']})
        answer['items'][0]['answers']=[{'message_id':'change','item_id':'M'}]
        answer['items'][0]['text']='The archive record is available.'
        result=analyze_trace(trace([receive('q',q),receive('change',revision),receive('s',answer)]))
        self.assertEqual(result['violations'],[])
        self.assertEqual(result['obligations'][0]['state'],'answered')

    def test_handoff_scope_does_not_authorize_a_later_checkpoint(self):
        q=message('q',A,B,[{'item_id':'Q','type':'REQUEST','text':'Supply the record.'}])
        h={'id':'h','at':AT,'actor':'urn:test:C','kind':'handoff','owner':'urn:test:C','for_items':[{'message_id':'q','item_id':'Q'}],'accepted':True,'due_at':'2026-11-15T15:00:00Z'}
        s=message('s',B,A,[{'item_id':'W','type':'STATUS','state':'waiting','text':'Review is pending.','for_items':[{'message_id':'q','item_id':'Q'}],'owner':'urn:test:C','next_step':'Review.','due_at':'2026-11-15T16:00:00Z'}])
        result=analyze_trace(trace([receive('q',q),h,receive('s',s)]))
        self.assertIn('coin-handoff',{x['requirement'] for x in result['violations']})

class CriteriaLogic(unittest.TestCase):
    def criteria(self,operator,count=None):
        exp={'id':'r','operator':operator,'operands':['a','b']}
        if count is not None:exp['count']=count
        return {'kind':'criteria','id':'urn:test:criteria','version':'1','title':'Synthetic predicates','sources':[{'origin':'Synthetic test author'}],'criteria':[{'id':'a','statement':'A'},{'id':'b','statement':'B'}],'expressions':[exp],'result':'r'}

    def test_count_operators_against_all_boolean_completions(self):
        # Independent oracle: enumerate all resolutions of unknown operands.
        values=['satisfied','not-satisfied','unresolved']
        for op in ('at-least','at-most','exactly'):
            for count in range(1 if op=='at-least' else 0,3):
                c=self.criteria(op,count)
                for pair in itertools.product(values,repeat=2):
                    choices=[[True,False] if s=='unresolved' else [s=='satisfied'] for s in pair]
                    outcomes=[]
                    for resolved in itertools.product(*choices):
                        n=sum(resolved)
                        outcomes.append(n>=count if op=='at-least' else n<=count if op=='at-most' else n==count)
                    expected='satisfied' if all(outcomes) else 'not-satisfied' if not any(outcomes) else 'unresolved'
                    self.assertEqual(evaluate_criteria(c,dict(zip(('a','b'),pair)),'r'),expected,(op,count,pair))

    def test_repeated_ids_cycles_and_missing_references_are_rejected(self):
        c=self.criteria('all');c['criteria'].append(deepcopy(c['criteria'][0]))
        self.assertTrue(criteria_errors(c))
        c=self.criteria('all');c['expressions'][0]['operands']=['a','r']
        self.assertTrue(criteria_errors(c))
        c=self.criteria('all');c['expressions'][0]['operands']=['a','missing']
        self.assertTrue(criteria_errors(c))

    def test_unknown_state_is_not_coerced_to_false(self):
        with self.assertRaises(ValueError):evaluate_criteria(self.criteria('all'),{'a':False},'r')

if __name__=='__main__':unittest.main()
