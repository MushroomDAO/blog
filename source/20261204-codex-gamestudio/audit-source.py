from pathlib import Path
import json,hashlib,re,datetime
base=Path(__file__).parent;root=base/'upstream';tree=json.loads((base/'tree.json').read_text())['tree'];expected={x['path']:x['sha'] for x in tree if x['type']=='blob'};files=[p for p in root.rglob('*') if p.is_file() and (p.suffix in ['.md','.yaml'] or p.name=='LICENSE')];verified=[]
for p in files:
 b=p.read_bytes();actual=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();assert actual==expected[p.relative_to(root).as_posix()];verified.append(p.relative_to(root).as_posix())
refs=sorted(set(re.findall(r'references/[a-z-]+\.md',(root/'SKILL.md').read_text())));assert len(refs)==12
for ref in refs:assert (root/ref).is_file()
code=[p for p in expected if p.endswith(('.py','.js','.ts','.gd','.cs','.sh'))];assert not code
summary={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'revision':'42838f2a4df97f77104a4c7a9561a4f6c9160621','verifiedGitBlobCount':len(verified),'verifiedFiles':verified,'referencedLocalDocuments':refs,'missingLocalReferences':[],'runtimeSourceFilesInPinnedTree':code,'scope':'Static source integrity and reference audit, not game execution, model evaluation or release certification.'};(base/'source-audit.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2));print(json.dumps(summary,ensure_ascii=False))
