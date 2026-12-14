from pathlib import Path
import json,datetime,shutil,re
r=Path(__file__).parent
s='nvx-openvmm-microvm-agent-sandbox-platform-review'
j=Path('/Users/jason/.heinu1-bot/jobs/eac7d8a0-fb4e-41c2-b533-bff032a5581d')
w=json.loads((r/'wechat-verification.json').read_text())
p=json.loads((r/'public-verification.json').read_text())
sem=json.loads((r/'semantic-status.json').read_text())
v=json.loads((r/'research/source-version.json').read_text())
d=json.loads((r/'deployment-readback.json').read_text())
assert w['status']=='draft' and p['articles'][0]['slug']==s and sem['status']=='verified' and d['Environment']=='Production'
x={'slug':s,'blogUrl':'https://blog.mushroom.cv/blog/'+s+'/','mediaId':w['mediaId'],'archivedMediaId':'','wechatStatus':'draft','wechatError':'','checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'wechatVerifiedAt':w['checkedAt'],'kbStatus':'pending-readback','semanticStatus':'verified','semanticVerifiedAt':sem['checkedAt'],'deployment':d['Id'].split('-')[0],'sourceUrl':v['sourceUrl'],'sourceCommit':v['sourceCommit'],'banner':json.loads(re.search(r'^heroImage: (.*)$',Path('src/content/blog',s+'.md').read_text(),re.M)[1]),'liveModelInference':False,'validationScope':'13 upstream Rust net/CIDR pure-function tests with default features disabled using installed Rust1.98.0 rather than pinned1.97.1, and three Python3.12 CLI documentation/guest/default-memory checks. No OpenVMM submodule, guest package, VM boot, snapshot execution, live agent/model/API, adversarial campaign, security assessment or performance benchmark.'}
(r/'publication-result.json').write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
m=Path('/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory/project_'+s+'.md')
m.write_text(m.read_text()+'\n\n## Verified publication receipts\n'+json.dumps(x,ensure_ascii=False,indent=2)+'\n')
for n in ['publish.log','m2.log','illustrations.log']:shutil.copy2(j/n,r/n)
print(json.dumps(x,ensure_ascii=False))
