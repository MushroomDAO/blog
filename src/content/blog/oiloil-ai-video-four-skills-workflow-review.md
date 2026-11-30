---
title: "Oil视频工作流：四个环节接力，发布前保留人工复核"
titleEn: "Oil Video Workflow: Four Stages and Reviewable Handoffs"
description: "Oil欧呦用选题、录剪、封面与草稿分发组织视频制作，公开Skill可按环节复用。核对当前仓库后，关键是把内容判断、剪辑提案、画幅产物与平台回执接成可复查的交接，而非安装四个文件就能全自动出片。本文区分开源Skill与付费App、原文经验与本地测试，给出适合个人创作者逐步搭建的流程以及具体的验收边界。"
descriptionEn: "Review Oil’s four-stage video workflow through its public skills: editing proposals, cover variants and platform drafts, with scoped tests and review points."
wechatTitle: "Oil视频工作流：四个环节如何接力"
wechatDigest: "从选题到平台草稿，先接好可复查的交接，再逐步自动化重复劳动。"
pubDate: "2026-11-30"
updatedDate: "2026-11-30"
lastPublishedAt: "2026-11-30T14:45:53.764578+00:00"
category: "Tech-News"
tags: ["ai视频", "agent skills", "视频剪辑", "Oil Studio", "工作流", "自媒体"]
heroImage: "../../assets/images/oiloil-ai-video-four-skills-workflow-review-banner.jpg"
---

> **一句话结论**：Oil的视频工作流把选题、录剪、封面和草稿分发拆开交给Agent协作，适合已有录制习惯、想减少重复操作的创作者。可复用的是交接方式与部分公开Skill；桌面App、模型能力、平台登录和成片审核仍需分别准备。

## 原文讲的四个Skill，和公开仓库是什么关系？

Oil欧呦在Oil Book于2026年11月29日发表个人实践，四个固定职责是选题判断、Oil Studio录剪、封面和草稿分发；写稿与幻灯片等另作辅助。本篇据此核对公开代码，并给出我们的交接设计建议，不复述整篇原文。

原文：https://book.oiloil.org/blog/ai-video-workflow-4-skills
公开集合：https://github.com/oil-oil/oil-media-skills

当前oil-media-skills的sources.yaml登记了八个独立来源，覆盖表达、演示、插图、剪辑、字幕、封面及分发，另把auto-publish标为待整理。它采用子模块和技能链接组织内容，普通浅克隆里有目录，不代表所有子模块源码已经下载。

这份清单没有列入原文的个人选题评分与写稿规则，所以不能把公开集合当成作者完整工作区。已有历史内容的创作者可以自建选题台账；还没有样本时，先记录判断依据和实际结果，比要求模型直接给出可信的流量预测更实用。

> 源码核对日期：2026年11月30日。集合固定提交f7d1e2eb、Oil Studio Skill固定9f9f4746、封面固定2a001b01、分发固定64eda801；完整提交号与测试记录另存发布证据。本次没有安装第三方Skill、桌面App或访问创作者账号。

## 先把四次交接说清楚，再谈全自动

我们建议把每个阶段的完成条件写成一个能检查的产物，而不只写“已处理”。下面是基于公开接口整理的落地方案，属于Mycelium Protocol的独立设计，不是作者声称已经提供的一键总控。

| 阶段 | 交给下一步的材料 | 完成前要看什么 |
|---|---|---|
| 选题 | 主题、观众、演示目标和数据依据 | 本期要解决的问题是否具体，有没有可演示案例 |
| 录剪 | 明确工程、剪辑提案、字幕和导出文件 | 使用了哪份源素材，改动是否已应用，成片能否播放 |
| 封面 | 对应标题及各画幅文件 | 封面能否代表真实内容，平台要的比例是否齐全 |
| 分发 | 指定平台的草稿与逐项回执 | 上传是否完成，标题、封面、账号和最终按钮状态是否正确 |

这能避免一种常见断点：上一步生成了一个看起来正确的文件名，下一个Agent却拿了目录中另一份旧视频。最小交接单可以只含源文件、版本、输出路径、当前状态和待审事项；不必一开始就引入复杂调度系统。

![小M在四个工作台之间递送带检查项的材料包，最后把草稿交给创作者](../../assets/images/oiloil-ai-video-four-skills-workflow-review-fig-01.png)

## Oil Studio的开源部分，具体提供了什么？

Oil Studio Agent Skill让Agent经oilstudio命令行查看转录、音频和画面，提交剪辑或缩放提案，再由App校验执行。它要求通过CLI操作工程，不直接改写.oilstudio包里的文件。

当前Skill元数据是0.15.0，最低App版本0.3.44。README要求Apple芯片Mac和macOS 15及以上。Skill采用MIT许可，但桌面App是付费专有软件，安装开源目录不会同时获得一个免费的剪辑引擎。

默认情况下，剪辑及缩放提案等待App内确认；字幕校对和章节可直接生效，并支持撤销。打开全局自动应用，或处于特定的Agent自录工程流程时，行为会不同。把“这次运行采用哪种应用方式”放进交接单，能避免把已提交提案误报为已导出的成片。

识别后端也要分开看。仓库说明本地识别不上传音频，选择配置的云端识别或配音服务则可能上传对应数据。开放的Skill协议并不意味着模型、转录和图像生成全都离线或免费。

Oil Studio Skill：https://github.com/oil-oil/oil-studio-skill
软件与安装说明：https://studio.oiloil.org/

## 剪辑可复核，比“剪得快”更值得先验收

我们运行了原仓库test_filler_coverage.py的15项测试，全部通过。它用人工构造的转录和候选时间段，检查删词是否完整覆盖、保留与删除是否冲突、低置信度决策是否可执行、工程或上下文指纹是否匹配，并包含直接调用原CLI脚本的检查。

其中一个有价值的反例是：只处理静音，不等于已经处理说话中的填充词。另一个是部分裁掉一个词，不能被归类为整词已删。脚本还会拒绝覆盖已有审计报告，避免重试时悄悄替换上一份记录。

这15项是固定输入测试，不是音频识别或真实剪辑测试。它们能证明所测审计逻辑的行为，不能证明判断所有口误都正确、成片听感自然，或一段视频能在多久剪完。

原文作者给出的极限一小时制作经验也应留在个人经验这一层：我们没有复现它。对初次使用者，更合适的第一步是用一段短录屏查看删掉、保留和待审的内容，再决定是否扩大自动应用范围。

![小M沿着时间轴核对完整词与部分切口，保留审核记录后才交付成片](../../assets/images/oiloil-ai-video-four-skills-workflow-review-fig-02.png)

## 封面与分发，目前怎样衔接？

当前oil-cover默认提供3:4、4:3和16:9三种画幅，也允许只生成需要的子集。相比原文叙述的双比例流程，这是核对时看到的工具现状，不能混成同一版本的固定规格。

它有脚本和Agent自主两种模式。默认脚本用外部服务分析和生图，需要相应凭据；自主模式复用宿主的视觉及参考图生图能力，不要求额外的ZenMux密钥，但仍依赖宿主提供能力。没有额外密钥不等于所有模型调用没有费用。产品Logo另有商标与第三方资产说明，也不能从代码MIT许可推导素材统一授权。

video-publisher当前独立仓库是video-publisher-skill。它使用Ego Lite及ego-browser，需要Node.js 18及以上和已登录的目标平台，支持准备小红书、抖音、B站、视频号和YouTube草稿。这里的微信视频号不是微信公众号长文草稿接口。

默认流程停在最终发布前；有本次内容和具体平台的明确授权，才进入单独的最终发布路径。README同时保留了验收缺口：当前五平台同跑和部分恢复路径尚未完成完整线上回归。支持列表不等于本次已经替用户验证了五个平台。

我们只运行了原仓库的2项最终按钮守卫测试。它在Node vm内构造假页面与按钮，检查默认拦截、显式释放和重新启用守卫，2项通过。它不是实际网站测试，没有登录、上传或点击真实发布按钮。

封面：https://github.com/oil-oil/oil-cover
分发：https://github.com/oil-oil/video-publisher-skill

![小M把三种画幅和平台草稿分开核对，在最终发布按钮前把决定权交还给人](../../assets/images/oiloil-ai-video-four-skills-workflow-review-fig-03.png)

## 从哪个环节开始，最容易得到可用结果？

已有录屏和稳定表达习惯的人，可以从一段素材的审计与字幕流程开始，先检查交接产物是否明确。已经有一套剪辑工具的人，也不必为整套流程立即迁移工程，可以独立评估公开的成片剪辑、字幕或封面模块。

我们会把自动化拆成三个验收层：脚本在固定输入上是否正确、单个工具在真实素材上是否可用、整条链路在自己的账号与平台上是否闭环。本次仅覆盖部分脚本层，以及源码与接口核对，后两层仍需实践。

最值得带走的是让重复操作产出可查看的中间结果。创作者既不必守着所有后台步骤，也不必只相信一个“全部完成”的消息；可以直接回看剪辑提案、封面文件和平台草稿，确认这一期真正交付了什么。

相关阅读：https://blog.mushroom.cv/blog/wallstreet-explainer-agent-video-production-guide/

## 常见问题

### 四个Skill安装后就能自动出片吗？

不能这样推断。原文是个人工作区的协作方法；公开集合采用独立来源组织，部分个人规则不在清单内。App、模型服务、素材、登录状态和各阶段交接仍需要准备。

### Oil Studio是免费开源剪辑软件吗？

它的Agent Skill是MIT开源，桌面App是付费专有软件。当前Skill还列有Mac系统和App版本要求，二者要分别核对。

### 本次跑通了真实剪辑与多平台上传吗？

没有。本次抓取原文、核对四个公开仓库，并通过15项剪辑覆盖逻辑测试和2项假页面守卫测试，未使用真实素材、模型服务或平台账号。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Oil’s video workflow separates topic selection, editing, covers and draft distribution. Its useful pattern is reviewable handoffs between agents and the creator. Public skills cover parts of the process; the desktop app, model services, platform sessions and final review remain separate requirements.

## How do the four stages relate to the public repositories?

Oil 欧呦 described a personal workflow in Oil Book on November 29, 2026: topic judgment, Oil Studio recording/editing, covers and platform drafts, with writing and slides as extras. We used that account as a starting point for a public-source audit and our own handoff design, rather than reproducing the article.

Original: https://book.oiloil.org/blog/ai-video-workflow-4-skills
Collection: https://github.com/oil-oil/oil-media-skills

The current collection manifest lists eight independent skill sources and marks auto-publish pending. It uses submodules and skill links; an ordinary shallow clone does not populate every source. Its manifest does not list the personal topic-scoring and script rules described in the article, so the collection is not the author’s entire workspace.

A creator with historical content can build a topic ledger. Without that history, recording the reasoning and eventual outcome is more useful than treating a model score as a reliable audience forecast.

Source check November 30: collection f7d1e2eb, Studio skill 9f9f4746, cover 2a001b01 and publisher 64eda801, with full pins archived. We installed no third-party skills or app and accessed no creator accounts.

## Define the handoffs before automating the whole chain

Our proposed acceptance units are concrete outputs, not an “already handled” message. This is Mycelium Protocol’s synthesis of the interfaces, not a claim that the author ships a one-click supervisor.

| Stage | Handoff | Check before continuing |
|---|---|---|
| Topic | Audience, problem, demo goal and supporting data | Is the problem specific and demonstrable? |
| Recording/editing | Exact project, proposal, captions and exported file | Which source was used, were edits applied, and does the export play? |
| Covers | Approved title and aspect-specific files | Do they represent the content and fit the platforms? |
| Distribution | Platform drafts and separate receipts | Correct upload, account, metadata, cover and final-button state? |

This prevents a downstream agent from selecting an older, similarly named export. A minimal handoff record can contain the source, version, outputs, state and unresolved review items. It need not start as a complex scheduling system.

![Little M passes checked material packages between four workbenches and hands the draft to the creator](../../assets/images/oiloil-ai-video-four-skills-workflow-review-fig-01.png)

## What does the open Oil Studio skill provide?

The agent reads transcripts, audio and frames through oilstudio, then submits editing or zoom proposals for the app to validate and execute. It is instructed to use the CLI rather than modify .oilstudio package internals directly.

Current skill metadata is version 0.15.0 with minimum app version 0.3.44. The README requires Apple silicon and macOS 15 or later. The skill is MIT; the desktop app is proprietary paid software. Installing an instruction folder does not provide a free editing engine.

Editing and zoom proposals normally await app review, while caption corrections and chapters can apply immediately and remain undoable. Global auto-apply settings and some agent-recorded project flows differ. Record the actual mode so submitting a proposal is not mistaken for exporting an edited video.

The repository distinguishes on-device recognition from configured cloud recognition or narration. Open instructions do not establish that models, transcription and image generation are all offline or free.

Studio skill: https://github.com/oil-oil/oil-studio-skill
App: https://studio.oiloil.org/

## Reviewability is a better first check than editing speed

We ran all 15 tests in the original test_filler_coverage.py. They passed using constructed transcript candidates and time ranges. Cases cover complete versus partial word removal, conflicting decisions, low-confidence cuts, matching project/context fingerprints, and direct subprocess calls to the original script.

Two useful negative cases are that removing silence does not resolve spoken fillers, and cutting only part of a word is not complete removal. The CLI also refuses to overwrite an existing audit report silently.

These are fixed-input logic tests, not speech recognition or editing real footage. They do not prove every retake is identified correctly, the audio sounds natural or editing finishes within a particular time. We did not reproduce the author’s best-case one-hour production experience.

Start with a short recording and inspect what is cut, kept and marked for review before increasing automatic application.

![Little M reviews complete words and partial cuts on a timeline and preserves an audit record](../../assets/images/oiloil-ai-video-four-skills-workflow-review-fig-02.png)

## How do covers and distribution connect today?

Current oil-cover defaults to 3:4, 4:3 and 16:9, with optional subsets. That is the audited tool state, distinct from the article’s two-format workflow.

Script mode uses external analysis and image services with credentials. Agent-native mode uses the host’s vision and reference-image generation without an additional ZenMux key; it still requires those capabilities and does not establish zero model cost. Product logos have separate trademark and third-party asset notices.

The current publisher is the independent video-publisher-skill repository. It requires Ego Lite, ego-browser, Node.js 18+ and logged-in creator platforms. It prepares drafts for Xiaohongshu, Douyin, Bilibili, WeChat Channels and YouTube. WeChat Channels is a different surface from Official Account long-form drafts.

It stops before final publication by default. Explicit authorization for the current content and named platforms enables a separate final-publication path. Its README acknowledges that current five-platform runs and some recovery paths lack complete live regression coverage; listed support is not our validation of those sites.

We ran two original final-button guard tests. They construct fake elements and a fake page inside Node vm, checking blocking, explicit release and rearming. Both passed. No real site, login, upload or publication button was used.

Covers: https://github.com/oil-oil/oil-cover
Distribution: https://github.com/oil-oil/video-publisher-skill

![Little M checks three cover variants and platform drafts while leaving the final publication decision with a human](../../assets/images/oiloil-ai-video-four-skills-workflow-review-fig-03.png)

## Where should a creator start?

With recordings and an established speaking style, start by checking audit and caption outputs for one clip. If your existing editor already works, evaluate the independent video, subtitle or cover modules before migrating your projects.

We separate three validation levels: scripts on fixed inputs, individual tools on real material, and the complete workflow with your accounts and platforms. This review covers selected checks at the first level and source/interface inspection, not the latter two.

The useful outcome is inspectable intermediate work. A creator need not supervise every background operation or trust a single completion message: editing proposals, cover files and platform drafts show what was actually delivered.

Related: https://blog.mushroom.cv/blog/wallstreet-explainer-agent-video-production-guide/

## FAQ

### Does installing four skills automatically produce a finished video?

No. The article describes a personal workspace; the public collection has independent sources and omits some personal rules. App, model services, assets, sessions and stage handoffs still need configuration.

### Is Oil Studio a free open-source editor?

The agent skill is MIT, while the app is proprietary paid software with Mac and version requirements. Check these separately.

### Did this review complete real editing and multi-platform uploads?

No. We fetched the article, audited four repositories and passed 15 coverage-logic tests plus two fake-page guard tests. We used no real footage, model service or platform account.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
