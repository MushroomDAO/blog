from pathlib import Path
import json,hashlib
r=Path(__file__).parent;rows=json.loads((r/'nano-smoke-results.json').read_text());assert len(rows)==8
seen=set();details=[]
for x in rows:
 key=(x['sampleId'],x['mode'],x['requestedLanguage']);assert key not in seen;seen.add(key)
 assert x['text'].strip() and len(x['alignment'])==1
 a=x['alignment'][0];assert a['text']==x['text'];chunks=a['chunks'];assert chunks
 prev=0
 for c in chunks:
  start,end=c['timestamp'];assert c['text'] and 0<=start<=end<=x['durationSeconds']+.1
  assert start>=prev-.011;prev=start
 details.append({'sample':x['sampleId'],'mode':x['mode'],'requestedLanguage':x['requestedLanguage'],'segments':len(chunks),'first':chunks[0],'last':chunks[-1]})
out={'cases':len(rows),'audioClips':2,'allNonempty':True,'timestampBoundsAndOrderVerified':True,'accuracyBenchmark':False,'humanBoundaryAccuracyMeasured':False,'details':details};(r/'smoke-verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print(json.dumps({k:v for k,v in out.items() if k!='details'}))
