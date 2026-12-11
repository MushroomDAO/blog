from pathlib import Path
import os,json,hashlib,urllib.request,datetime
out=Path(__file__).parent;slugs=['forma-agent-3d-modeling-wasm-mcp-cad-boundaries'];ids=[]
import importlib.util
spec=importlib.util.spec_from_file_location('incremental_readonly',Path.cwd()/'semantic-search/scripts/incremental-index.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
plan=mod.build_records(mod.load_articles(slugs));assert len(plan)==2
assert json.loads((out/'semantic-plan.json').read_text())=={'changed':[], 'unchanged_count':2}
ids=[hashlib.sha256(f"{r['article_id']}:{r['language']}:{r['content_hash']}".encode()).hexdigest()[:48]for r in plan]
(out/'semantic-expected-records.json').write_text(json.dumps([{k:r[k]for k in('article_id','language','content_hash')}for r in plan],indent=2))
base=f"https://api.cloudflare.com/client/v4/accounts/{os.environ['CLOUDFLARE_ACCOUNT_ID']}/vectorize/v2/indexes/blog-search-v1";headers={'Authorization':'Bearer '+os.environ['CLOUDFLARE_REGISTRAR_TOKEN'],'Content-Type':'application/json'}
def req(u,data,headers=headers):
 return json.load(urllib.request.urlopen(urllib.request.Request(u,data=json.dumps(data).encode(),headers=headers),timeout=45))
r=req(base+'/get_by_ids',{'ids':ids});assert r['success'];rows=[{'id':x['id'],'metadata':x.get('metadata',{})} for x in r['result']];(out/'semantic-readback.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
queries=['Forma Agent 三维建模 WASM MCP']
reports=[]
for slug,q in (zip(slugs,queries) if len(rows)==2 else []):
 a=req('https://blog.mushroom.cv/api/search',{'query':q},{'Content-Type':'application/json','User-Agent':'Mycelium-Publish-Verification'});reports.append({'slug':slug,'query':q,'found':slug in json.dumps(a),'response':a})
(out/'semantic-search-final.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2));s={'existingRecordsChecked':2,'readbackVerified':len(rows)==2,'publicSearchVerified':bool(reports) and all(x['found'] for x in reports),'status':'verified' if len(rows)==2 and bool(reports) and all(x['found']for x in reports) else 'propagation-pending','checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat()};(out/'semantic-status.json').write_text(json.dumps(s,indent=2));print(json.dumps(s))
