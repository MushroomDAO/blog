---
title: "张滚滚AI技能树：八阶段怎样走到第一个小产品？"
titleEn: "Zhang Gungun's AI Course: Eight Stages to a Prototype"
description: "zhanggungun-ai-course收录107集中文AI入门动画课，分八阶段覆盖基础、工具使用、提示词、应用、知识库、自动化、智能体与编程。本文静态核对目录、练习源码和许可，解释借书示例的工程边界，并提供从阅读到需求、数据、异常处理和交接说明的学习路线，避免把看完短课等同于完成生产系统。"
descriptionEn: "Explore 107 Chinese AI lessons across eight stages, inspect prototype boundaries and content permissions, and turn introductory concepts into a clear product design."
wechatTitle: "张滚滚AI课：八阶段走到小产品"
wechatDigest: "107集中文短课怎样学？看懂练习边界，再把知识变成能交接的产品设计。"
pubDate: "2026-12-28"
updatedDate: "2026-12-28"
category: "Tech-News"
tags: ["AI Agent", "AI课程", "产品开发", "开源教育", "提示词工程"]
heroImage: "../../assets/images/rlhf-book-chinese-post-training-learning-guide-banner.jpg"
lastPublishedAt: "2026-12-28T13:50:02Z"
---

> **一句话结论**：张滚滚的AI技能树用107集中文短课串起八阶段入门路线，适合建立从AI使用到小工具开发的全局认识；真正的学习成果，应是一份能解释需求、数据、异常和交接方式的产品设计。

这套课程帮助初学者把零散的AI名词放进同一条学习路线，最后通过一个借书小工具理解软件怎样从想法变成可操作的页面。作者张滚滚将课程发布在 `zarockfat/zhanggungun-ai-course`，提供免费学习入口和原创程序源码。

仓库：https://github.com/zarockfat/zhanggungun-ai-course

学习首页：https://zarockfat.github.io/zhanggungun-ai-course/

本篇截至2026年12月28日，固定源码版本为 `d951997`。**仅做公开文档、目录元数据与少量练习源码的静态核对；未安装或运行模型、Agent、课程练习和实验，未下载或播放音视频。**

## 八阶段怎样衔接？

先把课程的承诺放在合适的尺度上。作者介绍，这107集动画总时长约3小时15分钟。若按这个估算平均，每集约1.8分钟，不含读讲稿、做练习和排错的时间。这更像一张中文入门地图，不能把播放时长直接换算成掌握工程技能所需的时间。

| 阶段 | 集数 | 主要方向 | 阅读后可以留下什么 |
| --- | --- | --- | --- |
| 认识AI | 01–10 | 模型、搜索、上下文、可靠性与信息边界 | 一张概念和风险清单 |
| 学会使用AI | 11–20 | 选工具、处理资料、查证与比较结果 | 一份任务需求说明 |
| 提示词工程 | 21–32 | 背景、目标、例子、格式与迭代 | 一份可解释的输入输出约定 |
| AI实际应用 | 33–65 | 办公、内容、学习与生活应用，含自媒体 | 一个明确场景的处理流程 |
| AI知识库 | 66–74 | 资料、检索、引用与访问范围 | 一份资料来源和更新说明 |
| AI自动化 | 75–85 | API、JSON、Webhook与流程组织 | 一张数据流和异常路径图 |
| AI智能体 | 86–96 | Agent、MCP、Skills与权限 | 一份工具权限和人工决策表 |
| 编程与产品开发 | 97–107 | 页面、版本、本地保存、排错与部署准备 | 一份原型设计和交接清单 |

前三列概括仓库目录，最后一列是本文建议的阅读产物，并非官方考核标准。第33–65集里的自媒体内容属于第四阶段，不应因为目录另起了小标题就算成第九阶段。

我更看重这条路线把“会提问”继续连接到“资料从哪里来”“流程如何运转”“结果怎样检查”。这些问题贯穿产品开发，而不只是在选择某个AI工具时才出现。

![课程八阶段按理解、应用组织和产品交付分组的原创学习地图](../../assets/images/zhanggungun-ai-course-eight-stage-product-guide-fig-01.jpg)

## 仓库实际提供了哪些材料？

我们对固定版本的文件树做了编号核对：

- 分集HTML页面107个，编号01–107连续。
- 讲稿107份、字幕107份，编号同样连续。
- 第11–107集有97张文本练习卡。
- 文件树列出107个MP4条目；本次只看元数据，没有下载、解码或核验视频内容。

这证明了相关文件与编号的存在，不等于证明每个视频、播放器功能和外部软件操作都已经逐项测试。作者所写的总时长、配音方式与观看体验，仍属于项目说明中的信息。

README介绍，网页有学习进度、导出功能和五个本地练习入口。首页源码中可以看到用 `localStorage` 保存进度和导出数据的逻辑。它适合个人浏览器里的学习记录，但不能据此推断有跨设备账号同步或团队学习管理能力。清除站点数据、换浏览器以后，记录的保留还取决于备份与恢复方式。

基础学习不要求先安装一个Skill。至于延伸练习里出现的AI服务、Coze、Dify、n8n或开发环境，则是另外的工具选择，可能涉及账号、配置和费用。课程可免费阅读，不代表所有外部服务也能免费使用。

## 做出借书按钮，离AI产品还有多远？

第八阶段的价值，是用很小的例子暴露软件状态问题。我们静态查看了三个HTML示例：

| 示例 | 源码体现的教学重点 | 仍需另外考虑的能力 |
| --- | --- | --- |
| 基础借书卡 | 在页面内维护数量，借完后限制继续操作；刷新回到初始值 | 持久记录与跨设备使用 |
| 第104集页面 | 使用IndexedDB保存本机练习记录，处理读取与写入状态 | 多人共享、服务端一致性与恢复策略 |
| 第105集页面 | 并列展示直接扣减和先检查余量的两种逻辑 | 真实系统的并发、权限与完整业务规则 |

这些小页面本身不是LLM推理服务，也不等于课程交付了一套生产级AI应用后端。这个区别很重要：先用普通程序把确定规则说明白，才能看清哪些部分确实需要AI。

例如，一个工具显示“还剩几本”，首先要解决状态从哪里读取、谁能修改、失败时如何提示。加上模型对话，并不会自动补齐这些能力。反过来，一个规则清楚、结果可检查的小工具，即使没有模型参与，也可以成为学习产品开发的好起点。

以上是源码结构判断，不是本次浏览器运行、数据库测试或隐私审计的结果。我们没有执行这些页面，也没有据此承诺它们在所有浏览器中都能正常工作。

![把页面动作、本机保存和共享产品服务区分开的工程边界示意图](../../assets/images/zhanggungun-ai-course-eight-stage-product-guide-fig-02.jpg)

## 怎样学，才不会只剩一串看过的标题？

可以用一个自己的小问题贯穿阅读。例如“社区活动报名登记”，不用沿用课程的借书场景。下面是一份本文提出的设计作业，未在本次研究中实施，也不需要先运行模型来完成。

先写清楚使用者和目标：是参与者查看名额，还是组织者汇总报名？再明确输入字段、人数上限、取消规则，以及谁能看到名单。把这些约定写下来，比一开始就要求助手“做一个完整系统”更容易发现歧义。

读到知识库和自动化阶段时，补充两张图：一张标记规则文档的来源、适用时间和更新人；另一张画出提交、检查、记录和通知的顺序。对于重复提交、信息缺失、名额已满和提交失败，分别写出预期结果。这里是在定义系统，不是在宣称已经验证了某个模型的表现。

读到Agent阶段，再判断是否需要模型自由选择下一步。固定校验可以保持为普通规则；需要整理说明或回答活动问题的部分，才值得讨论AI能力。对任何可能修改记录或发出通知的动作，写明权限和负责人，避免把“能生成文字”直接当成“可以自动执行”。

最后收束成四份交接材料：

1. 一页需求：服务谁、解决什么、暂不处理哪些问题。
2. 一张数据表：字段含义、来源、访问范围和保存位置。
3. 一组预期行为：正常、重复、缺失、取消、失败分别应发生什么。
4. 一张交接卡：版本、已知限制、负责人，以及未来实施前还需确认的资源。

这些材料能帮助下一位开发者理解取舍。将来是否实现、使用哪个模型、接入什么外部系统，可以作为独立决定；本次课程调研没有替用户做这些实验或接入。

![从场景说明到数据规则、预期行为和交接材料的原创设计路线](../../assets/images/zhanggungun-ai-course-eight-stage-product-guide-fig-03.jpg)

## 代码MIT，是否等于整套课程都能转载？

不能这样理解。仓库的NOTICE明确区分了两类内容：原创网页、播放器、动画渲染器、页面生成脚本和练习程序代码采用MIT；课程视频、讲稿、字幕、课件、插图、讲师形象与配音可免费学习、观看和下载，但代码许可不涵盖这些内容的独立转载、重新打包发行、商业使用或对作者形象的授权。

因此，分享仓库或分集链接，与把课程视频或讲稿打包放到自己的平台，是不同的使用方式。需要超出NOTICE所述范围使用时，应联系权利人确认。本文采用自己的分析和静态示意图，没有转载课程视频、讲稿、字幕或讲师形象。

许可说明：https://github.com/zarockfat/zhanggungun-ai-course/blob/d9519970173c3362e0f85c1a6b805952e89da929/NOTICE.md

## 适合谁继续读？

完全陌生的读者，可以从基础阶段建立词汇，再按眼前任务选择应用内容。已经会使用聊天工具的人，可以重点比较提示词、资料检索和自动化之间的区别。已有软件经验的人，则更适合借目录发现概念空缺，把短课当作索引，继续查一手文档。

若想进一步进入模型、视觉、音频或机器人等方向，可参考本站的Hugging Face课程地图。两套材料定位不同：这套中文短课帮助建立全局认识，专业课程再展开特定领域的理论与实现。

https://blog.mushroom.cv/blog/hugging-face-learn-free-courses-learning-map/

## 常见问题

### 必须先安装课程里的AI工具吗？

阅读目录和讲稿不需要先安装Skill。外部平台练习可能有自己的账号和开发环境要求。本篇没有替读者安装任何课程工具，也没有运行模型或Agent。

### 三小时多就能做出成熟AI产品吗？

不能由视频总时长得出这个结论。约3小时15分钟是作者给出的观看时长；理解需求、整理数据、实现功能和验证交付通常还需要额外工作，课程的小示例也不覆盖完整生产系统。

### 学习记录和本地保存等于云同步吗？

不等于。首页进度使用浏览器本地存储，第104集示例使用本机IndexedDB。静态源码未证明跨设备同步或多人共享，使用时需要分别理解本地记录、备份和共享服务。

## 来源与核对范围

仓库：https://github.com/zarockfat/zhanggungun-ai-course

学习首页：https://zarockfat.github.io/zhanggungun-ai-course/

固定版本说明：https://github.com/zarockfat/zhanggungun-ai-course/blob/d9519970173c3362e0f85c1a6b805952e89da929/README.md

本次阅读README、LICENSE、NOTICE、课程目录、练习资料说明，以及三个小型HTML练习源码；文件编号来自固定提交的树元数据。首页仅获取静态HTML，没有执行页面脚本。未逐集观看或审计课程，未核验所有外部资料链接，未下载MP4、字幕包或课程压缩包，未运行检查脚本、动画渲染器、模型、课程实验或智能体流程。封面复用已有合格学习主题图片，正文三图为原创静态示意。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Zhang Gungun's AI Skill Tree organizes 107 short Chinese lessons into eight stages. Use it as an introductory map, then turn concepts into a product design with explicit data, expected behaviour and ownership.

The course connects AI basics, practical use, prompting, knowledge bases, automation, agents and introductory programming. Its final stage uses a small book-borrowing interface to explain software behaviour. The project is published by Zhang Gungun as `zarockfat/zhanggungun-ai-course`.

https://github.com/zarockfat/zhanggungun-ai-course

https://zarockfat.github.io/zhanggungun-ai-course/

We reviewed public documentation, repository metadata and selected exercise source at commit `d951997` on December 28, 2026. No model, agent, course exercise or experiment was installed or run. No source audio or video was downloaded or played.

## How do the eight stages fit together?

| Stage | Lessons | Main focus |
| --- | --- | --- |
| Understanding AI | 01–10 | Concepts, reliability and information boundaries |
| Using AI | 11–20 | Tool choice, documents and checking results |
| Prompt engineering | 21–32 | Context, goals, examples, format and iteration |
| Practical applications | 33–65 | Work, content, learning and daily-life scenarios |
| Knowledge bases | 66–74 | Sources, retrieval, citations and access |
| Automation | 75–85 | APIs, JSON, webhooks and workflow structure |
| Agents | 86–96 | Tools, MCP, skills and permissions |
| Programming and products | 97–107 | Interfaces, versions, local persistence and delivery preparation |

The author estimates roughly three hours and fifteen minutes of video. That averages about 1.8 minutes per lesson, excluding reading, practice and troubleshooting. It establishes the scale of an introduction, not a promise of engineering proficiency in one afternoon.

The useful progression is from asking for an answer to understanding where its information comes from, how work moves through a system, and how a result can be checked.

![An original map grouping the course into understanding, application structure and delivery](../../assets/images/zhanggungun-ai-course-eight-stage-product-guide-fig-01.jpg)

## What did the static inventory establish?

The pinned tree contains 107 numbered lesson pages, 107 transcripts and 107 subtitle files, with continuous numbering from01 to107. Exercise cards run from11 to107, giving97 text cards. There are also107 MP4 entries in the tree; we inspected metadata only, not the media files or their integrity.

The README describes five local practice tools and learning-progress export. The homepage source contains browser-local progress storage and export logic. That does not establish account-based synchronization, shared classroom management or cross-device recovery.

Reading the material does not require installing a skill. Extended work involving external AI services, automation platforms or development tools can have separate account, configuration and cost requirements.

## What does the prototype teach, and what does it omit?

Three small HTML examples illustrate different kinds of state:

- The basic borrowing card keeps its count in page memory and resets on refresh.
- Lesson104 uses IndexedDB for local exercise records and handles database operations.
- Lesson105 contrasts unconditional decrementing with a guard on the available count.

These examples are not LLM inference services. They do not establish a shared production backend, multi-user consistency, permissions or recovery procedures. We reached these conclusions by reading source, without executing the pages or auditing browser compatibility and privacy.

This distinction is useful for product thinking. Before adding an AI interface, a developer still needs to decide where state lives, who may change it and what happens when an operation fails. A small deterministic tool can make those questions easier to understand.

![Separating page behaviour, local persistence and a shared product service](../../assets/images/zhanggungun-ai-course-eight-stage-product-guide-fig-02.jpg)

## Turn the reading into a design someone can continue

Here is our proposed learning exercise, not a course assignment we executed: design a community-event registration tool.

Define its user and purpose first. Record field meanings, capacity limits, cancellation rules and who may view the list. During the knowledge-base and automation stages, add source ownership and a data-flow diagram. Specify expected outcomes for duplicates, missing information, full capacity and failed submissions.

At the agent stage, ask where flexible model decisions would actually help. Fixed validation rules can remain ordinary program logic. Any action that changes records or sends a notification needs explicit authority and ownership.

Finish with four documents: a one-page requirement, a data dictionary, expected behaviour for normal and exceptional cases, and a handover note with versions, limits and responsible people. Implementation, provider choice and external integrations remain separate decisions. None were carried out during this review.

![A proposed design path from a use case to data rules, expected behaviour and handover](../../assets/images/zhanggungun-ai-course-eight-stage-product-guide-fig-03.jpg)

## Does MIT cover the videos and teaching materials?

The repository's NOTICE distinguishes original program code from course media. Original website, player, animation-renderer, generation-script and exercise code uses MIT. Videos, transcripts, subtitles, slides, illustrations, the instructor's likeness and voice are available for free learning and download, but the code license does not grant their independent redistribution, repackaging, commercial use or likeness rights.

Share the project or lesson links rather than assuming that the course can be republished as your own bundle. Confirm uses outside the stated permission with the rights holder. This article uses original analysis and static diagrams, without republishing the course media, scripts or instructor artwork.

https://github.com/zarockfat/zhanggungun-ai-course/blob/d9519970173c3362e0f85c1a6b805952e89da929/NOTICE.md

For deeper domain study after this introductory map, see our Hugging Face Learn guide:

https://blog.mushroom.cv/blog/hugging-face-learn-free-courses-learning-map/

## FAQ

### Must I install the course's AI tools first?

No installation is needed to read its catalog and transcripts. External exercises can have their own account and environment requirements. No course tools, models or agents were installed for this review.

### Does the stated video duration establish product readiness?

No. The author's approximate viewing time excludes the work of understanding requirements, organizing data, implementing behaviour and preparing delivery. Small teaching examples do not cover a complete production system.

### Is local persistence the same as cloud synchronization?

No. Homepage progress is stored in the browser, and the inspected persistence example uses local IndexedDB. The reviewed source does not establish shared or cross-device storage.

## Sources and limits

https://github.com/zarockfat/zhanggungun-ai-course

https://zarockfat.github.io/zhanggungun-ai-course/

https://github.com/zarockfat/zhanggungun-ai-course/blob/d9519970173c3362e0f85c1a6b805952e89da929/README.md

Scope: pinned README, license and notice, catalog and resource guide, three small HTML exercises, tree numbering and static homepage HTML. No full lesson-by-lesson or external-link audit, page-script execution, media playback, archive download, check-script or animation-renderer run, model experiment or agent workflow. Artwork uses an existing qualified learning-themed banner and three original static diagrams.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
