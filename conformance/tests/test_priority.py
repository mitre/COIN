from copy import deepcopy
from datetime import timedelta
import unittest
from test_engine import message,receive,trace,A,B,AT
from engine import analyze_trace,instant,message_errors

SYSTEM={'system':'urn:coin:test:domain-priority','version':'fixture-1'}
POLICY={'id':'urn:coin:test:domain-timing','version':'fixture-1'}
def priority(code):return {**SYSTEM,'code':code}
def configuration():
    return {'default_timing_policy':POLICY,'timing_policies':[{**POLICY,'priority_rules':[
        {'priority':priority('domain-a'),'answer_interval_seconds':60},
        {'priority':priority('domain-b'),'answer_interval_seconds':1200}]}]}
def request(code=None):
    item={'item_id':'Q','type':'REQUEST','text':'Supply the scoped information.'}
    if code is not None:item['priority']=priority(code)
    return message('q',A,B,[item])
def inspect(q,extra_events=None,config=None):
    value=trace([receive('q',q)]+(extra_events or []));value.update(configuration() if config is None else config)
    return analyze_trace(value)

class DomainPriority(unittest.TestCase):
    def test_base_accepts_arbitrary_qualified_domain_codes(self):
        for system,code in (('urn:example:manufacturing','a-custom-code'),('urn:example:healthcare','987')):
            q=request();q['items'][0]['priority']={'system':system,'version':'2026','code':code}
            self.assertEqual(message_errors(q),[])

    def test_domain_mapping_derives_due_without_request_timestamp(self):
        for code,seconds in (('domain-a',60),('domain-b',1200)):
            result=inspect(request(code))
            self.assertEqual(result['violations'],[])
            self.assertEqual(instant(result['obligations'][0]['due_at']),instant(AT)+timedelta(seconds=seconds))

    def test_omission_has_no_base_default(self):
        result=inspect(request())
        self.assertIsNone(result['obligations'][0]['priority'])
        self.assertEqual(instant(result['obligations'][0]['due_at']),instant(AT)+timedelta(seconds=600))

    def test_only_explicit_domain_default_is_used(self):
        config=configuration();config['timing_policies'][0]['default_priority']=priority('domain-b')
        result=inspect(request(),config=config)
        self.assertEqual(result['obligations'][0]['priority'],priority('domain-b'))
        self.assertEqual(instant(result['obligations'][0]['due_at']),instant(AT)+timedelta(seconds=1200))

    def test_unsupported_or_wrong_version_priority_is_not_silently_downgraded(self):
        for q in (request('unsupported'),request('domain-a')):
            if q['items'][0]['priority']['code']=='domain-a':q['items'][0]['priority']['version']='different-version'
            result=inspect(q)
            self.assertIn('coin-spec-alignment',{v['requirement'] for v in result['violations']})
            self.assertIsNone(result['obligations'][0]['due_at'])

    def test_missing_policy_evidence_is_indeterminate(self):
        result=inspect(request('domain-a'),config={})
        self.assertEqual(result['violations'],[])
        self.assertIn('coin-priority',{v['requirement'] for v in result['unresolved']})

    def test_requested_deadline_alone_is_not_an_agreement(self):
        q=request('domain-b');q['items'][0]['due_at']='2026-11-15T14:00:30Z'
        result=inspect(q)
        self.assertEqual(instant(result['obligations'][0]['due_at']),instant(AT)+timedelta(seconds=1200))

    def test_established_deadline_is_an_additional_constraint(self):
        config=configuration();config['agreed_deadlines']=[{'request':{'message_id':'q','item_id':'Q'},'due_at':'2026-11-15T14:00:30Z'}]
        result=inspect(request('domain-b'),config=config)
        self.assertEqual(instant(result['obligations'][0]['due_at']),instant(AT)+timedelta(seconds=30))

    def test_priority_change_and_retry_do_not_restart_or_extend_clock(self):
        q=request('domain-a')
        change=message('change',A,B,[{'item_id':'M','type':'AMEND','target':{'message_id':'q','item_id':'Q'},'operation':'replace','reason':'Recorded priority change; existing deadline stays binding.','replacement':{'type':'REQUEST','text':'Supply the same information.','priority':priority('domain-b')}}])
        event=receive('change',change);event['at']='2026-11-15T14:00:20Z'
        retry=receive('retry',q);retry['at']='2026-11-15T14:00:40Z'
        result=inspect(q,[event,retry])
        self.assertEqual(result['violations'],[])
        self.assertEqual(instant(result['obligations'][0]['due_at']),instant(AT)+timedelta(seconds=60))

    def test_active_status_needs_next_step_but_not_repeated_timing_fields(self):
        for state in ('waiting','in-progress'):
            item={'item_id':'W','type':'STATUS','for_items':[{'message_id':'q','item_id':'Q'}],'state':state,'text':'Work remains open.','next_step':'Perform the agreed next action.'}
            m=message('s',B,A,[item])
            self.assertEqual(message_errors(m),[])
            self.assertNotIn('due_at',item)
            item.pop('next_step')
            self.assertTrue(message_errors(m))

    def test_amended_status_also_accepts_policy_timing(self):
        replacement={'type':'STATUS','for_items':[{'message_id':'q','item_id':'Q'}],'state':'in-progress','text':'Corrected next action.','next_step':'Perform the corrected action.','timing_policy':POLICY}
        m=message('s',B,A,[{'item_id':'M','type':'AMEND','target':{'message_id':'old','item_id':'W'},'operation':'replace','reason':'Correct the status.','replacement':replacement}])
        self.assertEqual(message_errors(m),[])

if __name__=='__main__':unittest.main()
