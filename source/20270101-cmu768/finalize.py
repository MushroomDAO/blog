from pathlib import Path
import json,sys,datetime
r=Path(__file__).parent
job=Path('/Users/jason/.heinu1-bot/jobs/d266791e-056d-44fa-8ca2-616e68fbdba1')
m=Path('/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory/project_cmu_11768_ai_agents.md')
def read(n):return json.loads((r/n).read_text())
def dump(o):return json.dumps(o,ensure_ascii=False,indent=2)+'\n'
def note(p,h,b):
 if h not in p.read_text():p.open('a').write('\n'+h+'\n\n'+b+'\n')
s=read('source-evidence.json')['existingSlug']
w=read('remote-preflight.json')
assert w['oldLookup']['code']==40007 and w['freepublish']['errcode']==48001 and not w['draft']['hits']
d=read('deployment-readback.json')
assert d['Environment']=='Production'
a=read('public-verification.json')['articles'][0]
assert a['slug']==s and a['liveHeroBytesMatchFinalAsset']
assert read('semantic-status.json')['status']=='verified'
p=Path('pipeline/m2/output')/(s+'.json')
old=json.loads(p.read_text())
err=f"旧草稿查询返回40007，远程{w['draft']['total']}份草稿中未找到，已发布列表48001无权限，当前状态未核验。保留旧凭证，未重复创建。"
old.update(currentStatusCheckedAt=w['checkedAt'],wechatError=err,currentMediaId='',wechatStatus='recorded')
p.write_text(dump(old))
out=r/'publication-result.json'
if not out.exists():
 x=dict(slug=s,blogUrl=a['url'],mediaId='',archivedMediaId=old['archivedMediaId'],wechatStatus='recorded',wechatError=err,checkedAt=datetime.datetime.now(datetime.timezone.utc).isoformat(),sourceHash=read('source-evidence.json')['files']['js'],sourceUrl='https://www.cmu-agents.com/',deployment=d['Id'][:8],banner='../../assets/images/'+s+'-banner.jpg',semanticStatus='verified',kbStatus='pending-readback',blogVerified=True,existingBlogReused=True,articleChangedThisBatch=True,newDraftCreatedThisBatch=False,massSent=False,currentTaskId=job.name,modelExperimentsPerformed=False)
 out.write_text(dump(x))
x=read(out.name)
body=f"原址更新 {a['url']} ，六张双语图串起 Harness、训练和生产安全，补充三次作业和三条岗位选读路线。首页轮播第 {a['carouselRank']}，原日期列表第 {a['listRank']}。静态核对课程资料，未运行模型。{err}未群发。"
note(m,'## CMU 11-768 curated source findings · '+job.name,body+'\n'+dump(x))
if '--final' in sys.argv:
 x.update(kbStatus='verified',kbVerifiedAt=read('kb-initial-readback.json')['checkedAt'])
 for f in [out,job/out.name]:f.write_text(dump(x))
 note(m,'## Final verified state · '+job.name,dump(x))
 note(Path('.agents/skills/forage/FEEDBACK.md'),'## 2027-01-01 CMU 11-768 · '+job.name,body+' KB 与双语索引已回读。')
