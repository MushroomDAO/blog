from pathlib import Path
import json,sqlite3,datetime
r=Path(__file__).parent;x=json.loads((r/'publication-result.json').read_text());p='/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory/project_'+x['slug']+'.md';c=sqlite3.connect('file:/Users/jason/.mempalace/palace/chroma.sqlite3?mode=ro',uri=True);ids=[v[0]for v in c.execute("select id from embedding_metadata where key='source_file' and string_value=?",(p,))];assert ids;q=','.join('?'for _ in ids);rows=[v[0]for v in c.execute(f"select string_value from embedding_metadata where key='chroma:document' and id in({q})",ids)]
if not rows:rows=[v[0]for v in c.execute(f'select string_value from embedding_fulltext_search where rowid in({q})',ids)]
s='\n'.join(rows)
for m in [x['mediaId'],x['blogUrl'],x['checkedAt'],x['deployment'],x['sourceSnapshotSha256'],x['validationScope']]:assert m in s,m
for marker in ['Showing 12 of 12 AI coworkers', 'Every hire starts with your business', 'No payment is taken here.']: assert marker in s, marker
out={'capturedSourceBodyVerified':True,'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sourceFile':p,'rowsRead':len(rows),'currentPublicationAndScopeVerified':True};(r/'kb-readback.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
