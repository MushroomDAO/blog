from pathlib import Path
import sys,json,hashlib,struct,math,statistics,random,collections,datetime,ast,subprocess
r=Path(__file__).parent;p=r/'research';w=Path(sys.argv[1]);a=(w/'adapter_model.safetensors').read_bytes();g=(w/'adapter.gguf').read_bytes();assert hashlib.sha256(a).hexdigest()=='c88ff5e82288fc2c550847cfe57601dd81a16fc42485a880755079bb3c38b939';assert hashlib.sha256(g).hexdigest()=='135fa675f82ff8399207c94bcb3a746ab24ae8f6b3cc8e1de078b9d8031179f7'
n=struct.unpack_from('<Q',a)[0];h=json.loads(a[8:8+n]);ts={k:v for k,v in h.items()if k!='__metadata__'};params=sum(math.prod(v['shape'])for v in ts.values());assert len(ts)==4 and params==102400;assert all(v['dtype']=='F32'for v in ts.values())
pos=4
assert g[:4]==b'GGUF'
def rd(f):
 global pos
 v=struct.unpack_from('<'+f,g,pos)[0];pos+=struct.calcsize('<'+f);return v
def st():
 global pos
 n=rd('Q');s=g[pos:pos+n].decode();pos+=n;return s
def val(t):
 if t==8:return st()
 if t==9:
  q=rd('I');return[val(q)for _ in range(rd('Q'))]
 return rd({0:'B',1:'b',2:'H',3:'h',4:'I',5:'i',6:'f',7:'?',10:'Q',11:'q',12:'d'}[t])
version=rd('I');nt=rd('Q');nk=rd('Q');meta={}
for _ in range(nk):k=st();meta[k]=val(rd('I'))
gt=[]
for _ in range(nt):
 k=st();dims=[rd('Q')for _ in range(rd('I'))];t=rd('I');o=rd('Q');gt.append({'name':k,'dims':dims,'type':t,'offset':o})
start=(pos+meta.get('general.alignment',32)-1)//meta.get('general.alignment',32)*meta.get('general.alignment',32);assert nt==4
matches=[]
for t in gt:
 assert t['type']==1
 q='q_proj'if'attn_q'in t['name']else'v_proj';ab='lora_A'if'lora_a'in t['name'].lower()else'lora_B';key=next(k for k in ts if q in k and ab in k);v=ts[key];s,e=v['data_offsets'];f32=a[8+n+s:8+n+e];vals=[x[0]for x in struct.iter_unpack('<f',f32)];assert all(math.isfinite(x)for x in vals);cast=b''.join(struct.pack('<e',x)for x in vals);payload=g[start+t['offset']:start+t['offset']+len(cast)];assert payload==cast,(t['name'],key);assert t['dims']==list(reversed(v['shape']));matches.append({'peft':key,'gguf':t['name'],'shape':v['shape'],'castF16Equal':True})
swe=json.loads((p/'swe.json').read_text());ultra=json.loads((p/'ultra.json').read_text());assert len(swe)==4 and len(ultra)==96
sums={k:{metric:sum(v[k][metric]for v in swe)for metric in ['duration_s','output_tokens','tool_calls']}for k in ['base','step070']};assert all(v[k]['passed']for v in swe for k in ['base','step070']);reductions={m:(1-sums['step070'][m]/sums['base'][m])*100 for m in sums['base']}
leave=[]
for i,row in enumerate(swe):
 b=sums['base']['duration_s']-row['base']['duration_s'];a2=sums['step070']['duration_s']-row['step070']['duration_s'];leave.append({'excludedTask':row['task'],'baseSeconds':b,'adapterSeconds':a2,'timeReductionPercent':(1-a2/b)*100})
tasks=collections.defaultdict(list)
for x in ultra:tasks[x['task']].append(x)
assert len(tasks)==32 and all(len(v)==3 and {x['seed']for x in v}=={9103,9127,9199}for v in tasks.values())
counts={k:sum(v[k]['passed']for v in ultra)for k in ['base','step070']};assert counts=={'base':79,'step070':85};paired={s:sum(v['step070']['passed']and not v['base']['passed']for v in ultra)if s=='wins'else sum(v['base']['passed']and not v['step070']['passed']for v in ultra)for s in ['wins','losses']};both=[v for v in ultra if v['base']['passed']and v['step070']['passed']];assert len(both)==72
shared={k:{m:statistics.mean(v[k][m]for v in both)for m in ['duration_s','output_tokens','tool_calls']}for k in ['base','step070']}
by_source=collections.defaultdict(list)
for vs in tasks.values():by_source[vs[0]['source']].append(sum(int(x['step070']['passed'])-int(x['base']['passed'])for x in vs))
rng=random.Random(20261212);boot=[]
for _ in range(10000):boot.append(sum(sum(rng.choices(v,k=len(v)))for v in by_source.values())/96*100)
boot.sort();ci=[boot[249],boot[9749]]
syntax=[]
for f in w.glob('hf-reference-*.py'):ast.parse(f.read_text());syntax.append(f.name)
subprocess.run(['bash','-n',str(w/'hf-reference-train_hf_jobs.sh')],check=True)
x={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'weightFilesSha256Verified':True,'safetensorsBytes':len(a),'ggufBytes':len(g),'ggufVersion':version,'ggufMetadata':meta,'trainableParameters':params,'tensors':matches,'sweTotals':sums,'sweReductionsPercent':reductions,'sweSpeedRatio':sums['base']['duration_s']/sums['step070']['duration_s'],'sweAdapterFasterTasks':sum(v['step070']['duration_s']<v['base']['duration_s']for v in swe),'sweLeaveOneOut':leave,'ultraTasks':32,'ultraAttempts':96,'ultraSuccessCounts':counts,'ultraPaired':paired,'ultraBothSolvedPairs':72,'ultraBothSolvedMeans':shared,'ultraBootstrap95PercentPoints':ci,'bootstrapSeed':20261212,'bootstrapDraws':10000,'referencePythonSyntaxParsed':syntax,'referenceShellSyntaxPassed':True,'trainingExecuted':False,'modelInferenceExecuted':False,'scope':'Published-metric arithmetic, task-stratified bootstrap and adapter hash/shape/F16-export checks only; no training, hardware performance benchmark or base-model inference.'};(r/'release-audit.json').write_text(json.dumps(x,ensure_ascii=False,indent=2));print(json.dumps(x,ensure_ascii=False,indent=2))
