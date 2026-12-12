from pathlib import Path
import json,subprocess,os,sys,time,urllib.request,urllib.error,socket,datetime,hashlib
r=Path(__file__).resolve().parent;up=Path(sys.argv[1]);bin=Path(sys.argv[2]);env=os.environ.copy()
for k in ['OPENROUTER_API_KEY','ONTOLOGY_CONFIG','RUST_LOG']:env.pop(k,None)
schema={'entity_types':[{'name':'Person','properties':{'name':{'type':'string','required':True},'role':{'type':'string'}},'keys':['name']},{'name':'Project','properties':{'name':{'type':'string','required':True},'language':{'type':'string'}},'keys':['name']},{'name':'Organization','properties':{'name':{'type':'string','required':True}},'keys':['name']}],'relation_types':[{'name':'LEADS','source':'Person','target':'Project'},{'name':'WORKS_AT','source':'Person','target':'Organization'},{'name':'OWNED_BY','source':'Project','target':'Organization'}]}
(r/'own-schema.json').write_text(json.dumps(schema,ensure_ascii=False,indent=2));text='person,role,project,language,organization\n林舟,工程师,知识地图,Rust,菌丝团队\n林舟,工程师,证据索引,Rust,菌丝团队\n';(r/'own-table.csv').write_text(text)
(r/'own-prose.txt').write_text('This is an unstructured account of a project meeting.')
def cli(name,args,good=True):
 o=subprocess.run([str(bin),*args],cwd=up,env=env,capture_output=True,text=True);(r/(name+'.stdout')).write_text(o.stdout);(r/(name+'.stderr')).write_text(o.stderr);assert (o.returncode==0)==good,(name,o.returncode,o.stderr);return o
cli('help',['--help']);cli('doctor',['doctor']);
base=json.loads(cli('official-table',['extract','examples/team.csv','--schema','examples/team.schema.yaml','--offline','-m','strict']).stdout);assert len(base['entities'])==11 and base['meta']['ai_calls']==0
args=['extract',str(r/'own-table.csv'),'--schema',str(r/'own-schema.json'),'--offline','-m','strict'];d=json.loads(cli('own-table',args).stdout);assert d['meta']['ai_calls']==0
for e in d['entities']:
 for p in e['provenance']:
  if 'char_start'in p and 'char_end'in p:assert text[p['char_start']:p['char_end']]==e['properties']['name']
cli('own-jsonld',args+['-f','json_ld']);cli('own-mcp',args+['-f','auto_ontology_mcp']);o=cli('offline-prose',['extract',str(r/'own-prose.txt'),'--schema',str(r/'own-schema.json'),'--offline'],False);assert 'offline mode' in o.stderr
names={e['id']:e['properties']['name']for e in d['entities']};rels=[{'source':names[e['source_id']],'relation':e['type'],'target':names[e['target_id']]}for e in d['relations']]
# Inspect behavior; do not claim the table states leadership.
ambiguous=[e for e in rels if e['relation']=='LEADS'];
def freeport():
 with socket.socket()as s:s.bind(('127.0.0.1',0));return s.getsockname()[1]
hp,gp=freeport(),freeport();cfg=r/'smoke-server.toml';cfg.write_text(f'[server]\nhttp_addr="127.0.0.1:{hp}"\ngrpc_addr="127.0.0.1:{gp}"\n');env['ONTOLOGY_CONFIG']=str(cfg);log=open(r/'server.log','w');proc=subprocess.Popen([str(bin),'serve'],cwd=up,env=env,stdout=log,stderr=log);reports=[]
def req(path,data=None,ct=None):
 q=urllib.request.Request(f'http://127.0.0.1:{hp}'+path,data=data,headers={'Content-Type':ct}if ct else {})
 try:
  with urllib.request.urlopen(q,timeout=15)as x:return x.status,x.read()
 except urllib.error.HTTPError as e:return e.code,e.read()
try:
 for _ in range(100):
  try:
   st,b=req('/healthz')
   if st==200:break
  except OSError:time.sleep(.05)
 else:raise RuntimeError('server not ready')
 for path in ['/healthz','/readyz','/v1/strategies']:
  st,b=req(path);assert st==200;(r/(path.strip('/').replace('/','-')+'.json')).write_bytes(b);reports.append({'path':path,'status':st})
 boundary='MyceliumOntologySmoke';options={'ontology_schema':schema,'schema_mode':'strict','output_format':'property_graph'}
 body=(f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="own.csv"\r\nContent-Type: text/csv\r\n\r\n'.encode()+text.encode()+f'\r\n--{boundary}\r\nContent-Disposition: form-data; name="options"\r\n\r\n{json.dumps(options)}\r\n--{boundary}--\r\n'.encode())
 for i in range(2):
  st,b=req('/v1/ontology/extract',body,'multipart/form-data; boundary='+boundary);(r/f'http-extract-{i}.json').write_bytes(b);assert st==200,(st,b[:1000]);o=json.loads(b);assert o['meta']['ai_calls']==0;reports.append({'path':'/v1/ontology/extract','attempt':i,'status':st,'meta':o['meta']})
finally:
 proc.terminate()
 try:proc.wait(5)
 except subprocess.TimeoutExpired:proc.kill();proc.wait()
 log.close()
x={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'binary':str(bin),'officialSampleEntities':len(base['entities']),'officialSampleRelations':len(base['relations']),'ownEntities':len(d['entities']),'ownRelations':rels,'ownUtf8CharacterLocatorsVerified':True,'ambiguousLeadershipEdges':ambiguous,'inputRole':'工程师','inputExplicitlyStatesLeadership':False,'http':reports,'serverStopped':proc.poll()is not None,'scope':'Actual offline CLI/table extraction, three output formats, explicit offline prose refusal, loopback HTTP endpoints and table extraction; no cloud model inference or actual image/audio/video semantic accuracy test.'};(r/'smoke-result.json').write_text(json.dumps(x,ensure_ascii=False,indent=2));print(json.dumps(x,ensure_ascii=False,indent=2))
