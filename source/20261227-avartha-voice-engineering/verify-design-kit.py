from pathlib import Path
import json,hashlib,subprocess,tempfile,zipfile,datetime
r=Path(__file__).parent;manifest=json.loads((r/'design-kit-manifest.json').read_text())
with tempfile.TemporaryDirectory()as d:
 p=Path(d)/'packet.zip';subprocess.run(['curl','-fsSL','--http1.1','--retry','2','--max-time','60','-o',str(p),manifest['url']],check=True)
 assert hashlib.sha256(p.read_bytes()).hexdigest()==manifest['sha256']
 with zipfile.ZipFile(p)as z:
  assert z.testzip()is None
  for x in manifest['files']:assert hashlib.sha256(z.read('voice-agent-design-kit/'+x['path'])).hexdigest()==x['sha256']
(r/'design-kit-public-verification.json').write_text(json.dumps({'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'url':manifest['url'],'httpStatus':200,'sha256':manifest['sha256'],'bytes':manifest['bytes'],'allFilesVerified':True,'filesExecuted':False},indent=2));print('Live static design packet matches local ZIP and every file hash.')
