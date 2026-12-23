from pathlib import Path
import sqlite3,json,datetime
r=Path(__file__).parent;x=json.loads((r/'publication-result.json').read_text());m='/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory/project_agent-sprite-stacking-four-view-voxel-guide.md';c=sqlite3.connect('file:/Users/jason/.mempalace/palace/chroma.sqlite3?mode=ro',uri=True);ids=[z[0]for z in c.execute("select id from embedding_metadata where key='source_file' and string_value=?",(m,))];assert ids;t=[]
for i in ids:t += [z[0]for z in c.execute("select string_value from embedding_metadata where id=? and key='chroma:document'",(i,))]
if not t:t=[z[0]for z in c.execute('select string_value from embedding_fulltext_search where rowid in ('+','.join('?'for i in ids)+')',ids)]
s='\n'.join(t)
for v in [x['sourceHash'],x['archivedMediaId'],x['blogUrl'],x['checkedAt'],'curated first-party findings']:assert v in s,v
if x['kbStatus']=='verified':assert '2026-12-23 Final verified state' in s and '"kbStatus": "verified"' in s
out={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'matchingChunks':len(ids),'sourceAndFinalReceiptsReadback':True,'kbStatus':x['kbStatus']};(r/'kb-readback.json').write_text(json.dumps(out,indent=2));print(out)
