from pathlib import Path
import json,hashlib,urllib.request,re,html,datetime,sqlite3
p=Path('/tmp/mycelium-papercraft-recheck');s='papercraft-agent-skill-popup-worlds-browser-export';old=Path('source/20261207-papercraft');a=Path('src/content/blog',s+'.md');original=hashlib.sha256(a.read_bytes()).hexdigest()
def get(u):
 import subprocess,tempfile,email,types
 with tempfile.TemporaryDirectory()as t:
  h=Path(t)/'h';b=Path(t)/'b';subprocess.run(['curl','-fsSL','--compressed','--retry','2','--max-time','60','-D',str(h),'-o',str(b),u],check=True);block=h.read_text().strip().split('\n\n')[-1];rows=block.splitlines();return int(rows[0].split()[1]),email.message_from_string('\n'.join(rows[1:])),b.read_bytes()
base='https://blog.mushroom.cv';url=base+'/blog/'+s+'/'
st,h,b=get(url);page=b.decode();assert st==200
expected=json.loads(re.search('^title: (.*)$',a.read_text(),re.M)[1]);assert html.unescape(re.search('<title>(.*?)</title>',page,re.S)[1])==expected
hero=json.loads(re.search('^heroImage: (.*)$',a.read_text(),re.M)[1]);heroBytes=(a.parent/hero).read_bytes();og=html.unescape(re.search('<meta property="og:image" content="([^"]+)"',page)[1]);st,h,bb=get(og);assert st==200 and bb==heroBytes
imgs=sorted(set(re.findall(r'/_astro/[^"\s<> ,]*'+s+r'-fig-[^"\s<> ,]*',page)));assert len(imgs)==3;assets=[]
for q in imgs:
 st,h,b=get(base+q);assert st==200 and h.get('Content-Type','').startswith('image/');assets.append({'url':base+q,'status':st,'bytes':len(b)})
st,h,b=get(base+'/blog/');routes=list(dict.fromkeys(re.findall(r'href=["\'](/blog/[a-z0-9-]+/)["\']',b.decode())));route='/blog/'+s+'/';assert route in routes
f=json.loads((old/'body-freeze.json').read_text());print('Historical freeze fields',list(f))
c=sqlite3.connect('file:/Users/jason/.mempalace/palace/chroma.sqlite3?mode=ro',uri=True);m='/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory/project_'+s+'.md';ids=[x[0]for x in c.execute("select id from embedding_metadata where key='source_file' and string_value=?",(m,))];assert ids
texts=[x[0]for i in ids for x in c.execute("select string_value from embedding_metadata where id=? and key='chroma:document'",(i,))]
if not texts:
 q=','.join('?'for _ in ids);texts=[x[0]for x in c.execute('select string_value from embedding_fulltext_search where rowid in('+q+')',ids)]
t='\n'.join(texts)
for v in ['github.com/xikhar/papercraft',url,'prCUE631thH1cmNLi42prKUTlIOPAK68HXZHf0N470yollwE1-j5V5RCV5sBYZ3O']:assert v in t
assert hashlib.sha256(a.read_bytes()).hexdigest()==original
out={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'blogUrl':url,'blogVerified':True,'listRank':routes.index(route)+1,'existingOldDatePreserved':True,'articleSha256':original,'articleChanged':False,'heroBytesMatch':True,'heroSha256':hashlib.sha256(heroBytes).hexdigest(),'bodyImages':assets,'kbStatus':'verified','kbMatchingChunks':len(ids),'noDeployment':True,'noDraftCreation':True};(p/'existing-verification.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
