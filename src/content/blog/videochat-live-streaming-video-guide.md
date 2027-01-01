---
title: "VideoChat-Live：盯着一只杯子，AI 该在什么时候开口？"
titleEn: "VideoChat-Live: When Should a Video Assistant Speak Up?"
description: "南京大学等团队发布 VideoChat-Live，让视频助手一边回答一边继续观察。本文从拿起杯子的例子出发，拆解主动提醒、重复报警、视觉历史和采样节奏，解释为什么每秒采四帧推不出端到端延迟。"
descriptionEn: "How VideoChat-Live decides when to speak, handles repeated alerts and retains visual history, and why four samples per second tell us little about latency."
wechatTitle: "VideoChat-Live：AI 看视频，何时该开口？"
wechatDigest: "手碰到杯子、杯子离开桌面、一直拿在手里。哪一刻该提醒，又该提醒几次？"
pubDate: "2027-01-01"
updatedDate: "2027-01-01"
category: "Tech-News"
tags: ["VideoChat-Live", "流式视频理解", "多模态模型", "主动交互", "南京大学"]
heroImage: "../../assets/images/mage-vl-local-mac-apple-silicon-image-video-banner.jpg"
lastPublishedAt: "2027-01-01T01:26:38Z"
---

> **一句话结论**：VideoChat-Live 让用户只提一次要求，视频助手持续观察，自行决定什么时候回应，并在回答期间继续接收画面。评价这种助手，要把漏报、抢答和重复提醒分开看。

“有人拿起杯子的时候告诉我。”

这是 VideoChat-Live 仓库里的一道示例题。把它拆成三个镜头，难处就出来了。手伸向杯子，碰到把手又缩回去。第二次，杯底终于离开桌面。接下来十秒，杯子一直握在手里。

第一段就开口，提醒早了。第二段没反应，错过了动作。第三段每秒都说一次“他拿着杯子”，每句话都描述对了画面，整段体验却糟透了。

![手靠近杯子时等待，杯底离开桌面时提醒一次，持续握住时避免重复报告](../../assets/images/videochat-live-streaming-video-guide-fig-01.jpg)

## 一句回答跨了好几秒，算几次提醒？

南京大学 MCG 等团队在 2026 年 12 月 31 日公布了项目主页、模型权重和推理代码。项目标题里的“双工”指向一个具体能力。助手开始生成回答之后，观察画面的过程仍在继续。假如一句话还没讲完，画面里的人已经放下了杯子，后续观察仍有机会接住这个变化。

这里有个训练上的麻烦。系统可能分几个时间步说完一句话。第一步决定“现在值得提醒”，后面几步只是在把这句话说完。如果一条长回答贡献了大量续写样本，训练时最关键的开口时机反而容易被淹没。

团队在项目页里介绍了两种处理方法。

- **Streaming-SFT** 把完整回答当作一个单位，围绕回答起点安排沉默样本，并降低续写片段的训练权重，让开始回答和继续回答得到不同的处理。
- **Streaming-RL** 先把属于同一回答的片段拼起来，再将完整回答与带时间窗的目标事件一一匹配。奖励同时考虑内容质量、时机、漏报和重复提醒。

回到杯子的例子。“他拿起了”和“桌上的杯子”可能是同一句话的两截。拼起来再评分，既能避免把后半句误罚成又报了一次，也能让真正重复的第二条提醒无处重复领分。

## 每秒采四帧，能在 250 毫秒内提醒吗？

从公开命令行示例推不出这个结论。打开仓库的 cli.py，可以看到两段分开的循环。第一段从视频文件取帧。按示例的 4 fps，一个完整的视频秒里，程序尝试在 0、0.25、0.5 和 0.75 秒处各取一帧，放进同一组。第二段把这一组画面一起交给后端，调用一次 step。

![示例在一秒内取四个画面，合为一次后端观察，文件取帧发生在步骤计时之前](../../assets/images/videochat-live-streaming-video-guide-fig-02.jpg)

还有一个容易错过的细节。命令行程序先把指定范围内的帧组准备好，释放视频文件，再开始逐步计时。所以结果文件里的 latency_seconds 不包含前面读取视频和定位帧的时间。它可以帮助分析一次后端处理用了多久，却无法回答一个拿着摄像头的用户要等多久。

假如要给提醒产品写验收条件，我会要求留下三个时间点。杯底什么时候离桌？助手什么时候决定回应？用户什么时候看到第一条有效提示？前两者相隔很久，先查观察和决策。后两者相隔很久，再去看传输、显示或语音播报。这是工程建议，本文没有测量设备延迟。

## 记得最初的问题，还记得最初的画面吗？

运行文档和 history.py 把明确提问的轮次单独保留。普通观察则按时间管理，每轮对应一秒视频。三个动态档位在普通历史达到上限后的下一次决策中加入新一轮，再移除最早的普通轮次。

| 档位 | 触发整理的普通历史 | 整理后保留 |
| --- | ---: | ---: |
| high | 128 秒 | 64 秒 |
| balanced | 32 秒 | 16 秒 |
| lite | 8 秒 | 4 秒 |

![三个动态档位的普通历史上限与保留量，明确提问的轮次单独保留](../../assets/images/videochat-live-streaming-video-guide-fig-03.jpg)

这会影响你怎样给任务下定义。“拿起杯子时告诉我”主要看近处的动作。“他第二次拿起同一只杯子时告诉我”还需要记住第一次发生过什么，以及两次是不是同一个物体。即使问题始终保留，第一次拿杯子的画面也可能早已移出普通历史。对需要可靠计数的应用，我会另存事件时间和对象标识，给后续核对留依据。

## 公开成绩应该怎么看？

项目组列出了 4B 和 Pro（35B-A3B）两个版本。下面摘取公开表格里的三项分数，按各自指标阅读。

| 作者报告的指标 | 4B | Pro |
| --- | ---: | ---: |
| InteractionBench | 54.7 | 56.0 |
| OmniMMI-PA 首次命中准确率 | 62.0 | 76.5 |
| StreamingBench Real-Time | 87.1 | 89.9 |

两版在 InteractionBench 上相差 1.3 分，在 OmniMMI-PA 的首次命中指标上相差 14.5 分。做一次性提醒时，我会优先查看后者的任务定义和漏报案例。仅凭三个分数，无法断定它在特定摄像头上能多快提醒，更无法推算连续看一小时会打扰用户几次。

## 常见问题

### 有现成的摄像头应用吗？

本次核对的仓库提供推理运行代码、后端适配器和视频文件示例。要做摄像头产品，还要处理实时取流、积压帧和提醒交付。项目名称里的 Live 不能替代这部分接入说明。

### 4B 版本可以直接在 Mac 上运行吗？

仓库列出的安装路线是 Linux、Python 3.10 或 3.11，以及匹配 CUDA 的 PyTorch。现有说明不足以确认 Apple Silicon 原生支持，也不能仅凭参数量给出内存承诺。

### 已经发布技术报告和电脑操作模型了吗？

截至 2027 年 1 月 1 日，主页仍把技术报告和 VideoChat-Live-CUA 权重标为待发布。主页介绍了桌面交互方向，公开的 Pro 和 4B 模型入口另列。

## 原始资料

项目主页与方法说明

https://mcg-nju.github.io/VideoChat-Live/

仓库、作者成绩表和模型入口

https://github.com/MCG-NJU/VideoChat-Live

固定版本的推理文档、采样循环与历史管理

https://github.com/MCG-NJU/VideoChat-Live/blob/0ec0510a88908387322540d1ba1dc3ee3aa6f41e/Inference/README.md

https://github.com/MCG-NJU/VideoChat-Live/blob/0ec0510a88908387322540d1ba1dc3ee3aa6f41e/Inference/videochat_live/cli.py

https://github.com/MCG-NJU/VideoChat-Live/blob/0ec0510a88908387322540d1ba1dc3ee3aa6f41e/Inference/videochat_live/history.py

Mycelium Protocol 仅静态核对官网、文档和源码。未下载权重、安装运行环境或调用模型验证。杯子场景是围绕官方示例问题的推演，所有成绩来自项目组。

---

> © 2027 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: VideoChat-Live takes a standing request, decides when to respond and keeps observing as it answers. A useful evaluation counts missed events, premature alerts and repeated reminders separately.

“Tell me when the person picks up the cup.”

Consider three moments inspired by this repository example. A hand touches the handle and retreats. On the second attempt, the cup leaves the table. It stays in the person’s hand for ten seconds.

An alert at first contact is premature. Silence at lift-off misses the event. Repeating “the person is holding the cup” every second afterward gives accurate descriptions and a terrible experience.

![Wait during the reach, alert once at lift-off and avoid another alert while the cup stays in hand](../../assets/images/videochat-live-streaming-video-guide-fig-01.jpg)

## How many alerts are in one long answer?

Nanjing University’s MCG and collaborators announced the project page, checkpoints and inference code on December 31, 2026. Full duplex here means that the assistant continues observing as it generates a response. If the person puts the cup down mid-sentence, subsequent observations can capture that change.

One answer may span several steps. Only the first decides whether the event warrants an interruption. Long responses produce many continuation examples that could overwhelm that opening decision during training.

The team describes two ways to handle this distinction.

- **Streaming-SFT** treats a complete reply as a unit. It allocates silence examples relative to the start of the response and downweights subsequent fragments.
- **Streaming-RL** joins fragments before matching complete replies one-to-one with target events in time windows. The reward accounts for timing, content, missed events and redundant alerts.

“The person picked up” and “the cup on the table” can belong to one response. Scoring the whole reply protects its second half from a duplicate penalty. A genuinely separate reminder cannot claim the same target a second time.

## Do four frames per second mean a 250 ms alert?

The published CLI has two loops. The first samples a video file. At the example setting of four frames per second, it attempts to read frames at 0, 0.25, 0.5 and 0.75 seconds within a full second of video. The second loop passes the entire group to one backend step.

![Four samples form one observation and the CLI samples the file before timing backend steps](../../assets/images/videochat-live-streaming-video-guide-fig-02.jpg)

The CLI prepares the requested groups and releases the video file before starting the per-step timer. The latency_seconds field therefore excludes that earlier seeking and decoding work. It cannot establish how long a camera user waits.

For a product review I would ask for three timestamps. When did the cup leave the table? When did the assistant decide to respond? When did a useful alert reach the user? A long first interval points toward observation and decision-making. A long second interval suggests looking at transport, display or speech delivery. This is a proposed diagnostic, not a device measurement.

## What stays in visual history?

Explicit question turns stay pinned outside the ordinary history budget. Each ordinary observation represents one second of video. Once the upper threshold is reached, the next decision includes the incoming turn and discards the oldest ordinary turns until the lower target is met.

| Profile | Upper threshold | Retained after compaction |
| --- | ---: | ---: |
| high | 128 seconds | 64 seconds |
| balanced | 32 seconds | 16 seconds |
| lite | 8 seconds | 4 seconds |

![Dynamic history thresholds for high, balanced and lite with question turns tracked separately](../../assets/images/videochat-live-streaming-video-guide-fig-03.jpg)

“Tell me when someone picks up a cup” mostly depends on recent motion. “Tell me the second time someone picks up the same cup” requires an earlier event and an object identity. The question can remain available long after the first pickup has left ordinary history. For reliable counting, I would keep a separate record of event times and object identifiers.

## Reading the published scores

The team lists 4B and Pro (35B-A3B) checkpoints. These are selected author-reported results.

| Metric | 4B | Pro |
| --- | ---: | ---: |
| InteractionBench | 54.7 | 56.0 |
| OmniMMI-PA first-hit accuracy | 62.0 | 76.5 |
| StreamingBench Real-Time | 87.1 | 89.9 |

The gap is 1.3 points on InteractionBench and 14.5 points on first-hit accuracy. For a one-time reminder, I would inspect the latter task definition and missed events first. These scores cannot predict camera latency or the number of unwanted interruptions in an hour.

## FAQ

### Is a camera application included?

The reviewed release provides inference code, backend adapters and a video-file example. Live capture, backlog management and alert delivery still need application-level decisions.

### Does the 4B release run directly on a Mac?

The published installation path specifies Linux, Python 3.10 or 3.11 and CUDA-compatible PyTorch. The instructions do not establish native Apple Silicon support or a memory requirement based on parameter count alone.

### Are the technical report and computer-use checkpoint available?

On January 1, 2027, the project page marked both the technical report and VideoChat-Live-CUA checkpoint as forthcoming. It lists Pro and 4B separately.

## Sources

Project page and methods

https://mcg-nju.github.io/VideoChat-Live/

Repository, results and model links

https://github.com/MCG-NJU/VideoChat-Live

Pinned runtime guide, sampling loop and history policy

https://github.com/MCG-NJU/VideoChat-Live/blob/0ec0510a88908387322540d1ba1dc3ee3aa6f41e/Inference/README.md

https://github.com/MCG-NJU/VideoChat-Live/blob/0ec0510a88908387322540d1ba1dc3ee3aa6f41e/Inference/videochat_live/cli.py

https://github.com/MCG-NJU/VideoChat-Live/blob/0ec0510a88908387322540d1ba1dc3ee3aa6f41e/Inference/videochat_live/history.py

Mycelium Protocol reviewed public documentation and code only. We downloaded no weights, installed no runtime and ran no models. The cup scenario expands on the sample question. All scores come from the project team.

---

> © 2027 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
