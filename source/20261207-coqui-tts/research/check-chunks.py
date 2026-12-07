from pathlib import Path
import ast,json,hashlib,platform,torch
p=Path('/tmp/coqui-tts-20261207/TTS/tts/models/xtts.py')
t=ast.parse(p.read_text()); c=next(n for n in t.body if isinstance(n,ast.ClassDef) and n.name=='Xtts'); f=next(n for n in c.body if isinstance(n,ast.FunctionDef) and n.name=='handle_chunks')
ns={'torch':torch};exec(compile(ast.Module(body=[f],type_ignores=[]),str(p),'exec'),ns);fn=ns['handle_chunks'];rows=[]
def check(name,cond):
 assert cond,name
 rows.append({'name':name,'passed':True})
w=torch.arange(10,dtype=torch.float32);chunk,prev,tail=fn(None,w.clone(),None,None,2)
check('first chunk withholds overlap',torch.equal(chunk,torch.arange(8,dtype=torch.float32)) and torch.equal(tail,torch.tensor([8.,9.])))
w=torch.arange(16,dtype=torch.float32);chunk,prev,tail=fn(None,w.clone(),prev,tail,2)
check('successive chunk advances without duplicate prefix',torch.equal(chunk,torch.arange(8,14,dtype=torch.float32)) and torch.equal(tail,torch.tensor([14.,15.])))
w=torch.full((16,),10.);chunk,prev,tail=fn(None,w.clone(),torch.zeros(10),torch.tensor([2.,4.]),2)
check('crossfade endpoints retain old then new',torch.equal(chunk,torch.tensor([2.,10.,10.,10.,10.,10.])))
chunk,prev,tail=fn(None,torch.arange(17,dtype=torch.float32),torch.arange(16,dtype=torch.float32),torch.tensor([14.,15.]),2)
check('short final chunk flushes pending tail',torch.equal(chunk,torch.tensor([14.,15.,16.])) and tail is None)
chunk,prev,tail=fn(None,torch.arange(3,dtype=torch.float32),None,torch.ones(2),2)
check('short no-previous fallback',torch.equal(chunk,torch.tensor([1.,2.])) and tail is None)
r={'sourceSha256':hashlib.sha256(p.read_bytes()).hexdigest(),'method':'AST-extracted unmodified Xtts.handle_chunks; synthetic CPU tensors only','python':platform.python_version(),'torch':torch.__version__,'cases':rows,'limitation':'Not full TTS import or pretrained inference; no audio quality, cloning or latency measurement. Original test_helpers blocked before collection by missing coqpit/scipy; no environment packages installed.'}
Path(__file__).with_name('chunk-results.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
