---
title: "NVIDIA NOCA：电脑Agent的任务编排与验收"
titleEn: "NVIDIA NOCA: Computer Agents, Controls and Evidence"
description: "NVIDIA NOCA 是连接桌面、浏览器和终端的实验性电脑操作框架，提供任务规划、模型路由、操作审批与执行记录，不附带模型权重。本文核对 v0.0.2 发布信息、宿主机与目标机分工及官方基准口径，说明完全完成和部分得分的区别，也不把针对 Skydive 的宣传说法当成官方事实。"
descriptionEn: "NVIDIA NOCA separates agents from target desktops and records task evidence. Review v0.0.2, model requirements, benchmark definitions and practical limits."
wechatTitle: "NVIDIA NOCA：电脑Agent怎样验收任务"
wechatDigest: "把规划、操作与完成证据分开，核对官方基准和部署边界，不把研究框架当成免费全能模型。"
pubDate: "2026-12-23"
updatedDate: "2026-12-23"
category: "Tech-News"
tags: ["AI Agent", "computer use", "开源", "自动化", "NVIDIA"]
heroImage: "../../assets/images/agent-relay-coding-agent-collaboration-banner.jpg"
lastPublishedAt: "2026-12-23T07:25:09Z"
---

> **一句话结论**：NVIDIA NOCA 把电脑操作 Agent 的规划、执行与任务验收组织成可检查的研究流程；它不附带模型权重，也不能仅凭演示或部分得分证明已能可靠接管日常工作。

NVIDIA Open Computer Agent，简称 NOCA，是让 AI 在目标电脑的桌面、浏览器和终端中执行任务的实验性框架。官方仓库为 NVIDIA/NOCA；NVIDIA 编写的项目代码采用 Apache 2.0，第三方组件保留各自许可。

本次核对的 v0.0.2 发布于 2026 年 12 月 23 日 04:48 UTC，版本标签与提交 `0807956d` 一致。网上“为了狙击 Skydive”的表述，本次检查的官方资料没有提供依据，因此不把竞争动机或领先结论写成事实。

## NOCA 把电脑操作拆成了哪几层？

它的基本结构有三部分：操作者的宿主机负责 CLI、资源管理与模型路由；Agent 在 OpenShell 沙箱中运行；真正的应用和桌面会话则位于关联的目标电脑。目标侧提供 Computer、Browser、Terminal 三类控制器。

Computer 处理截图、可访问控件、鼠标和键盘等交互；Browser 处理页面、标签和表单；Terminal 处理命令与文件操作。一次任务可以结合不同入口，所以“操作电脑”不应自动理解成全程只看截图、模拟鼠标。

![小M在宿主机调度沙箱里的Agent，再连接独立的目标桌面、浏览器和终端](../../assets/images/nvidia-noca-computer-agent-runtime-review-fig-01.png)

这种分工的实际意义，是能分别观察模型如何决策、工具做了什么、目标电脑最后变成什么状态。模型换了，不必把任务环境和结果检查全部重新设计；某一步出错，也更容易沿记录定位它发生在哪一层。

这里的隔离描述的是架构边界，不能自动等同于“无论做什么都安全”。目标应用中已发生的修改，仍然需要作为真实结果检查；暂停或恢复 Agent，不代表把应用数据恢复到操作前。

## 谁来判断“任务已经完成”？

官方 Agent 文档把职责分为 Planner、Executors、Assessor 和 Orchestrator。Planner 提议计划，Executors 按步骤操作，Assessor 根据已记录证据判断要求是否满足；最终任务状态由 Orchestrator 管理，不能只凭模型一句“完成了”就决定。

这是我认为它比炫酷演示更值得研究的部分：**把目标写成可验收要求，再让结果与观察记录对应。** 例如“导出报告”至少应检查文件确实存在、格式可打开、内容满足要求；点击过导出按钮，只能证明执行过一个动作。

原生运行时还提供操作审批、输入请求、暂停与恢复，以及 SQLite 任务状态和产物记录。按官方说明，需要审批的操作会在执行前等待确认。本文没有实际运行这些机制，不把文档中的设计目标当成经过本次验证的可靠性结论。

![小M将任务要求、操作记录与最终产物逐项核对，而不是只给完成按钮打勾](../../assets/images/nvidia-noca-computer-agent-runtime-review-fig-02.png)

对开发者而言，这个思路也适用于普通自动化：先约定“什么算完成”，保留足够的中间记录，遇到结果不确定时先检查现状。它能减少把模型的自我评价误当成业务验收的机会。

## 为什么 88.1%、44.4% 和 83.0% 不能混用？

官方 README 列出的成绩有不同版本、任务数和计分规则。下面仅摘取两行，均为作者报告，本文没有复跑：

| 基准与任务数 | 报告使用的模型 | 完全完成 | 含部分得分 |
| --- | --- | --- | --- |
| OSWorld 1.0，360 个任务 | Claude Opus 5.5 | 88.1% | 90.8% |
| OSWorld 2.1，108 个任务 | Claude Opus 5.5 | 44.4% | 83.0% |

尤其是第二行，83.0% 不能改写成“83% 的任务全部做成”。完全完成和部分得分回答的是不同问题；更不能把旧版基准的成绩搬到新版上，或据此推断任意办公流程都有相同成功率。

README 还报告 WebArena-Verified 在 812 个任务中的 678 个上取得 76.4% 通过率。阅读时应保留这个覆盖范围，而不是省略分母。模型、环境、预算与工具权限都会影响结果，这组成绩不是与 Skydive 的受控对比。

官方展示过八个虚拟机、八个沙箱与八个任务并行的例子。它说明了一种组织实验的方式，但演示本身没有替本文测出扩展吞吐量、任务成本或长期稳定性。

## 它是开源模型，还是需要自己接模型的工具？

NOCA 不附带模型权重。原生 Agent 通过兼容 OpenAI 格式的端点使用模型，规划、执行及视觉相关角色可以配置不同路由；对应模型仍要满足工具调用、结构化输出和图像输入等需求。

官方文档区分三种模式：Native 由 NOCA 原生 Agent 选择动作；Codex 在沙箱任务运行器中执行；Lite 由本地调用方或操作者理解观察、选择下一条请求。Lite 没有自己的常驻自主规划循环，也不能据此推断整个工作流不需要任何模型。

![小M分别摆放开源框架、模型服务与目标电脑资源，说明三者需要分别准备](../../assets/images/nvidia-noca-computer-agent-runtime-review-fig-03.png)

开源框架也不等于免费推理。模型服务、目标虚拟机和运行环境都可能产生费用。本次没有调用模型、测量成本或核验各家模型服务的兼容性。

## 科技工作者该怎样开始试？

先把它视为研究与工程工具。官方环境说明涉及 Linux 用户服务或 Apple Silicon macOS 的已登录用户会话、Docker CLI 与 Linux 容器引擎、OpenShell，以及目标机的交互桌面和所需系统权限；Linux 视觉捕获还要求 X11。不同平台的条件不能混成“一条命令在哪都能跑”。

一个合理的起点，是在测试环境中拿一份文档副本做小任务：修改指定标题，保存到新路径，再核对输出文件。观察操作记录能否解释结果，审批是否符合预期，失败后能否确定哪些修改已经发生。先建立可复核的闭环，再逐步扩大任务范围。

对做 Agent 产品的团队，NOCA 的参考价值主要在职责拆分、状态管理和完成证据。用户最终关心的是交付结果是否正确、失败是否可理解、修改是否可追踪；这些问题很难单靠更长的提示词解决。

本次完成的是官方源码文档、许可和发布身份核验。没有安装 Agent、创建沙箱或目标机，没有复现模型成绩，也没有运行桌面任务或安全控制测试。因此，文章提供的是框架分析与试用方向，不能视为本地部署成功报告。

## 常见问题

### NOCA 是 NVIDIA 新发布的电脑操作模型吗？

它是实验性电脑操作框架，包含 CLI、Agent 运行时和目标控制器，不附带模型权重。自主任务需要自行配置合适的模型服务。

### 官方是否证明 NOCA 专门针对或超过 Skydive？

本次核对的官方资料没有给出这种定位，也没有提供二者受控对比。本文不采用该宣传判断。

### 能把 OSWorld 的部分得分当成办公成功率吗？

不能。不同基准版本、任务集合和计分方式必须分开阅读。官方报告的部分得分不等于每项任务完整完成，更不是任意真实办公任务的成功保证。

## 来源与延伸阅读

官方仓库：https://github.com/NVIDIA/NOCA

v0.0.2 发布：https://github.com/NVIDIA/NOCA/releases/tag/v0.0.2

固定版本 README：https://github.com/NVIDIA/NOCA/blob/0807956d52a0da2664259973ceb5d1e9122dd00f/README.md

Agent 架构说明：https://github.com/NVIDIA/NOCA/blob/0807956d52a0da2664259973ceb5d1e9122dd00f/hosted_docs/docs/how-it-works/agent/index.mdx

论文入口：https://arxiv.org/abs/2612.29645

相关工程思路：https://blog.mushroom.cv/blog/opentv-agent-video-workflow-local-export-review/

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: NVIDIA NOCA organizes computer-use agents around separated runtimes, recorded actions and task evidence. It bundles no model weights, and reported partial-credit scores are not guarantees of completed everyday work.

NVIDIA Open Computer Agent is an experimental framework for desktop, browser and terminal tasks. NVIDIA-authored code is Apache-2.0; third-party components retain their own terms. Release v0.0.2 was published on December 23, 2026 at 04:48 UTC, and its tag matches the reviewed commit, `0807956d`.

The official material inspected here does not substantiate the claim that NOCA was launched specifically to counter Skydive. No controlled comparison between the two was established in this review.

## What runs on the host, sandbox and target?

The operator host runs the CLI, manages resources and routes model requests. The agent runs in an OpenShell sandbox. Applications and the interactive desktop live on a separately linked target machine.

Three target controllers expose computer, browser and terminal operations. A task can therefore combine graphical interaction with page-level operations and commands. “Computer use” does not necessarily mean screenshot-and-mouse-only execution.

![LittleM coordinates the operator host, agent sandbox and separate target applications](../../assets/images/nvidia-noca-computer-agent-runtime-review-fig-01.png)

This separation helps distinguish a model decision, a tool action and the resulting application state. It does not establish that every action is harmless, or that pausing an agent reverses changes already made to target data.

## Who decides that the task is complete?

The documented native runtime separates planner, executors, assessor and orchestrator. The planner proposes steps; executors act; the assessor judges recorded evidence. The orchestrator controls task state rather than letting a model independently declare success.

The useful engineering principle is to define acceptance requirements before execution. For an exported report, a button click is weaker evidence than a readable file with the requested contents at the intended path.

![LittleM matches task requirements with action records and saved output](../../assets/images/nvidia-noca-computer-agent-runtime-review-fig-02.png)

The native runtime documents approvals, input requests, pause/resume controls and SQLite task state with artifacts. These mechanisms were not exercised here, so their intended behavior is not presented as independently measured reliability.

## How should the benchmark figures be read?

The README reports 88.1% full success, or 90.8% including partial credit, on 360 OSWorld 1.0 tasks with Claude Opus 5.5. On 108 OSWorld 2.1 tasks with the same named model, it reports 44.4% full success and 83.0% including partial credit.

The latter 83.0% must not become “83% of tasks fully completed.” Versions, denominators and scoring rules differ. These are author-reported results, not measurements reproduced by Mycelium Protocol.

The reported WebArena-Verified pass rate is 76.4% over 678 of 812 tasks. Preserve that coverage qualifier when citing it. Likewise, the eight-VM parallel demonstration is an example configuration, not a throughput, cost or long-term stability measurement made in this review.

## Does open source include a free computer-use model?

No weights are bundled. Native roles use configured OpenAI-compatible endpoints with the tool, structured-output and image capabilities they require. Different roles can use different model routes.

The documentation distinguishes Native, Codex and Lite execution. Native uses NOCA's autonomous loop; Codex runs through a sandbox task runner; Lite leaves reasoning and action selection to its caller. Lite has no resident NOCA planning loop, but its caller may still use a model.

![LittleM separates the framework, model service and target-machine resources](../../assets/images/nvidia-noca-computer-agent-runtime-review-fig-03.png)

Inference, target machines and infrastructure can carry separate costs. No provider compatibility or cost measurements were performed here.

## Where should a developer begin?

The documented environment includes a supported Linux user service or a logged-in Apple Silicon macOS user session, Docker CLI with a Linux container engine, OpenShell and the target's desktop permissions. Linux visual capture requires X11. This is an engineering framework, not a universal one-command consumer application.

Start with a copy of a test document: change a specified heading, save a new file and check its contents. Evaluate whether the records explain the outcome and whether interruptions leave an understandable state before expanding the workflow.

For agent-product teams, the transferable ideas are responsibility boundaries, persistent task state and evidence-based acceptance. Correct deliverables and understandable failures matter more than an impressive sequence of clicks.

This review checked official documentation, licensing and release identity. It did not install NOCA, provision a sandbox or target, call a model, run a desktop task, reproduce benchmarks or test security controls. It is not a successful local-deployment report.

## FAQ

### Is NOCA a new NVIDIA computer-use model?

It is an experimental framework containing a CLI, agent runtime and target controllers. Autonomous tasks require configured model services; model weights are not bundled.

### Does the official evidence establish superiority over Skydive?

The inspected material provides neither that positioning nor a controlled head-to-head comparison. This review makes no such claim.

### Can partial-credit scores predict everyday office success?

No. Benchmark version, task set and scoring definition must be preserved. Partial credit is not full completion or a guarantee for arbitrary office workflows.

## Sources

Repository: https://github.com/NVIDIA/NOCA

Release: https://github.com/NVIDIA/NOCA/releases/tag/v0.0.2

Pinned README: https://github.com/NVIDIA/NOCA/blob/0807956d52a0da2664259973ceb5d1e9122dd00f/README.md

Agent architecture: https://github.com/NVIDIA/NOCA/blob/0807956d52a0da2664259973ceb5d1e9122dd00f/hosted_docs/docs/how-it-works/agent/index.mdx

Paper entry: https://arxiv.org/abs/2612.29645

Related workflow review: https://blog.mushroom.cv/blog/opentv-agent-video-workflow-local-export-review/

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
