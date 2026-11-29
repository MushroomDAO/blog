from pathlib import Path
import os,json,hashlib,urllib.request,datetime
slug="utopia-deeplethe-enterprise-world-model-bitemporal-knowledge-graph"
out=Path(__file__).parent
import sys,importlib.util
sys.path.insert(0,str(Path.cwd()/"semantic-search/scripts"))
spec=importlib.util.spec_from_file_location("inc",Path.cwd()/"semantic-search/scripts/incremental-index.py")
inc=importlib.util.module_from_spec(spec);spec.loader.exec_module(inc)
plan=inc.build_records(inc.load_articles([slug]))
assert len(plan)==2 and all(r["article_id"]==slug for r in plan)
ids=[hashlib.sha256(f"{r['article_id']}:{r['language']}:{r['content_hash']}".encode()).hexdigest()[:48] for r in plan]
base=f"https://api.cloudflare.com/client/v4/accounts/{os.environ['CLOUDFLARE_ACCOUNT_ID']}/vectorize/v2/indexes/blog-search-v1"
headers={"Authorization":"Bearer "+os.environ["CLOUDFLARE_REGISTRAR_TOKEN"],"Content-Type":"application/json"}
def get(url,data=None,headers=headers):
 req=urllib.request.Request(url,data=None if data is None else json.dumps(data).encode(),headers=headers)
 return json.load(urllib.request.urlopen(req,timeout=45))
r=get(base+"/get_by_ids",{"ids":ids});assert r["success"]
rows=[{"id":v["id"],"metadata":v.get("metadata",{})} for v in r["result"]]
out.joinpath("semantic-readback.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2))
info=get(base+"/info");out.joinpath("semantic-index-info.json").write_text(json.dumps(info,indent=2))
search=get("https://blog.mushroom.cv/api/search",{"query":"Utopia deeplethe bitemporal enterprise knowledge graph"},{"Content-Type":"application/json","User-Agent":"Mycelium-Publish-Verification"})
out.joinpath("semantic-search-final.json").write_text(json.dumps(search,ensure_ascii=False,indent=2))
hit=any(x.get('article_id')==slug for x in search.get('results',[]))
status={"existingRecordsVerified":2,"newUpsertPerformed":False,"readbackVerified":len(rows)==2,"publicSearchVerified":hit,"status":"verified" if len(rows)==2 and hit else "propagation-pending","checkedAt":datetime.datetime.now(datetime.timezone.utc).isoformat()}
out.joinpath("semantic-status.json").write_text(json.dumps(status,indent=2));print(json.dumps(status))
