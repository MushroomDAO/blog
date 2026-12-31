"""Maintain the production article index; no model validation or search probes.
Each normal embedding request has exactly one real article-language record.
Readback calls access stored Vectorize/KV records only. Repeated runs skip unchanged.
"""
from pathlib import Path
import importlib.util,json,time,urllib.request,os,datetime
root=Path(__file__).resolve().parents[2];out=Path(__file__).parent
import re
for line in (root/'.env').read_text().splitlines():
 match=re.match(r'^([A-Z_]+)=(.*)$',line)
 if match:os.environ[match[1]]=match[2].strip().strip("\"'")
assert os.environ.get('CLOUDFLARE_ACCOUNT_ID') and os.environ.get('CLOUDFLARE_REGISTRAR_TOKEN'), 'Production index environment missing'
spec=importlib.util.spec_from_file_location('inc',root/'semantic-search/scripts/incremental-index.py');inc=importlib.util.module_from_spec(spec);spec.loader.exec_module(inc)
s='dsh-grind-ai-tutor-pdf-lesson-guide';bvi=inc.bvi;mf=inc.mf
ns=mf.find_or_create_namespace(create_if_missing=False);records=inc.build_records(inc.load_articles([s]));changed,unchanged,cache=inc.diff_against_manifest(records,ns)
assert len(records)==2 and {r['language']for r in records}=={'zh','en'}
assert not changed, 'Production manifest does not match the final article'
requests=0
ids=[bvi.make_vector_id(s,r['language'],r['content_hash'])for r in records]
url=f'https://api.cloudflare.com/client/v4/accounts/{inc.ACCOUNT_ID}/vectorize/v2/indexes/{inc.INDEX_NAME}/get_by_ids'
read=[]
for attempt in range(15):
 req=urllib.request.Request(url,data=json.dumps({'ids':ids}).encode(),headers={'Authorization':f'Bearer {inc.TOKEN}','Content-Type':'application/json'},method='POST')
 with urllib.request.urlopen(req,timeout=40)as f:response=json.load(f)
 assert response.get('success'),response
 read=response.get('result',[])
 print('stored count',[item['metadata']['language'] for item in read],len(read), 'of', len(ids),flush=True)
 if {x['id']for x in read}==set(ids):break
 time.sleep(12)
assert {x['id']for x in read}==set(ids),'stored records not visible yet'
byid={x['id']:x for x in read}
manifest=mf.read_kv_entry(ns,s)
for rec,vid in zip(records,ids):
 metadata=byid[vid]['metadata']
 for key in ['article_id','language','content_hash','url','title']:assert metadata[key]==rec[key],key
 assert manifest['content_hash'][rec['language']]==rec['content_hash']
result={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'verified','scope':'Production article embeddings and stored Vectorize/KV metadata readback only; no model-based retrieval test.','productionEmbeddingRequestsThisRun':requests,'extraModelValidationCalls':0,'publicSemanticSearchQueried':False,'singleInputPerRequest':True,'records':[{'id':v,'metadata':byid[v]['metadata']}for v in ids],'manifest':manifest}
(out/'semantic-status.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps({k:v for k,v in result.items()if k not in ['records','manifest']}))
