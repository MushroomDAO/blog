---
title: "NamiAgent：从最小循环看懂权限、上下文与记忆"
titleEn: "NamiAgent: Learn the Agent Loop, Context and Memory"
description: "NamiAgent提供18篇中文教程与11个可运行课程快照，从模型工具循环逐步加入权限、上下文、Skills、MCP和记忆。本文核对代码MIT与文档非商业许可的区别，运行11项上下文及记忆测试，并通过假模型网页演示核验写文件、确认运行和事件展示，说明教学流程与真实模型能力的边界。"
descriptionEn: "Review NamiAgent's runnable Python lessons and license split, with eleven context/memory tests and a scripted local demo checking confirmations and tool events."
wechatTitle: "NamiAgent：从最小循环学懂Agent"
wechatDigest: "11个课程快照逐步增加能力，用假模型跑通工具流程，区分教学演示与真实智能。"
pubDate: "2026-12-22"
updatedDate: "2026-12-22"
category: "Tech-News"
tags: ["AI Agent", "Python", "开源", "学习资源", "上下文工程"]
heroImage: "../../assets/images/stanford-cs146s-modern-software-developer-ai-coding-agent-mcp-course-banner.jpg"
lastPublishedAt: "2026-12-22T14:45:47Z"
---

> **一句话结论**：NamiAgent把模型、工具和循环拆成可运行的中文课程，并用网页展示上下文与操作确认；本次11项测试及假模型演示通过，但没有验证真实模型能力、完整集成或安全隔离。

NamiAgent由「纳米AI」维护。它从约100行的最小Agent循环出发，一课增加一种能力，让学习者对照代码理解工具、权限、上下文、Skills、MCP和长期记忆怎样接起来。

仓库：https://github.com/aa1143/NamiAgent

教程入口：https://namiai.tech/agent/

本次源码固定在`13cdae0ac62571fc4e6e320d31651a01353de489`。仓库包含18篇文档和11个课程代码快照；第12至18课是主流Agent对照文章，没有新增代码快照。

## 学Agent，先弄清是谁在执行动作

最小闭环并不复杂：宿主程序向模型发送消息和工具定义；模型返回工具调用；程序执行工具，把结果加入上下文，再请求模型决定下一步。

关键在于区分“模型提出动作”和“程序真正执行动作”。模型生成了一个文件名，并不意味着文件已经写入；它声称命令成功，也不能替代实际工具返回和结果检查。

NamiAgent每课保留完整代码，可以直接对照相邻目录。对入门者而言，这种组织比一次阅读包含所有功能的大工程更容易定位变化：新增记忆后，系统提示怎样改变？加入计划后，执行流程多了哪些状态？

![小M把模型请求、工具执行与结果回填连接成循环，并在修改前等待确认](../../assets/images/namiagent-python-agent-loop-memory-tutorial-review-fig-01.png)

## 11个快照与18篇文章，分别承担什么？

| 阶段 | 内容 | 学习重点 |
|---|---|---|
| 第1至5课 | 最小循环、工具、权限、上下文、Skills | 看懂一次工具调用怎样完成 |
| 第6至7课 | 聊天接入、定时任务与心跳 | 理解持续运行与确认方式的变化 |
| 第8至11课 | MCP、子Agent、计划、记忆 | 分辨新增能力依赖哪些状态和接口 |
| 第12至18课 | 主流Agent对照文章 | 对照设计选择，返回实际产品文档复核 |

第三部分明确以2026年10月为观察时间。Claude Code、Codex等产品变化很快，这些文章适合帮助理解结构，不能自动当作当前产品功能清单。

项目使用Python 3.10+。核心运行代码直接依赖OpenAI SDK，没有引入Agent框架；`requirements.txt`还包含测试用的pytest，SDK自身也会安装间接依赖。因此，“只依赖一个运行包”不等于整个环境只有一个包。

“零基础入门”可以理解为从Agent概念开始讲。真正动手时，能读懂Python函数、字典、异常、环境变量和终端命令，仍然很有帮助。

## 上下文与长期记忆不是一回事

上下文是本轮发给模型的信息，长期记忆则是跨会话保存并在适当时机载入的内容。项目把工具结果截断、旧内容清理、摘要和会话持久化逐步加入课程，再在第11课增加记忆条目及历史会话检索。

这种分开讲解很重要。把所有历史直接放进提示词，既不等于检索准确，也不能保证模型始终理解同一个事实。记忆什么时候进入会话、修改是否需要确认、查不到时如何返回，都是可以独立检查的行为。

网页端展示每次请求的上下文、工具调用和返回结果，适合观察这些变化。对于“思考过程”，它展示的是接口返回的字段或演示脚本提供的文字，不能把界面上的内容理解成所有模型都会公开的完整内部推理。

![小M区分当前上下文和跨会话记忆，更新记忆前逐项确认](../../assets/images/namiagent-python-agent-loop-memory-tutorial-review-fig-02.png)

## 本地检查：11项测试和一次完整假模型流程

本次在独立Python环境中，运行第11课已有的上下文与记忆测试，11项全部通过。它们覆盖截断、保留工具消息配对、会话保存恢复、记忆增删改、会话开始时载入记忆及历史检索等行为。

随后启动网页端的`--demo`模式，通过本机HTTP接口与SSE事件流完成固定演示：列目录、请求写入`hello.py`、等待确认、请求运行脚本、再次等待确认，最后返回1到100的和为5050。文件内容和结果均已核对，服务随后停止。

| 检查对象 | 本次结果 |
|---|---|
| 上下文与记忆现有测试 | 11项通过 |
| 本地演示页面 | 返回HTTP 200 |
| 固定工具流程 | 两次预期确认后完成写入与运行 |
| 事件展示链路 | 收到模型请求、回复、工具结果与完成事件 |
| 真实模型调用 | 未进行 |

演示使用脚本化假模型，行为由预设流程决定。这能说明教学链路可运行，不能说明Agent具备处理新任务的智能。检查也没有覆盖实际浏览器点击、真实模型、MCP、聊天平台、定时任务或多Agent的完整集成，更不是权限隔离审计。上游受版本控制的源码没有改动。

## 本地运行与免费使用，要分开理解

NamiAgent默认使用DeepSeek，也可以配置其他OpenAI兼容接口。真实模式需要模型密钥、服务地址和模型名称；兼容接口不代表每家服务的工具调用行为都完全相同。

本地运行的是宿主程序和网页，不代表附带一个本地大模型。请求仍会发往所配置的服务，费用、联网需求和数据处理取决于该服务。本次测试不需要真实密钥，也没有调用模型API。

适合的学习顺序是先用演示看懂事件，再选择一个小型练习目录，只加入一种新能力，并给它写出预期结果。文件操作前能看到确认，是有用的教学机制；它不应被直接推广成“生产级安全沙箱”的结论。

![小M把脚本化演示、真实模型请求和完整系统验收分别核对](../../assets/images/namiagent-python-agent-loop-memory-tutorial-review-fig-03.png)

## 许可：代码MIT，教程文档另有条款

根目录代码采用MIT许可。`LICENSE-docs`单独规定，`docs/`文章采用CC BY-NC 4.0，要求注明作者「纳米AI」与原文链接，并限制商业性使用。

因此，不能把代码许可自动套到课程文章上。复用代码、转载教程和制作商业课程，是不同的使用方式，需要分别查看适用条款。本文介绍项目事实与本次检查结果，没有整段转载教程文章。

代码许可：https://github.com/aa1143/NamiAgent/blob/13cdae0ac62571fc4e6e320d31651a01353de489/LICENSE

文档许可：https://github.com/aa1143/NamiAgent/blob/13cdae0ac62571fc4e6e320d31651a01353de489/LICENSE-docs

## 常见问题

### 不填API Key也能体验吗？

可以运行文档中的`python web/app.py --demo`观察预设流程。它是假模型演示；处理真实新任务则需要配置实际模型服务。

### 跑在本机就意味着全部离线吗？

不是。本地运行宿主程序，真实模型请求仍发往配置的服务。是否使用本地推理后端以及能否离线，需要另行配置与验证。

### 教程文章也采用MIT许可吗？

不是。代码MIT与文档CC BY-NC 4.0分开，转载或商业使用前应按对象核对条款。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: NamiAgent teaches the model/tool loop through runnable Python snapshots and a local event viewer. Eleven tests and a scripted demo passed here; real-model capability, full integrations and security isolation were not evaluated.

Repository: https://github.com/aa1143/NamiAgent

Tutorial: https://namiai.tech/agent/

Revision inspected: `13cdae0ac62571fc4e6e320d31651a01353de489`. The project contains eighteen documentation articles and eleven runnable lesson snapshots. Lessons twelve through eighteen are comparative articles rather than additional implementations.

## Separate a proposed action from an executed tool

The host sends messages and tool definitions to a model, executes a returned tool call, appends the result and continues the loop. A proposed filename is not a completed write, and a success statement is not an execution result.

Complete lesson snapshots make each addition visible. Comparing neighboring directories can reveal how a permission decision, a context update or a memory load changes behavior without first reading a large framework.

![Little M connects model requests, tool execution and returned results, awaiting confirmation for changes](../../assets/images/namiagent-python-agent-loop-memory-tutorial-review-fig-01.png)

## Read the course as staged engineering

Lessons one through five introduce the loop, tools, permissions, context and Skills. Six and seven add chat integration and scheduled work. Eight through eleven cover MCP, subagents, planning and memory. The later product comparisons explicitly describe an October 2026 snapshot, so current vendor details need separate verification.

Python 3.10+ is required. The core direct runtime dependency is the OpenAI SDK; pytest is included for tests, and packages have transitive dependencies. An introductory Agent course still benefits from basic Python, terminal and environment-variable knowledge.

## Context is different from persistent memory

The course adds truncation, old-result cleanup, summaries and session persistence before cross-session memory and history search. Loading memory, confirming an edit and returning a failed search are distinct behaviors that can be inspected.

The web view exposes request context and tool events. Its displayed reasoning is a returned field or scripted demonstration text, not guaranteed access to every model's complete internal reasoning.

![Little M separates current context from persistent memory and confirms memory changes](../../assets/images/namiagent-python-agent-loop-memory-tutorial-review-fig-02.png)

## What actually passed

Eleven existing context and memory tests passed in an isolated Python environment. They cover truncation, message pairing, session round trips, memory edits, session-start snapshots and history search.

A real local HTTP/SSE run in demo mode then listed its temporary workspace, requested approval to write hello.py, requested approval to execute it and returned 5050 for the sum from one to one hundred. The page returned HTTP 200; expected requests, tool results and completion events arrived. File contents were checked and the server stopped.

The model was scripted. This establishes a working teaching path, not general intelligence. We tested no real provider, browser-click workflow, full MCP/chat/scheduler/multi-agent integration or security isolation. Tracked upstream source remained unchanged.

![Little M distinguishes scripted demonstration, real-model requests and complete system evaluation](../../assets/images/namiagent-python-agent-loop-memory-tutorial-review-fig-03.png)

## Local host, separate model service

The default model service is DeepSeek, with other OpenAI-compatible endpoints configurable. API compatibility does not guarantee identical tool behavior. Running the host locally does not supply a local model or remove network, billing and provider data-handling considerations.

A useful study sequence is to observe the demo, pick a small practice directory, add one capability and define its expected result. Confirmation prompts help explain control flow; they are not evidence of a production security sandbox. No Agent-model provider API was called in these checks.

## Code and documentation have different licenses

Code uses MIT. LICENSE-docs assigns the docs/ articles to CC BY-NC 4.0, requiring attribution to 纳米AI and the original link and limiting commercial use. Do not automatically apply the code license to tutorial redistribution or commercial teaching material.

Code license: https://github.com/aa1143/NamiAgent/blob/13cdae0ac62571fc4e6e320d31651a01353de489/LICENSE

Documentation license: https://github.com/aa1143/NamiAgent/blob/13cdae0ac62571fc4e6e320d31651a01353de489/LICENSE-docs

## FAQ

### Can the demo run without an API key?

Yes. The documented --demo mode uses a scripted model. Real new tasks require an actual model configuration.

### Does local execution mean fully offline operation?

No. Real requests reach the configured provider unless a suitable local inference backend is separately configured and verified.

### Are the tutorial articles MIT-licensed too?

No. Code and docs have separate terms: MIT and CC BY-NC 4.0 respectively.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
