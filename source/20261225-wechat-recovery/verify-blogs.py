from pathlib import Path
import json,re,html,subprocess,hashlib,concurrent.futures,datetime
r=Path(__file__).parent;scope=json.loads((r/'scope.json').read_text());todo=[x for x in scope if not x['archivedMediaId'] and not x['localCredential']]
def get(u):return subprocess.check_output(['curl','-fsSL','--compressed','--retry','2','--max-time','60',u])
def check(x):
 s=x['slug'];a=Path('src/content/blog')/(s+'.md');text=a.read_text();p=get(x['blogUrl']).decode();title=json.loads(re.search(r'^title: (.*)$',text,re.M)[1]);assert html.unescape(re.search(r'<title>(.*?)</title>',p,re.S)[1])==title
 hero=json.loads(re.search(r'^heroImage: (.*)$',text,re.M)[1]);og=html.unescape(re.search(r'<meta property="og:image" content="([^"]+)"',p)[1]);assert hashlib.sha256(get(og)).hexdigest()==hashlib.sha256((a.parent/hero).read_bytes()).hexdigest();m2=Path('pipeline/m2/output')/(s+'.json');assert not m2.exists();return{'job':x['job'],'slug':s,'blogUrl':x['blogUrl'],'title':title,'bodySha256':hashlib.sha256(text.split('---',2)[2].encode()).hexdigest(),'articleSha256':hashlib.sha256(a.read_bytes()).hexdigest(),'banner':hero,'liveHeroBytesMatch':True,'oldM2CredentialAbsent':True,'status':'ready'}
with concurrent.futures.ThreadPoolExecutor(max_workers=3)as pool:out=list(pool.map(check,todo))
(r/'ready.json').write_text(json.dumps({'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'articles':out},ensure_ascii=False,indent=2));print(json.dumps([{'slug':x['slug'],'status':x['status']}for x in out]))
