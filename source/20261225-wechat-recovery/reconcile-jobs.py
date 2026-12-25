from pathlib import Path
import sqlite3,json,datetime,os,subprocess
r=Path(__file__).parent;rows=json.loads((r/'receipt-index.json').read_text());assert json.loads((r/'kb-readback.json').read_text())['recordsVerified']==14;assert len(json.loads((r/'robot-validator.json').read_text()))==6
backupDir=Path('/Users/jason/.heinu1-bot/maintenance/wechat-recovery-20261225');backupDir.mkdir(parents=True,exist_ok=True,mode=0o700);backupFile=backupDir/'sessions-before.db';db=Path('/Users/jason/.heinu1-bot/sessions.db');c=sqlite3.connect(str(db),timeout=30)
if not backupFile.exists():
 b=sqlite3.connect(str(backupFile));c.backup(b);b.close();os.chmod(backupFile,0o600)
current='685bc918-1e58-4e3d-bcd7-b85252334cbb';owner=c.execute('select user_openid from workflow_jobs where id=?',(current,)).fetchone()[0];proofs={a['job']:json.loads((r/a['slug']/'publication-result.json').read_text())for a in rows};out=[]
with c:
 for a in rows:
  x=proofs[a['job']];assert x['kbStatus']=='verified';old=c.execute('select user_openid,status,result_json from workflow_jobs where id=?',(a['job'],)).fetchone();assert old and old[0]==owner
  prior=json.loads(old[2]or'{}');priorID=prior.get('mediaId','');assert not priorID or priorID==x['mediaId'],'Different current credential requires inspection'
  if a['job']==current:c.execute('update workflow_jobs set result_json=?,kb_confirmed=1,error=?,next_retry=0 where id=?',(json.dumps(x,ensure_ascii=False),'',a['job']))
  else:c.execute("update workflow_jobs set status='complete',result_json=?,kb_confirmed=1,error='',next_retry=0 where id=?",(json.dumps(x,ensure_ascii=False),a['job']))
for a in rows:
 x=proofs[a['job']];job=Path('/Users/jason/.heinu1-bot/jobs')/a['job'];job.mkdir(exist_ok=True);progress=job/'progress.json';p=json.loads(progress.read_text())if progress.exists()else{};backup=backupDir/(a['job']+'-progress-before.json')
 if not backup.exists():backup.write_text(json.dumps(p,ensure_ascii=False,indent=2));os.chmod(backup,0o600)
 p.update(x);p['status']='complete'if x['wechatStatus']=='draft'else'completed-recorded';p['wechatRecoveryArchive']=str(r.resolve());p['pendingStep']=''if x['wechatStatus']=='draft'else'Current published state unverified; preserve historical credential, no duplicate creation';p['lastWeChatRecoveryCheckAt']=x['checkedAt'];progress.write_text(json.dumps(p,ensure_ascii=False,indent=2));(job/'publication-result.json').write_text(json.dumps(x,ensure_ascii=False,indent=2));status,error,nextRetry,result=c.execute('select status,error,next_retry,result_json from workflow_jobs where id=?',(a['job'],)).fetchone();z=json.loads(result);assert z['mediaId']==x['mediaId']and z['wechatStatus']==x['wechatStatus']and error==''and nextRetry==0
 if a['job']!=current:assert status=='complete'
 out.append({'job':a['job'],'slug':a['slug'],'jobStatus':status,'wechatStatus':z['wechatStatus'],'mediaId':z['mediaId'],'archivedMediaId':z['archivedMediaId'],'automaticRetriesCleared':True})
report={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'recordsReconciled':len(out),'privateDatabaseBackupCreated':True,'currentRunningJobLeftForNormalRouterCompletion':True,'records':out};(r/'job-reconciliation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print('Original job rows reconciled/read back:',len(out))
