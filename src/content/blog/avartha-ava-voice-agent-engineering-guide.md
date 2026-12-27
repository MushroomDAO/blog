---
title: "Avartha 与 Ava 工程学习指南：从语音打断到确认后执行"
titleEn: "Avartha and Ava: A Voice-Agent Engineering Guide"
description: "核对 Avartha 融资时间线，区分 Ava 使用开放权重模型与整个平台开源。整理官方技术文章、Sarathi-Serve、Pipecat 和 τ-bench 代码入口，并提供事件契约、后台任务版本、语音打断与确认后执行的工程设计路线及静态资料包。"
descriptionEn: "Study Avartha and Ava through official docs and public code, with a model-free design kit for interruptions, worker lifecycles and confirmed business actions."
wechatTitle: "Avartha与Ava：语音Agent工程指南"
wechatDigest: "从官方技术文章和公开代码出发，拆解语音打断、后台任务与确认后执行，并附静态设计资料包。"
pubDate: "2026-12-27"
updatedDate: "2026-12-27"
category: "Tech-News"
tags: ["Agent", "语音AI", "AI基础设施", "开源工具", "工程实践"]
heroImage: "../../assets/images/avartha-ava-voice-agent-engineering-guide-banner.jpg"
lastPublishedAt: "2026-12-27T04:27:31Z"
---

> **一句话结论**：借鉴 Ava，先把语音打断、后台查询和业务提交拆成有明确状态的路径，再考虑推理基础设施；现有公开资料足以支持架构学习，但不能直接拼成一套自托管 Ava。

本文依据截至 2026 年 12 月 27 日的公开文章、仓库和源码静态核对，给出一份工程设计指南。没有安装、运行或实验任何模型，也没有调用语音服务、执行推理仿真或复现性能结果。随文资料包是我们提出的应用设计，不是 Ava 源码、可运行产品或部署证明。

## 先校正新闻：55 天和“开源”分别指什么？

Avartha 于 10 月 29 日公开介绍自身和 Ava；公司融资文章发表于 12 月 22 日，Air Street Capital 的投资文章发表于 12 月 23 日。两篇公告确认由 Air Street 领投的 700 万美元融资，原文称 inception round。公司还写明团队从 5 月开始建设。

因此，从亮相到公司公告是 54 天，到投资方公告是 55 天。这描述的是两次公开消息之间的间隔，不是团队只用了 55 天成立公司、完成研发并拿到钱。资金消息提供了研究线索，不能证明系统效果。

另一个关键区别：Ava 被描述为完全建立在开放权重模型上的语音 Agent。此次检索官方站点链接、技术文章与 GitHub 精确关键词，未找到官方发布、可以完整自托管的 Ava 和 Avartha 推理引擎源码。这里不能把“使用开放模型”写成“整套平台已经开源”。

## 实际能读到哪些文档与代码？

建议按以下顺序读。每个入口都对应一个明确的学习问题，避免把研究原型、托管服务客户端与产品本体混在一起。

| 入口 | 学什么 | 获取边界 |
| --- | --- | --- |
| Introducing Avartha，10 月 29 日 | 产品定位及系统协同优化思路 | 官方发布文章 |
| A Cascaded Approach to Duplex Problems，12 月 18 日，Elton Pinto | 交互、后台工作与会话分叉的责任划分 | 官方技术说明，不等于完整实现 |
| microsoft/sarathi-serve | 长提示词处理如何避免持续阻塞已有请求 | Apache-2.0 研究原型，非 Ava 引擎 |
| pipecat-ai/pipecat | 帧、管线任务与语音交互的组织方式 | BSD-2-Clause 语音框架，非 Ava 克隆 |
| sierra-research/tau2-bench | 业务任务、对话轨迹和托管语音 Agent 的适配边界 | MIT 评测框架，非 Ava 服务端 |
| Revati，arXiv:2601.00397 | 团队的系统研究背景 | 论文入口；本文不运行仿真或性能建模 |

三个主要仓库地址：

https://github.com/microsoft/sarathi-serve

https://github.com/pipecat-ai/pipecat

https://github.com/sierra-research/tau2-bench

尤其值得看 τ-bench 的 `src/tau2/voice/audio_native/avartha_pipecat/README.md`：它明确是连接托管 Avartha Agent 的适配器，需要服务地址与 API key，τ-bench 不负责启动或配置 Agent。目录名出现 Pipecat，也不能证明 Avartha 整个平台就是一个公开 Pipecat 示例。

本次固定源码版本为 Sarathi-Serve `bf7ddaf1d3464aec61d0fb6b9d1312b3b149dc8a`、Pipecat `7d96b511273d93a84ba1a1c762a89ea3a70477e1`、τ-bench `9daa383b5fe51615248e320759c86a9e100ba5fa`。许可证覆盖相应代码；所接模型、声音、数据和第三方服务仍各有自己的使用条件。

## 最值得借鉴的，是让不同工作拥有不同响应路径

Ava 的技术说明把职责拆成感知、决策、执行和快速反应，并将耗时工作委派给后台；会话分叉由服务端支持上下文和缓存继承。它还承认文本级联会丢失部分语气信息，语义规则检查本身也可能失败。

我们可以据此提出一个更容易落到业务代码里的设计：来电事件进入会话协调器；后台任务发布带版本的结果；播放控制器记录实际播到哪里；业务写入另设确认关口。下面三张图均为本文提出的参考设计，不是官方架构图。

![参考设计：语音开始事件直接停止播放，协调器与后台工具走独立路径](../../assets/images/avartha-ava-voice-agent-engineering-guide-fig-01.jpg)

### 1. 打断先停播，再判断用户的意思

用户开始说话时，播放控制器应尽快停播并清理尚未播放的队列。判断这句话是“嗯”、补充条件还是“取消”，可以随后进入协调流程。若把停播也排进一个耗时的业务推理队列，界面会持续抢话。

同时保留三种进度：已生成文本、已合成音频、客户端确认已播放的位置。只有第三种接近用户实际听到的内容；缺少播放确认时，应保留不确定状态，不能假定整句已被听完。

τ-bench 的 Avartha 适配说明专门处理已播音频与可见文本的对齐，并列出迟到字幕、切断与词时序的已知限制。这说明进度对齐是一项需要显式设计的工作，不宜简化成“收到文本就追加到共同历史”。

停播也不等于取消订单成功。音频队列、后台任务和外部业务操作分别有自己的生命周期，应分别记录处理结果。

### 2. 会话协调器保留解释权，后台任务返回证据

在改签场景里，可以让两个只读任务分别查询机场方案和费用。任务返回结构化结果及其来源版本，由协调器决定何时向用户解释。后台任务不直接抢占音频，也不绕过确认规则修改订单。

为一个任务至少保存 `session_id`、`worker_id`、`intent_revision`、输入快照、截止时间和状态。单会话协调器负责串行接受意图变更，后台结果通过事件汇入，从而避免多个任务同时修改“当前用户到底想要什么”。

还要区分语音识别的局部修订与业务意图变化。一个识别器不断修正标点，不应反复使所有报价失效；用户确认换机场，才应触发相应的语义版本变更。具体规则需要由应用定义。

### 3. 先拦住过期结果，再优化分叉速度

假设用户原本要飞 JFK，对应意图版本 7。查询尚未返回，用户改成 EWR，当前意图变为版本 8。随后到达的版本 7 报价可以留在审计记录中，但不能作为当前方案播报，更不能用于改签提交。

![参考设计：意图从版本7变为版本8后，拒绝迟到的旧版本结果](../../assets/images/avartha-ava-voice-agent-engineering-guide-fig-02.jpg)

下面是设计逻辑示意，未作为程序运行：

```text
收到 worker_result：
  如果 result.intent_revision != session.intent_revision：
    记录为过期结果，停止进入当前方案
  否则：
    保存为当前证据，交给协调器组织方案

准备提交业务操作：
  核对 plan_id、当前意图版本、报价版本与有效期
  核对绑定此方案的确认凭证尚未使用
  在串行提交关口消费凭证，使用稳定 operation_id 提交
  保存下游回执；结果不明时先查证，再决定是否重试
```

确认要绑定具体方案，不能只保存一个全局 `confirmed=true`。用户确认旧机场、旧价格之后再改条件，旧确认应当失效。幂等键用来避免同一操作重复执行，不负责证明用户同意了当前方案。

一旦下游已经接受了修改，取消后台任务也无法自动回滚它。需要查证回执，再根据业务规则提供补偿操作或人工处理，而不是把本地状态改回“已取消”就结束。

## “分叉上下文”如何借鉴，哪些能力不能靠复制字典得到？

应用层可以保存不可变的会话快照，再创建独立任务。这解决分支读取什么信息、结果如何归并的问题。普通语言模型接口仍可能在每个请求里重新处理历史内容。

推理层的缓存继承则需要相应引擎或服务 API 支持。共享前缀缓存还依赖模型、分词、配置、适配器与位置语义等条件相容；不能把一个模型的 KV 缓存直接交给另一个模型，也不应承诺每次都零成本复制。

Sarathi-Serve 可以帮助理解 prefill 与 decode 的调度干扰。固定版本中可从 `sarathi/core/scheduler/sarathi_scheduler.py` 阅读调度实现，再对照论文。它的 README 明确称其为研究原型、与完整 vLLM 功能不对等，还列出了 NVIDIA CUDA 环境，不能写成 Mac 上开箱即用的 Ava 安装包。

在普通业务工程里，先获得应用快照、过期结果隔离与可追踪任务，已经有独立价值。缓存分叉属于另一个服务能力层，等实际平台明确提供接口与语义后再接入，避免在应用 API 上虚构底层保证。

## 按四个交付物推进，而不是先堆模型依赖

![落地顺序：事件契约、会话状态、动作确认关口与运维设计](../../assets/images/avartha-ava-voice-agent-engineering-guide-fig-03.jpg)

| 交付物 | 需要回答的问题 | 可对照的阅读入口 |
| --- | --- | --- |
| 事件契约 | 哪些事件改变意图，哪些只改变识别或播放进度？ | Pipecat `src/pipecat/frames/frames.py` |
| 会话状态表 | 迟到结果、断线、任务结束后还保留什么状态？ | Pipecat `src/pipecat/pipeline/worker.py` 及 τ-bench 适配说明 |
| 业务提交规则 | 用户确认的到底是哪份方案，重复请求如何归并？ | 自有业务接口与回执语义，不依赖模型口头保证 |
| 运维时间戳表 | 首 token、首音频、真正开始播放和停止播放各是什么时间？ | 官方技术文章与既有服务的观测接口 |

第一步可在不接模型的情况下完成：写出事件字段、转移表和几条人工编写的事件记录，逐条审阅状态归属。本文提供的是这些静态设计材料，没有替你执行回放、模型测试或真实交易。

源码阅读还要注意版本迁移：本次 Pipecat 提交中的 `pipeline/task.py` 已是弃用兼容入口，实际应继续读 `pipeline/worker.py`，不要照旧教程把兼容类名当成当前推荐入口。

下一步把领域动作拆成查询、提案、确认、提交与回执。再定义单会话分支上限、任务超时、队列容量和断线处理。查询结果缓存也要有业务有效期，不能让“有缓存”变成“价格始终有效”的隐含承诺。

最后根据现有技术栈决定是否采用 Pipecat 管线，以及是否申请 Avartha 的托管服务。参考框架提供组织工具，不自动替应用实现上述领域规则。使用云服务还要明确数据留存、录音处理、地区、费用与服务约定。

静态设计资料包：

https://blog.mushroom.cv/downloads/avartha-ava-voice-agent-engineering-guide-design-kit.zip

包中包含事件外壳 JSON Schema、状态转移 CSV、人工编写的事件 JSON、实现评审说明和三张 SVG 图。事件 payload 需要按业务继续定义；仅符合外壳格式，不代表已经具备权限校验、正确语义或生产可用性。

## 如何理解性能宣称与系统目标？

官方称其在严格延迟约束下，每 GPU 可承载的并发对话量最高达到通用引擎的约十倍。这是特定条件下的容量宣称，不能直接换成所有请求都快十倍、完整系统成本降低十倍，本文也没有复现它。

对应用更有用的记录是用户停止说话、转写完成、工作派发、首 token、首个可播放音频、客户端开始播放和停播完成的时间。流式阶段可能重叠，需要按会话关联时间戳；不同设备的时钟也需要明确对应方式。

任务是否完成、是否抢话、是否在确认前提交，应分别记录。十月发布时的榜单位置与十二月更新的结果也属于不同时间切片，不能把“曾经第一”扩写成当前所有维度、所有业务都第一。

## 常见问题

### 找到的是可以直接部署的 Ava 开源仓库吗？

此次未找到官方公开的完整 Ava 与推理引擎实现。找到了官方技术文章、相关开源研究与框架，以及连接托管 Avartha Agent 的公开适配代码；这些交付物的边界不同。

### 没有专用 GPU，能先学到哪些可落地的内容？

可以先完成事件契约、播放进度语义、任务状态、意图版本、确认规则与业务回执设计。随文资料包不依赖模型或推理运行时，便于从代码评审和领域设计开始。

### 用户说“取消”，是否应该直接取消所有工具？

先处理音频与待处理工作，再判断具体业务意图。只读任务可以请求取消或使结果失效；已经提交的外部修改需要核对回执，必要时走补偿或人工流程，不能假定撤销成功。

## 一手资料与阅读路径

官方发布：https://avartha.ai/blog/introducing-avartha/

技术文章：https://avartha.ai/blog/cascaded-approach-to-duplex/

公司融资公告：https://avartha.ai/blog/avartha-raises-7m/

投资方公告：https://press.airstreet.com/p/our-investment-in-avartha

Sarathi-Serve 固定源码：https://github.com/microsoft/sarathi-serve/tree/bf7ddaf1d3464aec61d0fb6b9d1312b3b149dc8a

Pipecat 固定源码：https://github.com/pipecat-ai/pipecat/tree/7d96b511273d93a84ba1a1c762a89ea3a70477e1

Avartha 托管适配器：https://github.com/sierra-research/tau2-bench/tree/9daa383b5fe51615248e320759c86a9e100ba5fa/src/tau2/voice/audio_native/avartha_pipecat

Sarathi-Serve 论文：https://arxiv.org/abs/2403.02310

Revati 论文：https://arxiv.org/abs/2601.00397

vLLM 调度说明：https://docs.vllm.ai/en/stable/configuration/optimization/#chunked-prefill

相关多设备 Agent 工程讨论：https://blog.mushroom.cv/blog/alma-herdr-agent-desktop-mobile-review/

封面采用 Avartha 官方博客公开素材 `swirl.webp`，原图权利归 Avartha 或相应权利人；正文图与设计资料包由 Mycelium Protocol 以确定性绘图和静态文档方式制作，未使用图像模型。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Learn from Ava by separating interruption handling, background reads and confirmed business writes into explicit stateful paths. Public material supports architectural study, but does not constitute a self-hostable Ava release.

This guide statically reviews public documentation and source as of December 27, 2026. No models, voice services, inference emulators or performance experiments were run. The accompanying packet is our application-design proposal, not Ava source, a runnable agent or deployment evidence.

## What do “55 days” and “open” actually establish?

Avartha introduced itself and Ava on October 29. Its funding article appeared on December 22; Air Street Capital's investment article followed on December 23. They confirm a $7 million inception round led by Air Street. The company says it began building in May.

The intervals are therefore 54 days to the company announcement and 55 to the investor announcement, rather than a 55-day company lifetime. The funding news is a useful research lead, not technical validation.

Ava is described as running entirely on open-weight models. Our inspection of official links, technical posts and exact GitHub searches did not find an official complete self-hostable release of Ava and Avartha's inference engine. Open model use and open platform implementation are distinct delivery boundaries.

## Public reading and code worth following

Read the October launch post for positioning and Elton Pinto's December 18 technical article for responsibilities and system design. Then use public repositories for narrower questions:

| Resource | Learning purpose | Boundary |
| --- | --- | --- |
| microsoft/sarathi-serve | Prefill/decode scheduling interference | Apache-2.0 research prototype, not Ava's engine |
| pipecat-ai/pipecat | Frames, pipeline tasks and voice orchestration | BSD-2-Clause framework, not an Ava replica |
| sierra-research/tau2-bench | Domain tasks, trajectories and hosted-agent integration | MIT benchmark framework, not Ava's server |
| Revati, arXiv:2601.00397 | The team's systems-research background | Paper reading only here; no emulation executed |

The τ-bench adapter README explicitly connects to a hosted Avartha agent using a service URL and API key. τ-bench does not launch or configure that agent. Its Pipecat-related directory name does not establish that the whole commercial platform is a public Pipecat example.

We pinned Sarathi-Serve to `bf7ddaf1d3464aec61d0fb6b9d1312b3b149dc8a`, Pipecat to `7d96b511273d93a84ba1a1c762a89ea3a70477e1`, and τ-bench to `9daa383b5fe51615248e320759c86a9e100ba5fa`. Their code licenses do not replace separate model, voice, data and service conditions.

## Give different responsibilities different response paths

Ava's technical explanation separates perception, deliberation, execution and reflexes, delegates work to background agents, and describes server-supported conversation/cache forks. It also acknowledges limitations in text-mediated tone understanding and semantic rule checking.

Our proposed application design uses a session coordinator, versioned worker results, a playback journal and a separate business-action gate. The three figures below are original reference designs, not official diagrams.

![Reference design separating the fast interruption path from coordinator and worker paths](../../assets/images/avartha-ava-voice-agent-engineering-guide-fig-01.jpg)

### Stop playback promptly; interpret the interruption separately

Speech-start should promptly stop playback and clear unplayed output. Interpreting an acknowledgement, a correction or a cancellation can follow in the coordinator. Putting the stop action behind a long business-reasoning queue produces continued talking over the caller.

Track generated text, synthesized audio and client-acknowledged playback separately. Only the last approximates what was actually heard; absent acknowledgements should remain uncertain. Do not append an entire generated sentence to shared heard history merely because its text arrived.

The τ-bench adapter devotes substantial logic and documented limitations to aligning audible progress with visible text, including late captions and cuts. That is useful evidence that playback progress needs an explicit contract, rather than evidence of perfect alignment in every situation.

Stopping audio does not establish that an order was cancelled. Playback, worker tasks and external business mutations each need their own lifecycle and outcome records.

### Let workers return evidence to the coordinator

For a flight change, separate read-only tasks can collect route alternatives and fees. Workers publish structured, versioned evidence. The coordinator decides when to explain it; workers do not directly seize playback or bypass the action-confirmation gate.

A task record needs a session ID, worker ID, intent revision, input snapshot, deadline and status. A single session owner serializes accepted intent changes, while results arrive as events. Transcription punctuation revisions should not automatically invalidate every quote; an accepted semantic change needs an application-defined rule.

### Reject stale results before optimizing forks

Suppose JFK belongs to intent revision 7. Before its quote returns, the caller switches to EWR and the current revision becomes 8. The late revision-7 result can remain in the audit journal, but must not drive the current proposal or a business mutation.

![Reference design discarding late results after the caller changes intent](../../assets/images/avartha-ava-voice-agent-engineering-guide-fig-02.jpg)

Illustrative logic, not executed code:

```text
On worker_result:
  If result.intent_revision differs from session.intent_revision:
    Record the stale result; exclude it from the current proposal
  Otherwise:
    Store current evidence for the coordinator

Before business commit:
  Check exact plan, active intent, quote version and expiry
  Check an unused confirmation token bound to that plan
  Consume the token at the serialized commit gate
  Submit with a stable operation ID and retain the downstream receipt
  Reconcile unknown outcomes before deciding whether to retry
```

A global `confirmed=true` cannot express which airport, price or plan the caller accepted. Old confirmation must expire when the relevant conditions change. An idempotency key prevents duplicate execution of one operation; it does not prove consent for the current proposal.

Cancellation also cannot rewind a mutation already accepted downstream. Reconcile its receipt, then use the domain's compensation or manual-handling process instead of merely changing a local status to cancelled.

## Application snapshots and inference-cache forks are separate capabilities

An immutable conversation snapshot gives a worker independent application context. A conventional model request may still process that history again. Cache inheritance requires explicit serving-engine or service support.

Prefix reuse also depends on compatible model, tokenizer, configuration, adapters and positional semantics. Do not assume a KV cache can transfer between different models or that every fork is free.

For scheduling study, start at `sarathi/core/scheduler/sarathi_scheduler.py` and compare it with the Sarathi-Serve paper. Its README calls it a research prototype with reduced feature parity relative to vLLM and lists NVIDIA CUDA environments. It is not a ready-to-use Mac installer for Ava.

Application snapshots, stale-result isolation and traceable tasks have value independently. Integrate cache-fork support only when the actual platform provides a documented interface and semantics.

## Four concrete design deliverables

![Implementation sequence: event contracts, session state, action gates and operational definitions](../../assets/images/avartha-ava-voice-agent-engineering-guide-fig-03.jpg)

| Deliverable | Question to settle | Reading reference |
| --- | --- | --- |
| Event contract | Which events change intent, transcription or playback? | Pipecat `src/pipecat/frames/frames.py` |
| Session transition table | What happens to late results, disconnects and finished tasks? | Pipecat `src/pipecat/pipeline/worker.py` and the τ-bench adapter |
| Business commit rules | What exact proposal was confirmed, and how are duplicates reconciled? | Your business API and receipt semantics |
| Operational timestamp table | What do first token, first audio, actual playback and playback stop mean? | Existing service observability and the technical article |

Begin without a model dependency: specify fields, transitions and authored event records, then review ownership of each state change. This article supplies static design material; it does not execute replays, model tests or real transactions.

At the pinned Pipecat commit, `pipeline/task.py` is a deprecated compatibility module; follow its imports into `pipeline/worker.py` rather than assuming an older tutorial names the current implementation.

Next, separate queries, proposals, confirmation, commit and receipts. Define per-session branch limits, task deadlines, queue capacity and disconnect behavior. Cached quotes also need domain expiry rules; their existence does not imply that prices remain valid.

Only then choose whether your application should use Pipecat orchestration or apply for Avartha's hosted service. Frameworks do not automatically implement domain-specific confirmation or reconciliation rules. Service adoption also requires explicit decisions about data retention, recordings, region, costs and service terms.

Download the static design kit:

https://blog.mushroom.cv/downloads/avartha-ava-voice-agent-engineering-guide-design-kit.zip

It contains an event-envelope JSON Schema, transition CSV, authored example events, implementation review notes and three SVG figures. Payload-specific schemas still need to be defined. Envelope-format compliance alone establishes neither permission, correct semantics nor production readiness.

## Interpret performance claims through operational definitions

Avartha reports up to roughly ten times the concurrent conversations per GPU under strict latency constraints. That is a workload-capacity claim, not a general tenfold improvement in every request or total-system cost. We did not reproduce it.

For an application, distinguish caller speech-end, transcript finalization, task dispatch, first token, first playable audio, client playback-start and playback-stop. Streaming stages can overlap. Correlate events by session and define relationships between device clocks.

Track task completion, talking over the caller and acting before confirmation separately. Launch-time and December leaderboard snapshots also belong to different dates; an earlier first-place result should not become a blanket claim about current performance on every dimension or business domain.

## FAQ

### Did you find a directly deployable open-source Ava repository?

We did not find an official complete public Ava/inference-engine implementation in this inspection. We found official explanations, related open-source projects and a public client adapter for hosted Avartha agents. Those are different artifacts.

### What can I learn without a dedicated GPU?

You can specify event contracts, playback progress, task states, intent revisions, confirmation and business receipts. The design kit needs no model or inference runtime to read and review.

### Should “cancel” immediately cancel every tool operation?

Handle audio and pending work promptly, then interpret the domain intent. Read-only tasks can be cancelled or invalidated; accepted external mutations require receipt reconciliation and possibly compensation or manual handling.

## Primary sources and reading path

Launch: https://avartha.ai/blog/introducing-avartha/

Technical article: https://avartha.ai/blog/cascaded-approach-to-duplex/

Company funding: https://avartha.ai/blog/avartha-raises-7m/

Investor announcement: https://press.airstreet.com/p/our-investment-in-avartha

Pinned Sarathi-Serve: https://github.com/microsoft/sarathi-serve/tree/bf7ddaf1d3464aec61d0fb6b9d1312b3b149dc8a

Pinned Pipecat: https://github.com/pipecat-ai/pipecat/tree/7d96b511273d93a84ba1a1c762a89ea3a70477e1

Hosted Avartha adapter: https://github.com/sierra-research/tau2-bench/tree/9daa383b5fe51615248e320759c86a9e100ba5fa/src/tau2/voice/audio_native/avartha_pipecat

Sarathi-Serve paper: https://arxiv.org/abs/2403.02310

Revati paper: https://arxiv.org/abs/2601.00397

vLLM scheduling documentation: https://docs.vllm.ai/en/stable/configuration/optimization/#chunked-prefill

Related agent engineering: https://blog.mushroom.cv/blog/alma-herdr-agent-desktop-mobile-review/

The cover adopts Avartha's publicly supplied `swirl.webp` artwork; rights remain with Avartha or the relevant owner. Body figures and the static design kit are original Mycelium Protocol documents and deterministic drawings, created without an image model.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
