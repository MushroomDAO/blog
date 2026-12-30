from pathlib import Path
import urllib.request,re,json,html,datetime,hashlib
BASE='https://blog.mushroom.cv';slugs=['agent-wechat-shared-backend-interface-review'];root=Path(__file__).resolve().parents[2]
def get(u):
 import subprocess,tempfile,email,types
 with tempfile.TemporaryDirectory() as d:
  h=Path(d)/'headers';body=Path(d)/'body'
  subprocess.run(['curl','-fsSL','--compressed','--http1.1','--retry','2','--retry-all-errors','--retry-delay','1','--max-time','120','-A','Mycelium-Publish-Verification','-H','Cache-Control: no-cache','-D',str(h),'-o',str(body),u],check=True)
  block=h.read_text().strip().split('\n\n')[-1];lines=block.splitlines();headers=email.message_from_string('\n'.join(lines[1:]))
  return types.SimpleNamespace(status=int(lines[0].split()[1]),headers=headers),body.read_bytes()
_,b=get(BASE+'/');home=b.decode();i=home.index('id="carouselContainer"');e=home.index('id="carouselDots"',i);slides=list(dict.fromkeys(re.findall(r'href="(/blog/[^" ]+)"',home[i:e])))
_,b=get(BASE+'/blog/');links=list(dict.fromkeys(re.findall(r'href=["\'](/blog/[a-z0-9-]+/)["\']',b.decode())))
out={'orderingNote':'Existing article retains original publication/update dates and chronological list position; no top placement or carousel requirement.', 'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'articles':[]}
for slug in slugs:
 route='/blog/'+slug+'/';r,b=get(BASE+route);s=b.decode();expected=json.loads(re.search(r'^title: (.*)$',(root/'src/content/blog'/f'{slug}.md').read_text(),re.M)[1]);actual=html.unescape(re.search(r'<title>(.*?)</title>',s,re.S)[1]);assert r.status==200 and actual==expected, {"status":r.status,"actualTitle":actual,"expectedTitle":expected}
 assert route in links, 'Existing article missing from public blog list'
 catalog_response,catalog_bytes=get(BASE+'/agent-feed-index.json');catalog=json.loads(catalog_bytes)['posts'];entry=next(x for x in catalog if x['url'].rstrip('/')==route.rstrip('/'));assert entry['pubDate'].startswith('2026-12-27') and entry['updatedDate'].startswith('2026-12-27')
 dates={x['url']:x['pubDate'] for x in catalog};position=links.index(route);assert all(dates[u]>=entry['pubDate'] for u in links[:position] if u in dates);assert all(dates[u]<=entry['pubDate'] for u in links[position+1:] if u in dates) 
 images=set(re.findall(r'/_astro/[^"\s<> ,]*'+slug+r'-fig-[^"\s<> ,]*',s));assert len(images)==3
 local_hero=json.loads(re.search(r'^heroImage: (.*)$',(root/'src/content/blog'/f'{slug}.md').read_text(),re.M)[1]);expected_hero_hash=hashlib.sha256((root/'src/content/blog'/local_hero).read_bytes()).hexdigest()
 og=html.unescape(re.search(r'<meta property="og:image" content="([^"]+)"',s)[1]);assert og.startswith(BASE+'/_astro/');hero=og.removeprefix(BASE);images.add(hero)
 for u in re.findall(r'<img[^>]+src="([^"]+)"',s):
  if u.startswith(hero.rsplit('.',1)[0]):images.add(u)
 assert len(images)>=5
 assets=[]
 for p in sorted(images):
  a,d=get(BASE+html.unescape(p));
  if p==hero: assert hashlib.sha256(d).hexdigest()==expected_hero_hash,'Live hero bytes differ from final frontmatter asset'
  assert a.status==200 and a.headers.get('Content-Type','').startswith('image/'), {'url':BASE+p,'status':a.status,'contentType':a.headers.get('Content-Type'),'bytes':len(d)};assets.append({'url':BASE+p,'status':a.status,'contentType':a.headers['Content-Type'],'bytes':len(d)})
 out['articles'].append({'slug':slug,'url':BASE+route,'title':actual,'heroSha256':expected_hero_hash,'liveHeroBytesMatchFinalAsset':True,'listRank':links.index(route)+1,'carouselRank':slides.index(route)+1 if route in slides else None,'pubDate':entry['pubDate'],'updatedDate':entry['updatedDate'],'dateOrderVerified':True,'images':assets})
Path(__file__).with_name('public-verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print(json.dumps(out,ensure_ascii=False))
