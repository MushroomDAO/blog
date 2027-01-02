from pathlib import Path
import json,datetime,shutil
r=Path('/Users/jason/Dev/mycelium/blog/source/20270102-mattfactory');p=Path('/tmp/mattfact');s='matt-pocock-software-factory-skills-release-guide'
a=json.loads((r/'public-verification.json').read_text());sem=json.loads((r/'semantic-status.json').read_text());d=json.loads((r/'deployment-readback.json').read_text());w=json.loads((r/'wechat-verification.json').read_text());i=json.loads((r/'remote-preflight.json').read_text());e=json.loads((r/'source-evidence.json').read_text())
assert a['articles'][0]['slug']==s and sem['status']=='verified' and d['Environment']=='Production' and w['status']=='draft' and w['canonicalRenderedBodyVerified'] and w['coverAsset'] and len(w['images'])==3
assert len(i['draft']['hits'])==1 and i['draft']['hits'][0]['mediaId']==w['mediaId']
assert len(json.loads((p/'index-pending.json').read_text()))==2
x={'slug':s,'blogUrl':'https://blog.mushroom.cv/blog/'+s+'/','mediaId':w['mediaId'],'archivedMediaId':'','wechatStatus':'draft','wechatError':'','checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'kbStatus':'pending-readback','semanticStatus':'verified','semanticVerifiedAt':sem['checkedAt'],'semanticScope':'Ordinary final-article production indexing: two single-real-language inputs; stored Vectorize/KV readback only, no model validation or public search probes.','wechatRemoteVerifiedAt':w['checkedAt'],'deployment':d['Id'].split('-')[0],'banner':'../../assets/images/matt-pocock-software-factory-skills-release-guide-banner.jpg','currentTaskId':'c1718fd2-5960-4195-8eba-111762247e33','newDraftCreatedThisBatch':True,'existingBlogReused':False,'wechatAttemptCount':1,'automaticWechatRetryPaused':False,'blogVerified':True,'massSent':False,'modelExperimentsPerformed':False,'extraModelValidationCalls':0,'productionArticleIndexEmbeddingRequests':2,'publicSemanticSearchQueried':False,'sourceUrl':e['sourceUrl'],'sourceCommit':e['sourceCommit'],'validationScope':e['scope']}
(r/'publication-result.json').write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
m=Path('/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory/project_'+s+'.md');m.write_text(m.read_text()+'\n## Matt Pocock Software Factory curated source findings and publication receipts\n'+json.dumps(x,ensure_ascii=False,indent=2)+'\n')
for n in ['publish.log','m2.log','index-publication.log']:shutil.copy2(p/n,r/n)
if (p/'index-readback.log').exists():shutil.copy2(p/'index-readback.log',r/'index-readback.log')
print(x['wechatStatus'],x['mediaId'])
