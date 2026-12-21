from pathlib import Path
import json,datetime,shutil,re
r=Path(__file__).parent;s='explainer-video-code-motion-render-review';j=Path('/tmp/mycelium-explainer-review')
w=json.loads((r/'wechat-verification.json').read_text());p=json.loads((r/'public-verification.json').read_text());sem=json.loads((r/'semantic-status.json').read_text());d=json.loads((r/'deployment-readback.json').read_text());v=json.loads((r/'source-hashes.json').read_text())
assert w['status']=='draft' and p['articles'][0]['slug']==s and sem['status']=='verified' and d['Environment']=='Production'
x={'slug':s,'blogUrl':'https://blog.mushroom.cv/blog/'+s+'/','mediaId':w['mediaId'],'archivedMediaId':'','wechatStatus':'draft','wechatError':'','checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'wechatVerifiedAt':w['checkedAt'],'kbStatus':'pending-readback','semanticStatus':'verified','semanticVerifiedAt':sem['checkedAt'],'deployment':d['Id'].split('-')[0],'sourceUrl':v['repository'],'sourceCommit':v['commit'],'banner':json.loads(re.search(r'^heroImage: (.*)$',Path('src/content/blog',s+'.md').read_text(),re.M)[1]),'validationScope':'One cli-terminal-launch template passed dual-aspect Readcheck after isolated NumPy/Pillow dependency fix; two real four-second 12fps/48frame silent H264 exports verified with ffprobe and frame inspection; 12 thumbnail tests passed. Source unchanged. No full132-style rendering, narration/subtitle alignment, audio loudness or complete production-film validation. Jina succeeded; agent-reach unavailable.'}
(r/'publication-result.json').write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
m=Path('/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory/project_'+s+'.md');m.write_text(m.read_text()+'\n\n## Verified publication receipts\n'+json.dumps(x,ensure_ascii=False,indent=2)+'\n')
for n in ['publish.log','m2.log','illustrations.log']:shutil.copy2(j/n,r/n)
print(json.dumps(x,ensure_ascii=False))
