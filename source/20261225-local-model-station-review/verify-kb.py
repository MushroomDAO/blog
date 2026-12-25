from pathlib import Path
import sqlite3,json,datetime,sys
r=Path(__file__).parent;x=json.loads((r/'publication-result.json').read_text());m='/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory/project_'+x['slug']+'.md'
c=sqlite3.connect('file:/Users/jason/.mempalace/palace/chroma.sqlite3?mode=ro',uri=True);ids=[z[0] for z in c.execute("select id from embedding_metadata where key='source_file' and string_value=?",(m,))];assert ids
texts=[]
for i in ids:
 texts += [z[0] for z in c.execute("select string_value from embedding_metadata where id=? and key='chroma:document'",(i,))]
if not texts:
 q=','.join('?'for _ in ids);texts=[z[0] for z in c.execute(f'select string_value from embedding_fulltext_search where rowid in({q})',ids)]
t='\n'.join(texts)
for v in [x['sourceCommit'],x['blogUrl'],x['archivedMediaId'],x['deployment'],x['checkedAt'],'Local Model Station curated first-party findings','40164']:
 assert v in t,v
final='--final'in sys.argv
if final:assert '"kbStatus": "verified"'in t and 'Final verified state'in t
out={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'kbStatus':'verified','matchingChunks':len(ids),'sourceAndPublicationReceiptsVerified':True,'finalStateVerified':final};(r/('kb-readback.json'if final else 'kb-initial-readback.json')).write_text(json.dumps(out,indent=2));print(json.dumps(out))
