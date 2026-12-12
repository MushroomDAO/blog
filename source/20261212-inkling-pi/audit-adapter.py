from pathlib import Path
import json,struct,math,hashlib,datetime,sys
r=Path(__file__).parent;j=Path(sys.argv[1]);p=r/'research'
a=(j/'adapter_model.safetensors').read_bytes();n=struct.unpack_from('<Q',a)[0];h=json.loads(a[8:8+n]);ts={k:v for k,v in h.items() if k!='__metadata__'}
assert len(ts)==192
cfg=json.loads((p/'adapter-config.json').read_text());assert cfg['r']==32 and cfg['lora_alpha']==64
end=0;params=0
for k,v in ts.items():
 assert v['dtype']=='F32';s,e=v['data_offsets'];assert s==end;assert e-s==math.prod(v['shape'])*4;end=e;params+=math.prod(v['shape'])
 assert all(math.isfinite(x[0]) for x in struct.iter_unpack('<f',a[8+n+s:8+n+e]))
assert 8+n+end==len(a)
assert {int(k.split('.layers.')[1].split('.')[0]) for k in ts}==set(range(24))
for k,v in ts.items():
 if '.lora_A.' in k:
  b=ts[k.replace('.lora_A.','.lora_B.')];assert v['shape'][0]==b['shape'][1]==32
raw=(j/'Inkling-2-Mini-pi-adapted-lora-F16.gguf').read_bytes();pos=0
def read(fmt):
 global pos
 v=struct.unpack_from('<'+fmt,raw,pos);pos+=struct.calcsize('<'+fmt);return v[0] if len(v)==1 else v
def string():
 global pos
 n=read('Q');s=raw[pos:pos+n].decode();pos+=n;return s
def val(t):
 if t==8:return string()
 if t==9:
  sub=read('I');return [val(sub) for _ in range(read('Q'))]
 return read({0:'B',1:'b',2:'H',3:'h',4:'I',5:'i',6:'f',7:'?',10:'Q',11:'q',12:'d'}[t])
assert raw[:4]==b'GGUF';pos=4;version=read('I');nt=read('Q');nk=read('Q');meta={}
for _ in range(nk):
 key=string();meta[key]=val(read('I'))
gt=[]
for _ in range(nt):
 name=string();dims=[read('Q')for _ in range(read('I'))];typ=read('I');off=read('Q');gt.append({'name':name,'dimensions':dims,'type':typ,'offset':off})
assert nt==192 and all(t['type']==1 for t in gt)
assert sum(math.prod(t['dimensions'])for t in gt)==params
alignment=meta.get('general.alignment',32);start=(pos+alignment-1)//alignment*alignment
for t in gt:
 s=start+t['offset'];e=s+2*math.prod(t['dimensions']);assert e<=len(raw);assert all(math.isfinite(x[0])for x in struct.iter_unpack('<e',raw[s:e]))
q=json.loads((p/'gguf-api.json').read_text());sizes={x['rfilename']:x.get('size')for x in q['siblings']};base=json.loads((p/'base-config.json').read_text())['text_config'];assert base['loop_config']['num_passes']==3
out={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'safetensorsBytes':len(a),'safetensorsSha256':hashlib.sha256(a).hexdigest(),'safetensorsDtype':'F32','tensorCount':len(ts),'adapterParameters':params,'layerCount':24,'rank':32,'alpha':64,'finiteValues':True,'tensorByteRangesValid':True,'ggufVersion':version,'ggufMetadata':meta,'ggufTensorCount':nt,'ggufBytes':len(raw),'ggufSha256':hashlib.sha256(raw).hexdigest(),'ggufDtype':'F16','sameParameterCount':True,'mergedQ8Bytes':sizes['Inkling-2-Mini-pi-adapted-Q8_0.gguf'],'mergedQ8GiB':sizes['Inkling-2-Mini-pi-adapted-Q8_0.gguf']/2**30,'baseLoopPasses':3,'benchmarkPercentagePointGain':round(56.9-44.2,1),'benchmarkRelativeGain':(56.9/44.2-1)*100,'inferenceRun':False,'scope':'File structure, finite tensor values, model card and metadata checks only; no loaded base model or inference, tool execution or performance benchmark.'}
(r/'adapter-audit.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));(r/'gguf-tensors.json').write_text(json.dumps(gt,indent=2));print(json.dumps(out,ensure_ascii=False,indent=2))
