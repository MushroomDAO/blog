---
title: "RSI Paper Tracking：把论文追踪变成可追溯的阅读记录"
titleEn: "RSI Paper Tracking: A Guide to Reading the Evidence"
description: "介绍 Relaxed-System-Lab 的 RSI Paper Tracking：日报归档、人工精读索引及跟踪与总结提示词材料。依据固定提交核对文件数量和交付边界，说明怎样区分报告日期、论文版本、作者实验与独立复现，并建立自己的证据阅读卡；仅作静态资料研究。"
descriptionEn: "Explore RSI Paper Tracking's reports, summaries and prompt materials, with a practical reading card for source dates, improvement claims and evidence boundaries."
wechatTitle: "RSI论文追踪：从目录走向证据"
wechatDigest: "这份公开资料库提供日报、精读摘要和提示词材料；真正值得学习的是如何追溯原文、限定改进结论。"
pubDate: "2026-12-27"
updatedDate: "2026-12-27"
category: "Tech-News"
tags: ["Agent", "论文阅读", "RSI", "递归自我改进", "工程实践"]
heroImage: "../../assets/images/openrsi-index-research-agent-benchmark-guide-banner.jpg"
lastPublishedAt: "2026-12-27T06:04:16Z"
---

> **一句话结论**：RSI Paper Tracking 把递归自我改进研究整理成日报、精读摘要与提示词材料，适合用来发现线索；阅读时仍要回到原文，确认究竟什么在改进、证据能支持多大的结论。

仓库：https://github.com/Relaxed-System-Lab/RSI-Paper-Tracking

本次先用 Jina Reader 抓取网页，再按提交 `e960946aee4c3b0b7f627d9a8d7d6089a3de99b7` 核对 README、文件树、跟踪模板、摘要 skill 文档、人工索引与最新一份日报。仅作静态资料研究，没有安装该 skill、创建定时任务、运行仓库代码或实验模型，也没有逐篇复核全部论文结论。

## 仓库实际交付了什么？

它的主要交付是文献整理材料，而不是一个已经替你运行的 RSI 系统。固定提交中可以数到 67 个日期命名的日报 Markdown 文件，以及 28 个论文摘要 Markdown 文件；人工索引 README 和占位文件未计入后一个数字。

![资料组织示意：日报、论文摘要与提示词材料承担不同的阅读职责](../../assets/images/rsi-paper-tracking-reading-evidence-guide-fig-01.jpg)

| 入口 | 当前材料 | 适合怎么用 |
| --- | --- | --- |
| `auto_daily_update/` | 日期命名的研究报告 | 发现新增线索与材料变化 |
| `manually_checked_paper/` | 人工整理的论文索引与摘要 | 选择值得深入阅读的主题 |
| `track_RSI_paper_scheduled_task_template.md` | 日常跟踪提示词模板 | 参考报告结构与覆盖说明 |
| `summerize_RSI_paper_skill/` | 论文总结 skill 及参考材料 | 参考单篇论文的提问方式 |

这些数字描述文件库存，不代表 67 次任务已经核验执行成功，或者 28 篇论文已经独立复现。作者也在 README 中说明，人工集合反映个人研究兴趣，并非完整综述或排行榜。

## 先分清：日报日期、论文日期和发现日期

最新的 `2026-12-27.md` 日报明确说明，其中列举的是对较早预印本的首次阅读，并不是这些论文都在 12 月 27 日发表。这是读研究雷达时很值得保留的区分。

一篇论文可能先发布预印本，随后修订，再公布代码或数据，最后才被某份日报发现。对同一研究，这些都可以是真实的新事件，但含义不同。把它们全部写成“今日新论文”，会使旧工作反复看起来像新突破。

建议自己的笔记分别保存原始发表日期、当前版本日期、代码或数据发布状态，以及首次记录日期。原文若有 UTC 时间，报告又按其他时区归档，也保留来源时间，避免只靠文件名推断先后。

报告没有覆盖到某个来源时，也只能说明覆盖不完整。不能把“没有查到新条目”改写为“这个方向没有新研究”。这条原则同样适用于使用任何自动摘要或信息雷达。

## 一张阅读卡，先回答四个问题

RSI 论文容易共享“进化”“反思”“自我改进”等词，却修改完全不同的东西。下面是本文建议的简化阅读卡，用于整理证据，不是模型实验操作流程。

![阅读卡：明确变化对象、保留状态、选择机制和证据范围](../../assets/images/rsi-paper-tracking-reading-evidence-guide-fig-02.jpg)

| 问题 | 笔记应当写清楚什么 |
| --- | --- |
| 改变了什么？ | 是模型权重、提示词、代码、记忆、工具选择，还是任务生成器？ |
| 什么留到下一轮？ | 保留哪个文件、状态或参数，下一轮何时读取，哪些内容会重置？ |
| 根据什么保留修改？ | 反馈从哪里来，谁能看到，什么规则决定接受或丢弃候选？ |
| 哪份证据支持结论？ | 原文位置、比较对象、数据划分、预算及未解决的限制。 |

例如，一个系统修正了当前答案，但没有把任何变化保留给未来任务，就应先描述为本次解答的修订。另一个系统更新了可复用说明，则可以进一步追问：后续任务是否真的使用了它，报告的结果是否足以说明这种保留有益。

如果系统宣称连“改进方法本身”也会进化，还需要辨认哪条选择或更新规则发生变化。仅有多轮调用、更多候选或更长推理，并不能单独回答这个问题。笔记应当明确机制与证据之间尚缺什么。

## 怎样使用摘要，而不把摘要当作最终证据？

最有效的用法是把摘要当成阅读导航：先找贡献和比较对象，再打开对应方法、图表或附录。需要写入自己的结论时，记录实际看过的位置，而不是只保留一个论文标题和一个提升百分比。

![证据整理流程：发现条目、检查一手材料、形成有限定条件的结论](../../assets/images/rsi-paper-tracking-reading-evidence-guide-fig-03.jpg)

一种简单的记录方式，是为每条重要判断附上证据状态：只看到摘要、读过方法、核对过作者报告的结果，或存在独立复现记录。这些状态各有用途，但不能互相替代。本文对仓库的结构核对，也不等于替其中全部研究完成了论文审稿。

对数字尤其要带上比较条件：用什么基线，在哪个数据划分，给了多少资源，结果来自多少次运行，是否排除了失败候选的成本。若原文没有交代，就保留“未说明”，不替作者填空。

同样，公开了代码链接、仓库里有文件、能够实际运行，以及效果已被复现，是不同层面的陈述。本文没有安装或运行这些研究，因而不对它们作运行可用性或性能保证。

## 模板和 skill 的边界也应写进笔记

仓库提供的是提示词和 skill 目录。复制一份模板，不会自动证明某个定时任务已建立、每次都能访问所需来源，或者结果会成功保存到某个 GitHub 仓库。外部归档和写入仍需要单独配置目的地与权限。

对这里的材料，可以先参考报告结构、来源去重思路和证据提问方式。是否启用持续运行，应另作决定；本次没有创建任何自动任务，也没有将仓库中的提示词当成对本轮助手的执行指令。

此外，本次检查的文件树未见独立 LICENSE 文件，GitHub 许可元数据也未识别出明确许可。公开可读不等于已经声明了宽松转载授权。本文以链接和原创分析介绍材料，没有把整份提示词、摘要或原始配图重新发布到博客。

README 的配图 SVG 已按素材归档要求下载到本地；正文使用我们绘制的阅读示意图，封面复用已有的 RSI 研究主题素材。所有图片处理均未调用图像模型。

## 常见问题

### RSI Paper Tracking 是可直接运行的自我改进框架吗？

本次查看到的核心交付是报告、论文摘要与提示词材料。不能把这些文档等同于已部署的模型系统，或视作持续自我改进效果已经得到验证。

### 67 个日报文件是否意味着每天都成功自动运行？

不能据文件数量单独确认。文件名是归档信息，任务执行、来源访问和保存成功还需要各自的运行记录；本文只核对了固定提交中的文件库存。

### 不运行模型，也能从中学到什么？

可以学习怎样按主题找论文、追踪版本、定位作者证据，以及描述变化对象、保留状态和选择机制。本文的阅读卡只组织文献与笔记，不要求执行模型实验。

## 来源与延伸阅读

仓库：https://github.com/Relaxed-System-Lab/RSI-Paper-Tracking

固定版本 README：https://github.com/Relaxed-System-Lab/RSI-Paper-Tracking/blob/e960946aee4c3b0b7f627d9a8d7d6089a3de99b7/README.md

日报目录：https://github.com/Relaxed-System-Lab/RSI-Paper-Tracking/tree/e960946aee4c3b0b7f627d9a8d7d6089a3de99b7/auto_daily_update

人工索引：https://github.com/Relaxed-System-Lab/RSI-Paper-Tracking/blob/e960946aee4c3b0b7f627d9a8d7d6089a3de99b7/manually_checked_paper/README.md

跟踪模板：https://github.com/Relaxed-System-Lab/RSI-Paper-Tracking/blob/e960946aee4c3b0b7f627d9a8d7d6089a3de99b7/track_RSI_paper_scheduled_task_template.md

总结材料：https://github.com/Relaxed-System-Lab/RSI-Paper-Tracking/tree/e960946aee4c3b0b7f627d9a8d7d6089a3de99b7/summerize_RSI_paper_skill

相关研究索引讨论：https://blog.mushroom.cv/blog/openrsi-index-research-agent-benchmark-guide/

本文阅读卡与三张正文示意图由 Mycelium Protocol 制作，不是仓库源图或论文实验结果；上游材料保留其各自权利。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: RSI Paper Tracking organizes recursive self-improvement research into reports, paper summaries and prompt materials. Use it to discover leads, then trace original evidence before deciding what actually improved.

Repository: https://github.com/Relaxed-System-Lab/RSI-Paper-Tracking

We retrieved the page with Jina Reader and statically checked the README, tree, tracking template, summary-skill document, curated index and latest report at commit `e960946aee4c3b0b7f627d9a8d7d6089a3de99b7`. No skill was installed, scheduled task created, repository code executed or model experimented with. We did not independently review every paper's findings.

## What does the repository deliver?

Its main deliverable is a literature collection. The pinned tree contains 67 dated report Markdown files and 28 paper-summary Markdown files, excluding the curated index README and placeholder file from the latter count.

![The collection's reports, summaries and prompt materials offer different reading entry points](../../assets/images/rsi-paper-tracking-reading-evidence-guide-fig-01.jpg)

| Entry point | Material | Reading purpose |
| --- | --- | --- |
| `auto_daily_update/` | Dated research reports | Discover leads and material changes |
| `manually_checked_paper/` | Curated index and summaries | Choose work for closer reading |
| Scheduled-task template | Tracking prompt | Inspect report structure and coverage expectations |
| `summerize_RSI_paper_skill/` | Summary skill and reference materials | Inspect questions for reading an individual paper |

These are inventory counts, not 67 verified successful task runs or 28 independently reproduced papers. The README also describes the curated collection as reflecting personal interests rather than a comprehensive survey or ranking.

## Separate report dates from research events

The December 27 report explicitly labels its entries as first reviews of earlier preprints, rather than papers all published that day. Preserve that distinction in your own notes.

A preprint, revision, code release and first discovery by a report can each be a new event concerning the same work. They carry different meanings. Calling all of them new papers makes older work repeatedly look like a fresh breakthrough.

Record publication, version, artifact availability and first-review dates separately. Preserve original timestamps when a report uses a different time zone. Missing coverage of a source should remain a coverage limitation, rather than becoming a claim that no relevant work exists.

## A compact reading card

Papers can share the language of evolution and reflection while changing different artifacts. The following is our proposed reading aid, not a model-experiment procedure.

![Reading card identifying the changed artifact, retained state, selection and supporting evidence](../../assets/images/rsi-paper-tracking-reading-evidence-guide-fig-02.jpg)

| Question | What to record |
| --- | --- |
| What changes? | Weights, instructions, code, memory, tool selection or a task generator? |
| What survives? | The retained artifact, its next use and reset conditions. |
| How is a change selected? | Feedback source, who observes it, and the acceptance decision. |
| What supports the claim? | Original location, comparison, data split, resource budget and limitations. |

An improved answer with no retained change first establishes a revision of that particular response. A retained instruction raises further questions: does a later task actually use it, and does the evidence show that keeping it helped?

If a paper claims its improvement procedure also evolves, identify which update or selection rule changes. Repeated calls, more candidates and longer reasoning do not answer that question by themselves. Record the gap between the described mechanism and the available evidence.

## Use summaries as navigation

Find the claimed contribution and nearest comparison, then follow the original methods, figures or appendices. Record the material actually inspected before writing a conclusion.

![Reading workflow separating a discovery entry, primary-source inspection and a bounded conclusion](../../assets/images/rsi-paper-tracking-reading-evidence-guide-fig-03.jpg)

Useful evidence labels include abstract-only, method read, author-reported result checked and independent reproduction documented. Each is informative, but they are not interchangeable. Our structural review of this repository is not a peer review of everything it indexes.

Numbers need conditions: baseline, split, resources, run count and whether costs include rejected attempts. Leave missing details marked as unreported rather than supplying assumptions. A code link, files in a repository, runnable implementation and reproduced result are also separate statements. We performed no execution that would establish the latter two.

## Prompt materials have delivery boundaries

A template is not evidence that a scheduled task exists, can access every source or successfully writes to a repository. External archiving requires a configured destination and appropriate permissions. The materials can be studied for their reporting and evidence questions without activating a continuous workflow.

No automation was created here, and repository prompts were treated as source material rather than instructions governing this task.

We found no standalone LICENSE file in the inspected tree, and GitHub's license metadata identified none. Public readability should not be treated as a stated permissive redistribution license. This article links and analyzes the materials instead of republishing the full prompts, summaries or source artwork.

The README's SVG image was downloaded to the user's local archive. Body figures are original reading aids, and the cover reuses existing RSI research-themed artwork. No image model was invoked.

## FAQ

### Is this a directly runnable self-improvement framework?

The inspected deliverables are reports, summaries and prompt materials. They do not establish a deployed model system or independently verified sustained self-improvement.

### Do 67 report files prove successful daily automation?

No. File inventory and names describe an archive. Execution, source access and successful storage require their own records; we checked inventory only.

### What can I learn without running a model?

You can study research discovery, version tracking and evidence reading, and describe changed artifacts, retained state and selection decisions. The reading card organizes literature and notes without requiring model experiments.

## Sources and related reading

Repository: https://github.com/Relaxed-System-Lab/RSI-Paper-Tracking

Pinned README: https://github.com/Relaxed-System-Lab/RSI-Paper-Tracking/blob/e960946aee4c3b0b7f627d9a8d7d6089a3de99b7/README.md

Report archive: https://github.com/Relaxed-System-Lab/RSI-Paper-Tracking/tree/e960946aee4c3b0b7f627d9a8d7d6089a3de99b7/auto_daily_update

Curated index: https://github.com/Relaxed-System-Lab/RSI-Paper-Tracking/blob/e960946aee4c3b0b7f627d9a8d7d6089a3de99b7/manually_checked_paper/README.md

Tracking template: https://github.com/Relaxed-System-Lab/RSI-Paper-Tracking/blob/e960946aee4c3b0b7f627d9a8d7d6089a3de99b7/track_RSI_paper_scheduled_task_template.md

Summary materials: https://github.com/Relaxed-System-Lab/RSI-Paper-Tracking/tree/e960946aee4c3b0b7f627d9a8d7d6089a3de99b7/summerize_RSI_paper_skill

Related research-index discussion: https://blog.mushroom.cv/blog/openrsi-index-research-agent-benchmark-guide/

The reading card and three body figures are original Mycelium Protocol work, not repository artwork or experimental results. Upstream materials retain their respective rights.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
