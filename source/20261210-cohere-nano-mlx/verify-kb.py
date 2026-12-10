from pathlib import Path
import sqlite3,json,datetime
r=Path(__file__).parent
p='/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory/project_cohere-transcribe-2-nano-local-asr-timestamps-review.md'
c=sqlite3.connect('file:/Users/jason/.mempalace/palace/chroma.sqlite3?mode=ro',uri=True)
ids=[x[0] for x in c.execute("select id from embedding_metadata where key='source_file' and string_value=?",(p,))]
assert ids
texts=[x[0] for x in c.execute('select string_value from embedding_metadata where key=? and id in ('+','.join('?' for _ in ids)+')',['chroma:document',*ids])]
if not texts:
 texts=[x[0] for x in c.execute('select string_value from embedding_fulltext_search where rowid in ('+','.join('?' for _ in ids)+')',ids)]
s='\n'.join(texts)
for x in ['a672c2ff33b580749bd81473b4526a1a0b021e9f','8ccbdd35','40164','223.206.210.108','0.03%','cohere-transcribe-2-nano-local-asr-timestamps-review/',json.loads((r/'publication-result.json').read_text())['checkedAt']]:assert x in s,x
x={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'rowsRead':len(texts),'sourceFile':p,'modelRevisionFound':True,'deploymentFound':'8ccbdd35','wechatFailureFound':True,'canonicalUrlFound':True,'currentUpdateMarkerFound':True}
(r/'kb-readback.json').write_text(json.dumps(x,indent=2));print(json.dumps(x))
