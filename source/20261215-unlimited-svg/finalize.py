from pathlib import Path
import json,datetime,shutil,re
r=Path(__file__).parent
s='unlimited-svg-image-to-vector-deployment-review'
j=Path('/Users/jason/.heinu1-bot/jobs/af2d768d-23b6-411b-9478-aa56110831ff')
w=json.loads((r/'wechat-verification.json').read_text())
p=json.loads((r/'public-verification.json').read_text())
sem=json.loads((r/'semantic-status.json').read_text())
v=json.loads((r/'research/source-version.json').read_text())
d=json.loads((r/'deployment-readback.json').read_text())
assert w['status']=='draft' and p['articles'][0]['slug']==s and sem['status']=='verified' and d['Environment']=='Production'
x={'slug':s,'blogUrl':'https://blog.mushroom.cv/blog/'+s+'/','mediaId':w['mediaId'],'archivedMediaId':'','wechatStatus':'draft','wechatError':'','checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'wechatVerifiedAt':w['checkedAt'],'kbStatus':'pending-readback','semanticStatus':'verified','semanticVerifiedAt':sem['checkedAt'],'deployment':d['Id'].split('-')[0],'sourceUrl':v['sourceUrl'],'sourceCommit':v['sourceCommit'],'modelCommit':v['modelCommit'],'banner':json.loads(re.search(r'^heroImage: (.*)$',Path('src/content/blog',s+'.md').read_text(),re.M)[1]),'liveModelInference':False,'validationScope':'25 AST-only Python preprocessing, XML, index and placeholder checks plus three inspected gallery-playback expression checks. No full model weights downloaded or loaded, no CUDA/MPS or hosted inference request, browser interaction, quality score, timing, peak-memory benchmark or security assessment.'}
(r/'publication-result.json').write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
m=Path('/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory/project_'+s+'.md')
m.write_text(m.read_text()+'\n\n## Verified publication receipts\n'+json.dumps(x,ensure_ascii=False,indent=2)+'\n')
for n in ['publish.log','m2.log','illustrations.log']:shutil.copy2(j/n,r/n)
print(json.dumps(x,ensure_ascii=False))
