from pathlib import Path
import sqlite3,json,datetime
r=Path(__file__).parent;x=json.loads((r/'publication-result.json').read_text());p='/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory/project_'+x['slug']+'.md';c=sqlite3.connect('file:/Users/jason/.mempalace/palace/chroma.sqlite3?mode=ro',uri=True)
ids=[v[0] for v in c.execute("select id from embedding_metadata where key='source_file' and string_value=?",(p,))];assert ids
q=','.join('?'for _ in ids);text=[v[0]for v in c.execute(f"select string_value from embedding_metadata where key='chroma:document' and id in ({q})",ids)]
if not text:text=[v[0]for v in c.execute(f'select string_value from embedding_fulltext_search where rowid in ({q})',ids)]
s='\n'.join(text)
for marker in [x['blogUrl'],x['mediaId'],x['checkedAt'],x['sourceCommit'],x['deployment'],'No closed-model evaluation or forecast validation']:assert marker in s,marker
out={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sourceFile':p,'rowsRead':len(text),'currentMediaIdVerified':x['mediaId'],'currentUpdateMarkerFound':True,'sourceRevisionAndDeployFound':True,'validationScopeFound':True};(r/'kb-readback.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
