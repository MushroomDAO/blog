---
title: "MiniSkydive：边听边操作的桌面Agent，记忆如何跨重启保留？"
titleEn: "MiniSkydive: Streaming Desktop Actions and Persistent Memory"
description: "MiniSkydive把语音、屏幕观察、快速动作和规划检查连成桌面Agent。本文核对MiG-NJU仓库、Apache 2.0许可、平台入口与模型配置，并以10项定向测试检查部分语音处理和跨重启记忆；区分模拟验证、真实桌面控制与本地推理边界。"
descriptionEn: "MiniSkydive source review: streaming voice and screen actions, persistent memory, platform paths and ten bounded tests, with local and remote model boundaries."
wechatTitle: "MiniSkydive：边听边操作的桌面Agent"
wechatDigest: "核对流式动作与跨重启记忆，区分本地语音识别、远程模型和实际桌面控制。"
pubDate: "2026-12-20"
updatedDate: "2026-12-20"
category: "Tech-News"
tags: ["AI Agent", "Computer Use", "语音交互", "开源工具", "MCP"]
heroImage: "../../assets/images/atticus-mac-voice-assistant-banner.jpg"
lastPublishedAt: "2026-12-20T14:08:53Z"
---

> **一句话结论**：MiniSkydive把语音、屏幕观察和动作执行接成持续交互的桌面Agent，值得关注的是流式处理与持久记忆；10项定向测试通过，但真人语音、真实桌面控制和端到端延迟尚未实测。

MiniSkydive尝试让你一边说任务，Agent一边理解屏幕并准备操作，而不必每次都等一段完整对话结束。项目来自MiG-NJU，采用Apache 2.0许可；本文检查提交`0adca31b1c502c883ce69a73916991389e3f95c5`，Python包声明版本为0.1.0。

你发来的地址在换行处断开，完整仓库是：https://github.com/MiG-NJU/MiniSkydive

项目主页：https://miniskydive.github.io

组织页：https://github.com/MiG-NJU

组织页自述为南京大学多模态智能小组。README将项目定位为Skydive风格的开源探索，本文按这个独立仓库介绍，不将其能力描述当作OpenAI官方产品的验证结果。

## 边说边做，提前做的究竟是什么？

普通语音助手经常需要走完“说完—转写—规划—执行”一整轮。MiniSkydive让语音片段和屏幕更新持续进入运行时，并支持在话还没说完时准备动作。

这会带来一个具体问题：前半句话与完整意图可能不同。代码为部分语音单独设置了提前准备逻辑，测试也区分允许的准备动作和必须等待完整输入的动作。不能把“提前打开一个应用”和“提前完成整个用户任务”混为一谈。

配置包含屏幕变化触发、部分语音调度和动作后的新画面等待。它们描述的是调度机制，不是任何电脑、网络和模型组合都能达到的响应时间保证。

![小M先根据未完成的话准备工具，完整指令到达后再继续执行](../../assets/images/miniskydive-streaming-desktop-agent-memory-review-fig-01.png)

## 快动作与慢检查怎样配合？

快路径按模型流式输出逐条调度动作；规划路径再判断任务是否完成、是否继续，以及下一步计划。规划期间也可以记录新画面，回到动作路径时使用更新的屏幕信息。

我更看重后半段：当页面还在加载、窗口刚移动，或上一步没有产生预期结果时，Agent能否承认任务未完成，并重新读取当前状态。发出点击指令与得到目标结果，需要两份不同的证据。

仓库也提供Shell工具和MCP接入路径。它们扩大了可调用能力，但不能替代任务边界、结果检查和人工接管。对日常工作，先用一个结果容易核对的小任务测试这些环节，比直接交付长时间复杂操作更有参考价值。

![小M把动作结果交给检查台，依据新屏幕决定继续还是结束](../../assets/images/miniskydive-streaming-desktop-agent-memory-review-fig-02.png)

## “电脑记忆”具体保存了什么？

源码里的HistoryStore并非只保留聊天摘要。它会把用户输入、动作与回复写入历史记录，将结构化事件写入`events.jsonl`，并保存屏幕帧。启动时可以构建历史摘要，也能按关键词和时间范围取回相关记录与截图。

本次测试用临时目录模拟两次启动：第一次保存文字、动作和合成画面，第二次重建运行时，再检查历史能否进入记忆、帧序号能否延续，以及关键词召回是否包含原来的截图。另一个用例检查统一桌面历史与隔离会话的差别。

这证明了测试样本下的持久化与回读路径，并不证明它能准确理解电脑上的所有文件、聊天和应用。被记录的内容、召回范围与模型理解质量，仍然是不同的问题。

实际使用时，也需要知道这些记录在哪里、是否仍需保留，以及哪些截图会进入配置的视觉模型。默认配置的历史目录为`runs`，应用环境还可能解析到用户数据目录；应查看当前配置与实际文件，而不是仅凭“本地应用”推断数据路径。

![小M把文字、动作和屏幕帧放入带时间标记的档案，再在重启后取回](../../assets/images/miniskydive-streaming-desktop-agent-memory-review-fig-03.png)

## 本地ASR是否意味着完全本地运行？

README说明默认采用SenseVoice-Small int8本地语音识别，也允许配置独立的远程ASR服务。视觉推理模型则需要支持图像输入的OpenAI兼容接口，使用URL、模型名和Token配置。

因此，语音识别在本机完成，并不能证明屏幕图像和推理也不出机。是否离线、模型是否收费、截图发送到哪里，取决于所选端点和实际工作流。本文没有连接真实视觉模型，也没有测量README提到的ASR延迟。

| 入口 | 仓库给出的状态或条件 |
|---|---|
| macOS应用 | macOS 14+，Apple Silicon推荐，需相应系统权限 |
| Windows | Windows 10/11 x64预览版与安装指南 |
| Linux | x86_64预览版，文档区分X11与Wayland依赖 |
| Android | APK与ADB控制路径 |
| Agent接入 | MCP stdio服务与通用Skill文档 |

这些是项目文档描述的入口，不是本次跨平台兼容性测试结果。原生应用、手机连接和MCP调用也应分别验收。

## 我们实际验证了什么？

使用隔离Python 3.12环境，运行仓库的两份定向测试：

```bash
python -m pytest -q \
  tests/test_persistent_memory.py \
  tests/test_streaming_partial_asr.py
```

首次仅安装最小测试依赖时，结果为2通过、8失败，原因是缺少默认Silero VAD资源。按安装脚本的依赖方式补齐`onnxruntime`和不带额外依赖的`silero-vad`后，保持源码不变复跑，10项全部通过。

测试使用模拟ASR与LLM、合成屏幕、dry-run执行器及临时历史目录。覆盖的行为包括跨重启记忆、会话边界、部分语音准备动作及规划期间的新画面处理。本次没有安装原生应用、授予系统控制权限、录制真人语音或当前桌面、连接真实模型服务、测试安卓设备，也没有做速度基准。

## 常见问题

### 它是一个新发布的语音模型吗？

主要是桌面Agent应用和运行时，连接语音识别、视觉模型、动作与记忆。仓库不等于一个新训练完成的统一模型权重包。

### 能直接替换现有RPA吗？

目前应按具体任务验证。固定流程成功率、页面变化恢复、停止与接管、权限和历史保留都需要检查；10项模拟测试不能证明生产流程已可替换。

### 怎样先体验最有价值？

选一项可撤回、结果可见的简单任务，核对模型端点、系统权限和停止方式，再检查动作是否真正达到目标。需要MCP或手机控制时，再分别测试对应入口。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: MiniSkydive connects voice, screen observation and desktop actions through a streaming runtime with persistent memory. Ten targeted tests passed; real speech, live desktop control and end-to-end latency remain unmeasured.

MiniSkydive is a MiG-NJU desktop-agent project under Apache 2.0. We inspected commit `0adca31b1c502c883ce69a73916991389e3f95c5`; its Python package declares version 0.1.0. The supplied URL was split across lines.

Repository: https://github.com/MiG-NJU/MiniSkydive
Homepage: https://miniskydive.github.io
Organization: https://github.com/MiG-NJU

The organization describes itself as the Multimodal intelligence Group at Nanjing University. The repository calls this a Skydive-style exploration; its demonstrations are not verification of an official OpenAI product.

## What can happen before a sentence ends?

The runtime accepts partial speech and changing screens rather than treating every request as one completed conversational turn. Some preparation can begin before the final transcript.

Incomplete speech can change meaning. The code therefore distinguishes early preparation from actions that must wait for complete input. Launching an application early is different from completing the user's whole task. The tests exercise that distinction with synthetic inputs.

Screen-change triggers, partial-speech scheduling and post-action frame waits describe a mechanism. They do not guarantee the same response time across models, computers or network conditions.

![Little M prepares tools from partial speech and waits for the complete instruction](../../assets/images/miniskydive-streaming-desktop-agent-memory-review-fig-01.png)

## Fast actions still need outcome checks

The fast path dispatches streamed actions. A slower planning path judges completion, whether to continue and what to do next. New frames can be recorded during planning so the next step need not rely solely on an older screen.

For practical work, the important distinction is between issuing a click and obtaining the intended result. A changing page or moved window makes fresh observation and an honest “not complete” decision valuable.

Shell tools and MCP integration broaden the available operations. They still need bounded tasks, observable acceptance and a way for the user to take over. Start with a small task whose result is easy to inspect.

![Little M checks an action against the updated screen before continuing](../../assets/images/miniskydive-streaming-desktop-agent-memory-review-fig-02.png)

## Persistent memory has concrete files

HistoryStore saves user inputs, actions and replies, structured events in `events.jsonl`, and screen frames. It can build a startup digest and recall records or screenshots by keyword and time window.

Our selected test creates a temporary archive, saves text and synthetic screens, then reconstructs a runtime as a second launch. It checks hydration, continuing frame numbers and recall of earlier screenshots. Another case checks unified desktop history and isolated sessions.

This establishes persistence and readback for the tested examples. It does not establish accurate understanding of every file, conversation or application. Recording, retrieval and model interpretation remain separate questions.

Users also need to know where history is stored and which screenshots reach the configured vision endpoint. The configuration defaults to a `runs` directory, with application contexts able to resolve paths into user data storage. Inspect actual configuration and files rather than inferring a data boundary from “local app.”

![Little M archives text, actions and screenshots on a timeline and recalls them after restart](../../assets/images/miniskydive-streaming-desktop-agent-memory-review-fig-03.png)

## Local transcription is one component

The README describes built-in SenseVoice-Small int8 transcription and an optional independent remote ASR service. Visual reasoning requires an OpenAI-compatible model endpoint supporting image input.

Local ASR alone therefore does not establish fully local vision or reasoning. Offline operation, inference charges and screenshot destinations depend on the configured services. We did not connect a real vision model or reproduce the advertised ASR latency.

The documented interfaces include macOS 14+, Windows 10/11 x64 and Linux x86_64 preview builds, Android APK/ADB workflows, and an MCP stdio server with a universal Skill. Those are documented paths, not our cross-platform compatibility results. Native apps, phone control and MCP clients require separate checks.

## What did the tests establish?

In an isolated Python 3.12 environment, we selected `test_persistent_memory.py` and `test_streaming_partial_asr.py`. The first minimal-dependency attempt passed two tests and failed eight because the default Silero VAD resource was missing. After adding `onnxruntime` and `silero-vad` without extra dependencies, following the installation script's dependency approach, the unchanged source passed all ten.

These tests use mocked ASR/LLM, synthetic screens, dry-run execution and temporary history files. They exercise persistence, session boundaries, partial-speech preparation and fresh frames during planning. We did not install the native application, grant OS-control permissions, capture real speech or the current desktop, connect real model services, test Android hardware or benchmark latency.

## FAQ

### Is this a new speech model?

It is primarily an application and agent runtime connecting transcription, vision models, actions and memory. The repository is not a newly trained unified model-weight release.

### Can it replace an existing RPA workflow immediately?

Validate the specific workflow first: completion, recovery from UI changes, stopping, human takeover and permissions. Ten bounded tests do not establish production readiness.

### What is a useful first trial?

Choose a reversible task with a visible result, check the endpoint and permissions, and learn the documented stopping controls. Test MCP and phone paths separately if needed.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
