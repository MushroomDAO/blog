---
title: "Fish Realtime1-Mini与ATD：模型、通话系统和延迟"
titleEn: "Fish Realtime1-Mini and ATD: Models, Calls and Latency"
description: "Fish Audio公开Realtime1-Mini与ATD权重和参考通话服务。本文核对35B-A3B架构、320ms轮次检测、84.9榜单分数与B200/H200测试口径，跑通22项CPU替身服务测试，并说明托管端与自托管系统、社区许可和真实部署条件之间的区别。"
descriptionEn: "Review Fish Realtime1-Mini and ATD: model roles, hosted versus open serving, benchmark scope, community license and 22 local CPU loopback tests with model stand-ins."
wechatTitle: "Fish实时语音：模型、打断与延迟"
wechatDigest: "拆解Realtime1-Mini与ATD，核对榜单和延迟口径，并跑通22项参考服务测试。"
pubDate: "2026-12-21"
updatedDate: "2026-12-21"
category: "Tech-News"
tags: ["语音AI", "AI Agent", "MoE", "实时语音", "开源模型"]
heroImage: "../../assets/images/coqui-tts-xtts-streaming-model-license-boundaries-banner.jpg"
lastPublishedAt: "2026-12-21T01:02:43Z"
---

> **一句话结论**：Fish Realtime把听懂语音、决定何时接话与发声分成可组合部件；读成绩时要分清托管系统、开放参考实现和单组件测试，77–85ms也不是用户听到回答的完整延迟。

Fish Audio公开了Realtime1-Mini与配套ATD。最值得开发者注意的，是它如何处理通话中的“说完了吗”“只是附和吗”“用户又补了一句”。这些判断会直接影响工具调用和回答能否被打断。

仓库：https://github.com/fishaudio/fish-realtime

Realtime1-Mini报告：https://arxiv.org/abs/2612.21664

ATD报告：https://arxiv.org/abs/2612.21921

本次读取的仓库提交固定为`062d240559d4446204c5b88ef2ceecc5de17580b`，并在本机执行了参考服务器的22项测试。下面分别说明作者报告和实际验证范围。

## Realtime1-Mini并不独自完成发声

仓库将Realtime1-Mini-Thinker定位为语音输入、文本与工具调用输出的推理模型。它通过因果音频编码器直接读取用户音频，中间不必先得到ASR转写；输出仍需交给语音层。

35B-A3B描述的是语言主干：总参数约35B，每Token激活约3B，另有音频编码器。这能减少每步计算，但不意味着只需装下3B权重。

完整参考系统的职责分工是：

| 部件 | 负责什么 |
|---|---|
| ATD | 连续判断用户发言、附和、打断与话轮结束 |
| Thinker | 听取音频、推理、生成回复或工具调用 |
| S2-Pro等语音层 | 把回复变成可播放声音 |
| 通话服务器 | 管理事件、工具结果、播放与历史状态 |

当前README还明确区分托管服务与开放参考实现：线上系统使用Live 3语音交互层；`realtime/`参考服务则组合开放ATD、Thinker与S2-Pro。参考文档说明线上轮次检测版本为160ms，开放ATD是320ms。不能将线上成绩自动赋给自托管组合。

![小M分别协调听懂语音、决定接话和播放回答三个部件](../../assets/images/fish-realtime1-mini-atd-voice-agent-review-fig-01.png)

## ATD的320ms意味着什么？

320ms是开放模型持续处理和输出状态的音频块节拍，不是整个Agent每次回答的固定延迟。ATD还会接收助手正在播放还是空闲的状态，帮助区分“嗯嗯”这种附和与真正要接管话轮的发言。

参考服务把这些状态落实成动作：

- 用户似乎结束：先起草回答，暂不播放。
- 用户继续补充：丢弃这份草稿。
- 确认结束：播放已准备好的回答。
- 用户打断：停止播放，历史只保留用户实际听到的部分。

这一设计的价值，在于把可撤回的生成和不可撤回的播放分开。生成得早能省等待；过早把声音送出去，则可能打断用户尚未完成的表达。

ATD技术报告的85.3%–92.8%，是十种语言的“话轮结束”事件F1范围，不能理解为所有状态或所有对话场景的统一准确率。不同事件需要分别看，尤其是打断与附和之间的混淆。

![小M在用户停顿时起草，续说时撤回，确认结束后才播放](../../assets/images/fish-realtime1-mini-atd-voice-agent-review-fig-02.png)

## 榜单、首Token与640并发，分别测了什么？

仓库汇总的作者数据需要放回各自条件：

| 数字 | 对象与边界 |
|---|---|
| S2S Index 84.9 | Artificial Analysis S2S v2.1托管生产端点，报告时23个系统中第5 |
| Big Bench Audio 99.7、τ-Voice 2.0 80.7 | 作者比较的主要实验室旗舰实时系统中，两项居首 |
| TTFT 77–85ms | 单张B200、相同架构较早检查点、SGLang持久会话，模型首Token |
| 640会话、p99 53.3ms | 单张H200上的ATD内部服务引擎，10分钟长短上下文混合负载 |

因此，“双项第一”需要保留比较范围；原素材中的“T-Voice”对应的是τ-Voice。仓库同时列出Arena Task Success为82.6，评估产品时也应该查看这类实际任务结果，而非只选最高分。

ATD并发测试还有重要条件：预先计算log-mel特征，通过本机回环按320ms节拍发送，640会话的上下文年龄错开。报告说明，如果所有会话同时增长到2000块上限，容量为383会话。这不是640路完整Thinker加语音合成电话服务的容量承诺。

TTFT到第一段可听语音之间，还包括推理、文本释放、语音合成、缓冲与传输。最终应以客户端的可听响应测量交互体验。本文没有复测上述GPU成绩。

## 本地22项测试，验证到哪一步？

我们在独立Python 3.12.14环境运行仓库现有测试：

```bash
cd realtime
python -m pytest -q tests
```

结果为22项通过，源码保持原样。测试启动真实的本机WebSocket通话服务器，但ATD、Thinker和语音服务均由脚本替身提供，音频也是合成数据。

覆盖的行为包括：提前生成到确认结束才播放、续说时取消草稿、打断后修剪历史、连续工具调用、语音流中断、模型请求失败后的恢复，以及会话结束后的清理。它们对验证编排逻辑有用。

这些测试不验证ATD识别真实语音的能力，也没有加载35B或4B模型、运行CUDA服务、拨打电话、评估音质或测量端到端延迟。测试通过只能说明这份参考服务器在所覆盖的替身场景下行为符合断言。

![小M用替身服务检查事件编排，再把真实语音和GPU验收留给下一步](../../assets/images/fish-realtime1-mini-atd-voice-agent-review-fig-03.png)

## 开发者怎样评估是否值得接入？

先用自己的业务录音和工具流程做小规模验收：用户报数字中途停顿、补充条件、用“嗯”附和、真正打断，以及工具返回慢时继续说话。建议分别记录误打断、漏打断、任务完成和可听响应时间。这里是下一步建议，并非本文已运行的模型实验。

协议也要核对具体功能。参考实现提供OpenAI Realtime风格WebSocket接口，但文档列明客户端主动`input_audio_buffer.commit`、仅文本输出、用户转写和旧beta事件名尚未实现。“兼容”不等于覆盖每个客户端使用的功能。

硬件方面，参考文档给出的Thinker权重约66GB，示例使用两张B200分别承载模型与ATD/语音层，运行12路通话；这仍是作者报告，不能由“每Token激活3B”推断轻薄笔记本可完整承载。

最后要核对许可。仓库和相关权重采用Fish Audio Community License v1.1，包含收入门槛、托管服务及用途限制，并非MIT或Apache 2.0式宽松许可。条款对有限商用设有合并年度收入低于50万美元等条件；Hosted Service另有授权要求和具体例外。参考组合的S2-Pro权重还需分别查看其许可。

许可原文：https://github.com/fishaudio/fish-realtime/blob/062d240559d4446204c5b88ef2ceecc5de17580b/LICENSE

参考服务文档：https://github.com/fishaudio/fish-realtime/tree/062d240559d4446204c5b88ef2ceecc5de17580b/realtime

## 常见问题

### Realtime1-Mini能直接输出声音吗？

开放Thinker负责语音输入、文本和工具调用输出，完整Agent还需ATD、语音输出层与会话编排。

### 77–85ms和640并发能合成一个指标吗？

前者是B200上较早检查点的模型首Token延迟，后者是H200上ATD引擎的特定负载测试，不能合成完整通话系统的承诺。

### 22项测试通过，能证明真实通话质量吗？

它验证参考服务器在脚本替身与合成音频场景下的事件和恢复行为。真实音频理解、音质、GPU容量和完整延迟仍需实测。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Fish Realtime separates audio reasoning, turn decisions and speech output. Keep hosted scores, open reference serving and component benchmarks distinct; 77–85ms is not the complete audible response delay.

Repository: https://github.com/fishaudio/fish-realtime

Reports: https://arxiv.org/abs/2612.21664 and https://arxiv.org/abs/2612.21921

We inspected revision `062d240559d4446204c5b88ef2ceecc5de17580b` and ran 22 existing reference-server tests locally. Author results and our checks have different scopes.

## Three roles behind one voice agent

Realtime1-Mini-Thinker takes speech and emits text or tool calls. Its causal encoder avoids an intermediate ASR transcript. The language backbone has 35B total parameters and activates about 3B per token; sparse activation does not reduce stored weights to 3B.

ATD decides when the caller is speaking, taking over or finishing. A speech layer voices the reply. The server coordinates playback, tool results and conversation history.

The current repository distinguishes its hosted Live 3 voice-interaction layer from the open reference combination of ATD, Thinker and S2-Pro. The reference documentation also distinguishes the hosted 160ms turn detector from the open 320ms detector. Hosted scores do not certify an identical self-hosted stack.

![Little M coordinates audio reasoning, turn decisions and speech playback](../../assets/images/fish-realtime1-mini-atd-voice-agent-review-fig-01.png)

## A pause can start work without committing speech

ATD processes audio in 320ms blocks and receives the assistant's playing/idle state. That cadence is different from a complete response time.

In the reference server, an eager turn end starts a silent draft. Resumed speech cancels it. A confirmed end permits playback. A caller interruption stops playback and trims history to what was actually heard.

This separates reversible preparation from audible commitment. A fast draft is useful only when the system can discard it correctly.

The ATD report's 85.3–92.8% range describes end-of-turn event F1 across ten languages. It is not one accuracy figure covering every state. Backchannels and interruptions require their own checks.

![Little M drafts during a pause, discards on resumed speech and plays after turn confirmation](../../assets/images/fish-realtime1-mini-atd-voice-agent-review-fig-02.png)

## Put the headline numbers back in context

The repository reports an Artificial Analysis S2S v2.1 index of 84.9 for its hosted production endpoint, fifth among 23 systems at the reported snapshot. Big Bench Audio 99.7 and τ-Voice 2.0 80.7 lead the compared major-lab flagship realtime systems. Those qualifiers matter. Arena Task Success, also listed at 82.6, deserves attention in a product evaluation.

The 77–85ms TTFT result uses an earlier checkpoint on one B200 with persistent SGLang sessions. It measures a model token, not sound reaching a user.

The 640-session figure belongs to the internal ATD engine on one H200. Its 10-minute mixed-age-context load reaches 53.3ms p99. The ATD report describes precomputed log-mel input over loopback at the 320ms cadence; all sessions simultaneously reaching the 2,000-chunk cap fit only 383. This is not a capacity claim for 640 complete Thinker-plus-speech calls.

Reasoning, text release, speech synthesis, buffering and transport still separate TTFT from audible response. We reproduced none of these GPU performance figures.

## What our 22 local tests established

In an isolated Python 3.12.14 environment, we ran the repository's existing command with source unchanged:

```bash
cd realtime
python -m pytest -q tests
```

All 22 tests passed. They exercise a real loopback WebSocket server with scripted stand-ins for ATD, Thinker and speech, using synthetic audio.

Coverage includes draft/commit ordering, cancellation on resumed speech, interruption history trimming, chained tools, broken speech streams, failed model requests and cleanup. This is useful evidence for orchestration behavior within the assertions tested.

No weights were downloaded or loaded. We ran no CUDA model service, real phone call, listening/quality assessment, concurrency benchmark or end-to-end latency measurement. Passing simulated-service tests does not establish real model understanding.

![Little M checks orchestration with stand-in services and leaves real-audio GPU acceptance for a later stage](../../assets/images/fish-realtime1-mini-atd-voice-agent-review-fig-03.png)

## Evaluate your actual call workflow

A useful next evaluation would include interrupted numbers, added conditions, acknowledgements, genuine takeovers and slow tools. Measure false/missed interruptions, task completion and audible response time separately. This is a proposed evaluation, not one we performed.

Check the protocol features your client requires. The reference server documents an OpenAI Realtime-style WebSocket subset; client-driven `input_audio_buffer.commit`, text-only output, caller transcripts and old beta event names are not implemented.

The reference deployment describes roughly 66GB of Thinker weights and a two-B200 layout handling 12 calls. These are author deployment notes, not our measurements or evidence of a laptop-sized complete stack.

Finally, the repository and associated weights use Fish Audio Community License v1.1, with revenue, hosting and use restrictions. Limited commercial use includes an aggregate annual-revenue threshold below US$500,000 and other conditions. Hosted Service requires separate authorization subject to defined exceptions. S2-Pro weights have their own terms. Treat these as source-available/open-weight releases with explicit conditions, rather than assuming MIT or Apache permissions.

License: https://github.com/fishaudio/fish-realtime/blob/062d240559d4446204c5b88ef2ceecc5de17580b/LICENSE

Reference documentation: https://github.com/fishaudio/fish-realtime/tree/062d240559d4446204c5b88ef2ceecc5de17580b/realtime

## FAQ

### Does the open Thinker produce speech itself?

It takes speech and emits text/tool calls. A complete agent adds ATD, speech output and session coordination.

### Can TTFT and 640 sessions describe one system target?

They refer to different components, GPUs and test conditions. They do not establish one full-call latency or capacity guarantee.

### Do 22 passing tests establish real call quality?

They establish covered reference-server behaviors against scripted services. Real audio understanding, voice quality, GPU capacity and full latency need separate tests.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
