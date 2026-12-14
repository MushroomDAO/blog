from pathlib import Path
import sqlite3,json,datetime,hashlib
r=Path(__file__).parent;x=json.loads((r/'publication-result.json').read_text());p='/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory/project_haru-4b-full-duplex-voice-engineering.md';c=sqlite3.connect('file:/Users/jason/.mempalace/palace/chroma.sqlite3?mode=ro',uri=True);ids=[v[0]for v in c.execute("select id from embedding_metadata where key='source_file' and string_value=?",(p,))];assert ids;q=','.join('?'for _ in ids);rows=[v[0]for v in c.execute(f"select string_value from embedding_metadata where key='chroma:document' and id in({q})",ids)]
if not rows:rows=[v[0]for v in c.execute(f'select string_value from embedding_fulltext_search where rowid in({q})',ids)]
t='\n'.join(rows)
for needle in [x['archivedMediaId'],x['blogUrl'],x['checkedAt'],x['currentSourceCommit'],x['validationScope'],'40007','48001']:assert needle in t,needle
old=json.loads((r/'public-verification.json').read_text());s=x['slug'];assert hashlib.sha256(Path('src/content/blog',s+'.md').read_bytes()).hexdigest()==old['articleSha256'];assert hashlib.sha256(Path('src/assets/images',s+'-banner.jpg').read_bytes()).hexdigest()==old['bannerSha256']
a={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sourceFile':p,'rowsRead':len(rows),'currentSourceAndRecordedPublicationVerified':True,'historicalArticleAndBannerUnchanged':True};(r/'kb-readback.json').write_text(json.dumps(a,indent=2));print(a)
