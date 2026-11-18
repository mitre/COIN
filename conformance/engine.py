"""Bounded artifact and observed-trace checks, not an endpoint implementation.

Input events are supplied observations. This module cannot prove their honesty,
physical durability, semantic completeness, or clinical truth.
"""
from __future__ import annotations
from datetime import datetime, timedelta
from pathlib import Path
import base64
import hashlib
import json
import rfc8785

from jsonschema import Draft202012Validator, FormatChecker
from jsonschema.exceptions import best_match
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / 'static' / 'schemas'
SCHEMAS = {p.stem.replace('.schema', ''): json.loads(p.read_text(encoding='utf-8'))
           for p in SCHEMA_DIR.glob('*.schema.json')}
REGISTRY = Registry().with_resources((v['$id'], Resource.from_contents(v)) for v in SCHEMAS.values())

def schema_errors(value, name):
    validator = Draft202012Validator(SCHEMAS[name], registry=REGISTRY, format_checker=FormatChecker())
    errors = list(validator.iter_errors(value))
    if not errors:
        return []
    error = best_match(errors)
    return [f"/{'/'.join(map(str, error.absolute_path))}: {error.message}"]

def key(reference):
    return reference['message_id'] + '#' + reference['item_id']

def instant(value):
    return datetime.fromisoformat(value.replace('Z', '+00:00'))

def message_digest(value):
    return {'algorithm':'sha-256','value':hashlib.sha256(rfc8785.dumps(value)).hexdigest()}

def criteria_errors(value):
    errors = schema_errors(value, 'criteria')
    if errors:
        return errors
    entries = value['criteria'] + value['expressions']
    ids = [x['id'] for x in entries]
    if len(ids) != len(set(ids)):
        errors.append('Duplicate criterion/expression identifier.')
    nodes = {x['id']: x for x in entries}
    expressions = {x['id']: x for x in value['expressions']}
    if 'result' in value and value['result'] not in expressions:
        errors.append('result must identify an expression.')
    for expression in value['expressions']:
        n = len(expression['operands'])
        if expression['operator'] in ('at-least', 'at-most', 'exactly'):
            minimum = 1 if expression['operator'] == 'at-least' else 0
            if not minimum <= expression['count'] <= n:
                errors.append('Count outside operand bounds: ' + expression['id'])
        for target in expression['operands']:
            if target not in nodes:
                errors.append('Missing operand: ' + target)
    active, complete = set(), set()
    def walk(identifier):
        if identifier in active:
            errors.append('Cyclic expression: ' + identifier)
            return
        if identifier in complete or identifier not in expressions:
            return
        active.add(identifier)
        for operand in expressions[identifier]['operands']:
            walk(operand)
        active.remove(identifier)
        complete.add(identifier)
    for identifier in expressions:
        walk(identifier)
    for criterion in value['criteria']:
        terms = [b['term'] for b in criterion.get('bindings', [])]
        if len(terms) != len(set(terms)):
            errors.append('Repeated binding term: ' + criterion['id'])
        for binding in criterion.get('bindings', []):
            codes = [(c['system'], c['code'], c.get('version')) for c in binding.get('codes', [])]
            if len(codes) != len(set(codes)):
                errors.append('Repeated terminology code: ' + criterion['id'])
    return errors

def evaluate_criteria(criteria, states, target):
    errors = criteria_errors(criteria)
    if errors:
        raise ValueError('; '.join(errors))
    valid = {'satisfied', 'not-satisfied', 'unresolved'}
    if any(state not in valid for state in states.values()):
        raise ValueError('Unknown finding state.')
    nodes = {x['id']: x for x in criteria['criteria'] + criteria['expressions']}
    memo = {}
    def evaluate(identifier):
        if identifier in memo:
            return memo[identifier]
        node = nodes[identifier]
        if 'operator' not in node:
            # Missing input is computationally unknown, not an invented recorded finding.
            return states.get(identifier, 'unresolved')
        values = [evaluate(x) for x in node['operands']]
        s, u, n = values.count('satisfied'), values.count('unresolved'), len(values)
        op, count = node['operator'], node.get('count')
        yes = no = False
        if op == 'all': yes, no = s == n, 'not-satisfied' in values
        elif op == 'any': yes, no = s > 0, s == 0 and u == 0
        elif op == 'not': yes, no = values[0] == 'not-satisfied', values[0] == 'satisfied'
        elif op == 'at-least': yes, no = s >= count, s + u < count
        elif op == 'at-most': yes, no = s + u <= count, s > count
        elif op == 'exactly': yes, no = s == count and u == 0, s > count or s + u < count
        answer = 'satisfied' if yes else 'not-satisfied' if no else 'unresolved'
        memo[identifier] = answer
        return answer
    if target not in nodes:
        raise ValueError('Unknown target: ' + target)
    return evaluate(target)

def content_errors(content, file=False):
    errors = []
    if 'content' not in content:
        return errors  # Availability and actual remote bytes require a runtime probe.
    raw = content['content']
    if content.get('encoding') == 'base64':
        try:
            if not isinstance(raw, str) or any(c.isspace() for c in raw):
                raise ValueError('Base64 must be a string without whitespace.')
            data = base64.b64decode(raw, validate=True)
            if base64.b64encode(data).decode('ascii') != raw:
                raise ValueError('Noncanonical base64 padding or alphabet.')
        except (ValueError, TypeError) as exc:
            return ['Invalid base64: ' + str(exc)]
    elif isinstance(raw, str):
        data = raw.encode('utf-8')
    else:
        if file:
            return ['A file must identify its exact serialized bytes, not an unspecified JSON serialization.']
        return errors
    if 'size_bytes' in content and len(data) != content['size_bytes']:
        errors.append('Decoded file size differs from descriptor.')
    if 'digest' in content and hashlib.sha256(data).hexdigest() != content['digest']['value']:
        errors.append('Decoded file digest differs from descriptor.')
    return errors

def artifact_errors(value):
    errors = schema_errors(value, 'artifact')
    if errors:
        return errors
    kind = value['kind']
    if kind == 'criteria':
        return criteria_errors(value)
    if kind in ('requirements', 'evidence') and 'representation' in value:
        errors.extend(content_errors(value['representation']))
        represented = value['representation'].get('content')
        if isinstance(represented, dict) and represented.get('kind') == 'criteria':
            errors.extend(criteria_errors(represented))
    if kind == 'assessment':
        identifiers = [f['target_id'] for f in value['findings']]
        if len(identifiers) != len(set(identifiers)):
            errors.append('Repeated target finding.')
        if not set(identifiers).issubset(value['targets']):
            errors.append('Finding for an unassigned target.')
    if kind == 'activity-record':
        identifiers = [a['id'] for a in value['activities']]
        if len(identifiers) != len(set(identifiers)):
            errors.append('Repeated activity identity.')
    if kind == 'audit-history':
        for record in value.get('attachment_records', []):
            errors.extend(content_errors(record['current'], file=True))
    if kind == 'assurance-agreement':
        if instant(value['valid_until'])<=instant(value['valid_from']):
            errors.append('Assurance agreement has no positive validity interval.')
        if value['referee'] in value['participants']:
            errors.append('The referee must be identified separately from the assessed participants.')
        if 'block-preacceptance' in value['powers'] and 'gate' not in value['modes']:
            errors.append('Blocking power requires gate mode.')
        if 'accept-as-recipient' in value['powers'] and 'delegated-receiver' not in value['modes']:
            errors.append('Endpoint acceptance requires explicit delegated-receiver mode.')
    if kind == 'pa-decision':
        identifiers = [o['service_line'] for o in value['outcomes']]
        if len(identifiers) != len(set(identifiers)):
            errors.append('Repeated decision service line.')
        for outcome in value['outcomes']:
            if instant(outcome['validity']['through']) < instant(outcome['validity']['from']):
                errors.append('Decision validity ends before it starts.')
            if outcome['result'] == 'denied' and 'review_route' not in outcome:
                errors.append('An adverse result requires its review route.')
            if outcome['result'] == 'partially-approved' and not all(x in outcome for x in ('approved_scope', 'quantity', 'review_route')):
                errors.append('Partial approval must distinguish approved and unapproved scope.')
    return errors

def message_errors(message):
    errors = schema_errors(message, 'message')
    if errors:
        return errors
    try:
        message_digest(message)
    except rfc8785.CanonicalizationError as exc:
        return ['Message is not canonicalizable under RFC 8785: '+str(exc)]
    ids = [i['item_id'] for i in message['items']]
    if len(ids) != len(set(ids)):
        errors.append('Repeated item identifier.')
    for item in message['items']:
        files = item.get('attachments', []) + item.get('replacement', {}).get('attachments', [])
        identifiers = [a['attachment_id'] for a in files]
        if len(identifiers) != len(set(identifiers)):
            errors.append('Repeated attachment identifier within an item/replacement.')
        for attachment in files:
            errors.extend(content_errors(attachment['body'], file=True))
        if item['type'] == 'REQUEST' and item.get('audit', {}).get('target_conversation_id') == message['conversation_id']:
            errors.append('Audit must use a distinct conversation identifier.')
        candidates = [item]
        if 'replacement' in item:
            candidates.append(item['replacement'])
        for candidate in candidates:
            data = candidate.get('data')
            if isinstance(data, dict) and data.get('kind') in SCHEMAS['artifact']['$defs']:
                errors.extend(artifact_errors(data))
    return errors

def request_timing(trace, item, accepted_at, reference=None):
    """Elapsed-second test policy resolution; no built-in domain priority values."""
    selected = item.get('timing_policy', trace.get('default_timing_policy'))
    priority = item.get('priority')
    policy = None
    if selected is not None:
        matches = [p for p in trace.get('timing_policies', [])
                   if (p['id'], p['version']) == (selected['id'], selected['version'])]
        if len(matches) != 1:
            raise ValueError('Selected timing policy is unavailable or ambiguous.')
        policy = matches[0]
        if priority is None:
            priority = policy.get('default_priority')
    interval = trace['answer_interval_seconds']
    if priority is not None:
        matches = [r for r in policy.get('priority_rules', []) if r['priority'] == priority] if policy else []
        if len(matches) != 1:
            raise ValueError('Priority vocabulary/code/version lacks an agreed unique timing rule.')
        interval = matches[0]['answer_interval_seconds']
    due = instant(accepted_at) + timedelta(seconds=interval)
    for constraint in trace.get('agreed_deadlines', []):
        if reference is not None and constraint['request'] == reference:
            due = min(due, instant(constraint['due_at']))
    return {'accepted_at': accepted_at, 'priority': priority, 'timing_policy': selected,
            'due_at': due.isoformat()}

def analyze_trace(trace):
    errors = schema_errors(trace, 'trace')
    if errors:
        return {'violations':[{'requirement':'coin-http-json','event':'trace','detail':e} for e in errors],
                'unresolved':[], 'obligations':[], 'scope':'Supplied trace structure only.'}
    violations, unresolved = [], []
    items, messages, attempts, decisions, effects, obligations = {}, {}, {}, {}, set(), {}
    handoffs, tips, pending, acknowledgments = [], {}, {}, set()
    latest = None
    seen_events = set()
    def report(requirement, event, detail, uncertain=False):
        row={'requirement':requirement,'event':event,'detail':detail}
        (unresolved if uncertain else violations).append(row)
    def resolve(reference, seen=None):
        k = key(reference)
        seen = set() if seen is None else seen
        if k in seen:
            return None
        seen.add(k)
        found = items.get(k)
        if found and found['item']['type'] == 'AMEND':
            return resolve(found['item']['target'], seen)
        return found
    for event in trace['events']:
        eid, actor = event['id'], event['actor']
        if eid in seen_events:
            report('coin-identity',eid,'Repeated observation identity.')
            continue
        seen_events.add(eid)
        if latest is not None and instant(event['at']) < latest:
            report('coin-http-delivery',eid,'Instrumentation recording time moved backwards; causal review required.',True)
        latest = max(latest,instant(event['at'])) if latest else instant(event['at'])
        if event['kind'] == 'handoff':
            handoffs.append(event)
            continue
        if event['kind'] == 'business':
            decisions[event['transaction_ref']] = event
            continue
        if event['kind'] == 'failure':
            if event['reported_as'] == 'substantive-absence':
                report('coin-coverage',eid,'A recorded processing failure was reported as substantive absence.')
            continue
        if event['kind'] == 'clock':
            continue
        if event['kind'] == 'effect':
            attempt = attempts.get(event['for_event'])
            if not attempt:
                report('coin-references',eid,'Effect lacks its receive observation.',True)
            elif attempt.get('mode') == 'observation':
                report('coin-observation',eid,'An observation copy created an item effect.')
            elif attempt['result'] != 'accepted':
                report('coin-atomicity',eid,'A rejected attempt produced an item effect.')
            elif actor != attempt['actor']:
                report('coin-auth',eid,'Effect actor differs from the observed accepting participant.')
            else:
                message = attempt['message']
                if event['item_id'] not in {i['item_id'] for i in message['items']}:
                    report('coin-references',eid,'Effect identifies an absent item.')
                effect = (actor,message['message_id'],event['item_id'])
                if effect in effects:
                    report('coin-idempotency',eid,'The same logical item produced its effect twice.')
                effects.add(effect)
            continue
        attempts[eid]=event
        message = event['message']
        if event.get('mode') == 'observation':
            continue
        if event['result'] != 'accepted':
            continue
        if actor != message['recipient']:
            report('coin-auth',eid,'The receiving participant is not the intended recipient.')
            continue
        errors=message_errors(message)
        if errors:
            report('coin-http-json',eid,'Accepted message violates its required representation: '+'; '.join(errors))
            continue
        mid=message['message_id']
        if mid in messages:
            if message_digest(messages[mid]) != message_digest(message):
                report('coin-identity',eid,'Changed content was accepted under an existing message identity.')
            continue
        messages[mid]=message
        for item in message['items']:
            items[mid+'#'+item['item_id']]={'item':item,'message':message,'event':eid}
            if item['type']=='REQUEST':
                reference={'message_id':mid,'item_id':item['item_id']}
                try:
                    timing=request_timing(trace,item,event['at'],reference)
                except ValueError as exc:
                    report('coin-spec-alignment' if 'timing_policies' in trace else 'coin-priority',eid,str(exc),'timing_policies' not in trace)
                    timing={'accepted_at':event['at'],'priority':item.get('priority'),'timing_policy':item.get('timing_policy'),'due_at':None}
                obligations[mid+'#'+item['item_id']]={'target':{'message_id':mid,'item_id':item['item_id']},'owner':message['recipient'],'conversation_id':message['conversation_id'],
                    **timing,
                    'state':'open','answer_completeness':None}
        completion_claims=[]
        for item in message['items']:
            ik=mid+'#'+item['item_id']
            kind=item['type']
            if kind=='REQUEST':
                if 'supported_query_languages' in trace and 'query' in item and item['query']['language'] not in trace['supported_query_languages']:
                    report('coin-spec-alignment',eid,'An unsupported required query language was accepted.')
            elif kind=='SUPPLY':
                for answer in item.get('answers',[]):
                    original=resolve(answer)
                    if not original:
                        report('coin-references',eid,'Answer references missing history.',True)
                    elif original['item']['type']!='REQUEST':
                        report('coin-references',eid,'An answer references a known non-request item.')
                    elif original['message']['recipient']!=message['sender'] or original['message']['sender']!=message['recipient'] or original['message']['conversation_id']!=message['conversation_id']:
                        report('coin-answers',eid,'Answer does not match the supplier, requester, and conversation of the duty.')
                    else:
                        oid=original['message']['message_id']+'#'+original['item']['item_id']
                        current=tips.get(oid,set())
                        if current and (len(current)>1 or key(answer) not in current):
                            report('coin-answers',eid,'Historical answer is retained, but its sufficiency for the revised or conflicting need is unresolved.',True)
                            continue
                        obligations[oid]['state']='open' if item['completeness']=='partial' else 'answered'
                        obligations[oid]['answer_completeness']=item['completeness']
                data=item.get('data',{})
                if data.get('kind')=='pa-decision':
                    actual=decisions.get(data['transaction_ref'])
                    if not actual:
                        report('coin-pa-decisions',eid,'Decision lacks an observed authoritative transaction.',True)
                    else:
                        for outcome in data['outcomes']:
                            if outcome['service_line'] not in actual['service_lines'] or outcome['result']!=actual['result'] or data['authority']!=actual['authority']:
                                report('coin-pa-decisions',eid,'Reported decision differs from its observed transaction.')
            elif kind=='AMEND':
                original=items.get(key(item['target']))
                if not original:
                    report('coin-references',eid,'Amendment target is not in observed history.',True)
                    continue
                target=original['item']
                if target['type'] not in ('REQUEST','SUPPLY','STATUS') or original['message']['sender']!=message['sender']:
                    report('coin-amend',eid,'Amendment targets another sender or an invalid function.')
                    continue
                replacement=item.get('replacement',{})
                if item['operation']=='replace' and replacement['type']!=target['type']:
                    report('coin-amend',eid,'Replacement changes the original function.')
                previous=item.get('previous',[])
                for p in previous:
                    predecessor=items.get(key(p))
                    if not predecessor:
                        report('coin-references',eid,'A preceding amendment is missing.',True)
                    elif predecessor['item']['type']!='AMEND' or predecessor['item']['target']!=item['target']:
                        report('coin-conflict',eid,'previous identifies an amendment of different content.')
                ts=tips.setdefault(key(item['target']),set())
                ts.difference_update(key(p) for p in previous)
                ts.add(ik)
                if target['type']=='REQUEST':
                    obligation=obligations[key(item['target'])]
                    obligation['state']='withdrawn' if len(ts)==1 and item['operation']=='retract' else 'open'
                    obligation['answer_completeness']=None
                    if item['operation']=='replace' and len(ts)==1 and replacement['type']=='REQUEST':
                        try:
                            timing=request_timing(trace,replacement,obligation['accepted_at'],obligation['target'])
                            if obligation['due_at'] is not None:
                                timing['due_at']=min(instant(obligation['due_at']),instant(timing['due_at'])).isoformat()
                            obligation.update(timing)
                        except ValueError as exc:
                            report('coin-spec-alignment' if 'timing_policies' in trace else 'coin-priority',eid,str(exc),'timing_policies' not in trace)
                if target['type']=='STATUS' and 'due_at' in target and 'due_at' in replacement and instant(replacement['due_at'])>instant(target['due_at']):
                    report('coin-deadlines',eid,'A status correction silently extends an existing checkpoint.')
            elif kind=='STATUS':
                owner=item.get('owner',message['sender'])
                if owner!=message['sender']:
                    scope={key(r) for r in item.get('for_items',[])}
                    supported=set().union(*({key(r) for r in h['for_items']} for h in handoffs if h['accepted'] and h['owner']==owner and instant(h['at'])<=instant(event['at']) and ('due_at' not in item or 'due_at' not in h or instant(item['due_at'])<=instant(h['due_at'])))) if handoffs else set()
                    if not scope or not scope.issubset(supported):
                        report('coin-handoff',eid,'A named owner has not accepted the full referenced scope.')
                if item.get('scope','work')=='work':
                    for target in item['for_items']:
                        pending[(owner,message['conversation_id'],key(target))]=item['state']
                elif item['state']=='completed':
                    completion_claims.append(item)
            elif kind=='RECEIPT':
                original=messages.get(item['for_message']['message_id'])
                if not original:
                    report('coin-references',eid,'Receipt target is missing from observations.',True)
                elif original['recipient']!=message['sender'] or original['sender']!=message['recipient'] or original['conversation_id']!=message['conversation_id']:
                    report('coin-receipts',eid,'Receipt does not come from the intended accepting participant.')
                elif item['received_digest']!=message_digest(original):
                    report('coin-http-identity',eid,'Receipt is for a different attempted body; it cannot confirm or revoke this accepted message.',item['result']=='rejected')
                elif item['result']=='rejected':
                    report('coin-acceptance',eid,'A rejected receipt contradicts observed durable acceptance of the same body.')
                elif item['result']=='accepted':
                    acknowledgments.add(original['message_id'])
        # A mixed answer/status message has one accepted event, not array-order effects.
        for claim in completion_claims:
            conversation=message['conversation_id']
            open_work=any(x['state']=='open' and x['conversation_id']==conversation for x in obligations.values()) or any(s in ('waiting','in-progress','stopped') and k[1]==conversation for k,s in pending.items())
            conflicts=any(len(t)>1 and items[k]['message']['conversation_id']==conversation for k,t in tips.items())
            if open_work or trace.get('history_gaps') or conflicts:
                report('coin-lifecycle',eid,'Completion claim conceals outstanding work, history gaps, or competing amendments.')
    for target,branch in tips.items():
        if len(branch)>1:
            report('coin-conflict',target,'Competing amendment tips remain unresolved.',True)
    for mid,message in messages.items():
        if any(i['type']!='RECEIPT' for i in message['items']) and mid not in acknowledgments:
            report('coin-receipts',mid,'No delivered acceptance receipt is visible; sender confirmation is unresolved.',True)
    return {'violations':violations,'unresolved':unresolved,'obligations':list(obligations.values()),
            'scope':'Bounded logical checks of supplied observations; no proof of physical storage, authorization, source truth, or full conformance.'}
