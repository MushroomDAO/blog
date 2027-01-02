from pathlib import Path
from mempalace.miner import mine
import sqlite3,json,datetime
d=Path(__file__).parent
r=Path('/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory')
m=r/'project_four_7f4afd45-f6fa-4ff3-a09d-0cc268e190e2.md'
mine(str(r),'/Users/jason/.mempalace/palace',wing_override='mycelium-blog',agent='codex',files=[m])
c=sqlite3.connect('file:/Users/jason/.mempalace/palace/chroma.sqlite3?mode=ro',uri=True)
ids=[z[0] for z in c.execute("select id from embedding_metadata where key='source_file' and string_value=?",(str(m),))];assert ids
q=','.join('?'for _ in ids)
txt='\n'.join(z[0] for z in c.execute(f"select string_value from embedding_metadata where key='chroma:document' and id in({q})",ids))
if not txt:txt='\n'.join(z[0]for z in c.execute(f'select string_value from embedding_fulltext_search where rowid in({q})',ids))
p=d/'publication-result.json';x=json.loads(p.read_text())
for a in x['articles']:assert a['blogUrl'] in txt and (a['mediaId'] or a['archivedMediaId']) in txt
x.update(kbStatus='verified',kbChunks=len(ids),kbVerifiedAt=datetime.datetime.now(datetime.timezone.utc).isoformat())
for target in [p,Path('/Users/jason/.heinu1-bot/jobs')/x['currentTaskId']/p.name]:target.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
f=Path('.agents/skills/forage/FEEDBACK.md')
if x['currentTaskId'] not in f.read_text():
 with f.open('a') as out:
  out.write('\n## 2027-01-02 — 四仓库独立选题 '+x['currentTaskId']+'\n已验证正文、封面、索引和 KB。复用语音旧文，另外三篇远程草稿逐一验证，未群发。\n')
  for a in x['articles']:out.write('- '+a['blogUrl']+' '+a['wechatStatus']+' '+(a['mediaId']or a['archivedMediaId'])+' '+a['wechatError']+'\n')
print('verified',len(ids))
