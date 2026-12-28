---
title: "营销工程师：原文找到了，先把工作做成系统"
titleEn: "Marketing Engineer: Sources, Skills and Practical Systems"
description: "营销工程师把营销判断转成可交付、可维护的业务系统。本文找到Greg Isenberg原帖、Asa中文译文与appsail课程仓库，区分技能需求、美国招聘薪资和任职人数增速，说明译文覆盖与课程补写边界，再用一个原创的团队激活报表示例，给出从证据、数据定义到交接作品集的学习路线。"
descriptionEn: "Find Greg Isenberg's marketing engineer guide, Asa's translation and course, separate the hiring statistics, and plan a practical, evidence-led portfolio project."
wechatTitle: "营销工程师：把营销判断做成交付系统"
wechatDigest: "找到原帖、中文译文和课程仓库，分清招聘数字，再从一个可交接的小系统开始学习。"
pubDate: "2026-12-28"
updatedDate: "2026-12-28"
category: "Tech-News"
tags: ["营销工程师", "AI营销", "coding agent", "工作流", "Marketing Engineer"]
heroImage: "../../assets/images/growth-lab-tsingyuai-claude-code-codex-end-to-end-growth-agent-banner.jpg"
lastPublishedAt: "2026-12-28T13:16:07Z"
---

> **一句话结论**：营销工程师的价值，是把客户判断转成别人也能使用、维护和衡量的系统。Greg 的原帖、Asa 的中文译文与课程仓库都已找到；学习时先分清资料版本和数据口径，再做一个小而可交接的业务闭环。

这类工作同时要求业务判断与实现能力：选择值得解决的营销问题，定义输入和结果，再把重复劳动变成可靠流程。写更多提示词、接更多工具，都不能单独证明系统已经有用。

本文于 2026-12-28 搜索 X/Twitter、GitHub 和相关网页，核对原帖身份、原始前两页、公开中文译文及课程仓库。全程为静态资料研究，未安装技能、启动课程或运行模型，也未接入客户账号、发送营销消息或投放广告。

## 原文、中文译文和 GitHub 仓库分别在哪里？

Greg Isenberg 于 12 月 23 日发布的图文帖，标题为 How to Become a Marketing Engineer，封面标为 2027 版免费教材。X 直连抓取受限，我们通过公开镜像定位原帖，并读取其指向的原始封面与第二页，确认作者、标题和数字说明。

英文原帖：https://x.com/gregisenberg/status/2135741839420596348
原帖公开镜像：https://www.teapaw.org/gregisenberg/status/2135741839420596348

Asa（@app_sail）于 12 月 25 日发布中文长文，注明使用 AI 翻译。该公开版本的正文到第 11 章结束，末尾解释原帖仅展示第 1–12 页，后两章不在其中；封面目录则列出 13 章、14 页。这里不能把页数和章节数混为一谈。

中文原帖：https://x.com/app_sail/status/2136266227991675272
可读取的中文长文：https://teapawt.net/app_sail/article/2136266227991675272

对应的 GitHub 项目是 appsail/marketing-skills。它是中文 Agent Skill 课程，README 明确说内容是改编转述，第 12、13 步由改编者补写，不是原书正文。它也不是 Greg 的官方 GitHub 仓库。

课程仓库：https://github.com/appsail/marketing-skills
本次核对版本：8040542d030cc03d91db744a99d6d4d55b045b94

这三份资料各有用途：原帖用于确认原作者的表达，译文帮助中文阅读，课程把学习组织成进度和交付物。本文提供独立解读，不补写缺失原文，也不把课程新增内容归给 Greg。

![原作者图文、中文译文与课程改编是三个需要分别标注来源的材料](../../assets/images/marketing-engineer-sources-skills-practical-guide-fig-01.jpg)

## 那几组招聘数字，分别回答什么问题？

关键是分清分母。我们找到的统计说明来自 CXL 的研究文章；原始招聘和任职数据本次没有重建。

| 数字 | 对应范围 |
| --- | --- |
| 85%、78% | CXL 跟踪的 709 条相关广告中，分别提及 Agent/工作流与营销技能的比例 |
| 16 万美元 | 177 条披露美国薪资的岗位广告所报告的中位数 |
| 77% | 相关资料转引的岗位任职人数增幅：截至 2026 年 8 月的一年，98 人增至 173 人 |

来源：https://cxl.com/blog/what-is-a-marketing-engineer/

因此，77% 不能写成薪资涨幅，也不是前面那批广告的同比增长。任职人数的底层来源由 CXL 和教材经《华尔街日报》转引 Live Data Technologies，我们未独立取得其原始数据。

“2027 年最稀缺”则是进一步的预测，不是这几组数字已经证明的排名。招聘广告、任职记录和实际录用结果，应分别看；读者也不该把一个地区的报价样本换算成自己的收入承诺。

![广告技能标签、公开薪资和任职人数分别对应不同样本与时间窗口](../../assets/images/marketing-engineer-sources-skills-practical-guide-fig-02.jpg)

## 学这个岗位，先选择什么样的练习？

Mycelium Protocol 建议从你能解释、能拿到授权数据、也能判断结果好坏的一段工作开始。第一件作品最好足够小，让另一个人有机会完整检查，而不是一次接通所有渠道。

下面是一份原创练习提案，不是原书案例，也不是我们已执行的项目：为一个小型协作软件，制作“哪些新团队尚未完成首次多人协作”的内部报告。它服务于一个具体决策——团队该先改善哪一步引导。

先不发送邮件、不改广告预算，只形成可复核的报告。这样，业务问题、数据解释和技术实现可以逐项讨论，作品也不必依赖自动对外行动来显示价值。

### 第一份交付物：把问题写成数据约定

记录“团队”“新注册”“首次多人协作”分别是什么意思，观察窗口、时区和事件来源是什么。缺少事件，是尚未发生，还是采集失败？这些定义不同，同一份数据会得出不同结论。

练习中可以设计匿名的团队标识、注册时间、首次协作时间和来源记录引用。字段只是提案，不代表这些数据已经存在；实际使用前应由业务负责人确认来源和访问范围。

### 第二份交付物：让结论能追溯到输入

先用清楚的查询或规则计算，再考虑摘要怎样表达。报告应能解释每个统计口径，并把缺数、重复事件和无法判断的记录单独列出。语言模型生成的解释不能代替计算结果。

如果最后只能得到一个很像报告的段落，却找不到它依据的记录，就还没有完成这个练习。对系统的要求应包括失败时怎样显示，而不只是成功时长什么样。

### 第三份交付物：交给另一个人使用

交付的不只是代码，还包括输入说明、操作说明、版本、运行记录和负责人。让接手者知道什么时候数据过期，怎样重做一次任务，重复运行会不会重复计数，以及什么时候应停止并找人确认。

对外发布、客户联系和付费操作，可以继续留在人手中。作品首先要证明它能提供可检查的决策依据；动作越多，不代表工程完成度越高。

![原创练习从输入证据、可复核产出走到带版本和责任人的交接包](../../assets/images/marketing-engineer-sources-skills-practical-guide-fig-03.jpg)

## 中文课程能怎样帮助组织学习？

仓库 README 的设计很实用：围绕一个真实产品，一次推进一步；写清交付物，允许跳过但保留原因。进度模板从第 0 步准备开始，列到第 13 步，所以“13 步课程”的名称不等于进度表只有 13 行。

它将过程放在用户项目的 .agents/marketing/ 目录。这个目录可能积累产品资料与客户证据，公开项目需要注意排除私有内容。仓库采用 MIT 许可；这一许可并不自动改变原教材的版权。

README 还要求不编造数字或客户原话，不替用户发布、回复或花钱。我们核对的是这些文档约定，没有运行课程去验证 Agent 是否始终遵守，也没有把其中的模型练习或评测作为本轮任务执行。

对读者而言，可以先看 README 和进度模板，把自己已有的工作成果映射进去。课程顺序能帮助组织学习，但是否具备岗位能力，仍要看能否解释自己的业务判断与交付结果。

## 作品集怎样体现“工程”这一半？

一份有说服力的作品说明，应让读者看见问题、输入、实现、失败方式和结果之间的联系。界面截图只是其中一小部分；运行说明、数据定义和待解决问题，往往更能说明你是否真正拥有这个系统。

记录实际的人工基线、修改次数和交接情况；没有测量，就不写节省比例。一次改动前后同时发生了其他变化，也要保留这些背景，不能把业务波动全部归给新工具。

营销判断这一半同样需要解释：为什么选择这个问题，结果会改变谁的决定，什么情况说明应该停止继续投入。能回答这些问题，比把简历改成一个新头衔更接近可交付的能力。

本文封面复用既有的增长系统主题视觉素材，正文图为原创关系示意；它们不是课程运行或客户项目的实测截图。

## 常见问题

### 中文课程是不是 Greg 原教材的完整翻译？

不是同一份材料。公开中文译文注明覆盖缺口；仓库则明确将后两步列为改编者补写内容。阅读和引用时，应分别标注原作者、译者与课程改编来源。

### 可以把统计里的增速理解为工资涨幅吗？

不可以。技能广告、披露薪资的广告和任职人数是不同样本。对应资料中的增速针对任职人数，不代表工资增长，也不能作为个人薪资承诺。

### 本文是否安装并验证了这门 Agent 课程？

没有。本文只做公开资料和仓库文档的静态核对，未启动技能、运行模型、接入客户账号或执行营销行动。练习提案也没有被描述为已完成的系统。

## 来源与继续阅读

Greg 原帖：https://x.com/gregisenberg/status/2135741839420596348
Asa 中文长文镜像：https://teapawt.net/app_sail/article/2136266227991675272
课程固定版本：https://github.com/appsail/marketing-skills/tree/8040542d030cc03d91db744a99d6d4d55b045b94
进度模板：https://github.com/appsail/marketing-skills/blob/8040542d030cc03d91db744a99d6d4d55b045b94/skills/marketing-engineer/references/progress-template.md
统计说明：https://cxl.com/blog/what-is-a-marketing-engineer/
岗位命名讨论：https://www.wsj.com/cmo-today/marketers-are-rebranding-as-engineers-to-survive-the-ai-era-2938574b
相关工程实践：https://blog.mushroom.cv/blog/growth-lab-tsingyuai-claude-code-codex-end-to-end-growth-agent/

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。所引原教材与译文的版权归各自权利人。

<!--EN-->

> **TL;DR**: Marketing engineering turns business judgment into systems other people can use, maintain and assess. We located Greg's original post, Asa's Chinese translation and the course repository. Treat their provenance and statistical populations separately, then build one small, inspectable business workflow.

The combined skill is choosing a useful problem, defining inputs and outcomes, and turning repeated work into a reliable process. A larger prompt collection or tool stack does not by itself establish useful delivery.

This research, dated December 28, 2026, covers public X/Twitter material, GitHub and related sources. We did not install the skill, start a course session, run models, connect customer accounts, send marketing messages or buy advertising.

## Where are the original, translation and repository?

Greg Isenberg's December 23 image post presents How to Become a Marketing Engineer as a free 2027 edition. Direct X retrieval was unavailable; the repository backlink, public mirror and two original image pages established its identity and relevant captions.

Original: https://x.com/gregisenberg/status/2135741839420596348
Public mirror: https://www.teapaw.org/gregisenberg/status/2135741839420596348

Asa's December 25 Chinese article identifies its AI-assisted translation and ends at chapter 11. Its closing note explains the available-page gap. A contents page listing 13 chapters is not evidence that all chapters were published.

Chinese original: https://x.com/app_sail/status/2136266227991675272
Readable translation: https://teapawt.net/app_sail/article/2136266227991675272

The related appsail/marketing-skills repository is a Chinese Agent Skill course, not Greg's official GitHub project. Its README explicitly identifies steps 12 and 13 as the adapter's additions. The repository and translation therefore serve different purposes.

Course: https://github.com/appsail/marketing-skills
Reviewed commit: 8040542d030cc03d91db744a99d6d4d55b045b94

This article is independent analysis, not a complete translation or a reconstruction of missing original chapters.

![The original post, Chinese translation and course adaptation have separate provenance](../../assets/images/marketing-engineer-sources-skills-practical-guide-fig-01.jpg)

## What do the hiring numbers describe?

| Reported figure | Population |
| --- | --- |
| 85%, 78% | Agent/workflow and marketing-skill mentions in709 tracked ads |
| USD 160,000 | Reported median in177 ads disclosing US pay |
| 77% | New title holders,98 to 173, in the year to August 2026 |

Source: https://cxl.com/blog/what-is-a-marketing-engineer/

The last measure is relayed through Live Data Technologies and WSJ by the cited material. We did not rebuild the underlying datasets. It is not salary growth or year-over-year growth of the ad sample.

Different populations cannot establish a global 2027 scarcity ranking or promise a reader's income. Advertised ranges and actual hiring outcomes also require different evidence.

![Ad requirements, posted pay and new title holders answer different questions](../../assets/images/marketing-engineer-sources-skills-practical-guide-fig-02.jpg)

## What should a first learning project demonstrate?

Mycelium Protocol proposes starting with work you understand, authorized input you can access, and an output another person can check. A narrow project exposes the business and engineering decisions more clearly than connecting every channel at once.

Our original example is an internal report for a small collaboration product: identify new teams that have not completed their first multi-person collaboration. The decision it supports is which onboarding obstacle deserves attention. This is a proposal, not a source-book case or a project we implemented.

Keep the first output informational. No automatic messages or budget changes are needed to demonstrate a useful, reviewable decision aid.

### Define the data contract

Specify team identity, signup, first collaboration, observation window, timezone and event sources. Distinguish an action not happening from an event not being collected. Otherwise identical records can support incompatible conclusions.

Possible fields include an anonymized team identifier, signup time, first-collaboration time and a reference to the source record. These are proposed fields, not claims about available customer data. A responsible owner should confirm actual definitions and access.

### Make conclusions traceable

Use explicit queries or rules for calculations before deciding how a narrative summary should explain them. Show definitions, missing values, duplicate events and unresolved records. Generated language does not substitute for arithmetic.

A polished paragraph without traceable inputs is an unfinished deliverable. Specify how failure appears rather than designing only the successful screen.

### Deliver a handover package

Include input documentation, operating instructions, revisions, run records and ownership. A colleague should know when data becomes stale, how work is repeated, whether repetition duplicates counts, and when to stop for clarification.

External publication, customer contact and spending can remain human-controlled. More actions do not inherently demonstrate better engineering; inspectable decision support is a useful first outcome.

![An original practice design connects approved inputs, reviewable work and a handover package](../../assets/images/marketing-engineer-sources-skills-practical-guide-fig-03.jpg)

## How can the Chinese course organize learning?

The MIT repository's README structures learning around one real product, one step at a time, with deliverables and recorded reasons for skipping. Its progress template includes preparation step 0 and continues through 13, so the row count differs from the course's name.

Progress and product material belong in the user's project under .agents/marketing/. Such files can contain private evidence and should be excluded from a public repository as appropriate. The course's MIT licence does not automatically relicense the original textbook.

The README also requires truthful numbers and quotations and reserves publishing, replies and spending for the user. These are documented rules, not behavior we validated in a running agent. No source-course model exercise or evaluation was executed here.

Readers can inspect the README and progress template before mapping existing work to the course. An organized syllabus helps, but competence still depends on explaining business decisions and delivered results.

## What belongs in a portfolio?

A useful project account connects the problem, evidence, implementation, failure modes and outcome. Screenshots are only one part. Data definitions, operating notes and unresolved questions often reveal whether someone actually owns the system.

Record real manual baselines, revisions and handover experience. Do not claim savings that were not measured, or attribute every business fluctuation to a tool when other changes happened at the same time.

Business judgment also needs explanation: why this problem, whose decision changes, and what evidence would stop further investment. Those answers communicate more capability than a new title alone.

The cover reuses existing growth-systems artwork. Body diagrams are original explanatory illustrations, not course-execution or customer-project screenshots.

## FAQ

### Is the course a complete translation of Greg's textbook?

They are separate materials. The public translation identifies a coverage gap, and the repository identifies its final two steps as additions. Attribute the original, translator and adapter separately.

### Does the reported growth measure rising wages?

No. Skill-tagged ads, pay-disclosing ads and employment counts are different populations. The cited growth concerns people taking the title, not wage growth or a personal salary guarantee.

### Was the Agent Skill installed and tested?

No. This was static public-document research. No skill session, model experiment, customer-account access or marketing action was run. The practice example is a proposed design, not a completed system.

## Sources and further reading

Greg's post: https://x.com/gregisenberg/status/2135741839420596348
Asa's translation mirror: https://teapawt.net/app_sail/article/2136266227991675272
Pinned course: https://github.com/appsail/marketing-skills/tree/8040542d030cc03d91db744a99d6d4d55b045b94
Progress template: https://github.com/appsail/marketing-skills/blob/8040542d030cc03d91db744a99d6d4d55b045b94/skills/marketing-engineer/references/progress-template.md
Statistical explanation: https://cxl.com/blog/what-is-a-marketing-engineer/
Discussion of the title: https://www.wsj.com/cmo-today/marketers-are-rebranding-as-engineers-to-survive-the-ai-era-2938574b
Related engineering example: https://blog.mushroom.cv/blog/growth-lab-tsingyuai-claude-code-codex-end-to-end-growth-agent/

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted. Referenced textbook and translation rights remain with their respective holders.
