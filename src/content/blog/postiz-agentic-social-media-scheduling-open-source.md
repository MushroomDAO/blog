---
title: "Postiz：源码开放，为什么仍有人付费订阅？"
titleEn: "Postiz: Why Open Source Still Sells Subscriptions"
description: "Postiz的源码开放，自托管仍需承担基础设施、平台应用申请和维护。本文核对约1.66万活跃订阅的TrustMRR快照，区分订阅记录、独立用户和每月扣款，结合官方云版与自托管对照分析付费理由，并保留开源历史、Agent排期和许可边界的核查。"
descriptionEn: "Postiz sells managed scheduling alongside open source. Review the roughly 16.6k active-subscription snapshot, self-hosting costs and what the public evidence establishes."
wechatTitle: "Postiz：源码开放，用户为什么付费？"
wechatDigest: "核对约1.66万活跃订阅的口径，分析云托管服务与自托管成本。"
pubDate: "2026-07-24"
updatedDate: "2026-10-28"
category: "Tech-News"
tags: ["Postiz", "开源", "社交媒体", "AI Agent", "自托管"]
heroImage: "../../assets/images/postiz-agentic-social-media-scheduling-open-source-banner.jpg"
lastPublishedAt: "2026-12-21T13:03:05Z"
---

> **一句话结论**：Postiz开放的是源码，云服务收费对应的是持续运行、集成与维护；公开页面支持约1.66万活跃订阅记录，不能直接改写成同等人数每月扣款。

Postiz把内容、团队协作、社媒排期和自动化接入放在一个工作台里。理解“代码能自己部署，为什么还有人付费”，需要同时看订阅数据口径与托管服务的责任边界。

官方仓库：https://github.com/gitroomhq/postiz-app

官网：https://postiz.com

文档：https://docs.postiz.com

## 先核对：1.6万究竟是什么？

2026-12-21核对TrustMRR时，HTML页面显示16,651条“active subscriptions”；缓存Markdown页显示16,611条，并标注收入数据最后同步于2026-12-20。两份刷新时点不同，本次据此使用“约1.66万活跃订阅”这一表述。

它不是独立客户人数，也不能直接证明每条记录都按月扣款。平台称相关指标由Stripe支付记录计算；我们未访问支付账户或独立审计。该快照也不能用来推算净利润，或证明订阅增长由开源造成。

数据页：https://trustmrr.com/startup/postiz

缓存说明：https://trustmrr.com/startup/postiz.md

## 代码相同，用户购买的责任不同

本次核对的README固定在`98d02c140d00eb98e40072879f2a9d1bd5aa265c`。官方明确把Cloud和自托管描述为两种使用相同核心产品的方式；主要区别是基础设施、平台应用审批与维护由谁承担。

| 工作 | 云版提供的服务 | 自托管需要承担 |
|---|---|---|
| 运行应用 | 托管基础设施与媒体处理 | 服务器、数据库、存储和环境配置 |
| 接入社媒 | 官方维护已获审批的应用与连接流程 | 自建开发者应用、申请权限并处理接口变化 |
| 升级恢复 | 维护、补丁、备份与支持 | 镜像更新、迁移、监控、备份及恢复 |
| AI与自动化 | 按方案提供额度和接入能力 | 配置自己的模型密钥、费用与服务地址 |

这些是官方服务说明，不是我们对可用率的实测。“自己部署不用交Postiz云订阅费”成立于相应使用方式；“整个运行链路没有成本”则不成立。

我的判断是，对能维护这套系统的开发者，自托管是有价值的选择；对主要任务是运营内容的小团队，少做集成与运维可能更重要。用户可以获得相同代码，却为不同的交付方式付费。

## 对开源产品开发者，有什么启示？

开源可以提供试用、检查和修改的入口，也可能带来传播与信任。这是一条合理的获客路径假设，但公开订阅快照不能证明其因果强度，更不能保证另一个开源项目复现同样收入。

更值得验证的是一项具体服务：哪些工作用户不想自己做，失败时谁负责恢复？对于社媒工具，除了生成文案，还包括账号连接、时区排期、媒体处理和发布回执。

如果你也做开源SaaS，可以先用一个真实工作流检验付费理由，再观察续费、流失、支持时间与基础设施成本。公开代码与收费可以共存；是否形成健康生意，还要看用户持续获得的结果和成本结构。

下面保留原文对公开历史与产品边界的核查。我们没有找到足以确认“过去24小时X讨论”的原始帖子，也不把传播热度当作商业证据。

## “被炒后泄密”，哪些已经能核实？

用户提供的故事涉及 Will 与创始人 Nevo，核心传播句是离职后公开完整代码。要判断它，必须拆开三个命题。

| 命题 | 本次核验结果 | 能得出的结论 |
|---|---|---|
| 这次才首次公开源码 | 官方 2024-10-26 公告已指向 gitroomhq/postiz-app | 不成立，公开源码早于这轮故事 |
| Will 确实被解雇，且担任营销负责人 | 未取得足以独立确认劳动或顾问关系的一手材料 | 不能把社交说法升级为已核实人事事实 |
| 双方联合策划了营销戏码 | 未取得直接承认或其他充分证据 | 可以分析传播机制，不能断言合谋 |

![2024年已有官方开源记录，晚近传闻不能改写这个时间线](../../assets/images/postiz-agentic-social-media-scheduling-open-source-fig-01.png)

最直接的一手证据是 Nevo David 署名的旧公告：发布日期 2024-10-26，介绍 v1.6.7、自托管和团队功能，文末同时列出注册、开源与文档地址。这已经足以否定“最近才开放这份产品源码”，不需要借助猜测当事人动机。

公告：https://postiz.com/news/postiz-v1-6-7-more-social-media-platforms

仓库年龄与星标都不能证明实际部署量或收入。这里用有日期的官方公告确立公开历史，不把关注度当作商业成功证明。

## 它的产品价值是什么？

Postiz 把素材、渠道、团队评论、排期和发布操作放到同一个工作台，并提供公共 API、Node SDK 与自动化集成。对于一个同时运营多个社媒账号的小团队，价值是减少重复上传与排期操作，让每条内容的渠道版本有迹可查。

当前 README 同时提供官方云服务与自托管开源版。支持哪些渠道、哪些操作可以自动化，应以对应渠道文档和实际账号权限为准。“支持某个平台”不代表能绕过它的开发者申请、OAuth、付费接口和限流。

官方列出的技术栈包含 pnpm 工作区、Next.js、NestJS、Prisma/PostgreSQL、Temporal 和邮件服务；不能继续沿用“前端加 Redis 就能完整运行”的简化描述。上线需要按当前 Docker Compose 与环境变量说明配置实际依赖。

## Agent 应该如何进入发布流程？

合理的落地顺序是：Agent 提供渠道变体与配图建议，人工确认，排期服务执行，最后读取平台回执。模型决定“可能发什么”，发布服务负责执行已授权的动作，两者之间保留审核记录。

![草稿经过审核进入渠道队列，回执决定是否重试](../../assets/images/postiz-agentic-social-media-scheduling-open-source-fig-02.png)

例如一家小型软件公司发布新版本，可以先只接一个测试社媒账号。给同一主题准备短帖、专业长帖和视频简介，审核链接、图片版权、产品事实和时区。第一次不要同时向所有正式账号发送。

发布账本至少记录内部任务 ID、内容版本哈希、目标账号、计划时间、平台返回 ID 与状态。网络超时后先查平台或服务端记录：超时只说明客户端没收到结果，不证明发布失败。这个幂等设计是本文的工程建议，不是声称 Postiz 已为所有渠道提供统一的去重保证。

试运行一周看三个指标：从定稿到成功排期的时间、重复发布次数、失败能否定位到渠道/凭证/素材。浏览量可以评估内容效果，却不能替代交付可靠性。

API入口：https://docs.postiz.com/public-api

## 自托管真的意味着数据不出设备吗？

不是。自托管意味着你可以控制应用服务、数据库和存储的位置。发布到外部社交平台仍需把内容发送出去；使用外部 AI、邮件服务、对象存储或其他集成，也会形成相应出网链路。

![自托管控制核心服务，外部平台和可选AI仍是数据接收方](../../assets/images/postiz-agentic-social-media-scheduling-open-source-fig-03.png)

因此评估时画出实际数据路径：账号令牌放哪里、哪些进日志、谁能执行发布、备份如何加密、离职成员如何撤权。云版少运维，自托管增加控制权，也增加升级、备份、故障恢复和凭证管理责任。本文没有连接真实社媒账号，也未完成自托管安装验收。

## AGPL 能阻止别人做商业克隆吗？

不能这样概括。仓库当前为 AGPL-3.0，许可允许依条件使用、修改与分发，也允许商业用途。其网络交互相关源码提供义务需要结合实际修改、交互与分发方式判断；并不是“只要收费就违法”，也不是“企业内部使用一律没有义务”。

旧文把 AGPL 描述成阻断竞品 SaaS 的工具，并把个人与内部部署一概说成无须关注许可，这些表述过度，本次已删除。部署前应检查仓库 LICENSE、所用依赖与具体业务安排；商标、托管服务和源码许可也要分开看。

许可原文：https://github.com/gitroomhq/postiz-app/blob/main/LICENSE

## 常见问题

### 能免费跑起来吗？

开源版源码可按许可使用，但服务器、数据库、存储、邮件、模型和社媒接口可能有成本。开源不等于整个运营链路零成本。

### 活跃订阅数等于每月付费用户数吗？

不能直接等同。订阅记录、独立客户和收费周期是不同口径，公开快照也不提供净利润证明。

### 所以这一定是营销 stunt？

不能据此定案。可以确认“早就开源”，不能从“故事有流量”反推双方提前协商。读者更值得关注的是产品能否解决排期问题。

## 给中小团队的判断

传播把“公开代码”包装成冲突事件，容易让人错把叙事新鲜度当产品新鲜度。更稳妥的判断流程是先找官方仓库与历史公告，再核对许可，最后用一个真实渠道跑通草稿、审核、排期、回执与恢复。

已有多 Agent 工具的读者，可以结合 Magpie 的连接与资源管理分析阅读：https://blog.mushroom.cv/blog/magpie-multi-agent-model-gateway/

资料均来自官方仓库、README、许可与带日期公告。未核实的人事关系和策划动机不作为事实发布。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Postiz makes its source available while charging for managed operation and integration work. Public snapshots support roughly 16.6k active subscription records, not proof that the same number of unique people are billed every month.

Postiz combines content, collaboration, scheduling and automation. The business question depends on both metric definitions and who takes responsibility for running the service.

Repository: https://github.com/gitroomhq/postiz-app

Website: https://postiz.com

## What does the subscription count establish?

At our December 21, 2026 check, TrustMRR's HTML page displayed 16,651 active subscriptions. Its cached Markdown showed 16,611 and a December 20 revenue-sync timestamp. We therefore describe roughly 16.6k active subscription records.

The count does not establish unique customers or monthly billing frequency. TrustMRR says it derives payment metrics through Stripe; we did not audit the account. It also does not establish profit or an open-source-to-revenue causal effect.

Sources: https://trustmrr.com/startup/postiz and https://trustmrr.com/startup/postiz.md

## Users pay for a different allocation of work

The README checked at `98d02c140d00eb98e40072879f2a9d1bd5aa265c` presents Cloud and self-hosting as two ways to use the same core product. Cloud operates infrastructure, platform integrations, updates, backups and support. Self-hosters configure their infrastructure, developer applications and model-provider keys, then maintain them.

These are vendor service descriptions, not our uptime measurements. Avoiding a Postiz Cloud subscription does not remove infrastructure, API and labor costs.

My interpretation is that self-hosting suits developers who want and can maintain that control. A content team may prefer delegating those responsibilities. Source access and a maintained service are different deliverables even when the application code overlaps.

## A practical lesson for open-source builders

Open source offers a path to trying, inspecting and extending a product. It may support distribution and trust, but these public figures do not measure its causal contribution or guarantee another project's income.

Test which operational burden customers want removed: channel connections, schedules, media processing and recovery can matter alongside generated copy. Start with one real workflow, then examine retention, support effort and infrastructure costs. Subscription revenue alone does not establish sustainable economics.

The earlier historical and product-boundary checks remain below. We did not identify a primary post sufficient to verify the claimed past-day discussion on X.

## What can be established about the story?

Separate three claims: whether the source became public for the first time; whether the reported dismissal and marketing role are accurate; and whether the parties coordinated a campaign.

The first claim is contradicted by an official, dated announcement. We did not obtain sufficient primary evidence to independently establish the employment relationship or coordinated intent. Neither should be presented as a proven personnel event or conspiracy.

![The official open-source record predates the later source-leak narrative](../../assets/images/postiz-agentic-social-media-scheduling-open-source-fig-01.png)

Nevo David's October 26, 2024 announcement covers v1.6.7, team functions and self-hosting, and explicitly links the same source repository:
https://postiz.com/news/postiz-v1-6-7-more-social-media-platforms

Repository age and stars do not establish production adoption or revenue. The dated announcement is evidence of prior public availability.

## What is the product useful for?

Postiz centralizes channel-specific content, team comments, schedules and publishing. Its README offers a managed cloud product and a self-hosted open-source edition, with a public API, Node SDK and automation integrations.

Platform support remains subject to each channel's permissions, OAuth requirements, API access and rate limits. It does not bypass those requirements.

The current listed stack includes pnpm workspaces, Next.js, NestJS, Prisma/PostgreSQL, Temporal and email services. Follow the current deployment documentation and dependency configuration rather than assuming a front end plus Redis is a complete installation.

## How should an agent participate?

A practical workflow is: generate channel-specific drafts, review facts and assets, approve a schedule, execute publishing, and read receipts. Keep model suggestions distinct from permission to publish.

![Draft approval, channel queues and receipts make retries reviewable](../../assets/images/postiz-agentic-social-media-scheduling-open-source-fig-02.png)

Start with one test account. Check links, image rights, product claims and time zones before broad distribution. A useful ledger records task ID, content hash, target account, schedule, returned platform ID and status.

After a network timeout, reconcile server or platform state before retrying. A missing response is not proof of failure. This is our engineering recommendation, not a claim that Postiz guarantees uniform idempotency across every channel.

Measure time from approved copy to successful scheduling, duplicate publications and whether failures can be traced to credentials, assets or channels. Impressions measure content performance, not delivery correctness.

API documentation: https://docs.postiz.com/public-api

## Does self-hosting keep all data local?

No. It gives control over application infrastructure, databases and storage. Publishing still sends content to social platforms. Optional AI, email, storage and other integrations have their own data paths.

![Self-hosted infrastructure still communicates with external platforms and optional AI services](../../assets/images/postiz-agentic-social-media-scheduling-open-source-fig-03.png)

Review token storage, logs, publishing permissions, backups and member offboarding. Self-hosting adds operational responsibilities as well as control. This review did not connect social accounts or validate a deployed installation.

## Does AGPL prevent commercial clones?

That is an incorrect generalization. The current repository uses AGPL-3.0, which permits commercial use subject to its conditions. Source-offer obligations depend on relevant modifications, network interaction and distribution circumstances. Charging money alone is not the violation test, and internal enterprise use is not a universal exemption.

The earlier article overstated both points and claimed self-hosting prevented all third-party data transfer. Those statements have been removed. Review the actual license and dependencies for a deployment; trademarks and hosted-service terms are separate matters.

License: https://github.com/gitroomhq/postiz-app/blob/main/LICENSE

## FAQ

### Is the whole system free to operate?

No. Infrastructure, storage, models, email and platform APIs may cost money even when the source is available under an open-source license.

### Are active subscriptions unique monthly-paying users?

Not necessarily. Subscription records, customers and billing intervals are different measures, and a snapshot is not a profit statement.

### Was the firing story definitely staged?

The evidence reviewed does not establish that. Prior public availability is verified; coordinated intent is not.

## Assessment

The useful evaluation sequence is repository history, license, channel requirements and a real draft-to-receipt trial. A dramatic source-release narrative changes none of those engineering checks.

Related gateway and resource-management review: https://blog.mushroom.cv/blog/magpie-multi-agent-model-gateway/

Sources are the official repository, README, license and dated announcement. Unverified employment claims and campaign intent are not treated as established facts.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
