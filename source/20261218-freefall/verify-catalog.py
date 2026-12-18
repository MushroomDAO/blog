from pathlib import Path
import json,subprocess,re,datetime
p=Path(__file__).parent;before={x['url'].replace('https://blog.mushroom.cv','').rstrip('/') for x in json.loads((p/'catalog-before.json').read_text())['posts']};local={x['url'].replace('https://blog.mushroom.cv','').rstrip('/') for x in json.loads(Path('dist/agent-feed-index.json').read_text())['posts']}
assert not before-local,{'missingCount':len(before-local),'sample':sorted(before-local)[:3]}
s=subprocess.check_output(['curl','-fsSL','--compressed','--http1.1','--retry','2','--max-time','60','-A','Mycelium-Publish-Verification','https://blog.mushroom.cv/sitemap.xml'],text=True);live={u.replace('https://blog.mushroom.cv','').rstrip('/') for u in re.findall(r'<loc>(.*?)</loc>',s)};assert not before-live,{'missingCount':len(before-live),'sample':sorted(before-live)[:3]}
r={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'priorLiveRoutes':len(before),'localArticleRoutes':len(local),'missingPriorRoutes':[],'publicSource':'sitemap.xml'};(p/'catalog-preservation.json').write_text(json.dumps(r,indent=2));print(r)
