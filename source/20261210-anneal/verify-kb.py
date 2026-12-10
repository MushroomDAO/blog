from pathlib import Path
import sqlite3,json,datetime
r=Path(__file__).parent;res=json.loads((r/'publication-result.json').read_text());p='/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory/project_'+res['slug']+'.md'
c=sqlite3.connect('file:/Users/jason/.mempalace/palace/chroma.sqlite3?mode=ro',uri=True)
ids=[x[0] for x in c.execute("select id from embedding_metadata where key='source_file' and string_value=?",(p,))];assert ids
text=[x[0] for x in c.execute('select string_value from embedding_metadata where key=? and id in ('+','.join('?' for _ in ids)+')',['chroma:document',*ids])]
if not text:text=[x[0] for x in c.execute('select string_value from embedding_fulltext_search where rowid in ('+','.join('?' for _ in ids)+')',ids)]
s='\n'.join(text)
for marker in [res['blogUrl'],res['mediaId'],res['checkedAt'],'7acf5be056d4de20515abd4a33f3eaa4a890d057','e90f1358','No fullproof']:assert marker in s,marker
x={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sourceFile':p,'rowsRead':len(text),'urlVerified':True,'currentMediaIdVerified':res['mediaId'],'revisionVerified':True,'currentUpdateMarkerFound':True}
(r/'kb-readback.json').write_text(json.dumps(x,indent=2));print(json.dumps(x))
