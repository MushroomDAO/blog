from pathlib import Path
import json,sqlite3,re,yaml
c=sqlite3.connect('file:/Users/jason/.heinu1-bot/sessions.db?mode=ro',uri=True);c.row_factory=sqlite3.Row
by={};recorded=[]
for row in c.execute('select id,status,result_json from workflow_jobs'):
 try:x=json.loads(row['result_json'] or '{}')
 except:continue
 if not isinstance(x,dict):continue
 if x.get('wechatStatus')=='recorded':recorded.append({'id':row['id'],'slug':x.get('slug'),'archivedMediaId':x.get('archivedMediaId','')})
 if row['status']=='failed' and x.get('blogUrl') and x.get('wechatError'):
  slug=x['slug'];d=by.setdefault(slug,{'slug':slug,'blogUrl':x['blogUrl'],'jobIds':[],'archivedIds':[],'sourceDirs':[]});d['jobIds'].append(row['id'])
slug='cohere-transcribe-2-nano-local-asr-timestamps-review'
if slug in by:by[slug]['jobIds'].append('1c81de68-c5a7-4ddc-8239-f5ecef3eab94')
for slug,d in by.items():
 p=Path('src/content/blog')/(slug+'.md');fm=yaml.safe_load(p.read_text().split('---',2)[1]);d.update(title=fm['title'],wechatTitle=fm.get('wechatTitle',fm['title']),digest=fm.get('wechatDigest',''),article=str(p),heroImage=fm['heroImage'])
 for p in Path('source').glob('*/publication-result.json'):
  try:x=json.loads(p.read_text())
  except:continue
  if not isinstance(x,dict) or x.get('slug')!=slug:continue
  d['sourceDirs'].append(str(p.parent))
  for k in ['mediaId','archivedMediaId']:
   if x.get(k):d['archivedIds'].append(x[k])
 p=Path('pipeline/m2/output')/(slug+'.json')
 if p.exists():
  x=json.loads(p.read_text());d['archivedIds'] += [x[k] for k in ['mediaId','archivedMediaId'] if x.get(k)]
 p=Path('/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory')/('project_'+slug+'.md')
 if p.exists():d['archivedIds']+=re.findall(r'prCUE[A-Za-z0-9_-]{40,}',p.read_text())
 d['archivedIds']=sorted(set(d['archivedIds']))
r=Path(__file__).parent;(r/'plan.json').write_text(json.dumps(list(by.values()),ensure_ascii=False,indent=2));(r/'recorded-preserved.json').write_text(json.dumps(recorded,ensure_ascii=False,indent=2));print('unique',len(by),'recorded not recreated',len(recorded));print([(s,len(d['archivedIds'])) for s,d in by.items()])
