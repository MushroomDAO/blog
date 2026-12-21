from pathlib import Path
import json,datetime,shutil,re
r=Path(__file__).parent;s='xlive-dual-async-voice-task-control-review';j=Path('/tmp/mycelium-xlive-review')
w=json.loads((r/'wechat-verification.json').read_text());p=json.loads((r/'public-verification.json').read_text());sem=json.loads((r/'semantic-status.json').read_text());d=json.loads((r/'deployment-readback.json').read_text());v=json.loads((r/'source-hashes.json').read_text())
assert w['status']=='draft' and p['articles'][0]['slug']==s and sem['status']=='verified' and d['Environment']=='Production'
x={'slug':s,'blogUrl':'https://blog.mushroom.cv/blog/'+s+'/','mediaId':w['mediaId'],'archivedMediaId':'','wechatStatus':'draft','wechatError':'','checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'wechatVerifiedAt':w['checkedAt'],'kbStatus':'pending-readback','semanticStatus':'verified','semanticVerifiedAt':sem['checkedAt'],'deployment':d['Id'].split('-')[0],'sourceUrl':v['repository'],'sourceCommit':v['commit'],'banner':json.loads(re.search(r'^heroImage: (.*)$',Path('src/content/blog',s+'.md').read_text(),re.M)[1]),'validationScope':'100 English episode structures and 456 WAVs validated; six deterministic sandbox lifecycle probes passed with manually provided calls and simulated timestamps. Source unchanged. No gated weights/SFT downloads, full stack, real voice/model/backend Agent/ASR/TTS/judge, Pass@1 or performance reproduction. Model/data gates and author metric tradeoffs documented.'}
(r/'publication-result.json').write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
m=Path('/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory/project_'+s+'.md');m.write_text(m.read_text()+'\n\n## Verified publication receipts\n'+json.dumps(x,ensure_ascii=False,indent=2)+'\n')
for n in ['publish.log','m2.log','illustrations.log']:shutil.copy2(j/n,r/n)
print(json.dumps(x,ensure_ascii=False))
