from pathlib import Path
import json,datetime,re,shutil
r=Path(__file__).parent;s='inferrax-rust-metal-local-inference-review';p=Path('/tmp/mycelium-inferrax')
a=json.loads((r/'public-verification.json').read_text());sem=json.loads((r/'semantic-status.json').read_text());d=json.loads((r/'deployment-readback.json').read_text());v=json.loads((r/'source-hashes.json').read_text());assert a['articles'][0]['slug']==s and sem['status']=='verified' and d['Environment']=='Production'
log=(p/'m2.log').read_text();w=r/'wechat-verification.json'
if w.exists():
 wx=json.loads(w.read_text());assert wx['status']=='draft';media=wx['mediaId'];status='draft';err=''
else:
 assert '40164' in log and '223.204.68.48' in log,'M2 failure differs; inspect before finalizing';media='';status='failed';err='公众号IP白名单拒绝（40164）：223.204.68.48不在白名单。Blog上线后已实际尝试一次M2，未创建草稿；暂停自动重试，需在公众号后台保留已有条目并添加该IP后再重试。'
x={'slug':s,'blogUrl':'https://blog.mushroom.cv/blog/'+s+'/','mediaId':media,'archivedMediaId':'','wechatStatus':status,'wechatError':err,'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'kbStatus':'pending-readback','semanticStatus':'verified','semanticVerifiedAt':sem['checkedAt'],'deployment':d['Id'].split('-')[0],'sourceUrl':v['sourceUrl'],'sourceCommit':v['commit'],'banner':'../../assets/images/rapid-mlx-apple-silicon-local-ai-inference-banner.jpg','currentTaskId':'9cef94a4-b194-4945-aa16-1d25a80dabfb','newDraftCreatedThisBatch':bool(media),'existingBlogReused':False,'wechatAttemptCount':1,'automaticWechatRetryPaused':not bool(media),'validationScope':'Pinned MIT0.1.0 Rust>=1.87 source/docs reviewed. Cargo metadata and native normalbuild/existingCLIhelp-versiontest1passed2filtered onmacOS26.6.2 SDK26.5 Rust1.98.1. Offlinecachedependencygap resolvedonline;initialparentmanifestharnesserrorcorrected. Memoryarithmeticonly,authorM5MaxbenchrecordsnotProperformance. No modeldownload/inference/GPUbenchmark/APIorallformatvalidation.'}
(r/'publication-result.json').write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n');m=Path('/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory/project_'+s+'.md')
with m.open('a')as f:f.write('\n\n## Verified publication receipts\n'+json.dumps(x,ensure_ascii=False,indent=2)+'\n')
for name in ['publish.log','m2.log','image-worker.log']:shutil.copy2(p/name,r/name)
print(status)
