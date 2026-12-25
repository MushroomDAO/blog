from pathlib import Path
import sqlite3,json,datetime,sys
r=Path(__file__).parent;rows=json.loads((r/'receipt-index.json').read_text());c=sqlite3.connect('file:/Users/jason/.mempalace/palace/chroma.sqlite3?mode=ro',uri=True);final='--final'in sys.argv;out=[]
for a in rows:
 x=json.loads((r/a['slug']/'publication-result.json').read_text());ids=[z[0]for z in c.execute("select id from embedding_metadata where key='source_file' and string_value=?",(a['memoryFile'],))];assert ids;q=','.join('?'for _ in ids);t='\n'.join(z[0]for z in c.execute(f'select string_value from embedding_fulltext_search where rowid in({q})',ids))
 for v in [x['checkedAt'],x['mediaId']or x['archivedMediaId'],x['wechatRecoveryBatch']]:assert v in t,(a['slug'],v)
 if final:
  for v in [x['kbVerifiedAt'],'Final WeChat recovery state']:assert v in t,(a['slug'],v)
 out.append({'slug':a['slug'],'wechatStatus':x['wechatStatus'],'chunks':len(ids),'verified':True})
z={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'finalState':final,'recordsVerified':len(out),'articles':out};(r/('kb-readback.json'if final else 'kb-initial-readback.json')).write_text(json.dumps(z,indent=2));print('KB records verified:',len(out),'final:',final)
