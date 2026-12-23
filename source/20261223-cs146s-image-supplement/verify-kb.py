from pathlib import Path
import sqlite3,json,datetime
r=Path(__file__).parent;x=json.loads((r/'publication-result.json').read_text());m='/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory/project_stanford_cs146s.md';c=sqlite3.connect('file:/Users/jason/.mempalace/palace/chroma.sqlite3?mode=ro',uri=True);ids=[z[0]for z in c.execute("select id from embedding_metadata where key='source_file' and string_value=?",(m,))];assert ids;t=[]
for i in ids:t += [z[0]for z in c.execute("select string_value from embedding_metadata where id=? and key='chroma:document'",(i,))]
if not t:t=[z[0]for z in c.execute('select string_value from embedding_fulltext_search where rowid in ('+','.join('?'for i in ids)+')',ids)]
s='\n'.join(t);im=json.loads((r/'image-findings.json').read_text())
for v in [im['imageSha256'],'CS329Z',x['checkedAt'],x['archivedMediaId']]:assert v in s,v
if x['kbStatus']=='verified':assert 'Supplemental image final verified state' in s
(r/'kb-readback.json').write_text(json.dumps({'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'matchingChunks':len(ids),'kbStatus':x['kbStatus'],'imageIdentityAndReceiptReadback':True},indent=2));print('KB image and receipt verified')
