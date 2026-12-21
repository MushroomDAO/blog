from pathlib import Path
import sqlite3,json,datetime
r=Path(__file__).parent;x=json.loads((r/'publication-result.json').read_text());s=x['slug'];memory='/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory/project_'+s+'.md'
c=sqlite3.connect('file:/Users/jason/.mempalace/palace/chroma.sqlite3?mode=ro',uri=True)
ids=[z[0] for z in c.execute("select id from embedding_metadata where key='source_file' and string_value=?",(memory,))];assert ids
texts=[]
for id in ids:
 for z in c.execute("select string_value from embedding_metadata where id=? and key='chroma:document'",(id,)):texts.append(z[0])
if not texts:
 q=','.join('?' for _ in ids);texts=[z[0] for z in c.execute(f'select string_value from embedding_fulltext_search where rowid in({q})',ids)]
t='\n'.join(texts)
for v in [x['sourceCommit'],(x.get('mediaId') or x.get('archivedMediaId')),x['blogUrl'],x['deployment'],x['checkedAt'],'curated first-party findings']:
 assert v in t, v
assert '"kbStatus": "verified"' in t and 'Final verified state' in t
out={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'kbStatus':'verified','matchingChunks':len(ids),'sourceAndFinalReceiptsVerified':True};(r/'kb-readback.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
