#!/usr/bin/env python3
"""Validate the unified draft package without modifying inputs or calling models."""
from pathlib import Path
from urllib.parse import unquote, urlparse
from collections import Counter
import argparse
import hashlib
import json
import posixpath
import re
import sys

import yaml
from jsonschema import Draft202012Validator
from engine import (ROOT, SCHEMAS, schema_errors, message_errors, artifact_errors,
                    criteria_errors, evaluate_criteria, analyze_trace)

def load(path):
    def pairs(entries):
        out={}
        for key,value in entries:
            if key in out:raise ValueError('Duplicate JSON key: '+key)
            out[key]=value
        return out
    return json.loads(Path(path).read_text(encoding='utf-8-sig'),object_pairs_hook=pairs)

def require(condition,message):
    if not condition:raise ValueError(message)

def package_files():
    files=[]
    for directory in ('static/schemas','static/examples','static/conformance','content/criteria/examples'):
        files.extend((ROOT/directory).glob('*.json'))
    return sorted(files)

def contract_files():
    files=[]
    for directory in ('static/schemas','static/examples','static/conformance','content','conformance','provenance','themes/coin/layouts/shortcodes'):
        files.extend(p for p in (ROOT/directory).rglob('*') if p.is_file() and p.suffix in ('.json','.md','.py','.txt','.html') and '__pycache__' not in p.parts and p.name!='package-lock.json')
    return sorted(set(files))

def check_lock():
    path=ROOT/'conformance/package-lock.json'
    if not path.exists():return False
    lock=load(path)
    require(set(lock['files'])=={p.relative_to(ROOT).as_posix() for p in contract_files()},'Package membership changed; explicitly refresh its fingerprint.')
    for name,digest in lock['files'].items():
        p=ROOT/name
        require(p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==digest,'Package fingerprint mismatch: '+name)
    require(lock['fingerprint']==hashlib.sha256(json.dumps(lock['files'],sort_keys=True,separators=(',',':')).encode()).hexdigest(),'Invalid aggregate fingerprint.')
    return True

def evaluate_vector(vector):
    kind,value,expected=vector['kind'],vector['value'],vector['expected']
    if kind in ('message','artifact','criteria'):
        errors={'message':message_errors,'artifact':artifact_errors,'criteria':criteria_errors}[kind](value)
        require((not errors)==expected['valid'],vector['id']+': unexpected validity '+repr(errors))
    elif kind=='criteria-logic':
        actual=evaluate_criteria(value['criteria'],value['states'],value['target'])
        require(actual==expected['state'],vector['id']+': wrong three-valued result '+actual)
    elif kind=='trace':
        actual=analyze_trace(value)
        codes=sorted({f['requirement'] for f in actual['violations']})
        require(codes==sorted(expected['violations']),vector['id']+': violations '+repr(actual['violations']))
        if 'open_obligations' in expected:
            require(sum(o['state']=='open' for o in actual['obligations'])==expected['open_obligations'],vector['id']+': wrong open duty count')
        if 'unresolved_requirements' in expected:
            require(set(expected['unresolved_requirements']).issubset({f['requirement'] for f in actual['unresolved']}),vector['id']+': missing unresolved finding')
        if 'effective_due_at' in expected:
            require(len(actual['obligations'])==1 and actual['obligations'][0]['due_at']==expected['effective_due_at'],vector['id']+': wrong policy-derived deadline')
    else:raise ValueError('Unknown vector kind: '+kind)

def headings(text):
    # Headings used for cross-links intentionally avoid implementation-specific syntax.
    ordinary={re.sub(r'[^\w -]','',h.lower()).strip().replace(' ','-') for h in re.findall(r'^#{1,6} (.+)$',text,re.M)}
    return ordinary | set(re.findall(r'\{\{< requirement "(coin-[a-z0-9-]+)" >\}\}',text))

def check_documents():
    links=tables=0
    nav=[]
    for p in (ROOT/'content').rglob('*.md'):
        text=p.read_text(encoding='utf-8')
        require(text.count('```')%2==0,'Unclosed code block: '+str(p))
        require('\ufffd' not in text,'Invalid Unicode: '+str(p))
        require(not re.search(r'^(<<<<<<<|=======|>>>>>>>)',text,re.M),'Merge conflict: '+str(p))
        front=yaml.safe_load(text.split('---',2)[1])
        if not front.get('nav_hidden'):
            nav.append((front.get('weight',0),front['title'],front.get('nav_top',False),front.get('category')))
        for block in re.findall(r'(?:^\|[^\n]*\n)+',text,re.M):
            require(len({len(re.split(r'(?<!\\)\|',line)) for line in block.splitlines()})==1,'Inconsistent table: '+str(p))
            tables+=1
        for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',text):
            if urlparse(target).scheme:continue
            name,_,anchor=unquote(target).partition('#')
            dest=(p.parent/name).resolve() if name else p.resolve()
            if not dest.is_file():
                route='/' if p.name=='_index.md' else '/'+p.parent.relative_to(ROOT/'content').as_posix()+'/'
                relative=posixpath.normpath(posixpath.join(route,name)).lstrip('/')
                dest=ROOT/'static'/relative
            require(dest.is_file(),'Missing local link: '+str(p.relative_to(ROOT))+': '+target)
            if anchor and dest.suffix=='.md':
                require(anchor in headings(dest.read_text(encoding='utf-8')),'Missing heading: '+target)
            links+=1
    nav.sort()
    require([t for _,t,top,_ in nav if top]==['Introduction','Base Specification','Prior Authorization Specification'],'Core specifications must be top-level navigation entries.')
    require(len(nav)==18,'Unexpected sidebar page count: '+str(len(nav)))
    require([category for category in dict.fromkeys(x[3] for x in nav) if category]==['Shared Components','Bindings','Conformance','Reference'],'Unexpected navigation groups.')
    for slug in ('disclosure','inquiry'):
        front=yaml.safe_load((ROOT/'content'/slug/'index.md').read_text().split('---',2)[1])
        require(front.get('nav_hidden') is True,'Legacy protocols remain in main navigation.')
    return {'local_links':links,'tables':tables,'sidebar_pages':len(nav)}

def check_conversions():
    count=0
    for row in load(ROOT/'provenance/criteria-conversions.json'):
        path=ROOT/row['file'];original=ROOT/'provenance/criteria-inputs'/path.name
        require(hashlib.sha256(original.read_bytes()).hexdigest()==row['source_sha256'],'Source example bytes changed: '+path.name)
        before=load(original);after=load(path)
        require(before['id']==row['source_identifier'] and after['id']==row['target_identifier'],'Example namespace mapping changed: '+path.name)
        require(after['version']==row['target_version'],'Example conversion revision metadata is stale: '+path.name)
        def normalize(x):
            if isinstance(x,list):return [normalize(v) for v in x]
            if not isinstance(x,dict):return x
            out={}
            for k,v in x.items():
                if k=='valueSet':out['value_set']={'id':v['uri'],**({'version':v['version']} if 'version' in v else {})}
                else:out[k]=normalize(v)
            return out
        for field in ('criteria','expressions','result'):
            require(normalize(before.get(field))==after.get(field),'Example meaning changed: '+path.name+': '+field)
        require(after['sources']==[{'origin':before['metadata']['source']}] and after['title']==before['metadata']['title'],'Example attribution changed: '+path.name)
        require(not criteria_errors(after),path.name+': '+repr(criteria_errors(after)))
        count+=1
    return count

def validate_package():
    for definition in SCHEMAS.values():Draft202012Validator.check_schema(definition)
    for p in package_files():load(p)
    examples=ROOT/'static/examples'
    require(not schema_errors(load(examples/'pa-profile.json'),'profile'),'Invalid PA Profile example.')
    require(not schema_errors(load(examples/'manifest.json'),'http'),'Invalid manifest example.')
    for name in ('attachment','formal-query'):
        require(not message_errors(load(examples/(name+'.json'))),'Invalid '+name+' example: '+repr(message_errors(load(examples/(name+'.json')))))
    for name in ('mixed-exchange','audit-exchange','domain-priority'):
        for m in load(examples/(name+'.json'))['messages']:require(not message_errors(m),'Invalid '+name+' message: '+repr(message_errors(m)))
    for a in load(examples/'artifacts.json')+[load(examples/'activity-record.json'),load(examples/'assurance-report.json'),load(examples/'assurance-agreement.json')]:require(not artifact_errors(a),'Invalid example artifact: '+repr(artifact_errors(a)))
    requirements=load(ROOT/'static/conformance/requirements.json')['requirements']
    identifiers=[r['id'] for r in requirements]
    require(len(identifiers)==len(set(identifiers)),'Repeated requirement identity.')
    actual_ids=[]
    for p in (ROOT/'content').rglob('*.md'):
        text=p.read_text(encoding='utf-8')
        require(not re.search(r'\*\*[A-Z]+-[A-Z-]+\.\*\*',text),'Opaque legacy requirement labels remain in '+str(p))
        actual_ids.extend(re.findall(r'\{\{< requirement "(coin-[a-z0-9-]+)" >\}\}',text))
    require(len(actual_ids)==len(set(actual_ids)) and set(actual_ids)==set(identifiers),'Requirement registry does not match unique normative anchors.')
    require((ROOT/'themes/coin/layouts/shortcodes/requirement.html').is_file(),'Missing requirement-label renderer.')
    for row in requirements:
        expected='/'+Path(row['source']).parent.name+'/#'+row['id']
        require(row['url']==expected and row['fragment']=='#'+row['id'] and row.get('legacy_ids'),'Incomplete requirement link/migration metadata: '+row['id'])
    vectors=load(ROOT/'static/conformance/vectors.json')['vectors']
    require(len({v['id'] for v in vectors})==len(vectors),'Repeated vector identity.')
    for v in vectors:
        require(set(v['requirements']).issubset(identifiers),'Unknown requirement in '+v['id'])
        evaluate_vector(v)
    legacy=load(ROOT/'static/conformance/legacy-tests.json')
    allowed={'portable-intent','binding-choice','pa-specific','retain-research','superseded','review-before-port'}
    for row in legacy['tests']:
        require(row['disposition'] in allowed and row['rationale'] and row['source_sha256'],'Incomplete migration row.')
        require(set(row['target_requirements']).issubset(identifiers),'Unknown migration requirement: '+row['test'])
    require(len(legacy['generated_case_seeds']['case_ids'])==42,'Historical 42-case source inventory changed.')
    result={'version':'unified-draft-4','checks':'passed','schemas':len(SCHEMAS),'examples':len(list(examples.glob('*.json'))),'vectors':len(vectors),'requirements':len(requirements),'criteria_sources_preserved':check_conversions(),'legacy_test_methods':len(legacy['tests']),'legacy_dispositions':dict(Counter(x['disposition'] for x in legacy['tests'])),'package_lock_verified':check_lock(),'runtime_conformance_established':False,**check_documents()}
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--trace',type=Path)
    parser.add_argument('--report',type=Path,help='Optional new report destination; refuses to overwrite an existing report.')
    args=parser.parse_args()
    if args.trace:
        result=analyze_trace(load(args.trace))
    else:result=validate_package()
    if args.report:
        with args.report.open('x',encoding='utf-8',newline='\n') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(result,indent=2))
    return 1 if result.get('violations') else 0

if __name__=='__main__':
    try:sys.exit(main())
    except (ValueError,KeyError) as error:
        print(json.dumps({'checks':'failed','error':str(error)}),file=sys.stderr)
        sys.exit(1)
