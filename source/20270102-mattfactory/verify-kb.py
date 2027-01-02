from pathlib import Path
import sqlite3,json,datetime,sys
r=Path(__file__).parent;x=json.loads((r/'publication-result.json').read_text());base='/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory/'
c=sqlite3.connect('file:/Users/jason/.mempalace/palace/chroma.sqlite3?mode=ro',uri=True)
def read(name):
 ids=[z[0] for z in c.execute("select id from embedding_metadata where key='source_file' and string_value=?",(base+name,))];assert ids,name
 texts=[]
 for i in ids:texts += [z[0] for z in c.execute("select string_value from embedding_metadata where id=? and key='chroma:document'",(i,))]
 if not texts:
  q=','.join('?'for _ in ids);texts=[z[0] for z in c.execute(f'select string_value from embedding_fulltext_search where rowid in({q})',ids)]
 return '\n'.join(texts),len(ids)
t,n=read('project_'+x['slug']+'.md')
for v in [x['sourceCommit'],x['blogUrl'],x['mediaId'],x['deployment'],x['checkedAt'],'Matt Pocock Software Factory curated source findings']:
 assert v in t,v
f,k=read('feedback_no_self_initiated_model_experiments.md');assert '禁止自己实验模型'in f
final='--final'in sys.argv
if final:assert '"kbStatus": "verified"'in t and 'Final verified state'in t
out={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'kbStatus':'verified','matchingChunks':n,'permanentUserBanStoredChunks':k,'sourceAndPublicationReceiptsVerified':True,'finalStateVerified':final};(r/('kb-readback.json'if final else 'kb-initial-readback.json')).write_text(json.dumps(out,indent=2));print(json.dumps(out))
