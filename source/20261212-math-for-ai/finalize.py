from pathlib import Path
import json,datetime,shutil
r=Path(__file__).parent;s='math-for-ai-python-learning-guide';j=Path('/Users/jason/.heinu1-bot/jobs/12922815-2a07-4826-9cfc-b979d10f3234');w=json.loads((r/'wechat-verification.json').read_text());p=json.loads((r/'public-verification.json').read_text());sem=json.loads((r/'semantic-status.json').read_text());source=json.loads((r/'research/source-version.json').read_text());assert w['status']=='draft';assert p['articles'][0]['slug']==s
log=(j/'publish.log').read_text();import re
deploy=re.findall(r'https://([a-z0-9]+)\.[a-z0-9-]+\.pages\.dev',log);assert deploy, 'Missing real deployment URL'
x={'slug':s,'blogUrl':'https://blog.mushroom.cv/blog/'+s+'/','mediaId':w['mediaId'],'archivedMediaId':'','wechatStatus':'draft','wechatError':'','checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'wechatVerifiedAt':w['checkedAt'],'kbStatus':'pending-readback','semanticStatus':sem['status'],'semanticCheckedAt':sem['checkedAt'],'deployment':deploy[-1],'sourceUrl':source['url'],'sourceCommit':source['sourceCommit'],'banner':'../../assets/images/'+s+'-banner.jpg','validationScope':'Eight selected numerical checks only; no full textbook audit, SciPy/sklearn examples, PDF rebuild, training or performance benchmark.'};(r/'publication-result.json').write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
m=Path('/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory/project_'+s+'.md');m.write_text(m.read_text()+'\n\n## Verified publication receipts\n\n'+json.dumps(x,ensure_ascii=False,indent=2)+'\n')
for f in ['publish.log','m2.log','illustrations.log']:shutil.copy2(j/f,r/f)
print(json.dumps(x,ensure_ascii=False))
