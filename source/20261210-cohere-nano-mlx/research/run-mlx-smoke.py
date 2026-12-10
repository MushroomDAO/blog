"""Functional smoke only: two existing FLEURS clips, no speed or quality benchmark."""
from pathlib import Path
import hashlib,json,platform,subprocess,importlib.metadata as md
import mlx.core as mx
from mlx_audio.stt import load
out=Path(__file__).parent
samples=json.loads(Path('source/20261209-cohere-transcribe/research/smoke-samples.json').read_text())
model=load('/tmp/cohere-nano-mlx-8bit-model')
mx.eval(model.parameters());mx.synchronize()
rows=[]
for s in samples:
 p=Path('/tmp/cohere-transcribe-nano-model/tests')/s['audio']
 assert hashlib.sha256(p.read_bytes()).hexdigest()==s['audio_sha256']
 for mode,language in [('verbatim',s['language']),('clean',s['language']),('clean','auto')]:
  result=model.generate(str(p),language=language,transcript_mode=mode,word_timestamps=True,max_tokens=512)
  mx.synchronize()
  row={'sampleId':s['sample_id'],'language':language,'mode':mode,'text':result.text,'segments':result.segments,'durationSeconds':s['duration_s']}
  assert result.text.strip()
  words=[w for seg in result.segments for w in seg.get('words',[])]
  assert words
  starts=[w['start'] for w in words]
  assert starts==sorted(starts)
  assert all(0<=w['start']<=w['end']<=s['duration_s']+.05 for w in words)
  row['wordCount']=len(words);row['boundsOrdered']=True
  rows.append(row)
  (out/'mlx-smoke-results.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
  print(json.dumps({'language':language,'mode':mode,'text':result.text,'words':len(words)},ensure_ascii=False),flush=True)
r={'claim':'functional smoke only, no timing benchmark','cases':len(rows),'python':platform.python_version(),'chip':subprocess.check_output(['sysctl','-n','machdep.cpu.brand_string'],text=True).strip(),'packages':{p:md.version(p) for p in ['mlx','mlx-audio','transformers','numpy']},'runtimeCommit':'c69a7fcefa35b98f1fe891edddfc124e02afeb91','modelRevision':'a672c2ff33b580749bd81473b4526a1a0b021e9f','mlxAllocatorPeakBytes':mx.get_peak_memory(),'peakScope':'MLX allocator, not process RSS or total host memory','benchmark':False}
(out/'runtime.json').write_text(json.dumps(r,indent=2))
