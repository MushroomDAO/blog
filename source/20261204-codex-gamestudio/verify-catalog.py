from pathlib import Path
import json,subprocess,re,datetime
p=Path(__file__).parent;before={x['url'] for x in json.loads((p/'catalog-before.json').read_text())['posts']};local={x['url'] for x in json.loads(Path('dist/agent-feed-index.json').read_text())['posts']}
assert not before-local,sorted(before-local)
s=subprocess.check_output(['curl','-fsSL','--compressed','--http1.1','--retry','2','--max-time','60','-A','Mycelium-Publish-Verification','https://blog.mushroom.cv/sitemap.xml'],text=True);live=set(re.findall(r'<loc>(.*?)</loc>',s));assert not before-live,sorted(before-live)
r={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'priorLiveRoutes':len(before),'localArticleRoutes':len(local),'missingPriorRoutes':[],'publicSource':'sitemap.xml'};(p/'catalog-preservation.json').write_text(json.dumps(r,indent=2));print(r)
