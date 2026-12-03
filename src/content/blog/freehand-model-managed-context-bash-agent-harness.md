---
title: "FreeHand：单bash与模型自管上下文的边界"
titleEn: "FreeHand: One Bash Tool and Model-Managed Context"
description: "FreeHand 用单个 bash 工具、可由模型编辑的会话上下文与用量计量构建 Agent。我们逐项核对 MIT 源码，实际运行四个离线测试文件，检查循环执行、上下文恢复、MCP 调用和工作区撤销，说明可选自动压缩、默认无沙箱与审批的含义，并将作者在强模型上的评测结果与较弱模型的反向结果一起解读。"
descriptionEn: "FreeHand gives models one bash tool and editable context. We run offline tests, explain optional compaction and permissions, and bound its benchmark claims."
wechatTitle: "FreeHand：模型自己管理上下文"
wechatDigest: "单bash与可编辑上下文，把决策交给模型，也把权限边界交给运行环境。"
pubDate: "2026-12-03"
updatedDate: "2026-12-03"
category: "Tech-News"
tags: ["coding agent", "mcp", "上下文工程", "FreeHand", "Microsoft"]
heroImage: "../../assets/images/freehand-model-managed-context-bash-agent-harness-banner.jpg"
lastPublishedAt: "2026-12-03T15:57:00Z"
---

> **一句话结论**：FreeHand 将模型端接口收缩到单个 bash 工具、可自行编辑的会话历史和用量计量，让模型决定怎么执行和记忆；它适合研究强模型的自主决策，但默认没有命令审批或沙箱，作者的跑分也不等于任意模型都能获益。

## FreeHand 是什么，省掉了哪一层？

FreeHand 是让大模型在项目目录里执行任务的 Agent 运行框架。它没有把编辑文件、搜索、调用外部工具分别包装成一大套模型工具，而是让模型通过 bash 使用现有命令，再根据结果继续工作。上下文、成本和耗时由状态计量提供反馈。

Microsoft 的 microsoft/FreeHand 仓库采用 MIT 许可，当前仍标注 Alpha。本次固定核对提交 f51ed740a01d1d444416498e330baf68c8b2ed3d，代码版本为 0.1.1。它属于 AgentOpt 系列，但不是一个新模型，也不负责训练模型权重。

仓库：https://github.com/microsoft/FreeHand
固定代码：https://github.com/microsoft/FreeHand/tree/f51ed740a01d1d444416498e330baf68c8b2ed3d

“约两百词提示”和“单工具”描述的是模型看到的接口。给人使用的部分并不只有一个命令行：仓库还提供终端、浏览器界面和可选桌面应用，会话与配置可以共享。精简模型接口和减少用户功能，是两个不同的设计选择。约两百词是运行说明，不是任务输入总长度；可信项目的 AGENTS 和技能仍可进入首条消息。

## 一个 bash 怎样承载多种能力？

模型可以通过 shell 读写文件、运行测试和发起外部程序调用，也能设置命令超时或安排后台任务。FreeHand 的 MCP 客户端同样从 bash 访问已配置的服务器，不会把每个 MCP 方法都扩展成模型端独立工具。

因此，“只有一个工具”并不意味着只能做一种工作。真正的变化是把工具组织和执行策略交给模型，降低框架提前替模型作决定的比例。代价是模型需要更会组合命令、理解错误和安排工作，单纯缩短工具列表不保证完成任务。

![小M通过一个bash入口使用文件、测试和外部工具，表现单入口承载多种能力](../../assets/images/freehand-model-managed-context-bash-agent-harness-fig-01.png)

## 模型真的能改自己的上下文吗？

运行框架把当前上下文写入 transcript 文件，模型可删减、缩短或重组其中内容；检测到改动后，下一次请求使用修改后的版本。查看图片也通过向上下文加入图片项实现，而不是额外增加一个模型工具。

这是一种会话内的信息选择机制，不应直接叫作无限记忆或跨项目长期记忆。删除了关键假设，后续推理可能缺少依据；保留了太多无关输出，又会增加开销。状态计量能提供信号，不能代替模型判断信息价值。

自动压缩也不是被永久禁止：当前版本提供可选的 compaction，默认关闭。打开后会产生有损摘要和额外模型调用，工作方式随设置变化。把它介绍成“绝不自动压缩”，会漏掉已经存在的配置分支。

![小M重新整理会话卡片，把关键约束保留在下一轮输入中，旁边是用量计量](../../assets/images/freehand-model-managed-context-bash-agent-harness-fig-02.png)

## 我们本地验证到了哪一步？

本次在独立检出目录通过 uv 安装开发依赖，使用 CPython 3.14.7，运行四个原有离线测试文件：runtime、context_window、mcp、snapshots。结果为 51 项通过、1 项跳过；跳过的是缺少可选 Harbor 依赖的适配器检查。

这些测试用本地假模型服务脚本化返回结果，但 shell、文件和运行循环确实执行。测试包括真实写入文件后继续下一轮、上下文修改进入后续请求、无效上下文或 API 拒绝编辑时保留可用状态、命令超时处理、通过 bash 调用测试 MCP 服务，以及工作区快照恢复。

| 核验项目 | 本次证据 | 没有证明的内容 |
|---|---|---|
| 运行循环 | 假服务响应，真实 bash 与文件 | 真实模型能自主解决复杂任务 |
| 上下文管理 | 编辑、异常恢复及窗口行为原有测试 | 长期任务不会遗失关键事实 |
| MCP | 本地测试服务器列出及调用工具 | 任意第三方服务器都兼容 |
| 快照 | 工作区修改、删除、新增文件恢复 | 外部文件或网络操作可撤销 |
| 作者跑分 | 阅读固定 README 与基准适配说明 | 本站复现成功率、成本或速度 |

这里没有使用付费模型账号，没有执行整套测试，也没有安装桌面包或实际验收浏览器交互。更没有把“假的模型 API”写成“真实模型表现”：它验证的是框架行为，模型能力仍需单独评估。

## 作者跑分应该怎样读？

README 报告了五类基准、三个前沿模型家族、共十一种设置，作者称 FreeHand 在这些设置中得分最高且成本最低。这是作者特定评测设置下的结果，不是本地测试得到的结论，也不是对所有模型和任务的保证。

同一份 README 还列出相反方向的结果：较低档模型在 Terminal-Bench 4 上使用各自一方框架得分更高。这条负面边界与正面结果同样关键。少一些框架约束，对善于规划的模型可能有利；对依赖预置流程的模型，帮助也可能随之减少。

基准文档还说明 Harbor 适配器使用非流式响应、API key 和固定计价表。界面中供模型参考的成本计量，不应在缺少账单与端点核对时直接当成用户实际支出。我们没有重跑作者的对照评测。

基准接入说明：https://github.com/microsoft/FreeHand/blob/f51ed740a01d1d444416498e330baf68c8b2ed3d/docs/benchmarks.md

## 自主执行的权限由谁控制？

FreeHand 明确不内置沙箱和逐条命令审批。命令以启动它的账户权限执行，能够触及该账户可访问的文件、网络及凭证。首次信任项目目录的提示，决定是否加载该目录的 AGENTS 和技能；它不等于给之后的每条命令设置权限隔离。

用户可以配置 pre_bash hook 拒绝某些命令，也可以设置 shell_environment_policy 调整继承的环境变量。这些属于执行策略；如果需要把任务限制在容器或虚拟机内，隔离需要由外部运行环境提供。不能把工作目录路径当作操作系统的文件访问边界。

![小M把自主执行工作台放进由外部搭建的容器边界，区分模型决策与宿主权限](../../assets/images/freehand-model-managed-context-bash-agent-harness-fig-03.png)

撤销同样有限制：/undo 依靠工作目录内的逐轮快照，不涵盖忽略文件、超过 1 MB 的文件、部分依赖缓存目录、工作目录以外的文件或已经发出的网络操作。它能恢复一部分项目编辑，却不是系统级回滚。

安全模型：https://github.com/microsoft/FreeHand/blob/f51ed740a01d1d444416498e330baf68c8b2ed3d/docs/security.md

## 谁适合先试？

它适合想研究模型如何组织工具和管理上下文、并且愿意明确配置运行环境的开发者。可以先在独立工作副本和一个有明确验收标准的小任务中观察：模型删掉了什么信息、错误后能否恢复、最终改动和成本是否值得。

安装入口为 freehand-ai，Python 要求 3.10 或更新；终端和 Web 支持 macOS、Linux，Windows 路径主要是 WSL2。桌面界面是可选 Beta，不能把这些平台口径写成所有系统都原生可用。

对 Mycelium Protocol 而言，更有价值的命题不是“框架越少越好”，而是分别测量模型端约束、信息选择与外部执行边界。FreeHand 提供了一份可运行的实验设计，但实际交付仍需要任务验收。

## 常见问题

### FreeHand 的一个工具能调用 MCP 吗？

可以。模型通过 bash 使用 FreeHand 的 MCP 客户端访问用户配置的服务器，而不是把每个 MCP 方法直接加入模型工具列表。

### FreeHand 完全没有自动压缩吗？

不是。当前版本提供可选自动压缩，默认关闭。默认由模型管理上下文，启用压缩后会增加摘要与模型调用。

### 本次是否证明它比其他编程 Agent 更强？

没有。本次四个离线测试文件得到 51 通过、1 跳过，用假模型服务验证真实框架行为，没有用真实模型复跑排行榜或成本对照。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。第三方归档源码仍保留原许可证。

<!--EN-->

> **TL;DR**: FreeHand exposes one bash tool, model-editable conversation context and usage meters. It is an interesting harness for studying capable models’ autonomy, but it has no built-in command approvals or sandbox, and the author’s benchmark results do not apply to every model.

## What is FreeHand?

FreeHand is an agent runtime for working in a project directory. Rather than exposing separate model tools for editing, searching and external actions, it lets the model compose shell commands and respond to their results. Context size, token use, cost and elapsed time provide feedback.

Microsoft’s MIT-licensed microsoft/FreeHand repository labels the project Alpha. This review pins commit f51ed740a01d1d444416498e330baf68c8b2ed3d, code version 0.1.1. It is part of AgentOpt, not a new model or a model-training system.

Source: https://github.com/microsoft/FreeHand
Pinned code: https://github.com/microsoft/FreeHand/tree/f51ed740a01d1d444416498e330baf68c8b2ed3d

The roughly 200-word prompt and single-tool description concern the model-facing interface. The human-facing product also includes terminal, web and optional desktop interfaces with shared sessions and configuration. Simplifying one side does not require removing the other. The roughly 200 words describe the runtime, not the entire task context: trusted project instructions and skills can still load into the first message.

## How can one tool do different work?

Bash gives the model access to files, tests and external programs. It can choose command timeouts and detached execution. FreeHand’s MCP client is also reached through bash; individual MCP methods do not become separate model-facing tools.

The design moves tool composition and execution strategy toward the model. It therefore requires the model to handle commands, errors and scheduling competently. A shorter tool list alone cannot establish better task completion.

![Little M uses a single bash entrance to reach files, tests and external tools](../../assets/images/freehand-model-managed-context-bash-agent-harness-fig-01.png)

## Can the model edit its context?

The runtime stores the active conversation in a transcript file. The model can remove, shorten or reorganize content, and an accepted changed version is used for the next request. Images are introduced through transcript image items rather than a separate model tool.

This is within-session information selection, not unlimited or cross-project long-term memory. Removing an important assumption can harm later reasoning; retaining irrelevant output can add overhead. Meters supply signals, not judgments about relevance.

Automatic compaction is optional and disabled by default. Enabling it introduces lossy summaries and additional model calls. Describing the current project as never supporting automatic compaction would miss an existing configuration branch.

![Little M rearranges conversation cards while preserving constraints for the next request](../../assets/images/freehand-model-managed-context-bash-agent-harness-fig-02.png)

## What did we test locally?

We installed development dependencies in an isolated checkout and ran four original offline test files under CPython 3.14.7: runtime, context_window, mcp and snapshots. The result was 51 passed and one skipped. The skipped Harbor-adapter check requires the optional Harbor package.

These tests script responses through local fake model services, while shell execution, files and the runtime loop are real. They cover file writing across turns, edited context in subsequent requests, recovery from invalid or rejected transcript edits, command timeouts, test MCP servers and workspace snapshots.

| Check | Actual evidence | Not established |
|---|---|---|
| Runtime loop | Fake responses; real shell and files | Autonomous performance of a real model |
| Context | Editing, error recovery and window behavior | Reliable retention in long tasks |
| MCP | Local test server calls | Every third-party integration |
| Undo | Workspace edit, deletion and addition recovery | External-file or network rollback |
| Benchmarks | Pinned README and adapter documentation | Locally reproduced scores, cost or speed |

We did not use a paid model account, run the complete test suite, install the desktop package or perform a browser UI acceptance test. Fake model APIs establish harness behavior, not model quality.

## How should the benchmark claims be read?

The README reports eleven settings across five benchmarks and three frontier-model families, with the highest score and lowest cost in each reported setting. These are the author’s results under those conditions, not findings from our local tests or guarantees for arbitrary tasks.

The same README reports reversed comparisons with lower-tier models on Terminal-Bench 4: their first-party harnesses score higher. That limitation belongs beside the positive results. Removing preset structure may help a model that can plan well and remove support from one that relies on it.

The Harbor adapter documentation also specifies non-streaming responses, API-key authentication and a fixed price table. A model-facing cost meter should not automatically be treated as the user’s actual bill without checking endpoints and billing. We did not rerun the author’s evaluation.

Benchmark adapter: https://github.com/microsoft/FreeHand/blob/f51ed740a01d1d444416498e330baf68c8b2ed3d/docs/benchmarks.md

## Who controls execution permissions?

FreeHand explicitly provides no built-in sandbox or per-command approval prompt. Commands run with the launching account’s file, network and credential access. Trusting a repository determines whether its instructions and skills load; it is not operating-system isolation for later commands.

A user-configured pre_bash hook can reject commands, and shell_environment_policy controls inherited variables. A container or VM must supply external isolation when required. The working-directory path itself is not a filesystem access boundary.

![Little M places the autonomous workbench inside an externally supplied execution boundary](../../assets/images/freehand-model-managed-context-bash-agent-harness-fig-03.png)

Undo is limited too: per-turn workspace snapshots exclude ignored files, files over 1 MB, some dependency/cache folders, locations outside the working directory and network side effects. It restores part of a project-editing workflow, not the entire host.

Security model: https://github.com/microsoft/FreeHand/blob/f51ed740a01d1d444416498e330baf68c8b2ed3d/docs/security.md

## Who should try it first?

Developers studying tool composition and model-managed context can start with an isolated working copy and a task with explicit acceptance criteria. Observe what information the model removes, whether it recovers from errors and whether the resulting edits and cost meet the task.

The package is freehand-ai, requiring Python 3.10 or newer. Terminal and web paths support macOS and Linux, with WSL2 as the Windows route. The optional desktop interface is Beta; that is not native support for every platform.

For Mycelium Protocol, the useful experiment is to measure model-facing constraints, information selection and external execution boundaries separately, rather than assuming less harness is always better. Task acceptance remains necessary.

## FAQ

### Can the single tool reach MCP servers?

Yes. Bash invokes FreeHand’s MCP client for user-configured servers. Individual MCP methods are not added directly to the model’s tool list.

### Does FreeHand never compact context automatically?

No. Optional automatic compaction exists and is off by default. Enabling it adds summarization and model usage.

### Did the local tests show it beats other coding agents?

No. Four offline test files produced 51 passes and one skip using fake model services with real framework operations. We did not rerun leaderboards or cost comparisons with real models.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted. Archived third-party code retains its original license.
