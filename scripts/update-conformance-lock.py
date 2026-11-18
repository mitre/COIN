"""Explicitly refresh the working package fingerprint; never run during checks."""
from pathlib import Path
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'conformance'))
from check import contract_files
hashes={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in contract_files()}
lock={'version':'unified-draft-4','source_state':'unified-spec working tree; not a published release','files':hashes,'fingerprint':hashlib.sha256(json.dumps(hashes,sort_keys=True,separators=(',',':')).encode()).hexdigest()}
(ROOT/'conformance/package-lock.json').write_text(json.dumps(lock,indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps({'fingerprint':lock['fingerprint'],'files':len(hashes)}))
