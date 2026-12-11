from pathlib import Path
import sqlite3,json,datetime,hashlib
p=Path(__file__).parent;x=json.loads((p/'publication-result.json').read_text());f='/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory/project_'+x['slug']+'.md'
c=sqlite3.connect('file:/Users/jason/.mempalace/palace/chroma.sqlite3?mode=ro',uri=True)
ids=[z[0]for z in c.execute("select id from embedding_metadata where key='source_file'and string_value=?",(f,))];assert ids;q=','.join('?'for _ in ids)
t=[z[0]for z in c.execute(f"select string_value from embedding_metadata where key='chroma:document'and id in({q})",ids)]
if not t:t=[z[0]for z in c.execute(f'select string_value from embedding_fulltext_search where rowid in({q})',ids)]
s='\n'.join(t)
for v in [x['checkedAt'],x['blogUrl'],x['archivedMediaId'],'"wechatStatus": "recorded"','draft/get40007','freepublish48001','no new draft','Historical0.4.2 faceted-only article does not establish current0.4.6 limits']:assert v in s,v
live=json.loads((p/'public-verification.json').read_text());a=Path('src/content/blog')/(x['slug']+'.md');assert hashlib.sha256(a.read_bytes()).hexdigest()==live['originalArticleSha256']
r={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'rowsRead':len(t),'sourceFile':f,'latestRecordedStateVerified':True,'archivedMediaId':x['archivedMediaId'],'historicalVersionBoundaryVerified':True,'articleUnchanged':True};(p/'kb-readback.json').write_text(json.dumps(r,indent=2));print(json.dumps(r))
