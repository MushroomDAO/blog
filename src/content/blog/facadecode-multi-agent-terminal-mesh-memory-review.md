---
title: "Facade Code：多代理终端协作，44MB统计了什么"
titleEn: "Facade Code: Multi-Agent Terminals and the 44 MB Claim"
description: "Facade Code 用 Rust Framework 管理多个 AI CLI 的终端、消息与生命周期，再用 IDE 面板组织协作。本文核对 MCP 控制、SSH Mesh、可选 worktree 和作者的44MB内存数据，并完成82项隔离终端单测，区分框架开销与完整任务表现。"
descriptionEn: "Facade Code coordinates coding CLIs through Rust, MCP and an IDE panel. We inspect the 44 MB claim, worktree support and 82 isolated terminal unit tests."
wechatTitle: "Facade Code：多代理终端协作"
wechatDigest: "把代理进程、消息与终端统一管理，同时读清44MB内存数据的统计范围。"
pubDate: "2026-12-20"
updatedDate: "2026-12-20"
category: "Tech-News"
tags: ["Facade Code", "AI Agent", "mcp", "ai编程", "多智能体", "Rust"]
heroImage: "../../assets/images/thinkterm-multi-agent-terminal-banner.jpg"
lastPublishedAt: "2026-12-20T02:38:58Z"
---

> **一句话结论**：Facade Code 为多个编码 CLI 提供统一终端和消息控制层；作者的 44 MB 指框架开销，不能直接理解为整支 AI 团队的总资源占用。

Facade Code 帮助你在 IDE 里组织多个 AI 编码会话，让代理之间也能传递任务、读取终端状态和协作。仓库为 y5ez3g/facadecode，采用 MIT 许可；本次固定提交 `961eb534761c09d259f5114c4e3ecfb1e046019d`，其中 Rust Framework 为 0.1.1，IDE Extension 为 0.1.7。

当一个会话实现功能、另一个检查差异、第三个负责验收时，难点往往已经包括“谁在做什么、消息有没有进去、窗口切到哪里”。Facade Code 将这些操作放到同一套控制接口和面板里。

## 一个框架，加一个 IDE 面板

Framework 负责代理进程、消息、终端画面和生命周期。Claude Code、Codex、Pi 等工具以各自的 CLI 进程运行，背后保留独立的伪终端 PTY。Extension 在 IDE 中提供代理列表、置顶与终端入口。

因此，面板是使用入口，持续管理会话的工作由 Framework 承担。项目也提供 MCP 集成，让支持 MCP 的应用调用这层能力，不必只从 IDE 面板操作。

![小M用终端控制台连接独立代理会话，上方另有IDE面板](../../assets/images/facadecode-multi-agent-terminal-mesh-memory-review-fig-01.png)

当前 MCP 接口包括启动与列举代理、发送消息、读取终端，以及在对应终端输入文本或按键。这里的“读屏”主要是终端文本和状态，不等同于观察整个桌面。

这给协调者一个实用能力：可以读取执行者当前的输出，再发下一条任务。至于如何拆任务、何时需要复核和如何评价结果，仍要在团队工作流里定义。

## Agent Use 与 Agent Mesh 分别做什么？

Agent Use 让代理通过接口管理其他代理，例如启动一个负责测试的会话，发送范围明确的任务，并读取其输出。它建立的是可操作、可观察的会话关系。

Agent Mesh 则把多台机器上的 Framework 连接起来，通过 SSH 路由控制消息，并支持多跳路径。每台机器保留自己的进程与终端，网络不依赖单一的中央控制服务；这与团队是否设置一个任务协调者是两个层面。

跨机器使用仍需要相应机器、SSH 连通性和 CLI 环境就绪。本文没有连接远程主机，也没有实测 Mesh 延迟。作者性能页中的那组大规模数据也明确属于单机实验，不能直接拿来预测跨机器体验。

## “10 个代理只占44MB”少了哪些条件？

官方性能页给出了比 README 更完整的说明。其记录标为 Framework 0.1.0、2026 年 12 月 8 日测量，机器是 10 核、32 GB 内存的 MacBook Air M5；这比本次源码中的 Framework 0.1.1 更早。

| 作者报告的指标 | 10代理负载下的数值 | 统计范围 |
|---|---|---|
| Framework 内存峰值 | 44 MB | 框架进程类别，不含编码 CLI |
| 全部编码 CLI 的内存峰值 | 1,286 MB | CLI 类别在同一采样时刻求和，再取峰值 |
| Framework 平均 CPU | 0.03 核 | 核当量，1.0 代表占满一个 CPU 核 |
| 消息送达 p50 / p95 | 13 / 60 ms | 收件箱接纳到 CLI 接收，不含模型思考和回复 |

两类内存峰值也未必发生在同一时刻，不能随手相加后当作已测得的同时总峰值。作者还说明，测试驱动与桥接进程被排除在这两个进程类别之外。

![小M分别称量框架与CLI两类资源，并把模型思考时间放在计时范围外](../../assets/images/facadecode-multi-agent-terminal-mesh-memory-review-fig-02.png)

测试任务是 Fibonacci 接力：真实编码 CLI 读取消息、计算下一步，再通过 MCP 回复。网关使用 DeepSeek，并人为延迟每次响应 5–25 秒来模拟思考时间。它主要测量受控负载下的终端输入、消息送达和资源使用。

这不是代码质量、模型生成速度或整个软件任务完成时间的基准。作者也没有把结果写成最大容量保证：不同机器和 CLI 组合存在差异，每档保留一个最终运行，没有重复运行平均值或置信区间。

这些数据支持的判断是，作者在给定负载下测到了较低的框架开销。它们不能单独回答“多开多少代理，实际编码效率就提高多少”。我们没有复现该压力实验或内存、延迟数据。

## 多代理怎样避免互相覆盖改动？

项目提供可选的工作目录和 worktree 支持。CLI 的启动参数包含 `--workdir` 与 `--worktree`，MCP 的 `start_agent` 也有 `folder` 和 `worktree` 字段。

worktree 能让不同任务拥有分开的文件视图与分支，减少同时修改同一路径的直接碰撞。但实现之间是否冲突、接口是否一致、最后怎样合并，仍需要检查差异与验收结果。

一个适合起步的分工是：实现者只改约定范围，复核者先读差异，验收者运行约定检查。协调者根据交付结果决定下一步，而不是仅依据代理列表中的运行状态。

![小M把任务放进不同worktree，再把补丁交到同一验收台](../../assets/images/facadecode-multi-agent-terminal-mesh-memory-review-fig-03.png)

消息也有类似边界。发送命令的回执可以说明消息已保存进收件箱；性能页测量的 CLI 接收则比这更进一步。两者都不是代码已经正确完成的证明，完整工作流还需要可检查的交付物。

## 我们本地验证了哪一层？

Mycelium Protocol 使用仓库固定的 Rust 1.98.1，在上游隔离脚本中运行 `facade-screen` 库测试，共 82 项通过，0 项失败。测试脚本报告临时 home 没有写入，也没有遗留进程。

这一组件管理每个代理的无界面终端状态。测试覆盖终端序列处理、读取与重绘、滚动历史和重启等行为，直接关系到协调者能看到什么终端信息。

这些测试没有安装 IDE 扩展，也没有通过 Facade 启动真实编码代理或模型、建立 SSH Mesh 或运行百代理压力负载。它能支持这些终端组件用例的结果，不能替代完整产品集成或性能复测。

## 如何开始评估？

作者提供 VS Code Marketplace 与 Open VSX 安装入口，扩展使用对应版本的 Framework；也可以按官方文档单独安装 Framework。当前扩展声明的 VS Code 最低版本为 1.105。

建议先在一个可回退的小任务里安排两个或三个会话，观察任务投递、状态读取、结果返回和 diff 验收是否顺畅。若工作流确实因此减少来回切换，再扩大团队或引入远程机器。

我更看重 Facade Code 为会话提供统一地址、消息与可读取的终端状态。它让协作过程更容易观察；实际收益仍取决于任务边界、交付标准，以及每个执行者所用工具的能力。

## 常见问题

### Facade Code 会替代 Claude Code 或 Codex 吗？

它将这些工具作为独立 CLI 进程组织起来，提供终端、消息与管理面板。模型和编码能力来自所选择的工具及其后端。

### 44MB 是十个模型的完整内存占用吗？

不是。作者记录的是 Framework 进程类别的峰值；编码 CLI 另计，模型服务也不能据此推断。该数字还有版本、机器和受控负载条件。

### 支持 worktree 就能自动保证所有改动兼容吗？

不能。worktree 提供文件与分支隔离，任务之间的语义冲突、接口一致性和合并结果仍需要复核与验收。

## 来源与延伸阅读

仓库与 MIT 许可：https://github.com/y5ez3g/facadecode

官方性能页与方法：https://facadecode.com/docs/performance/

安装说明：https://facadecode.com/docs/install/

固定版本 MCP 接口：https://github.com/y5ez3g/facadecode/blob/961eb534761c09d259f5114c4e3ecfb1e046019d/docs/framework/spec/interfaces/mcp.md

启动与 worktree 语义：https://github.com/y5ez3g/facadecode/blob/961eb534761c09d259f5114c4e3ecfb1e046019d/docs/framework/spec/interfaces/shell.md

终端组件：https://github.com/y5ez3g/facadecode/tree/961eb534761c09d259f5114c4e3ecfb1e046019d/framework/crates/screen

关于任务反馈如何进入 Agent 工作流优化，也可阅读 Gear：https://blog.mushroom.cv/blog/gear-rsi-agent-harness-feedback-optimization-review/

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Facade Code supplies a shared terminal and messaging control layer for coding CLIs. The reported 44 MB describes framework overhead, not the total resources of an AI team.

Facade Code organizes multiple coding sessions inside an IDE and lets agents exchange tasks and inspect terminal state. The MIT-licensed repository is y5ez3g/facadecode. This review fixes commit `961eb534761c09d259f5114c4e3ecfb1e046019d`, with Framework 0.1.1 and Extension 0.1.7.

When one session implements a feature, another reviews the diff and a third validates it, coordination includes knowing who is active, whether a message arrived and where the relevant terminal is. Facade Code puts those operations behind a common interface and panel.

## A framework and an IDE panel

Framework owns processes, messages, terminal state and lifecycle. Tools such as Claude Code, Codex and Pi run as separate CLI processes in their own PTYs. Extension supplies the agent list, pinning and terminal entry points.

MCP integration also lets compatible applications use the control layer without relying exclusively on the IDE panel.

![Little M connects independent CLI terminals through a control console and IDE panel](../../assets/images/facadecode-multi-agent-terminal-mesh-memory-review-fig-01.png)

The MCP interface exposes agent startup and listing, messaging, terminal reads, text input and key presses. Its screen reading concerns terminal text and state, rather than observing an entire desktop.

A coordinator can inspect an executor's output before sending another task. Task decomposition, review timing and acceptance criteria still belong to the team's workflow.

## What do Agent Use and Agent Mesh provide?

Agent Use makes other agents manageable through interfaces: start a testing session, send a bounded task and read its output. It creates observable, controllable session relationships.

Agent Mesh connects Framework nodes over SSH, including multi-hop routes. Each machine retains its processes and terminals; the network does not require one central controller. A team can still choose a logical task coordinator.

Remote use requires prepared hosts, SSH connectivity and CLI environments. We connected no remote machine and measured no Mesh latency. The large-scale figures discussed below are explicitly single-machine experiments.

## What does “10 agents, 44 MB” include?

The performance page identifies Framework 0.1.0, measured December 8, 2026, on a ten-core MacBook Air M5 with 32 GB RAM. That precedes the Framework 0.1.1 source inspected here.

| Author-reported metric | Ten-agent workload | Scope |
|---|---|---|
| Framework peak memory | 44 MB | Framework process category, excluding coding CLIs |
| Combined coding-CLI peak memory | 1,286 MB | CLI category summed at each sample before taking its peak |
| Framework mean CPU | 0.03 cores | Core equivalents; 1.0 is one fully occupied core |
| Delivery p50 / p95 | 13 / 60 ms | Inbox admission to CLI acceptance, excluding model thinking and replies |

The two category peaks need not occur simultaneously, so adding them does not produce a measured simultaneous total peak. Test-harness and bridge processes are excluded from both categories.

![Little M weighs framework and CLI resources separately and excludes model thinking from delivery timing](../../assets/images/facadecode-multi-agent-terminal-mesh-memory-review-fig-02.png)

The workload relays Fibonacci tasks among real coding CLIs through MCP. A DeepSeek gateway holds each response for five to twenty-five seconds to simulate thinking time. This measures terminal input, delivery and resources under controlled load.

It is not a code-quality, model-speed or complete software-task benchmark. The author describes workload levels rather than maximum capacities, with differing hardware and CLI mixes. Each tier retains one selected final run, without repeated-run averages or confidence intervals.

These figures support the author's observation of low framework overhead in that setup. They do not establish how much extra coding productivity follows from adding agents. We reproduced none of the memory, latency or stress results.

## How can agents avoid overwriting changes?

The interface supports optional working directories and worktrees. Shell startup exposes `--workdir` and `--worktree`; MCP `start_agent` includes `folder` and `worktree` fields.

Separate worktrees provide different file views and branches. Semantic conflicts, compatible interfaces and the final merge still require diff review and acceptance checks.

Start with bounded implementation work, a reviewer who examines the diff and a validator who runs agreed checks. A coordinator can then decide the next step from deliverables instead of relying only on a running-agent indicator.

![Little M separates tasks into worktrees and brings patches to one acceptance desk](../../assets/images/facadecode-multi-agent-terminal-mesh-memory-review-fig-03.png)

Messaging has similar boundaries. A send receipt can establish that an inbox stored the message; measured CLI acceptance goes further. Neither establishes that the requested code is complete and correct.

## What did we verify locally?

Mycelium Protocol used the pinned Rust 1.98.1 toolchain and upstream isolation script to run the `facade-screen` library tests: 82 passed and none failed. The harness reported no writes to its temporary home and no leftover processes.

This component maintains each agent's headless terminal. Tests exercise terminal sequences, reads and redraws, scrollback and restart behavior, which affect the information a coordinator can inspect.

This test run installed no IDE extension, launched no real coding agent or model through Facade, connected no SSH Mesh and ran no hundred-agent stress workload. These unit results do not substitute for full integration or performance qualification.

## How should a developer evaluate it?

The project provides VS Code Marketplace and Open VSX installation routes, using the corresponding Framework version, plus standalone Framework installation documentation. The current extension declares VS Code 1.105 as its minimum.

Try two or three sessions on one reversible task. Observe delivery, state inspection, returned results and diff acceptance before growing the team or adding remote hosts.

Facade Code makes sessions easier to observe through common addresses, messages and terminal state. Practical value depends on task boundaries, acceptance criteria and the tools each executor uses.

## FAQ

### Does Facade Code replace Claude Code or Codex?

It organizes those tools as independent CLI processes and supplies terminal, messaging and panel controls. Coding and model capabilities come from the selected tools and backends.

### Is 44 MB the complete memory usage of ten models?

No. It is the author's framework-category peak under stated version, machine and workload conditions. Coding CLIs are counted separately, and model-server memory cannot be inferred from it.

### Do worktrees automatically make every change compatible?

No. They isolate file views and branches. Semantic conflicts, interface compatibility and merged results still require review and validation.

## Sources

Repository and license: https://github.com/y5ez3g/facadecode

Performance and methodology: https://facadecode.com/docs/performance/

Installation: https://facadecode.com/docs/install/

Pinned MCP interface: https://github.com/y5ez3g/facadecode/blob/961eb534761c09d259f5114c4e3ecfb1e046019d/docs/framework/spec/interfaces/mcp.md

Startup and worktrees: https://github.com/y5ez3g/facadecode/blob/961eb534761c09d259f5114c4e3ecfb1e046019d/docs/framework/spec/interfaces/shell.md

Terminal component: https://github.com/y5ez3g/facadecode/tree/961eb534761c09d259f5114c4e3ecfb1e046019d/framework/crates/screen

Related agent-workflow optimization: https://blog.mushroom.cv/blog/gear-rsi-agent-harness-feedback-optimization-review/

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
