---
title: "Perplexity Teammates：能力范围、自动化边界与27倍运行量"
titleEn: "Perplexity Teammates: Capabilities and Automation Limits"
description: "Perplexity披露Teammates上线三周自动化运行量达到首日的27倍，但运行次数不等于有效交付。本文核对CEO原帖、帮助文档和更新日志，纠正仅Max网页可用的旧信息，解释持续职责、多Agent协作、额度计费与企业权限，并给出以交付验收、人工返工和成本为核心的试用方法，区分官方能力说明、独立分析与未实测范围。"
descriptionEn: "Perplexity says Teammates automation runs grew 27x. Check current access, credit costs and owner controls, then evaluate accepted work rather than activity."
wechatTitle: "Teammates：能做什么，哪些环节还要人？"
wechatDigest: "从调研、写作到业务操作，逐项核对AI同事的能力、接入条件与持续运行边界。"
pubDate: "2026-11-29"
updatedDate: "2026-11-29"
lastPublishedAt: "2026-11-29T16:15:36.691197+00:00"
category: "Tech-News"
tags: ["Perplexity", "Teammates", "AI Agent", "工作流自动化", "多Agent协作"]
heroImage: "../../assets/images/perplexity-teammates-27x-automation-workflow-boundaries-banner.jpg"
---

Teammates 是 Perplexity 用来承接持续工作职责的 AI Agent。CEO 披露的“三周自动化运行量增长 27 倍”值得关注，但它衡量使用活动，不能直接换算为成功交付、节省工时或替代了多少员工。

本次核对还有一个更新：素材中的“目前只对每月200美元的Max用户开放”已不完整。11月25日的官方帮助文档已列出个人Max和Enterprise计划，并列出网页、移动与桌面端；企业能否使用仍取决于管理员权限和具体开放条件。

> 核对日期：2026年11月29日。本文基于官方帮助文档、更新日志及CEO原帖的Reader抓取；没有登录付费账户运行Teammates，没有执行Slack发送、并行项目或自动化任务，因此不提供产品实测成功率。

## 27倍到底统计了什么？

Aravind Srinivas的原帖说，面向外部用户的自动化运行量相对上线日达到27倍，最近10天达到9倍；感恩节期间，自动化运行次数多于人工消息数。Reader给出的发布时间是11月28日04:10 UTC，页面当地时间显示11月27日晚，两者是同一个时刻。

这是一项公司负责人披露的运营指标。我们找到了原帖正文，但没有拿到后台统计表、运行日志或独立审计。它没有给出首日绝对数量、活跃用户数、任务去重、重试计数规则、成功率、任务难度分布或单位成本。

来源原帖：https://x.com/AravSrinivas/status/2126529117466345619

**运行量增长，最稳妥的含义是更多自动化被触发，而非每一次触发都完成了有价值的工作。** 一项每日检查可能贡献很多次运行，一项复杂研究也可能只有一次；拿次数比较，不能推出两者产出相同。

“超过人工消息数”同样比较了两种不同单位。假日期间人工消息本来就可能减少，定时任务仍会执行。这个交叉点支持“后台活动不再完全依赖实时聊天”的观察，尚不能证明AI创造的业务价值已经超过人。

![小M分别记录自动化运行次数与经过验收的交付物，提醒两种单位不能直接互换](../../assets/images/perplexity-teammates-27x-automation-workflow-boundaries-fig-01.png)

## Teammates具体能做哪些工作？

下面是11月29日公开文档支持的能力范围。它们仍受账号、连接器、执行环境及权限限制；本次没有登录付费产品进行验证。

| 能力 | 可以交办的工作 | 需要的条件 |
|---|---|---|
| 调研分析 | 跟踪新闻与竞品、对比资料、制作带引用的研究报告 | 信息源可访问，结论需要验收 |
| 文件与内容生产 | 写报告、表格、PPT、文案，制作网页或应用原型 | 使用Computer的文件、代码和媒体能力 |
| 工程协作 | 调查Issue、复现问题、改代码、提PR，跟进检查与评审 | 仓库授权、相关工具和可用执行环境 |
| 业务系统操作 | 处理邮件、整理反馈、建立Linear工单、更新项目记录 | 接入对应账号并允许相关读写 |
| 浏览器操作 | 查看登录后的后台、填表、测试网站流程 | 云端桌面，部分步骤需要人工接管 |
| 持续监控 | 按时间或事件检查信息、在变化时启动后续工作 | 设置触发条件，保持连接和额度可用 |
| 多Agent协作 | 拆分任务、并行执行、汇总与相互检查 | 并行能力与套餐、模式及额度有关 |
| 角色与上下文 | 延续职责、记住偏好，共享Project资料 | 明确职责与项目范围，不等于永久保存全部历史 |

Teammates建立在Computer之上。Computer提供文件制作和工具执行，Teammates增加持续职责与协作。单个工具支持某种操作，不代表Agent在任意复杂业务里都能可靠地完成它。

能力来源：https://www.perplexity.ai/help-center/en/articles/13837784-what-is-computer
Teammates说明：https://www.perplexity.ai/help-center/en/articles/2026102601-perplexity-teammates

## 持续运行、外部写入和本机访问有哪些限制？

Computer自动化支持定时和事件触发：定时最密每15分钟，事件入口包括新邮件、Slack消息、日历变化、Drive文件与Linear活动。普通后台运行通常启动一个新的隔离Agent，不带此前对话上下文；需要制作文件、操作浏览器或沿用对话的任务会采用另一种运行方式。不能把“持续职责”理解成每一次后台运行都天然记得上一轮细节。

官方Slack文档说明，应用可以发送消息、处理文件和会话，但读取范围受被加入的会话与账号权限约束。没有现成连接器时，Computer还可通过自定义API凭证访问第三方服务。这条路径支持安全代理转发的API请求，不支持把SSH密钥当成通用远程执行入口。新保存的API凭证默认可为Always allow，因而“结果交人审阅”不等于每一次对外写入前都会确认。

云端桌面与用户本机是分开的电脑。双重验证、SSO等步骤可能要求人接管；接管期间Agent不能同时操作该桌面。Personal Computer另有访问本机文件与应用、在支持硬件上使用Local或Hybrid模式的能力，需要单独配置，不能据此承诺Teammates整套流程已完全离线运行。

额度也约束持续工作：活动任务耗尽额度可能暂停，定时触发时无额度可能跳过该次运行。补足额度后，部分暂停任务需要手动Resume，不能默认所有积压工作都会自动补跑。

自动化：https://www.perplexity.ai/help-center/en/articles/11521526-perplexity-tasks
Slack：https://www.perplexity.ai/help-center/en/articles/14016915-using-perplexity-in-slack
API凭证：https://www.perplexity.ai/help-center/en/articles/20260716-using-custom-api-credentials-in-computer
云端桌面：https://www.perplexity.ai/help-center/en/articles/2026111201-using-the-cloud-desktop-in-computer
本机执行：https://www.perplexity.ai/help-center/en/articles/14659663-what-is-personal-computer

## 用在选题、写作与发布流程里，哪些可以先交给它？

按这些能力，我建议先试“选题研究员”：固定几个信息源，让它提交带一手链接、日期和历史差异的候选清单，再记录一周的漏报、重复与人工修改时间。这是适配判断和试用方案，不是产品实测结果。

| 工作 | 本文的适配判断 |
|---|---|
| GitHub、模型与论文选题雷达 | 适合先试，重点核对来源、去重和新变化 |
| 双语文章、表格与内容草稿 | 能力覆盖，仍需事实和编辑验收 |
| 跟进Issue、PR与项目待办 | 有官方描述的工作路径，依赖授权 |
| 自有知识库、Blog、公众号连续发布 | 需要另接工具、凭证、查重与失败恢复，不能当作开箱即用 |
| 本地模型、显存、电量与温度管理 | 需要本机执行和控制层，单靠云端Teammate不够 |

以自有发布流程为例，云端Teammate不会自动拥有本机仓库、环境变量和脚本。可以研究用受控API接入现有发布器，但需要验证媒体上传、原稿复用、发布状态回读与失败补偿。Agent能写文章，是内容生产能力；同一篇最终稿能安全、完整地到达多个平台，是另一项工程验收。

## AI同事和一次性任务有什么差别？

11月5日的官方发布帖介绍了Teammates，11月6日更新日志随后说明：它可以承接长期工作、利用已有Computer上下文并与同事协作。这里的产品变化，是给Agent一个持续职责，而不只是在每次聊天中重新交代事情。

例如，“帮我总结今天的客服反馈”是一项任务；“持续观察这个反馈入口，有新问题就归类，工作日汇总待处理项”是一份职责。后者还需要定义何时触发、没有新信息时怎么办、遇到不确定问题找谁，以及交付到哪里。

官方设置文档将职责拆成来源、预期产物、时间或触发条件、受众四部分。我建议再加两项：何种情况算完成，以及哪些动作必须先由人批准。这两项是本文的试用建议，不是对所有产品操作都设有强制审批的声明。

官方发布帖：https://x.com/perplexity_ai/status/2118389326459670825
11月6日更新日志：https://www.perplexity.ai/changelog/teammates-fully-local-computer-on-mac-and-voice-mode

## 现在谁能用，200美元包不包全部工作？

11月初的“Max、网页端”描述的是初始开放状态。11月25日帮助文档列出个人Max、Enterprise Pro与Enterprise Max，并说明企业由管理员分配权限。普通个人Pro不包含Teammates，不能因为Pro能使用部分Computer功能就认为也能创建AI同事。

11月24日更新日志也列出了Mac、iOS、Android及CarPlay的Teammates入口，同时对企业beta开放条件作了限定。管理员应核对自己的组织设置，不能仅凭套餐名称认定每个成员都已开通。

个人Max的官方标价是200美元/月或2000美元/年。订阅价格和实际运行消耗是两笔不同的记录：当前额度文档列出Max每月10000 credits，100 credits对应1美元，复杂任务和并行工作会消耗额度；地区、活动和套餐条件可能变化，以账户页面为准。

这也不意味着“200美元月费再固定加100美元”。包含的额度可用于运行，是否额外付费取决于实际使用与购买设置。促销额度、订阅费和额外购买额度应分别记账，不要把发布期优惠理解成永久无限运行。

套餐：https://www.perplexity.ai/help-center/en/articles/11680686-perplexity-max
额度：https://www.perplexity.ai/help-center/en/articles/13838041-how-credits-work-on-perplexity
最新平台更新：https://www.perplexity.ai/changelog/multiagent-teammates-on-mobile-and-chrome-extension

## 多个AI一起干活，谁对结果负责？

官方文档描述了任务分解、并行执行、汇总检查，以及持续监控。共享Project提供上下文，各Teammate保留自己的职责。协作能力可以扩大吞吐量，但模型之间互相检查，并不天然等于来自独立证据的验证。

企业文档里有几个更影响落地的细节：费用归Teammate的创建者，其他人在共享Project或Slack里交办的工作也算在其账下；预算限制作用于所有者，而非单个Teammate或Project。成员离职后，其Teammates和定时工作停止，且不能直接转让给另一成员。

因此，团队需要明确业务负责人、预算归属和交接办法。创建十个角色却仍用一个人的身份和额度承接全部任务，可能只是把责任集中到一个账号，而没有形成可维护的交付流程。

官方还说明，修改指令、批准动作和连接账号由所有者管理；Slack频道成员可以停止任务。我的建议是把这些控制写进试用验收：谁有权改目标、谁能止损、停止后如何确认不再发生新动作。

企业文档：https://www.perplexity.ai/help-center/en/articles/2026111701-teammates-for-enterprise

![小M把任务交给多个角色，同时用责任人、预算和停止按钮约束整条协作流程](../../assets/images/perplexity-teammates-27x-automation-workflow-boundaries-fig-02.png)

## 怎样判断它省了时间，而非制造了更多消息？

可以先选一个低频、结果易检查的重复工作，例如每个工作日整理一份带来源链接的产品变更摘要。先限定信息源和接收位置，不必一开始就把客服、财务与研发都接进来。

下面是一份可以自行试用的职责说明，不是我们已经运行过的任务：

```text
职责：工作日检查指定的两个产品更新页。
产物：只报告新变化，每条附来源、发布时间和与上次记录的差异。
无变化：记为无新变化，不重复生成同一份报告。
交付：先保存到当前Project，供负责人审阅。
边界：不要替我向客户发消息、购买服务或更改生产配置。
异常：来源打不开或无法判断日期时，报告不确定性。
```

验收时不要只看“运行了多少次”，至少记五列：计划任务、唯一交付物、首次验收是否通过、人工检查与返工分钟数、实际额度。一次运行失败后重试成功，应归到同一项业务任务下，而不是当作两次生产力增长。

| 观察结果 | 可以说明什么 | 还不能说明什么 |
|---|---|---|
| 定时任务按时启动 | 调度触发有效 | 内容正确、交付被使用 |
| 报告附有来源链接 | 有回查入口 | 引用准确、结论受来源支持 |
| 多Agent都同意结论 | 结果达成一致 | 已排除共享上下文中的同一错误 |
| 无需追问也能交付 | 该流程减少了提醒 | 人工审阅、返工和成本都降低 |
| 人工验收通过且返工较少 | 这类任务具备实际收益线索 | 可推广到全部岗位和任务 |

还应单独记录“没有产生报告但正常完成检查”的运行。否则为了追求交付数量，Agent可能被诱导在没有变化时也不断输出，让统计更好看、人的负担更重。

![小M逐项验收来源、唯一交付、人工返工与实际额度，只有通过的成果才进入完成清单](../../assets/images/perplexity-teammates-27x-automation-workflow-boundaries-fig-03.png)

## 对本地Agent项目有什么启发？

Teammates提供的是托管工作产品。安装一个桌面客户端，并不能据此推定全部推理、调度与执行都在本地。11月6日更新日志把“Computer fully local on Mac”列为另一项功能，不宜将两项公告合并为Teammates已完整离线运行的证据。

对自己搭建Agent工作流的人，更值得借鉴的是职责持久化、触发规则、项目上下文、交付验收和人工接管。这些环节与选用哪家模型不同：模型换了，责任、记录与停止机制仍需保留。

本站关于交付流程的相关分析：https://blog.mushroom.cv/blog/loopforge-coding-agent-delivery-sop-workbench-guide/

## 常见问题

### 27倍是否代表工作效率提高27倍？

不能。它是CEO披露的外部自动化运行量倍数。没有绝对量、成功交付和人工返工数据，不能换算为效率或节省工时。

### 现在只有个人Max能使用吗？

不是。当前帮助文档还列出Enterprise Pro和Enterprise Max，企业由管理员控制访问；普通个人Pro不包含。具体平台与组织条件应按当前账户核对。

### 本文有没有验证它能连续工作或发送Slack消息？

没有。本次验证范围是公开资料与统计口径核对，未登录付费产品，也没有执行消息发送、长期任务或成本测试。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

Teammates are Perplexity agents assigned ongoing responsibilities. The CEO’s claim that external automation runs grew 27x in three weeks is a meaningful usage signal, but it does not establish a 27x gain in accepted output, productivity or hours saved.

The access claim in the original material also needs updating. Perplexity’s November 25 help page includes individual Max and Enterprise plans, across web, mobile and desktop. The early “Max on the web” description is launch context, not a complete current eligibility statement.

> Checked November 29, 2026. This is document research, including a Reader retrieval of the CEO’s original post. We did not sign into a paid account, run automations, send Slack messages or measure completion rates.

## What does the 27x number measure?

Aravind Srinivas reported external automation runs at 27 times launch-day volume and nine times the level ten days earlier. He also said Thanksgiving automation runs exceeded human messages. Reader metadata dates the post to November 28 at 04:10 UTC; the page’s local display is the previous evening.

Source: https://x.com/AravSrinivas/status/2126529117466345619

We recovered the post, not an audited dataset. It supplies no starting count, active-user denominator, retry policy, unique-task count, completion rate or cost distribution. A repeated check can produce many runs; a complex research assignment may produce one. Those counts are not interchangeable units of business value.

Comparing automated runs with human messages adds a second measurement problem: they are different activities. Human messaging can decline over a holiday while scheduled checks continue. The crossover is consistent with background work becoming less dependent on live prompting. It does not establish that AI delivered more useful work than people.

![Little M keeps automation-run counts separate from reviewed deliverables](../../assets/images/perplexity-teammates-27x-automation-workflow-boundaries-fig-01.png)

## What work can Teammates actually handle?

The following scope is documented as of November29. Access, permissions and execution environments still apply. We did not test these workflows in a paid account.

| Capability | Work to delegate | Conditions |
|---|---|---|
| Research | News tracking, competitive comparisons, cited reports | Accessible sources and reviewed conclusions |
| Files and content | Reports, spreadsheets, slides, copy, websites and app prototypes | Computer tools and media capabilities |
| Engineering | Investigate issues, reproduce bugs, change code, open PRs and address review | Repository authorization and a usable environment |
| Business apps | Handle email, organize feedback, create tickets and update records | Connected accounts and permitted operations |
| Browser work | Use account dashboards, fill forms and test website flows | Cloud Desktop and possible human intervention |
| Monitoring | Start follow-up work on schedules or events | Working triggers, connections and credits |
| Coordination | Decompose tasks, work in parallel and consolidate results | Applicable mode, plan and compute allowance |
| Context | Retain a role and preferences and share Project materials | Explicit scope, without assuming permanent history |

Computer supplies execution and artifact tools; Teammates adds continuing responsibility and collaboration. An available tool operation is not evidence of reliable completion of every larger business process.

Computer: https://www.perplexity.ai/help-center/en/articles/13837784-what-is-computer
Teammates: https://www.perplexity.ai/help-center/en/articles/2026102601-perplexity-teammates

## Where do unattended operation and integration stop?

Computer supports schedules as frequent as15minutes and events from email, Slack, Calendar, Drive and Linear. Ordinary background runs generally start fresh isolated agents without the earlier conversation. Tasks needing documents, browser control or conversation context use an attended execution path. A persistent role should not be mistaken for automatic context continuity in every run.

Slack operations can include posting and files, subject to conversation membership and account permissions. Custom API credentials extend access beyond built-in connectors, but only for supported requests through the secure proxy; this credential facility does not support SSH keys. Newly saved API credentials can default to Always allow, so returning a result for review does not establish approval before every external write.

The Cloud Desktop is separate from the user's computer. Login or2FA may need intervention, and the agent cannot operate that desktop while a human controls it. Personal Computer separately provides local files, apps and supported Local or Hybrid execution; that requires configuration and does not establish an entirely offline Teammates workflow.

Credits also bound continuity: active tasks can pause and scheduled runs can be skipped when credits are unavailable. Some paused tasks require manual Resume after replenishment. Do not assume automatic catch-up of every missed run.

Automations: https://www.perplexity.ai/help-center/en/articles/11521526-perplexity-tasks
Slack: https://www.perplexity.ai/help-center/en/articles/14016915-using-perplexity-in-slack
API credentials: https://www.perplexity.ai/help-center/en/articles/20260716-using-custom-api-credentials-in-computer
Cloud Desktop: https://www.perplexity.ai/help-center/en/articles/2026111201-using-the-cloud-desktop-in-computer
Local execution: https://www.perplexity.ai/help-center/en/articles/14659663-what-is-personal-computer

## How does this fit a research-to-publication workflow?

Our suggested first role is a research scout: watch a small approved source list and submit candidates with primary links, dates and changes against earlier records. Track missed items, duplicates and editing effort for a week. This is a proposed evaluation, not a completed trial.

| Work | Our fit assessment |
|---|---|
| Repository, model and paper monitoring | A useful starting pilot; inspect sources and deduplication |
| Bilingual copy, tables and drafts | Within the described scope, with factual and editorial review |
| Issues, PRs and project follow-up | Documented workflow, dependent on access |
| Knowledge-base, Blog and WeChat publishing | Requires integration, credentials, deduplication and recovery |
| Local models, GPU memory, battery and temperature | Requires a local execution and control layer |

A cloud teammate does not automatically inherit a local repository, environment variables or publishing scripts. A controlled API could bridge to an existing publisher, but media upload, reuse of prior drafts, publication readback and failure compensation need testing. Producing an article and delivering the same final version safely across platforms are separate acceptance criteria.

## What changes when an agent owns a responsibility?

The November 5 launch post and November 6 changelog describe agents that carry ongoing work forward using Computer context and collaboration. The useful distinction is continuity: the user can assign a continuing responsibility rather than restating a task every morning.

“Summarize today’s feedback” ends with a report. “Watch this feedback source and prepare a weekday triage summary” also needs rules for timing, unchanged inputs, uncertainty and handoff. Giving an agent a job title does not answer those questions.

The setup guide suggests specifying the source, output, trigger and audience. Our additional recommendation is to define completion and actions requiring approval. This is a proposed operating rule, not a claim that the product requires human approval for every action.

Launch: https://x.com/perplexity_ai/status/2118389326459670825
Setup: https://www.perplexity.ai/help-center/en/articles/2026102601-perplexity-teammates
Launch changelog: https://www.perplexity.ai/changelog/teammates-fully-local-computer-on-mac-and-voice-mode

## Who can use it, and what does $200 cover?

Current help documentation includes individual Max, Enterprise Pro and Enterprise Max; administrators control enterprise access. Consumer Pro does not include Teammates. The November 24 changelog also lists mobile, Mac and CarPlay entry points, with enterprise rollout conditions. Check the organization’s actual settings rather than assuming every eligible seat is enabled.

Consumer Max is listed at $200 monthly or $2,000 annually. Computer usage has its own credit accounting: the current help page lists 10,000 monthly credits for Max and a conversion of 100 credits to $1. Actual usage, purchased credits and promotions vary; the account page governs the applicable allowance.

Included credits are not a fixed additional $100 charge. They are an allowance for work. Keep subscription fees, included or promotional credits, and extra purchases separate. An introductory promotion should not become a promise of unlimited unattended work.

Pricing: https://www.perplexity.ai/help-center/en/articles/11680686-perplexity-max
Credits: https://www.perplexity.ai/help-center/en/articles/13838041-how-credits-work-on-perplexity
Platform update: https://www.perplexity.ai/changelog/multiagent-teammates-on-mobile-and-chrome-extension

## Who owns a multi-agent result?

The documentation describes decomposition, parallel execution and result review, with shared Project context and separate roles. More workers can increase throughput, but agreement between models is not equivalent to verification against independent evidence.

Enterprise rules expose practical ownership constraints. Work is charged to the teammate’s creator, including requests from others. Limits apply to that owner, not to an individual teammate or Project. When the creator leaves, their teammates stop; they cannot simply be transferred to another member.

The owner manages instructions, action approvals and account connections. Slack channel members can stop a task. Teams should therefore name a business owner, budget owner and handover process, then verify who can change a goal or stop further actions. Ten agent names under one account do not by themselves create a maintainable organization.

Enterprise guide: https://www.perplexity.ai/help-center/en/articles/2026111701-teammates-for-enterprise

![Little M coordinates workers while keeping an owner, budget and stop control visible](../../assets/images/perplexity-teammates-27x-automation-workflow-boundaries-fig-02.png)

## How should a team evaluate useful work?

Start with a recurring task whose result is easy to inspect, such as a weekday product-change brief from two approved sources. The following is a suggested pilot, not an experiment we ran:

```text
Watch the two specified product-update pages on weekdays.
Report only new changes, with source, publication date and a comparison.
If nothing changed, record a successful check without another report.
Save the result in this Project for review.
Do not contact customers, buy services or change production settings.
Report inaccessible sources or uncertain dates rather than filling gaps.
```

Track scheduled assignments, unique outputs, first-review acceptance, human review and rework minutes, and actual credits. A failure followed by a successful retry belongs to one business assignment; it is not two units of increased productivity.

| Observation | What it establishes | What remains unproven |
|---|---|---|
| A schedule fired | The trigger worked | Correct content or useful delivery |
| A report has links | Evidence can be revisited | Accurate quotation and supported conclusions |
| Agents agree | Their outputs converge | Independence from a shared error |
| Work arrives without reminders | Less prompting for that workflow | Lower total review time or cost |
| Accepted work needs little rework | A useful signal for this task class | Generalization to all roles |

Record successful no-change checks separately from deliverables. Otherwise a team rewards unnecessary reports, improving output counts while increasing human reading load. This is our evaluation framework, not a published Teammates benchmark.

![Little M reviews sources, unique outputs, rework and credits before accepting a deliverable](../../assets/images/perplexity-teammates-27x-automation-workflow-boundaries-fig-03.png)

## What can local-agent builders learn?

Teammates is a managed work product. A desktop entry point alone does not prove local inference, scheduling and execution. The November 6 changelog presents fully local Computer on Mac as a separate feature; that announcement cannot establish that Teammates runs entirely offline.

For a self-hosted workflow, the transferable ideas are persistent responsibilities, triggers, shared context, acceptance criteria and human takeover. These obligations remain even if the underlying model changes.

Related analysis: https://blog.mushroom.cv/blog/loopforge-coding-agent-delivery-sop-workbench-guide/

## FAQ

### Does 27x mean a 27x productivity gain?

No. It is the CEO’s external automation-run multiplier. Accepted outputs, review time and absolute volumes are needed to assess productivity.

### Is access still limited to individual Max?

No. Current documentation also includes Enterprise Pro and Enterprise Max, subject to administrator access. Consumer Pro is excluded. Verify current account and platform conditions.

### Did we test continuous work or Slack delivery?

No. We checked public documentation and metric interpretation. We did not run paid workflows, send messages or measure costs or reliability.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
