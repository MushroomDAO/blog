from pathlib import Path
import subprocess,json,hashlib,re,html,datetime
r=Path(__file__).parent;s='harness2-recursive-agent-improvement';base='https://blog.mushroom.cv';a=Path('src/content/blog',s+'.md');text=a.read_text()
def get(u):return subprocess.check_output(['curl','-fsSL','--compressed','--http1.1','--retry','2','--max-time','60',u])
page=get(base+'/blog/'+s+'/').decode();title=html.unescape(re.search(r'<title>(.*?)</title>',page,re.S)[1]);assert title==json.loads(re.search(r'^title: (.*)$',text,re.M)[1]);assert '1cfe254e8d25b15f37048c3730134686abe60335' in page and 'language:en' in page
og=html.unescape(re.search(r'<meta property="og:image" content="([^"]+)"',page)[1]);hero=Path('src/content/blog')/json.loads(re.search(r'^heroImage: (.*)$',text,re.M)[1]);assert hashlib.sha256(get(og)).hexdigest()==hashlib.sha256(hero.read_bytes()).hexdigest()
urls={base+html.unescape(x)for x in re.findall(r'/_astro/[^"\s<> ,]*'+s+r'-fig-[^"\s<> ,]*',page)};assert len(urls)==3;images=[{'url':u,'bytes':len(get(u)),'status':200}for u in sorted(urls)];images.append({'url':og,'bytes':len(hero.read_bytes()),'status':200})
listing=get(base+'/blog/').decode();links=list(dict.fromkeys(re.findall(r'/blog/[a-z0-9-]+/',listing)));route='/blog/'+s+'/';assert route in links
old=json.loads(Path('source/20261018-harness2/article-identity.json').read_text());assert hashlib.sha256(a.read_bytes()).hexdigest()==old['sha256']
for row in json.loads(Path('source/20261018-harness2/image-identities.json').read_text()):assert hashlib.sha256(Path(row['file']).read_bytes()).hexdigest()==row['sha256']
out={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'blogUrl':base+route,'status':200,'title':title,'listRank':links.index(route)+1,'oldArticleUnchanged':True,'oldImagesUnchanged':True,'originalDatePreserved':'2026-10-18','liveHeroMatchesCanonicalAsset':True,'images':images,'newDeployment':False,'appTestsRerun':False};(r/'public-verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print(json.dumps(out,ensure_ascii=False))
