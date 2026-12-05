---
title: "LearnGraph：学习证据怎样改变掌握状态？"
titleEn: "LearnGraph: How Evidence Changes Learning State"
description: "LearnGraph 围绕目标生成知识路线，再把对话、资料和练习连接到学习证据与状态更新。本文固定开源版本，核对证据投影和阅读进度分离逻辑，运行15项原有测试与7个合成数据库场景，解释成长星级、当前掌握度和复习状态的差别，同时说明早期产品、自托管部署与模型评分的边界，避免把状态变绿直接当作学习效果。"
descriptionEn: "LearnGraph links goals, graphs and practice evidence. We test learning-state projection and separate reading progress from mastery and educational efficacy."
wechatTitle: "LearnGraph：学习证据怎样回写图谱"
wechatDigest: "阅读进度、成长星级与当前掌握状态是三件事；用本地测试看证据怎样改变图谱。"
pubDate: "2026-12-05"
updatedDate: "2026-12-05"
category: "Tech-News"
tags: ["LearnGraph", "knowledge graph", "AI教育", "learning analytics", "agent skills"]
heroImage: "../../assets/images/learngraph-evidence-driven-learning-state-review-banner.jpg"
lastPublishedAt: "2026-12-05T13:16:55Z"
---

> **一句话结论**：LearnGraph 想把目标、知识路线、对话和练习接成可持续更新的学习过程；固定版本中确实有证据记录和状态重算逻辑，但图谱状态、成长星级与真实掌握能力仍需分开看。

## 对应的是哪个 LearnGraph？

与你描述一致的是 `SunnyBoy-y/LearnGraph`，一个 MIT 许可的自托管学习平台。本次固定提交 `928bdcd1b9fca02734af53ae561ba69145033f37`，根版本为 `v0.7`，后端包版本为 `0.7.0`。它与其他同名学习项目不是同一套实现，不能把同名仓库的特性拼过来。

仓库：https://github.com/SunnyBoy-y/LearnGraph
固定版本：https://github.com/SunnyBoy-y/LearnGraph/tree/928bdcd1b9fca02734af53ae561ba69145033f37

README 的流程是：说出目标，审核生成的知识图谱；围绕节点对话、读资料、做练习或实践；记录证据，更新能力状态并给出下一步建议。项目还包括 Agent、记忆、语音和 Android 客户端。作者明确标注它处于早期开发阶段，请勿用于生产环境。

## “会生长”怎样落到代码里？

关键不是给一组知识点画线，而是把后续学习活动与节点关联。当前代码有 `/api/v1/learning/evidence` 写入入口，证据包含节点、来源、结果、难度、辅助程度、分数和置信信息，再交给事件记录与状态投影逻辑处理。

这条链路让状态更新有可检查的依据：哪些证据被计入、哪些已失效、当前错误记录是什么、何时需要复习。它并不意味着每次聊天都会自动变成可靠能力证明；证据如何产生、评分是否可信，仍决定了最终状态是否有参考价值。

![小M沿学习路线完成练习，把结果卡带回对应的图谱节点](../../assets/images/learngraph-evidence-driven-learning-state-review-fig-01.png)

## 阅读进度、成长星级和掌握状态为何要分开？

这是源码里最值得留意的区别。资料阅读记录可以保存看到哪页、访问过哪些单元；练习完成情况又有自己的记录。阅读条推进，不会直接把节点的成长星级一起抬高。

成长星级主要表达累计的学习里程碑。按 `MasteryService` 的注释设计，成长星级记录累计里程碑；`LearningStateProjector` 则根据当前有效证据重算状态，允许出现 `weak`、`learning`、`familiar`、`mastered` 和 `needs_review` 等变化。因此，星级没下降与当前需要补课可以同时成立。

| 看见的信号 | 它主要记录什么 | 不应该直接推断什么 |
|---|---|---|
| 阅读进度 | 页码、访问单元、阅读位置 | 已能独立应用知识 |
| 练习记录 | 回答、结果、反馈及练习活动 | 对该领域的长期稳定掌握 |
| 成长星级 | 按规则累计的学习里程碑 | 当前能力只会上升 |
| 掌握状态 | 当前有效证据的算法投影 | 经校准的心理测量结论 |

核心实现：
https://github.com/SunnyBoy-y/LearnGraph/blob/928bdcd1b9fca02734af53ae561ba69145033f37/backend/app/services/learning_state.py
https://github.com/SunnyBoy-y/LearnGraph/blob/928bdcd1b9fca02734af53ae561ba69145033f37/backend/app/services/mastery.py

![小M调整阅读书签，旁边的练习记录和能力指示保持独立](../../assets/images/learngraph-evidence-driven-learning-state-review-fig-02.png)

## 证据怎样影响当前状态？

固定版本的状态投影会筛选有效证据，再综合置信度、难度、辅助程度与结果分数。待审核的正向记录不会直接计入；系统判定的练习错答则有专门路径，即使未按一般正向流程审核，也会影响薄弱状态与错误记录，避免只积累成功而忽略失败。

同一组已存证据再次重算，不应被当成新增学习；失效的证据会被排除。达到熟悉或掌握条件后，较长时间没有新评估，也可能转为 `needs_review`。这些都是产品中的规则，不是已经证明适用于所有人群、学科和时间跨度的学习科学模型。

尤其要注意界面的“置信度”：这里它与累计证据权重有关，并不是经过独立校准的“你真正学会的概率”。如果上游把一道题判错，或者把低质量内容写成高置信证据，后面的状态计算再确定，也无法自动修正输入事实。`accepted` 也是系统中的处理状态，不能直接当成独立教师审核的认证。

## 本次在本地验证了哪些部分？

Mycelium Protocol 在隔离克隆与临时数据库中完成两组检查，没有接入私人工作区，也没有调用外部模型。

第一组是仓库原有的 3 个聚焦测试文件，共 15 项通过。范围包括资料阅读与掌握进度分离、工作区上下文、旧学习包下线保护以及图谱恢复相关回归；这不是前后端全仓测试。

第二组是 7 个合成 SQLite 服务层场景：直接写入可控证据，调用原始 `LearningStateProjector`，观察真实数据库投影结果。没有用假的投影函数代替原实现，但也没有通过 HTTP 验证登录、授权或证据入口幂等性。

| 合成场景 | 实际观察 |
|---|---|
| 尚无证据 | `unseen`，计入 0 条 |
| 一条系统练习错答 | `weak`，保留错误记录 |
| 加入待审核的正向记录 | 未计入，仍为 `weak` |
| 加入四条已接受的正确记录 | `mastered`，共计入 5 条证据 |
| 对相同证据再次重算 | 分数、证据数量与来源集合不变 |
| 将正向证据标记失效 | 排除这些记录，回到 `weak` |
| 恢复正向记录，并将评估时间设为 21 天前 | `needs_review` |

这些结果验证了规则如何处理数据库里的记录，不是一次真人学习实验。我们没有测试真实模型生成路线的质量、题目与答案准确率、长期学习提升、Android、实时语音或完整 Docker 部署，也没有声称完成安全审计。

![小M保留成长徽章，同时根据新错题和时间提醒重新安排复习](../../assets/images/learngraph-evidence-driven-learning-state-review-fig-03.png)

## 旧文档里的七步“学习包”还算当前功能吗？

不能只看旧设计稿。仓库在 2026 年 11 月 13 日的下线说明里明确：独立学习包页面、内容准备入口和自动构建轮询已退出生产入口；旧数据保留，练习、测评与复习改走现有练习中心。当前代码保留历史实现，不代表它还在默认用户流程里运行。

这也解释了为什么研究这种快速演进的项目时，要同时看路由、队列和退役文档，而不只摘抄一个曾经很完整的功能设计。本次没有把历史七阶段教学包生成描述成当前可用的一键流水线。

下线说明：https://github.com/SunnyBoy-y/LearnGraph/blob/928bdcd1b9fca02734af53ae561ba69145033f37/docs/learning-package-retirement.md

## 自托管之后，还需要准备什么？

作者提供 Docker Compose 和源码开发入口。README 列出的主体是 React 前端、FastAPI 后端、默认 SQLite 数据及 Docker 沙箱；模型和工具供应商需要工作区配置，沙箱默认断网并有单独的授权边界。这些部署说明不等于本次已完成全套部署验证。

自托管也不能直接理解为全部推理离线。README 明确，当前实时语音适配包括阿里 DashScope 和火山引擎 TTS，音频会发送到对应云服务；对话模型的网络路径同样取决于配置。本次没有启用这些服务或产生相关费用。

我的判断是，它更值得作为“学习活动如何形成可追溯状态”的开源样本来看。若要判断它能否帮助自己学习，先选一个范围小、答案能核查的目标，检查路线、先修关系和几道独立练习，再观察证据与下一步建议是否合理，而不是只看节点是否变绿。

相关记忆工具边界：https://blog.mushroom.cv/blog/knowledge-compiler-okf-local-memory-offline-boundaries/

## 常见问题

### 看完资料就会提高掌握度吗？

阅读进度与掌握指标是分开的，阅读到某一页不等于能够独立完成练习。原有测试也检查了阅读记录更新不会直接改变成长星级，能力状态还需看被计入的学习证据。

### 成长星级不下降，为什么还会提示薄弱或复习？

成长星级记录累计里程碑，当前掌握状态则会根据有效证据、错误与评估时间重新计算。两者目的不同，不能把星级看成永不退步的能力证明。

### 这些测试能证明平台提高学习成绩吗？

不能。15 项原测试和 7 个合成数据库场景验证的是代码行为，没有评估真实模型评分、真人学习效果或长期保留率。项目本身也仍处于早期开发阶段。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。归档的第三方源码与文档保留原 MIT 许可及第三方声明；封面和小M插图为独立创作。

<!--EN-->

> **TL;DR**: LearnGraph connects goals, learning routes, conversations and practice with evidence-backed state updates. The pinned implementation has real evidence and projection logic, while reading progress, accumulated milestones and actual learning ability remain different signals.

## Which LearnGraph is this?

The description matches `SunnyBoy-y/LearnGraph`, an MIT-licensed self-hosted learning platform. We pinned commit `928bdcd1b9fca02734af53ae561ba69145033f37`; the root version is `v0.7` and the backend package is `0.7.0`. Other projects share the name, so their features should not be combined with this implementation.

Repository: https://github.com/SunnyBoy-y/LearnGraph
Pinned source: https://github.com/SunnyBoy-y/LearnGraph/tree/928bdcd1b9fca02734af53ae561ba69145033f37

The README describes a loop: state a goal, review the generated graph, study through node-linked conversations, sources and practice, then record evidence and update the next steps. It also documents agents, memory, voice and an Android client. The author explicitly labels the project early development and advises against production use.

## How does the learning loop reach the code?

The current `/api/v1/learning/evidence` endpoint accepts node-linked evidence with source, result, difficulty, assistance, score and confidence information. Event recording and a learning-state projector then make the update inspectable.

That is more substantive than displaying a graph: the system can identify counted evidence, invalidated records, misconceptions and review timing. It does not establish that every conversation is a reliable assessment. The quality of the incoming evidence and grading still determines the usefulness of the state.

![Little M completes practice along a learning route and returns evidence to the corresponding node](../../assets/images/learngraph-evidence-driven-learning-state-review-fig-01.png)

## Why separate reading, growth stars and current mastery?

Reading records track positions and visited units. Practice has its own answers and feedback. Advancing a reading indicator does not automatically raise the growth-star milestone.

`MasteryService` describes growth stars as accumulated milestones. `LearningStateProjector` recalculates current state from eligible evidence, allowing labels such as weak, learning, familiar, mastered and needs_review. A preserved milestone can therefore coexist with a current need for remediation.

| Signal | Main meaning | Unsupported shortcut |
|---|---|---|
| Reading progress | Position and visited material | Independent application of knowledge |
| Practice records | Answers, outcomes and feedback | Stable long-term mastery |
| Growth stars | Accumulated rule-based milestones | Ability can only increase |
| Current learning state | Projection of currently eligible evidence | A calibrated psychometric conclusion |

Core implementations:
https://github.com/SunnyBoy-y/LearnGraph/blob/928bdcd1b9fca02734af53ae561ba69145033f37/backend/app/services/learning_state.py
https://github.com/SunnyBoy-y/LearnGraph/blob/928bdcd1b9fca02734af53ae561ba69145033f37/backend/app/services/mastery.py

![Little M moves a reading bookmark while keeping practice records and the ability indicator separate](../../assets/images/learngraph-evidence-driven-learning-state-review-fig-02.png)

## How does evidence affect state?

The pinned projector filters active evidence and combines confidence, difficulty, assistance and result scores. Pending positive evidence is excluded. Automatically evaluated incorrect exercise answers have a specific inclusion path, so failures can affect weakness and misconception records instead of disappearing behind success-only history.

Rebuilding the same stored evidence should not create new learning facts. Invalidated records are excluded. Familiar or mastered states can also become needs_review after an assessment becomes stale. These are implemented product rules, not proof that the weighting and intervals are educationally valid for every subject and population.

The confidence field is particularly easy to overread: it derives from accumulated evidence weight here, rather than an independently calibrated probability of genuine understanding. Deterministic downstream calculations cannot repair an incorrectly graded or overstated upstream observation. An accepted status is also a processing state, rather than independent teacher certification.

## What did we test?

Mycelium Protocol used an isolated clone and disposable databases, without a private workspace or external model calls.

Three original focused test files passed all 15 tests. They cover separation of reading and mastery progress, workspace context, retired-package protections and graph-recovery regressions. This is not the complete backend or frontend suite.

A separate seven-scenario SQLite smoke inserted synthetic evidence and invoked the original `LearningStateProjector`. The real service and database were used, but this was not HTTP authentication, authorization or ingestion-idempotency testing.

| Synthetic scenario | Observed state |
|---|---|
| No evidence | unseen, zero counted records |
| One automatically evaluated wrong exercise | weak, with a misconception record |
| Add pending positive evidence | Excluded; state remains weak |
| Add four accepted correct records | mastered, five records counted |
| Rebuild the same evidence | Same score, count and source set |
| Invalidate the positive records | Excluded; state returns to weak |
| Restore positives and move assessment times 21 days into the past | needs_review |

This checks how code handles controlled records. We did not evaluate real route generation, model grading, learning gains, Android, realtime voice or a complete Docker deployment. It is not a security audit or a study of students.

![Little M keeps a growth badge while using new mistakes and time reminders to revisit learning](../../assets/images/learngraph-evidence-driven-learning-state-review-fig-03.png)

## Is the older seven-stage learning-package workflow current?

Historical documentation needs care. The repository's November 13, 2026 retirement note removes the separate learning-package pages, content-preparation entry points and automatic-build polling from production routes. Historical data remains; explanations use ordinary conversations and practice, assessment and review use the existing practice center.

Retained source files do not establish an active default feature. We checked the retirement boundary rather than describing the old seven-stage package design as a currently available one-click pipeline.

Retirement note: https://github.com/SunnyBoy-y/LearnGraph/blob/928bdcd1b9fca02734af53ae561ba69145033f37/docs/learning-package-retirement.md

## What does self-hosting require?

The author provides Docker Compose and source-development paths. The documented stack combines React, FastAPI, SQLite by default and a Docker sandbox. Model and tool providers require workspace configuration; sandbox networking has a separate authorization boundary. These are deployment instructions, rather than a full deployment acceptance test performed here.

Self-hosting is also distinct from offline inference. The README identifies DashScope and Volcengine TTS voice integrations and says audio reaches those cloud providers. Dialogue-model traffic depends on configuration as well. We did not activate these services or incur model or voice costs.

Our assessment is that LearnGraph is an interesting open-source example of turning learning activity into inspectable state. To judge personal usefulness, choose a small goal with checkable answers, inspect the route and prerequisites, try independent exercises, then review the evidence and suggested next steps. A green node alone is insufficient.

Related memory-tool boundaries: https://blog.mushroom.cv/blog/knowledge-compiler-okf-local-memory-offline-boundaries/

## FAQ

### Does finishing a document prove mastery?

No. Reading progress is separate from mastery-related records. The original tests verify that updating reading state does not directly change growth stars; current ability depends on the evidence that is actually counted.

### Why can a node need review if growth stars stay?

Stars preserve accumulated milestones, while current state is recalculated using eligible evidence, errors and assessment time. They serve different purposes; stars are not proof that ability never declines.

### Do the tests prove improved educational outcomes?

No. The 15 original tests and seven synthetic database scenarios check software behavior. They do not measure real grading quality, student outcomes or long-term retention. The project remains early-stage.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted. Archived upstream code and documentation retain MIT licensing and third-party notices. The cover and Little M illustrations are independent creations.
