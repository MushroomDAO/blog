---
title: "X-Live：边说边做，难点在后台任务的更新与取消"
titleEn: "X-Live: Speaking While Asynchronous Tasks Run"
description: "X-Live用动作门控双分支前台模型并行生成对话和工具控制，后台长任务可以持续更新、查询与取消。本文核对AsyncVoiceBench的0.470 Pass@1和72.4%追问回答率、模型与SFT数据的访问条件，并实际检查100个基准场景、456段录音和沙箱任务生命周期。"
descriptionEn: "Review X-Live's dual dialogue/tool branches, AsyncVoiceBench scores, gated model/data access and local checks of 100 episodes, 456 WAVs and task lifecycles."
wechatTitle: "X-Live：边说边做，任务还能改"
wechatDigest: "双分支让聊天与工具控制并行；核对基准成绩、数据访问条件和后台任务生命周期。"
pubDate: "2026-12-21"
updatedDate: "2026-12-21"
category: "Tech-News"
tags: ["AI Agent", "语音AI", "异步任务", "模型评测", "开源模型"]
heroImage: "../../assets/images/ming-3-tts-small-model-evaluation-banner.jpg"
lastPublishedAt: "2026-12-21T01:15:18Z"
---

> **一句话结论**：X-Live把聊天与工具控制拆成并行分支，让后台任务运行时仍能接话和修改要求；要复用这套方法，模型架构、任务状态和评测口径需要一起看。

用户让助手查航班，又补一句“酒店也查一下”，随后取消酒店、继续问目的地天气。这段对话要求系统记住多个仍在运行的任务，区分新需求与修改，也不能把后来完成的旧结果当作最新答案。

X-Live研究的正是这一类交互。项目由上海交通大学X-LANCE Lab等团队提出，论文为《X-Live: Concurrent Speaking and Acting in Real-Time Voice Agents》。

项目页：https://hengtaowu.github.io/xlive/

代码：https://github.com/HengtaoWu/xlive

论文：https://arxiv.org/abs/2612.14829

本次源码核对固定在`704ebf5111eca17682b1c7312239f8a71cd72368`。我们运行了基准数据和沙箱检查，没有启动完整语音模型服务。

## 双分支究竟拆开了什么？

X-Live是级联语音系统。参考实现组合ASR、轮次检测、前台语言模型、语音合成与异步后台Agent；不是把原始声音直接交给同一个模型完成全部处理。

X-Live Base从Qwen3-30B-A3B-Instruct-2507训练而来。Dual在其上使用共享主干、Action Gate和两条带不同LoRA的上层分支：一条生成自然语言，另一条按需生成结构化工具调用。

模型文档给出的共享部分为第1–44层，分支部分为最后4层。门控选择“不调用工具、委派、更新、查询、取消”之一；两条分支各有自己的状态和结束条件，Token不必一一对齐。

这样，口头确认不必等待整段工具JSON生成完，工具控制也不必挤进同一条口语输出流。这个机制值得借鉴，但实际速度和错误率仍取决于具体推理实现。

模型说明：https://github.com/HengtaoWu/xlive/tree/704ebf5111eca17682b1c7312239f8a71cd72368/models/x-live-dual

![小M将同一份上下文分别送往对话分支和工具控制分支](../../assets/images/xlive-dual-async-voice-task-control-review-fig-01.png)

## 能说“取消”之后，后台还需要做什么？

前台使用`delegate`、`update`、`inspect`、`cancel`等操作管理任务，后台回传进度和结果。这里最重要的是：一句确认与一次真实状态变更，不能混为一谈。

我们检查的AsyncVoiceBench沙箱保留任务ID、版本与参数历史。修改要求会合并新条件、增加版本并重新调度；完成事件带着对应版本。取消后，任务不会再产生正常完成事件。

我的理解是，异步语音产品需要把“用户当前想要什么”和“后台曾经收到什么”分开保存。否则，用户将预算改为250美元，旧搜索结果恰好此时返回，助手很容易把过期答案读出来。

真实业务还要定义取消边界：停止本地计算、停止播报和撤销已经执行的外部操作，是三种不同效果。项目里的确定性沙箱不能替真实支付、预订或其他外部系统证明撤销能力。

![小M用任务ID与版本区分更新后的结果，并关闭被取消的任务](../../assets/images/xlive-dual-async-voice-task-control-review-fig-02.png)

## 0.470与72.4%应该怎样读？

项目报告在Full-Duplex-Bench v3的所比较开源系统中领先。对于异步长任务，它另外提供AsyncVoiceBench，避免把同步工具调用成绩当作长任务管理能力。

官网表格里的主要结果是：

| 系统 | Pass@1 | 追问回答率 | 追问响应延迟 |
|---|---:|---:|---:|
| Venus-Audio | 0.230 | 4.7% | 2.21秒 |
| X-Live Base | 0.370 | 78.1% | 1.65秒 |
| X-Live Dual | 0.470 | 72.4% | 2.24秒 |

Dual相对最强外部基线的Pass@1约为2.04倍，绝对增加24个百分点；相对自家的Base则增加10个百分点。同时，Dual的追问回答率和表中响应延迟并没有都优于Base。选择模型时需要结合执行正确性和交互目标，而不是只看一个最高分。

基准文档把Pass@1定义为单次尝试中所需操作、参数与最终任务状态完全正确。它不直接等同于完整对话满意度，交互成功还有另外的判断。

表里的自然度评分也不直接衡量音色或韵律：文档说明它基于用户实际听到的转写与交付表现进行评判。完整评测还需要录音、事件、时间记录和指定LLM裁判；我们没有复跑这些模型成绩。

## 基准的范围与本地检查

AsyncVoiceBench包含100个英文场景、29种模板和456段用户录音，任务涵盖结果乱序到达、中途改条件、选择性取消与失败重试。后台使用固定材料和确定性执行，不是真实联网搜索或订票服务。

本次在Python 3.12.14中运行仓库提供的检查：

```bash
cd benchmark
python -m async_voice_bench.cli validate
python -m async_voice_bench.index_audio
```

实际确认100个场景结构通过验证，全部为英文；456段WAV与场景清单匹配，均为非空、单声道、16kHz PCM16，总时长1574.16秒。

另外，我们用一个酒店搜索场景手工调用沙箱，验证即时任务回执、保留原日期的预算更新、版本化完成事件、取消阻止后续完成、拒绝修改已取消任务，以及拒绝缺参任务。这六项行为检查通过，源码未修改。

这些检查证明数据工件和部分沙箱语义可用。它们没有让模型理解真实语音、选择工具或说话，也没有调用后台Codex、ASR、TTS或LLM裁判，不能冒充一次Pass@1复测。

基准说明：https://github.com/HengtaoWu/xlive/tree/704ebf5111eca17682b1c7312239f8a71cd72368/benchmark

![小M检查场景、录音与任务沙箱，把真实模型通话验收留到下一步](../../assets/images/xlive-dual-async-voice-task-control-review-fig-03.png)

## 权重、75.1k数据与部署条件

HF模型页列出的Dual规模约31B、BF16；模型包包含Base和Dual组件。普通Transformers或原版vLLM仅加载Base权重，不代表已经实现双分支执行，需要对应参考代码或定制集成。

SFT数据卡的75.1k具体指75,117条独立消息轨迹，不是同等数量的录音。带重复次数的有效训练曝光为96,707次，数据由合成场景构建。它适合研究异步工具策略，不应将其中虚构的价格、行程或任务结果当成事实知识。

模型和数据页面均可公开查看，但本次匿名访问文件返回401，页面要求登录并接受访问条件。我们没有代替用户接受条件，也没有下载受门控的权重或SFT记录。

源码、Dual和SFT分别标明Apache 2.0；ASR、TTS等第三方工件仍需按各自许可核对。公开许可与下载访问流程是两回事。

参考部署使用Linux与六张RTX 4090：四张运行Dual，一张承载ASR和Smart Turn，一张运行TTS。它是作者的配置说明，不是我们实测的最低要求。本次没有运行`setup.sh`或下载整套模型。

模型：https://huggingface.co/HengtaoWu/X-Live-Dual

训练数据：https://huggingface.co/datasets/HengtaoWu/X-Live-SFT

基准数据：https://huggingface.co/datasets/HengtaoWu/AsyncVoiceBench

对于开发者，最值得先拿来用的可能是任务生命周期和评测设计：用一个已有业务流程，检查后台忙碌时能否回答、修改是否保留原约束、取消后旧结果会不会重新冒出来。确定这些验收条件后，再决定是否承担完整双分支语音部署的成本。

## 常见问题

### X-Live是直接听音频的单一模型吗？

参考系统是ASR、轮次检测、语言模型、TTS和异步后台组成的级联。Dual模型主要并行生成对话与工具控制。

### 0.470代表所有通话都成功了47%吗？

它是该基准单次尝试下操作、参数和最终状态的精确通过率。对话质量、追问响应和真实业务效果需要分别评估。

### 权重公开就能匿名下载并直接启动吗？

本次HF页面要求先接受访问条件；双分支还需要专门的推理集成，完整系统包含额外语音组件和后台Agent。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: X-Live separates dialogue and tool control into parallel branches so conversation can continue during background tasks. Reusing the design requires matching model execution, task-state semantics and evaluation scope.

Project: https://hengtaowu.github.io/xlive/

Code: https://github.com/HengtaoWu/xlive

Paper: https://arxiv.org/abs/2612.14829

We inspected source revision `704ebf5111eca17682b1c7312239f8a71cd72368`, checked benchmark artifacts and exercised a deterministic sandbox. We did not deploy the complete voice stack.

## Separate speaking from tool control

The reference system is a speech cascade: ASR, turn detection, frontend language model, TTS and asynchronous backend Agent. The Dual frontend operates on the conversational context rather than replacing every speech stage with a direct-audio model.

Its model documentation describes shared layers 1–44, an Action Gate and separate final-four-layer Dialogue/Tool branches with different LoRA adapters. Five actions cover no tool, delegate, update, inspect and cancel. Branch states and stopping conditions are independent, so token counts need not align.

An acknowledgement can therefore stream without waiting for the entire tool payload. Real speed and reliability still depend on the serving implementation.

Model reference: https://github.com/HengtaoWu/xlive/tree/704ebf5111eca17682b1c7312239f8a71cd72368/models/x-live-dual

![Little M sends shared context to separate dialogue and tool-control branches](../../assets/images/xlive-dual-async-voice-task-control-review-fig-01.png)

## Acknowledging cancellation is not the whole operation

The benchmark sandbox preserves task IDs, argument history and versions. An amendment merges constraints, increments the version and reschedules work. Completion events carry their version; cancelled tasks do not later emit a normal completion event.

This illustrates a practical requirement: distinguish what the user currently wants from what the backend previously received. Otherwise an old search can finish just as a new budget arrives and be spoken as current advice.

Stopping computation, stopping speech and undoing an external transaction are different effects. A deterministic sandbox cannot establish rollback for real payments or reservations.

![Little M tracks amended task versions and closes cancelled work](../../assets/images/xlive-dual-async-voice-task-control-review-fig-02.png)

## Read execution and conversation scores together

The reported Full-Duplex-Bench v3 result leads the compared open systems. AsyncVoiceBench separately targets long-running work during dialogue.

The project table reports Pass@1 of 0.470 for Dual versus the strongest external baseline's 0.230, about 2.04 times the rate and a 24-percentage-point difference. Base scores 0.370.

The same table gives Base a 78.1% follow-up answer rate and 1.65s response latency, versus Dual's 72.4% and 2.24s. Execution improves without every interaction measure improving. These are author-reported results, not our reproduction.

Benchmark documentation defines Pass@1 as exact required operations, arguments and final task states in one attempt. Dialogue quality is assessed separately. Its naturalness score uses heard transcripts and delivery evidence, not a direct timbre or prosody assessment. Full evaluation also needs recordings, event timing and the specified LLM judge.

## What worked locally

The benchmark contains 100 English episodes across 29 templates with 456 recorded utterances. It uses finite, frozen materials and deterministic tools rather than live search or booking.

We ran its existing commands under Python 3.12.14:

```bash
cd benchmark
python -m async_voice_bench.cli validate
python -m async_voice_bench.index_audio
```

All 100 episode structures validated. The 456 WAV files exactly matched the inventory and were nonempty mono 16kHz PCM16, totaling 1,574.16 seconds.

A separate sandbox probe passed six behavior checks: immediate receipt, amendment preserving original dates, versioned completion, cancellation preventing later completion, rejecting amendments to cancelled work and rejecting incomplete arguments. Calls were supplied manually and time was simulated; source stayed unchanged.

No model chose these operations. We ran no real voice understanding, backend Codex, ASR/TTS, judge, Pass@1 reproduction or performance benchmark.

Benchmark documentation: https://github.com/HengtaoWu/xlive/tree/704ebf5111eca17682b1c7312239f8a71cd72368/benchmark

![Little M validates episodes, WAV inventory and sandbox behavior before real-model call testing](../../assets/images/xlive-dual-async-voice-task-control-review-fig-03.png)

## Published artifacts still have access and runtime requirements

The Dual page lists roughly 31B BF16 parameters. Its package includes Base plus Dual artifacts; loading Base through stock Transformers or vLLM does not execute the dual branches. Use the supplied reference path or custom integration.

The SFT card reports 75,117 unique message trajectories and 96,707 effective exposures after repetitions. These are synthetic conversational records, not 75,117 audio recordings or factual search results.

Both the model and SFT pages require login and acceptance of access conditions; anonymous file requests returned 401. We did not accept those conditions for the user or download gated files. Source, Dual and SFT state Apache 2.0, while third-party components retain their terms.

The reference Linux deployment uses six RTX 4090 GPUs: four for Dual, one shared by ASR/Smart Turn and one for TTS. This is an author reference layout, not a measured minimum. We did not run full setup or download the stack.

Model: https://huggingface.co/HengtaoWu/X-Live-Dual

Training data: https://huggingface.co/datasets/HengtaoWu/X-Live-SFT

Benchmark data: https://huggingface.co/datasets/HengtaoWu/AsyncVoiceBench

A useful first adoption step is to test an existing workflow's lifecycle: answers during pending work, preserved constraints after amendment, and stale results after cancellation. Establish acceptance criteria before taking on the full voice deployment.

## FAQ

### Is X-Live one direct-audio model?

The reference system combines ASR, turn detection, language modeling, TTS and an asynchronous backend. Dual separates dialogue from tool control within its frontend.

### Does 0.470 mean general call success?

It is the benchmark's exact single-attempt operation/argument/final-state pass rate. Conversation quality and real business outcomes need separate evaluation.

### Can anyone anonymously download and launch the weights?

The checked HF pages require acceptance of access conditions. Dual execution also needs its integration, and a full voice system adds speech services and a backend Agent.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
