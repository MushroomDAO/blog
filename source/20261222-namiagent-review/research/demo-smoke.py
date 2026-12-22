from pathlib import Path
import subprocess,os,json,time,urllib.request,threading,queue,socket,hashlib,datetime
r=Path('/tmp/mycelium-namiagent-review');repo=r/'repo'
with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
base=f'http://127.0.0.1:{port}';env={k:os.environ[k]for k in ['PATH','HOME','TMPDIR','LANG']if k in os.environ};env['PYTHONUNBUFFERED']='1'
log=(r/'web-server.log').open('w');p=subprocess.Popen([str(r/'venv/bin/python'),str(repo/'web/app.py'),'--demo','--port',str(port)],cwd=r,env=env,stdout=log,stderr=subprocess.STDOUT)
def req(path,data=None):
 d=None if data is None else json.dumps(data,ensure_ascii=False).encode();return json.load(urllib.request.urlopen(urllib.request.Request(base+path,data=d,headers={'Content-Type':'application/json'}),timeout=10))
try:
 for _ in range(100):
  if p.poll() is not None:raise RuntimeError('Demo exited early')
  try:state=req('/api/state');break
  except Exception:time.sleep(.1)
 else:raise RuntimeError('Demo not ready')
 assert state['demo'] is True and state['lesson']=='lesson-11';ws=Path(state['workspace']).resolve();assert ws.name.startswith('nami-demo-ws-');assert not list(ws.iterdir())
 with urllib.request.urlopen(base,timeout=10)as response:page=response.read();assert response.status==200 and b'<html' in page.lower()
 q=queue.Queue();events=[]
 def stream():
  try:
   with urllib.request.urlopen(base+'/api/events',timeout=30)as response:
    for line in response:
     if line.startswith(b'data: '):q.put(json.loads(line[6:]))
  except Exception as e:q.put({'kind':'reader_error','message':type(e).__name__})
 threading.Thread(target=stream,daemon=True).start();assert req('/api/chat',{'text':'请写 hello.py，打印你好并计算1到100的和，再运行它。'})['ok'];confirmed=[];deadline=time.monotonic()+40
 while time.monotonic()<deadline:
  ev=q.get(timeout=10);events.append(ev)
  if ev['kind']=='confirm_request':
   n,a=ev['name'],ev['args']
   if n=='write_file':assert a['path']=='hello.py' and 'sum(range(1, 101))' in a['content']
   elif n=='run_shell':assert a['command']=='python3 hello.py'
   else:raise AssertionError('Unexpected confirmation action')
   confirmed.append(n);assert req('/api/confirm',{'confirm_id':ev['confirm_id'],'answer':'y','note':'Approved this fixed harmless demo step'})['ok']
  if ev['kind']=='done':break
 else:raise AssertionError('Demo did not finish')
 assert confirmed==['write_file','run_shell'];assert '5050' in ev['reply'];target=ws/'hello.py';assert target.is_file() and 'sum(range(1, 101))' in target.read_text();kinds=[e['kind']for e in events];assert 'llm_request'in kinds and 'llm_response'in kinds and 'tool_result'in kinds
 out={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'mode':'scripted fake model, no model API request','localPageStatus':200,'lesson':'lesson-11','eventCount':len(events),'eventKinds':sorted(set(kinds)),'approvedActions':confirmed,'resultContains5050':True,'helloFileSha256':hashlib.sha256(target.read_bytes()).hexdigest(),'scope':'One normal scripted demo through local HTTP/SSE and explicit expected confirmations. Not a real-model, browser-click, sandbox/security audit, MCP or multi-agent test.'};(r/'demo-verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));(r/'demo-events.json').write_text(json.dumps(events,ensure_ascii=False,indent=2));print(json.dumps(out))
finally:
 p.terminate()
 try:p.wait(timeout=5)
 except subprocess.TimeoutExpired:p.kill();p.wait()
 log.close()
