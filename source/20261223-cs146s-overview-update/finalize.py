from pathlib import Path
import json,datetime
r=Path(__file__).parent
sem=json.loads((r/'semantic-status.json').read_text());assert sem['status']=='verified'
pub=json.loads((r/'public-verification.json').read_text());assert pub['articles'][0]['title']=='斯坦福CS146S整体导读：围绕Agent组织软件开发'
src=json.loads((r/'source-hashes.json').read_text());remote=json.loads((r/'remote-preflight.json').read_text())
now=datetime.datetime.now(datetime.timezone.utc).isoformat();slug='stanford-cs146s-modern-software-developer-ai-coding-agent-mcp-course'
x={'slug':slug,'blogUrl':'https://blog.mushroom.cv/blog/'+slug+'/','mediaId':'','archivedMediaId':'prCUE631thH1cmNLi42prN1rszDWcO6YSW9oXCGda0Yl6M-6G2P-7c5B10lAA3H-','wechatStatus':'recorded','wechatError':'旧草稿查询40007，当前14条草稿中未找到；已发布接口48001无权限，当前状态未核验。保留历史创建凭证，未重复创建；本次博客更新未同步至公众号。','banner':'../../assets/images/'+slug+'-banner.jpg','checkedAt':now,'wechatCheckedAt':remote['checkedAt'],'semanticStatus':'verified','semanticVerifiedAt':sem['checkedAt'],'semanticRepairPerformed':True,'kbStatus':'pending-readback','sourceUrl':src['officialCourse'],'sourceHash':src['syllabusSha256'],'deployment':'95f85da5','articleCommit':'d4c22fec','currentSourceTaskId':'773c68e2-8aa0-46e2-abbc-5627b7d85f2e','existingBlogReused':True,'existingArticleUpdated':True,'existingKBReused':True,'noBlogDeploymentThisRetry':False,'newDraftCreatedThisBatch':False,'validationScope':'Official Fall2026 syllabus/Stanford identity/assignment README checked;20 dated slots include1holiday,15gated markers,onepublicTXTavailability. No gated access/full-resource audit/assignment execution/learning test. Substantive bilingual overview updated in place;original pubDate,matching cover/3figures/M2history preserved. Old WeChat status unknown and not synchronized.'}
(r/'publication-result.json').write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
m=Path('/Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory/project_stanford_cs146s.md')
with m.open('a')as f:f.write('\n\n## 2026-12-23 Updated official course overview — publication readback\n'+json.dumps(x,ensure_ascii=False,indent=2)+'\n')
print('Wrote current verified Blog/semantic receipt; KB readback pending.')
