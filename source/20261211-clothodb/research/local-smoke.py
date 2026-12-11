from pathlib import Path
import os,json,subprocess,time,asyncio,hashlib,datetime
import httpx
OUT=Path(__file__).parent
BASE='http://127.0.0.1:18765'
clips=Path('/tmp/clothodb-smoke-clips');clips.mkdir(exist_ok=True)
for name,src in [('test-pattern.mp4','testsrc2=size=320x180:rate=25:duration=2'),('bars.mp4','smptebars=size=320x180:rate=25:duration=3')]:
 subprocess.run(['ffmpeg','-y','-v','error','-f','lavfi','-i',src,'-c:v','libx264','-pix_fmt','yuv420p',str(clips/name)],check=True)
with httpx.Client(base_url=BASE,timeout=30) as a:
 health=a.get('/healthz').raise_for_status().json();assert health['model_configured'] is False
 sid=a.post('/v1/sessions',json={'title':'ClothoDB review: five-second note evidence'}).raise_for_status().json()['id'];r=f'/v1/sessions/{sid}'
 def upload(name,key,start):
  return a.post(r+'/chunks',params={'expected_start_ms':start},headers={'Idempotency-Key':key},files={'file':(name,(clips/name).read_bytes(),'video/mp4')})
 one=upload('test-pattern.mp4','clip-a',0).raise_for_status().json();two=upload('bars.mp4','clip-b',2000).raise_for_status().json()
 assert [(one['start_ms'],one['end_ms']),(two['start_ms'],two['end_ms'])]==[(0,2000),(2000,5000)]
 repeat=upload('bars.mp4','clip-b',2000).raise_for_status().json();assert repeat['id']==two['id']
 conflict=upload('test-pattern.mp4','clip-b',5000);assert conflict.status_code==409
 stale=upload('bars.mp4','clip-stale',0);assert stale.status_code==409
 note=a.post(r+'/annotations',json={'chunk_id':two['id'],'start_ms':2000,'end_ms':5000,'text':'Signal check: SMPTE color bars appear.'}).raise_for_status().json()
 hit=next(x for x in a.get('/v1/search',params={'query':'SMPTE','session_id':sid}).raise_for_status().json()['hits'] if x['id']==note['id']);assert hit['start_ms']==2000 and hit['end_ms']==5000 and hit['chunk_id']==two['id']
 media=a.get(hit['media_url']);media.raise_for_status();assert hashlib.sha256(media.content).digest()==hashlib.sha256((clips/'bars.mp4').read_bytes()).digest()
 for _ in range(30):
  jobs=a.get(r+'/jobs').raise_for_status().json()['jobs']
  if jobs and all(x['state']=='blocked'for x in jobs):break
  time.sleep(.2)
 assert len(jobs)==2 and all(x['state']=='blocked' for x in jobs),jobs
 state=a.get(r).raise_for_status().json();assert state['media_committed_until_ms']==5000 and state['searchable_until_ms']==0
 query=a.post('/v1/query',json={'session_id':sid,'question':'When do color bars appear?'});assert query.status_code==503
 chunks=a.get(r+'/chunks').raise_for_status().json()['chunks'];assert len(chunks)==2
 report={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sessionId':sid,'sessionUrl':BASE+'/#session='+sid,'health':health,'intervals':[[x['start_ms'],x['end_ms']]for x in chunks],'sameKeySameBytesSameId':True,'sameKeyDifferentBytesStatus':conflict.status_code,'staleOffsetStatus':stale.status_code,'searchHit':hit,'sourceBytesSha256':hashlib.sha256(media.content).hexdigest(),'originalBytesEqual':True,'watermarks':{k:state[k] for k in('media_committed_until_ms','searchable_until_ms')},'jobs':jobs,'noKeyQueryStatus':query.status_code}
os.environ['CLOTHOSDB_API_URL']=BASE
from mcp import Client
from clothosdb import mcp_server
async def mcp_check():
 async with Client(mcp_server.mcp) as c:
  names=[x.name for x in(await c.list_tools()).tools]
  x=(await c.call_tool('get_timeline',{'session_id':sid,'start_ms':2000,'end_ms':5000})).structured_content
  assert len(x['chunks'])==1 and x['chunks'][0]['id']==two['id']
  y=(await c.call_tool('search_media',{'session_id':sid,'query':'SMPTE'})).structured_content
  assert y['hits'][0]['chunk_id']==two['id'] and y['hits'][0]['download_url']==BASE+hit['media_url']
  report['mcp']={'tools':names,'timeline':x,'search':y,'transport':'SDK in-process MCP server with real local HTTP backend; no editor integration test'}
asyncio.run(mcp_check())
(OUT/'local-smoke-result.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False))
