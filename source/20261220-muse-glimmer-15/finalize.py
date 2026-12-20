from pathlib import Path
import datetime,json,shutil

r=Path(__file__).parent
j=Path('/Users/jason/.heinu1-bot/jobs/dec0622a-8e1f-4ea4-b52b-5997fe9b4fec')
x=json.loads((j/'validator-input.json').read_text())
p=json.loads((r/'public-verification.json').read_text())
d=json.loads((r/'deployment-readback.json').read_text())
sem=json.loads((r/'semantic-status.json').read_text())
state=json.loads((r/'wechat-state.json').read_text())
assert p['articles'][0]['liveHeroBytesMatchFinalAsset']
assert sem['status']=='verified' and d['Environment']=='Production' and d['Branch']=='main'
assert state['draftGetError']==40007 and state['publishedListError']==48001
assert not state['matchingRemoteDrafts'] and not x['mediaId']
x.update(checkedAt=datetime.datetime.now(datetime.timezone.utc).isoformat(),
         kbStatus='pending-readback',semanticStatus='verified',semanticVerifiedAt=sem['checkedAt'],
         deployment=d['Id'].split('-')[0],hfCommit=json.loads((r/'source-checks.json').read_text())['hfCommit'],
         existingBlogUpdated=True,originalPubDatePreserved='2026-08-11',
         newDraftCreated=False,wechatCurrentStateVerified=False,wechatCheckedAt=state['checkedAt'],
         sourceUrl='https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B',
         validationScope='Official documentation and downloaded configuration only; no weights, inference, RTX5090, memory, throughput or task-quality benchmark.')
(r/'publication-result.json').write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
m=Path('/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory/project_'+x['slug']+'.md')
m.write_text(m.read_text()+'\n\n## Verified Blog update and preserved WeChat receipt\n'+json.dumps(x,ensure_ascii=False,indent=2)+'\n')
for name in ['publish.log','illustrations.log','robot-validator.json']:
    shutil.copy2(j/name,r/name)
print(json.dumps(x,ensure_ascii=False))
