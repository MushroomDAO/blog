from pathlib import Path
import json,re,datetime,shutil
p=Path(__file__).parent;s='magenta-music-ai-archived-repo-midi-workflow-guide';j=Path('/Users/jason/.heinu1-bot/jobs/628701eb-e0fc-490f-b546-f46b2964f10c')
w=json.loads((p/'wechat-verification.json').read_text());a=json.loads((p/'public-verification.json').read_text());assert a['articles'][0]['slug']==s and w['status']=='draft'
sem=json.loads((p/'semantic-status.json').read_text())
x={'slug':s,'blogUrl':'https://blog.mushroom.cv/blog/'+s+'/','mediaId':w['mediaId'],'archivedMediaId':'','wechatStatus':'draft','wechatError':'','kbStatus':'pending-readback','semanticStatus':sem['status'],'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'wechatVerifiedAt':w['checkedAt'],'banner':'../../assets/images/'+s+'-banner.jpg','sourceCommit':'c15687ebd1c1cc12658cd468c737d3c24c02b918','deployment':re.search(r'https://([a-f0-9]+)\.blog-mushroom\.pages\.dev',(j/'publish.log').read_text())[1],'automaticWechatRetryPaused':False,'localValidation':'Three Magenta.js1.23.1 basic_rnn CPU continuation cases passed:8/8/11 notes. node/core import failed; node/music_rnn passed. No legacy Python install, audio render, MIDI export, quality or speed benchmark.'}
if sem['status']=='verified':x['semanticVerifiedAt']=sem['checkedAt']
(p/'publication-result.json').write_text(json.dumps(x,ensure_ascii=False,indent=2))
note=Path('/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory/project_'+s+'.md')
note.write_text('# Magenta music tooling: archived Python repo and tested JS path\n\nSource https://github.com/tensorflow/magenta redirects https://github.com/magenta/magenta . Apache-2.0 code; archived2026-01-06. Source pin '+x['sourceCommit']+' . Distinguish MIDI from audio rendering, GrooVAE velocity/microtiming from full-song style transfer, image style transfer from audio. Legacy Python dependencies not installed/tested. Three JS CPU continuation cases8/8/11notes passed; node/core import failed; node/music_rnn passed. No speed/audio/quality benchmark. Stochastic outputs and checkpoint hash snapshot saved.\n\n'+json.dumps(x,ensure_ascii=False,indent=2)+'\n')
for n in ['publish.log','m2.log','illustrations.log']:shutil.copy(j/n,p/n)
print(json.dumps(x,ensure_ascii=False))
