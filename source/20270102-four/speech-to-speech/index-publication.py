"""Maintain the production article index; no model validation or search probes.
Each normal embedding request has exactly one real article-language record.
Readback calls access stored Vectorize/KV records only. Repeated runs skip unchanged.
"""
from pathlib import Path
import importlib.util,json,time,urllib.request,os,datetime
root=Path(__file__).resolve().parents[3];out=Path(__file__).parent
import re
for line in (root/'.env').read_text().splitlines():
 match=re.match(r'^([A-Z_]+)=(.*)$',line)
 if match:os.environ[match[1]]=match[2].strip().strip("\"'")
assert os.environ.get('CLOUDFLARE_ACCOUNT_ID') and os.environ.get('CLOUDFLARE_REGISTRAR_TOKEN'), 'Production index environment missing'
spec=importlib.util.spec_from_file_location('inc',root/'semantic-search/scripts/incremental-index.py');inc=importlib.util.module_from_spec(spec);spec.loader.exec_module(inc)
s='huggingface-speech-to-speech-voice-agent-vad-stt-llm-tts-local';bvi=inc.bvi;mf=inc.mf
ns=mf.find_or_create_namespace(create_if_missing=False);records=inc.build_records(inc.load_articles([s]));changed,unchanged,cache=inc.diff_against_manifest(records,ns)
assert len(records)==2 and {r['language']for r in records}=={'zh','en'}
# A durable pending payload prevents an interrupted storage write from repeating
# a successful production embedding request. Values remain outside the repository.
pending=Path('/tmp/jan2four/speech-to-speech/index-pending.json')
vec_cache=json.loads(pending.read_text())if pending.exists()else{}
requests=0
for rec in changed:
 vid=bvi.make_vector_id(s,rec['language'],rec['content_hash'])
 if vid not in vec_cache:
  vec_cache[vid]=bvi.embed_all([rec['text']],'publication-single-input')[0];requests+=1;pending.write_text(json.dumps(vec_cache))
 payload={'id':vid,'values':vec_cache[vid],'metadata':{k:rec[k]for k in ['article_id','url','title','language','tags','content_hash']}}
 payload['metadata']['excerpt']=rec['text'][:280]
 result=bvi.upsert_vectors(inc.INDEX_NAME,[payload]);assert result.get('success'),result
 prev=(cache.get(s)or{}).get('content_hash',{}).get(rec['language'])
 if prev and prev!=rec['content_hash']:
  result=bvi.delete_by_ids(inc.INDEX_NAME,[bvi.make_vector_id(s,rec['language'],prev)]);assert result.get('success'),result
if changed:
 entry=dict(cache.get(s)or{});entry['content_hash']=dict(entry.get('content_hash',{}))
 for rec in changed:entry['content_hash'][rec['language']]=rec['content_hash']
 entry['chunking_version']=bvi.CHUNKING_VERSION;entry['indexed_at']=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
 assert mf.write_kv_entry(ns,s,entry).get('success')
ids=[bvi.make_vector_id(s,r['language'],r['content_hash'])for r in records]
url=f'https://api.cloudflare.com/client/v4/accounts/{inc.ACCOUNT_ID}/vectorize/v2/indexes/{inc.INDEX_NAME}/get_by_ids'
read=[]
for attempt in range(12):
 req=urllib.request.Request(url,data=json.dumps({'ids':ids}).encode(),headers={'Authorization':f'Bearer {inc.TOKEN}','Content-Type':'application/json'},method='POST')
 with urllib.request.urlopen(req,timeout=40)as f:response=json.load(f)
 assert response.get('success'),response
 read=response.get('result',[])
 if {x['id']for x in read}==set(ids):break
 time.sleep(5)
assert {x['id']for x in read}==set(ids),'stored records not visible yet'
byid={x['id']:x for x in read}
manifest=mf.read_kv_entry(ns,s)
for rec,vid in zip(records,ids):
 metadata=byid[vid]['metadata']
 for key in ['article_id','language','content_hash','url','title']:assert metadata[key]==rec[key],key
 assert manifest['content_hash'][rec['language']]==rec['content_hash']
result={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'verified','scope':'Production article embeddings and stored Vectorize/KV metadata readback only; no model-based retrieval test.','productionEmbeddingRequestsThisRun':requests,'extraModelValidationCalls':0,'publicSemanticSearchQueried':False,'singleInputPerRequest':True,'records':[{'id':v,'metadata':byid[v]['metadata']}for v in ids],'manifest':manifest}
(out/'semantic-status.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps({k:v for k,v in result.items()if k not in ['records','manifest']}))
