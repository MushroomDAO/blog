from pathlib import Path
import subprocess,os,json,datetime,re,sys
root=Path('/tmp/mobile-agent-testers-review');out=Path(__file__).parent
cases=[]
for platform,ids,expected in [('android','all',10),('ios','all',10),('android','anna,malik',2),('ios','clara,jonas',2),('ios','none',0),('android','clara',None),('android','not-a-persona',None)]:
 r=subprocess.run([sys.executable,'scripts/matrix.py'],cwd=root,env={**os.environ,'PLATFORM':platform,'PERSONAS':ids},capture_output=True,text=True)
 x={'platform':platform,'requested':ids,'exitCode':r.returncode}
 if expected is None:assert r.returncode!=0;x['error']=r.stderr.strip()
 else:
  assert r.returncode==0;rows=json.loads(r.stdout.strip().split('=',1)[1]);assert len(rows)==expected;x.update(count=len(rows),rows=rows)
 cases.append(x)
a=json.loads((root/'docs/runs/data/localsend-20.json').read_text());lines=(root/'docs/runs/localsend-20.md').read_text().splitlines();groups=[x for x in lines if re.match(r'^\| \d+ \|',x)];checked=[x for x in groups if x.endswith('| checked |')]
assert len(a['agents_detail'])==a['agents']==20 and sum(len(x['reports'])for x in a['agents_detail'])==a['reports']==103 and len(groups)==46 and len(checked)==8
result={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'python':sys.version.split()[0],'sourceCommit':'918aa668810769d9599bd7635e5faf9ee4d4f146','matrixCases':cases,'authorDataAudit':{'app':a['app'],'date':a['date'],'agents':a['agents'],'reports':a['reports'],'groupsInAuthorTable':len(groups),'groupsMarkedCheckedByAuthor':len(checked),'authorModelUsageUSD':a['model_usage_usd'],'authorWallClockMinutes':a['wall_clock_minutes'],'run':a['run']},'scope':'Offline matrix CLI execution and consistency audit of author records only; no CI, model, emulator or app test executed.'}
(out/'matrix-smoke-result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps({'matrixCases':len(cases),'allAndroid':cases[0]['count'],'allIOS':cases[1]['count'],'authorGroups':len(groups),'authorCheckedLabels':len(checked)}))
