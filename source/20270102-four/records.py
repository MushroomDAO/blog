from pathlib import Path as P
import json,datetime,shutil
d=P(__file__).parent;t=P('/tmp/jan2four');job='7f4afd45-f6fa-4ff3-a09d-0cc268e190e2'
def read(p):return json.loads(p.read_text())
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
rows=[];remote=read(d/'remote-preflight.json');assert remote['freepublish']['errcode']==48001
m=P('/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory')/('project_four_'+job+'.md')
body='# 2027-01-02 四个项目独立文章与发布核验\n\n原图 5b07a20f-bf6b-44f0-8c33-a4bcec26949a.jpg。静态核对项目文档，没有实验模型。语音旧文复用，另三篇新发。已发布列表接口无权限 48001。\n'
for l in (d/'projects.txt').read_text().splitlines():
 r,s,*imgs=l.split();n=r.split('/')[1];o=d/n
 assert read(o/'semantic-status.json')['status']=='verified'
 x=dict(slug=s,blogUrl='https://blog.mushroom.cv/blog/'+s+'/',mediaId='',archivedMediaId='',wechatStatus='draft',wechatError='')
 if imgs:
  a=read(o/'public-verification.json')['articles'][0];q=read(o/'wechat-verification.json')
  assert a['slug']==s and a['listRank']<=3 and a['carouselRank']<=3 and a['liveHeroBytesMatchFinalAsset']
  assert q['canonicalRenderedBodyVerified'] and q['coverAsset'] and len(q['images'])==3
  x['mediaId']=q['mediaId'];assert sum(h['mediaId']==q['mediaId']for h in remote['draft']['hits'])==1
  for log in ['m2.log','index-publication.log','index-readback.log']:
   if (t/n/log).exists():shutil.copy(t/n/log,o/log)
 else:
  y=read(o/(s+'.json'));assert y['listed'] and y['errcode']==40007 and y['url']==x['blogUrl']
  x.update(wechatStatus='recorded',archivedMediaId=y['archivedMediaId'],wechatError='旧草稿查询返回 40007，远程草稿箱未命中，已发布列表接口 48001 无权限。当前状态未核验，保留旧凭证，未重建。')
  assert not any(h['mediaId']==x['archivedMediaId'] for h in remote['draft']['hits'])
 rows.append(x);save(o/'publication-result.json',x)
 article=P('src/content/blog/'+s+'.md').read_text()
 body+='\n## '+r+'\n'+article.split('description: ',1)[1].splitlines()[0]+'\n'+json.dumps(read(o/'source.json'),ensure_ascii=False)+'\n'+json.dumps(x,ensure_ascii=False)+'\n'
m.write_text(body)
save(d/'publication-result.json',dict(**rows[1],articles=rows,currentTaskId=job,checkedAt=datetime.datetime.now(datetime.timezone.utc).isoformat(),massSent=False,semanticStatus='verified'))
shutil.copy(t/'publish.log',d/'publish.log')
print(m.name)
