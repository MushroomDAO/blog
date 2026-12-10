from pathlib import Path
import json,sqlite3,datetime,hashlib,subprocess,shutil
r=Path(__file__).parent;plan=json.loads((r/'plan.json').read_text());rows=json.loads((r/'results.json').read_text());by={x['slug']:x for x in rows};assert len(by)==len(plan)==8
now=datetime.datetime.now(datetime.timezone.utc).isoformat();memory=Path('/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory');notes=[];final=[];inputs={}
for p in plan:
 v=by[p['slug']];assert v['wechatStatus']=='draft' and v['canonicalBodyVerified'] and v['mediaId'];proof=json.loads((r/p['slug']/'verification.json').read_text());assert proof['mediaId']==v['mediaId']
 base=json.loads((Path(p['sourceDirs'][-1])/'publication-result.json').read_text());base.update(slug=p['slug'],blogUrl=p['blogUrl'],mediaId=v['mediaId'],archivedMediaId='',wechatStatus='draft',wechatError='',kbStatus='verified',semanticStatus='verified',checkedAt=now,wechatVerifiedAt=v['checkedAt'],wechatBackfilledAt=now,automaticWechatRetryPaused=False,existingBlogReused=True,noBlogDeploymentThisRetry=True,newDraftCreatedThisBatch=True)
 for k in ['noNewM2Invocation','semanticError']:base.pop(k,None)
 final.append(base)
 for d in p['sourceDirs']:
  d=Path(d);old=d/'publication-result.json';archive=d/'publication-result-before-wechat-backfill.json'
  if old.exists() and not archive.exists():shutil.copy(old,archive)
  for name in ['publication-result.json','.published']:(d/name).write_text(json.dumps(base,ensure_ascii=False,indent=2))
  (d/'wechat-current-check.json').write_text(json.dumps({'checkedAt':now,'wechatStatus':'draft','mediaId':v['mediaId'],'canonicalBodyVerified':True,'newDraftCreatedThisBatch':True,'verificationSource':str(r/p['slug']/'verification.json')},ensure_ascii=False,indent=2))
  shutil.copy(r/p['slug']/'verification.json',d/'wechat-verification.json')
 for jid in p['jobIds']:
  d=Path('/Users/jason/.heinu1-bot/jobs')/jid;(d/'publication-result.json').write_text(json.dumps(base,ensure_ascii=False,indent=2));(d/'progress.json').write_text(json.dumps({'stage':'blog-kb-semantic-wechat-verified','result':base},ensure_ascii=False,indent=2))
 note=memory/('project_'+p['slug']+'.md');assert note.exists();note.write_text(note.read_text()+'\n## Whitelist-fixed WeChat backfill '+now+'\n'+json.dumps(base,ensure_ascii=False,indent=2)+'\nCurrent remote draft/get verifies title,author,digest,sourceURL,matchingcoverID,comments,and canonical finalM2HTML after observed WeChat entity/anchor/responsive-image transformations; all3bodyimagesHTTP200. Original finalarticle/banner/tests/Blogdeployment reused without changes. One draft/add for this slug in this batch; token refresh/read-only verification retries did not recreate. Current semantic status verified; previous failed-token records are historical.\n');notes.append(str(note))
 a=Path(p['article']);inputs[str(a)]=hashlib.sha256(a.read_bytes()).hexdigest();committed=subprocess.check_output(['git','show','HEAD:'+str(a)]);assert hashlib.sha256(committed).hexdigest()==inputs[str(a)],'article changed'
(r/'final-publication-results.json').write_text(json.dumps(final,ensure_ascii=False,indent=2));(r/'memory-files.json').write_text(json.dumps(notes,indent=2));(r/'article-input-preservation.json').write_text(json.dumps({'checkedAt':now,'unchangedAgainstHead':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'articles':inputs,'blogDeploymentsThisRetry':0,'newDrafts':8,'verifiedDrafts':8},indent=2))
# Persist compensated results only for failed jobs; the currently running job is finalized by its owner.
c=sqlite3.connect('/Users/jason/.heinu1-bot/sessions.db');c.row_factory=sqlite3.Row;ids=[i for p in plan for i in p['jobIds']];q=','.join('?' for _ in ids);old=[dict(x)for x in c.execute(f'select id,status,error,next_retry,result_json from workflow_jobs where id in ({q})',ids)];(r/'task-records-before.json').write_text(json.dumps(old,ensure_ascii=False,indent=2))
with c:
 for p,result in zip(plan,final):
  for jid in p['jobIds']:c.execute("update workflow_jobs set status='complete', error='', next_retry=0, result_json=? where id=? and status='failed'",(json.dumps(result,ensure_ascii=False),jid))
after=[dict(x)for x in c.execute(f'select id,status,error,next_retry,result_json from workflow_jobs where id in ({q})',ids)];assert sum(x['status']=='complete' for x in after)==9;assert not any(x['status']=='failed'for x in after);(r/'task-records-after.json').write_text(json.dumps(after,ensure_ascii=False,indent=2));print('8 drafts verified; 9 failed task rows compensated; current task left running')
