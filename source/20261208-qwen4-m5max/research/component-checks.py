from pathlib import Path
import json,subprocess,tempfile,hashlib,importlib.util,argparse,os,sys,datetime
base=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/qwen4-m5max-20261208');out=Path('source/20261208-qwen4-m5max/research');lock=json.loads((base/'configs/upstream-lock.json').read_text());rows=[]
def check(name,ok):
 assert ok,name
 rows.append({'name':name,'passed':True})
with tempfile.TemporaryDirectory(prefix='qwen4-review-') as td:
 root=Path(td).resolve();source=root/'upstream';source.mkdir()
 for name,h in lock['omlx']['source_before'].items():
  p=source/name;p.parent.mkdir(parents=True,exist_ok=True);subprocess.run(['curl','-fsSL','--retry','2','--max-time','40','https://raw.githubusercontent.com/jundot/omlx/'+lock['omlx']['commit']+'/'+name,'-o',str(p)],check=True);check('pinned upstream fingerprint '+name,hashlib.sha256(p.read_bytes()).hexdigest()==h)
 r=subprocess.run(['/usr/bin/patch','--batch','--fuzz=0','-p1','-i',str(base/'patches/omlx-0.8.5-native-video.patch')],cwd=source,capture_output=True,text=True);assert r.returncode==0,r.stdout+r.stderr
 for name,h in lock['omlx']['source_after'].items():check('patched fingerprint '+name,hashlib.sha256((source/name).read_bytes()).hexdigest()==h)
 spec=importlib.util.spec_from_file_location('reviewstage',base/'scripts/stage.py');stage=importlib.util.module_from_spec(spec);spec.loader.exec_module(stage)
 oldmask=os.umask(0o077)
 try:
  for enabled in [False,True]:
   p=root/('config-'+str(enabled));p.mkdir();stage.configure(p,root/'final',enabled);cfg=json.loads((p/'server/settings.json').read_text());ms=json.loads((p/'server/model_settings.json').read_text())['models'][stage.MODEL];check('isolated configuration opt-in '+str(enabled),ms['trust_remote_code'] is enabled and cfg['server']['host']=='127.0.0.1' and cfg['server']['port']==18085 and not cfg['server']['auto_start_on_launch'] and not cfg['server']['distributed_inference_enabled'] and len(cfg['auth']['api_key'])>=32 and (p/'server/settings.json').stat().st_mode & 0o077==0)
 finally:os.umask(oldmask)
 target=root/'existing';target.mkdir();sentinel=target/'retain';sentinel.write_text('unchanged');args=argparse.Namespace(omlx_resources=root/'app',qwen_root=root/'client',model_parent=root/'models',stage=target,allow_checkpoint_code=False)
 try:stage.build(args);raise AssertionError('accepted existing target')
 except ValueError as e:check('existing stage rejected before mutation','new path' in str(e) and sentinel.read_text()=='unchanged')
 args.stage=root/'missing-stage'
 try:stage.build(args);raise AssertionError('accepted missing checkpoint')
 except ValueError as e:check('missing checkpoint rejected without new stage','Install the pinned checkpoint' in str(e) and not args.stage.exists())
 p=root/'fake-src/chunk-E7GV6DAC.js';p.parent.mkdir();p.write_text('// wrong version');dest=root/'fake-dest/chunk-E7GV6DAC.js';dest.parent.mkdir();r=subprocess.run(['node',str(base/'patches/qwen-code-0.29.4-recovery.mjs'),str(p),str(dest)],capture_output=True,text=True);check('wrong Qwen Code core rejected without output',r.returncode!=0 and 'Qwen Code changed' in r.stderr and not dest.exists())
 env=dict(os.environ,QWEN4_STAGE=str(root/'stage'),OMLX_BASE_PATH=str(root/'stage/server'));r=subprocess.run([sys.executable,str(base/'scripts/native_entry.py'),'--host','0.0.0.0','--port','18085'],env=env,capture_output=True,text=True);check('non-loopback native entry rejected before engine import',r.returncode!=0 and 'Refusing to start outside' in r.stderr)
r={'revision':'cf335c765cabcd1f3d57ed5d850af28b28617ab9','checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'python':sys.version.split()[0],'node':subprocess.check_output(['node','--version'],text=True).strip(),'passed':len(rows),'checks':rows,'limits':'Original profile check separately passed. No weights, app install, inference, video semantics, native UI, M5 Max benchmark, full private stage or actual Qwen recovery fixture. Original implementations unchanged.'};(out/'component-results.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
