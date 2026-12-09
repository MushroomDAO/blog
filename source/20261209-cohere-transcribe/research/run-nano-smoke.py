import os
os.environ['PYTORCH_ENABLE_MPS_FALLBACK']='1'
from pathlib import Path
import json,hashlib,platform,subprocess,torch,transformers,wave,numpy as np
from transformers import AutoModelForSpeechSeq2Seq,AutoProcessor
import argparse
p=argparse.ArgumentParser();p.add_argument('--model-dir',required=True);args=p.parse_args()
out=Path(__file__).resolve().parent;modelpath=Path(args.model_dir)
processor=AutoProcessor.from_pretrained(str(modelpath),local_files_only=True)
model=AutoModelForSpeechSeq2Seq.from_pretrained(str(modelpath),local_files_only=True,dtype=torch.float32,attn_implementation='sdpa',use_kernels=False).to('mps').eval()
samples=json.loads((out/'smoke-samples.json').read_text());reports=json.loads((out/'nano-smoke-results.json').read_text()) if (out/'nano-smoke-results.json').exists() else []
for sample in samples:
 path=modelpath/'tests'/sample['audio'];assert hashlib.sha256(path.read_bytes()).hexdigest()==sample['audio_sha256']
 with wave.open(str(path)) as w:
  sr=w.getframerate();assert w.getsampwidth()==2 and w.getnchannels()==1
  audio=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype('float32')/32768
 assert sr==16000 and audio.ndim==1
 for mode,language in [('verbatim',sample['language']),('clean',None),('verbatim',None),('clean',sample['language'])]:
  if any(r['sampleId']==sample['sample_id'] and r['mode']==mode and r['requestedLanguage']==language for r in reports):continue
  inputs=processor.apply_transcription_request(audio,language=language,transcript_mode=mode).to(model.device,dtype=model.dtype)
  with torch.inference_mode():output=model.generate(**inputs,max_new_tokens=512,return_alignment_logits=True)
  transcripts=processor.decode(output.sequences,skip_special_tokens=True)
  words=processor.align_word_timestamps(transcripts,output.alignment_logits,inputs['attention_mask'],language=sample['language'],audio_chunk_index=inputs['audio_chunk_index'])
  row={'language':sample['language'],'mode':mode,'requestedLanguage':language,'sampleId':sample['sample_id'],'durationSeconds':len(audio)/sr,'text':transcripts[0],'alignment':words,'reference':sample['reference']}
  reports.append(row);(out/'nano-smoke-results.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2));print(json.dumps({'sample':sample['sample_id'],'mode':mode,'text':transcripts[0]},ensure_ascii=False),flush=True)
(out/'runtime.json').write_text(json.dumps({'transformers':transformers.__version__,'torch':torch.__version__,'python':platform.python_version(),'platform':platform.platform(),'chip':subprocess.check_output(['sysctl','-n','machdep.cpu.brand_string'],text=True).strip(),'transformersCommit':'a1cb35ed6e4f49ff107f37a796857be3d49a94cc','modelRevision':'5c711e69110b7a9759876fe2e1ad4d831ab7bdc8','dtype':'float32','device':'mps','MPSFallbackEnabled':True,'benchmark':False,'cases':len(reports)},indent=2))
