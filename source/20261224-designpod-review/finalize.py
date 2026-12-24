from pathlib import Path
import json,datetime,re,shutil
r=Path(__file__).parent;s='designpod-ai-design-workspace-self-host-review';p=Path('/tmp/mycelium-designpod')
a=json.loads((r/'public-verification.json').read_text());sem=json.loads((r/'semantic-status.json').read_text());d=json.loads((r/'deployment-readback.json').read_text());v=json.loads((r/'source-hashes.json').read_text());assert a['articles'][0]['slug']==s and sem['status']=='verified' and d['Environment']=='Production'
log=(p/'m2.log').read_text();w=r/'wechat-verification.json'
if w.exists():
 wx=json.loads(w.read_text());assert wx['status']=='draft';media=wx['mediaId'];status='draft';err=''
else:
 assert '40164' in log and '223.204.68.48' in log,'M2 failure differs; inspect before finalizing';media='';status='failed';err='公众号IP白名单拒绝（40164）：223.204.68.48不在白名单。Blog上线后已实际尝试一次M2，未创建草稿；暂停自动重试，需在公众号后台保留已有条目并添加该IP后再重试。'
x={'slug':s,'blogUrl':'https://blog.mushroom.cv/blog/'+s+'/','mediaId':media,'archivedMediaId':'','wechatStatus':status,'wechatError':err,'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'kbStatus':'pending-readback','semanticStatus':'verified','semanticVerifiedAt':sem['checkedAt'],'deployment':d['Id'].split('-')[0],'sourceUrl':v['sourceUrl'],'sourceCommit':v['commit'],'banner':'../../assets/images/designpod-ai-design-workspace-self-host-review-banner.jpg','currentTaskId':'7705f331-43b8-419c-bfed-22355c1d756b','newDraftCreatedThisBatch':bool(media),'existingBlogReused':False,'wechatAttemptCount':1,'automaticWechatRetryPaused':not bool(media),'validationScope':'Pinned Apache2.0 docs/NOTICE/package/Compose reviewed. DockerComposeconfigexpansion withsyntheticplaceholders:5services2volumes127.0.0.1web,migrate-before-API. No imagesbuilt/pulled/containersstarted/UI/modelcalls/desktopinstaller/signaturecheck/FigmaPPTXfidelity/collaborationSSO/isolationtest. Officialsourcecanvasscreenshot adoptedbanner,notlocalUItest.'}
(r/'publication-result.json').write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n');m=Path('/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory/project_'+s+'.md')
with m.open('a')as f:f.write('\n\n## Verified publication receipts\n'+json.dumps(x,ensure_ascii=False,indent=2)+'\n')
for name in ['publish.log','m2.log','image-worker.log']:shutil.copy2(p/name,r/name)
print(status)
