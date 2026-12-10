"""Mac CLI behavior checks only; does not run or claim a Lean proof."""
from pathlib import Path
import subprocess,json,tempfile,hashlib,platform
out=Path(__file__).parent
binary=Path('/tmp/anneal-review/target/debug/cargo-anneal')
rows=[]
def run(name,args,ok):
 p=subprocess.run([str(binary),*args],text=True,capture_output=True)
 (out/(name+'.log')).write_text(p.stdout+p.stderr)
 assert (p.returncode==0)==ok,(name,p.returncode,p.stderr)
 rows.append({'name':name,'args':args,'exitCode':p.returncode,'expectedSuccess':ok,'output':p.stdout+p.stderr})
 return p
with tempfile.TemporaryDirectory(prefix='anneal-cli-smoke-') as d:
 proof=Path(d)/'proof'
 run('skill-list',['skill','list'],True)
 run('init-standalone',['init','--standalone','--proof-dir',str(proof)],True)
 files=sorted(str(x.relative_to(proof)) for x in proof.rglob('*') if x.is_file());assert len(files)==4,files
 hashes={str(x.relative_to(proof)):hashlib.sha256(x.read_bytes()).hexdigest() for x in proof.rglob('*') if x.is_file()}
 run('init-existing-refused',['init','--standalone','--proof-dir',str(proof)],False)
 assert hashes=={str(x.relative_to(proof)):hashlib.sha256(x.read_bytes()).hexdigest() for x in proof.rglob('*') if x.is_file()}
 bad=Path(d)/'invalid-receipt.json';bad.write_text('{"schema_version":3}')
 run('invalid-receipt-refused',['inspect',str(bad)],False)
 run('verify-without-pinned-tools',['verify','--request',str(proof/'request.json')],False)
 for x in proof.rglob('*'):
  if x.is_file(): (out/('starter-'+x.name)).write_bytes(x.read_bytes())
(out/'cli-smoke-results.json').write_text(json.dumps({'platform':platform.platform(),'commit':'7acf5be056d4de20515abd4a33f3eaa4a890d057','cases':rows,'starterFiles':files,'existingFilesPreserved':True,'fullLeanVerification':False,'claim':'CLI build/scaffolding/refusal checks only, not formal proof or performance benchmark'},ensure_ascii=False,indent=2))
print(json.dumps({'cases':len(rows),'fullLeanVerification':False,'starterFiles':files}))
