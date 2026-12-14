---
title: "Manina手机AI模型：HD定位、Lite动作与本地部署边界"
titleEn: "Manina Phone AI: HD Grounding, Lite Actions and Local Use"
description: "Manina AI让模型从手机截图中定位控件，并通过不同产品路径输出动作。本文区分HD研究权重与Lite托管API，核对HD1.0外部定位头、HD1.1原生GGUF、非商业研究许可，以及96.81%定位成绩与完整任务成功率的区别；另复算公开预测并运行小型定位头检查，说明本地验证范围。"
descriptionEn: "Understand Manina HD versus Lite, research-only licensing, HD 1.1 GGUF support and benchmark limits, with prediction recounts and a small spatial-head check."
wechatTitle: "Manina：手机AI的定位与动作之别"
wechatDigest: "区分HD研究权重和Lite动作API，核对GGUF版本、许可与定位成绩的真实含义。"
pubDate: "2026-12-14"
updatedDate: "2026-12-14"
category: "Tech-News"
tags: ["AI", "GUI Agent", "视觉模型", "手机自动化", "本地部署"]
heroImage: "../../assets/images/manina-phone-ai-hd-grounding-lite-agent-model-guide-banner.jpg"
lastPublishedAt: "2026-12-14T02:52:53Z"
---

> **一句话结论**：Manina 是面向手机界面的 AI 模型与工具体系；HD 开放权重负责定位，Lite 托管 API 可返回下一步动作，开放下载、实际操作与商业许可需要分别判断。

你说的“manina，操作手机的 AI 模型”，对应的是 Manina AI。它让模型看手机截图、找出目标控件，并与规划器和执行端配合完成操作。项目还提供手机应用、CLI 和 ESP32 硬件路径，这些与模型权重不是同一件产品。

本次核对日期为 2026 年 12 月 14 日。我们读取了官方模型卡、论文和产品文档，检查了已发布预测与小型定位头，没有连接或控制真实手机。

官网：https://manina.ai

论文：Henry Yuan，Manina-4B-HD-1.0，https://arxiv.org/abs/2612.00985

*封面采用官方设备概念图，作为手机交互主题配图；它不是本机实测照片。该即插即用设备仍在候补名单阶段，不能据此理解为已上市或能在小设备上运行完整4B模型。*

## Manina HD 与 Lite，究竟差在哪里？

| 路线 | 提供什么 | 还缺什么 |
| --- | --- | --- |
| Manina-4B-HD | 根据截图和一个可见目标，输出框、点等定位结果 | 多步任务规划、执行端和结果验证 |
| Manina-4B-Lite 托管 API | 定位，以及点击、滑动、输入、等待、完成等下一步动作输出 | 客户端仍需执行动作并反馈新截图 |
| 手机应用、CLI、硬件 | 获取画面、传递动作、组织交互 | 具体模型、权限、连接环境与验收规则 |

HD 基于 Qwen/Qwen3.5-4B。它回答的是“这个按钮在哪里”，不是独立完成“帮我处理所有待办”。Lite 的 `/v1/act` 更接近操作决策，但服务器返回动作，不代表它绕过客户端直接接管手机。

![小M用放大镜找到按钮，另一侧的规划与执行模块把定位变成动作](../../assets/images/manina-phone-ai-hd-grounding-lite-agent-model-guide-fig-01.png)

官方模型与 API 说明：https://manina.ai/docs/api

## HD 1.0 与1.1，本地加载方式不能混用

HD 1.0 通过额外的 `locator.safetensors` 空间读出头得到坐标，不依赖逐个生成坐标数字。模型卡明确提醒：把1.0直接转换成普通 GGUF，不能期待标准聊天推理自动保留这套定位行为。

新发布的 HD 1.1 同时保留空间头路径，并增加标准聊天输出 `bbox_2d` JSON 的路径，坐标范围为0–1000。官方提供1.1 GGUF，用于支持相应架构与多模态输入的 llama.cpp 等工具。不同路径的输出结构和成绩要分别看。

| 作者报告的移动定位成绩 | 命中/样本 | 比例 |
| --- | ---: | ---: |
| HD1.0，空间头 `support_kl` | 485/501 | 96.81% |
| HD1.1，空间头 `support_kl` | 483/501 | 96.41% |
| HD1.1，原生聊天路径 Q4_K_M GGUF | 470/501 | 93.81% |

这里同时改变了解码路径与权重表示，不能把差距全叫作“四位量化损失”。同样，1.0论文的96.81%不能直接贴到1.1 GGUF上。

官方 GGUF 卡列出 Q4_K_M 文本模型约2.62GB，推荐配套的 `mmproj-F16.gguf` 约641MB。视觉投影文件是图片输入所需组件；磁盘文件大小也不是运行峰值内存。本次没有下载完整4B模型或GGUF，也没有验证具体Mac内存门槛。

HD1.0：https://huggingface.co/manina-ai/Manina-4B-HD-1.0

HD1.1：https://huggingface.co/manina-ai/Manina-4B-HD-1.1

官方GGUF：https://huggingface.co/manina-ai/Manina-4B-HD-1.1-GGUF

## 96.81%，为什么不是手机任务成功率？

ScreenSpot-v2 的这项指标检查：给定一张截图和一个目标，预测点击点是否命中标注区域。移动子集是501个项目；这不包含从启动应用、理解目标到多步操作完成的整条链路。

论文另有完整任务评估：在133项原生 iOSWorld 任务、纯视觉观察条件下，GPT-4o 规划器搭配 HD1.0，作者报告完整任务通过率26.3%，评分条目满足率65.5%。这个结果属于组合系统，不能归给HD单个定位模型。

![小M在单张截图上命中靶心，完整任务还要经过多道不同关卡](../../assets/images/manina-phone-ai-hd-grounding-lite-agent-model-guide-fig-02.png)

我们复算了模型仓库公开的1,272条预测：移动485/501、桌面317/334、网页396/437，总计1,198/1,272。用发布点坐标和标注框重新判断，统计一致。这是对已发布结果的检查，没有重新运行模型，也不能独立证明训练数据与评测数据没有重叠。

一个额外观察是：移动子集中，有134条命中的结果，其 `confidence` 低于0.5。官方1.0实现把这个字段组合自目标存在概率与区域质量估计；它不能直接当成“点对的概率”，也不宜未经校准就套统一阈值。

## 本机检查覆盖了哪些部分？

Mycelium Protocol 下载并核对了48,688,112字节的小型定位头，SHA-256与仓库LFS记录一致。20个权重张量均为有限值，12,171,522个参数严格加载成功。

随后，我们只执行经过检查的读出头数学定义，用合成的零隐藏状态在CPU上检查三种解码模式的输出形状、有限性和范围；另对四种图像尺寸检查32像素对齐及1,280视觉Token预算约束。

这不是完整模型的截图推理。Qwen视觉/语言骨干没有加载，检查也没有评价“看懂按钮”的能力。完整4B推理、Lite调用、GGUF效果、手机任务和速度/峰值内存均未实测。相关复算脚本、范围说明与文件摘要已保存，原始模型材料保留其原许可。

## 开放权重能直接拿来商用吗？

HD1.0、1.1及官方GGUF标注的是 Manina Research License1.0，而非MIT或Apache2.0。其条款限定非商业研究用途，并对商业部署、企业内部业务用途，以及利用材料或输出进行商业训练等作出限制；量化或格式转换也不会自动换掉原许可。

这与底座Qwen的Apache2.0许可要分开理解。若目标是产品集成，应查具体授权或托管API条款，不能仅凭“能下载权重”判断用途。

模型许可原文：https://huggingface.co/manina-ai/Manina-4B-HD-1.1/blob/main/LICENSE

## 真正操作手机，还需要什么？

官方DIY路线使用ESP32-S3传递屏幕与鼠标/键盘动作；它承担连接和执行工作，4B神经模型并不运行在这块小板上。当前CLI文档还提供无板卡路线，支持情况取决于手机、电脑和连接方式，不应把旧的硬件流程当成唯一入口。

使用云端模型时，截图需要送给所选服务；使用HD本地权重也仍需自己配置规划器和执行器。实际评估应从你自己的无敏感数据页面开始，分别记录定位、动作执行和任务验收，便于知道失败发生在哪一层。

![小M把模型、视觉投影和执行器分别装入系统，研究许可单独核对](../../assets/images/manina-phone-ai-hd-grounding-lite-agent-model-guide-fig-03.png)

官方页面的延迟口径也有变化：模型卡提到A100上的84/113ms，而当前API介绍列L4上的280/410ms。它们不是同一硬件条件，也不是你的手机端到端耗时。本次没有把任一数字写成本机性能。

硬件与链路：https://manina.ai/how-it-works

如果关注手机自动化测试，另一个维度是任务编排与设备运行器，可对照此前的拆解：https://blog.mushroom.cv/blog/mobile-agent-testers-ai-mobile-qa-emulator-evidence-review/

## 常见问题

### Manina能直接离线完成所有手机操作吗？

HD权重可供获许可的本地研究，但主要输出控件位置。完整任务仍需要规划、设备执行与反馈验证；Lite托管API则需要网络。本次没有验证离线手机闭环。

### 在Ollama或LM Studio中该看哪个版本？

应查看支持标准坐标文本输出的HD1.1及对应官方GGUF，并准备所需视觉投影与兼容运行时。不要把1.0外部空间头的成绩直接套到普通聊天转换版本。

### 96.81%能证明它比某个手机Agent更强吗？

不能直接证明。这是特定版本在静态移动控件定位集上的成绩，和完整任务、不同数据集或不同解码路径不可直接横比；本文的预测复算也不是独立推理复测。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Manina combines phone-oriented AI models and tools. Open-weight HD models localize controls; the hosted Lite API returns next actions. Grounding accuracy, device execution and commercial permission are separate questions.

Manina AI is the project behind the phone-use model you mentioned. A screenshot provides visual input; localization, planning and a device executor together make an action happen. Its apps, CLI and ESP32 route are separate from the model weights.

We reviewed the official cards, technical report and product documentation on December 14, 2026. We recounted released predictions and checked a small spatial head, without connecting or controlling a phone.

Website: https://manina.ai

Technical report by Henry Yuan: https://arxiv.org/abs/2612.00985

*The cover uses official concept-device artwork, not our test photography. The plug-and-play device remains a waitlist product; the image does not establish availability or imply that its small hardware runs the complete 4B model.*

## HD grounding versus Lite actions

| Route | Provides | Still requires |
| --- | --- | --- |
| Manina-4B-HD | Location of one visible target as a box, point and related scores | Planning, execution and outcome validation |
| Hosted Manina-4B-Lite | Localization and next-step actions such as tapping, swiping or typing | A client to execute actions and return new screenshots |
| Apps, CLI and hardware | Screen transport, action delivery and interaction orchestration | Compatible models, permissions and device connections |

HD builds on Qwen/Qwen3.5-4B. It answers where a control is. Lite's action endpoint adds decision outputs; returning an operation does not mean that the server directly controls a phone without a client.

![Little M separates finding a control from planning and executing its action](../../assets/images/manina-phone-ai-hd-grounding-lite-agent-model-guide-fig-01.png)

Official API overview: https://manina.ai/docs/api

## HD 1.0 and 1.1 use different loading paths

HD 1.0 predicts coordinates through an external `locator.safetensors` spatial head, rather than ordinary autoregressive coordinate text. Its card warns that a straightforward GGUF conversion does not preserve this behavior in a standard chat runtime.

HD 1.1 adds native `bbox_2d` JSON generation with 0–1000 coordinates while retaining the spatial-head path. Official GGUFs support compatible multimodal runtimes. Scores must remain attached to the correct version and decoding path.

| Author-reported mobile grounding | Hits/items | Rate |
| --- | ---: | ---: |
| HD 1.0 spatial head, `support_kl` | 485/501 | 96.81% |
| HD 1.1 spatial head, `support_kl` | 483/501 | 96.41% |
| HD 1.1 native-chat Q4_K_M GGUF | 470/501 | 93.81% |

These comparisons change decoding as well as weight representation. The gap is not an isolated measurement of 4-bit quantization loss, and the original 96.81% does not transfer automatically to GGUF.

The official card lists the Q4_K_M text model at approximately 2.62 GB and the recommended F16 vision projector at 641 MB. The projector is required for image input. Disk size is not peak runtime memory. We did not download the complete model or validate a Mac memory threshold.

HD 1.0: https://huggingface.co/manina-ai/Manina-4B-HD-1.0

HD 1.1: https://huggingface.co/manina-ai/Manina-4B-HD-1.1

Official GGUFs: https://huggingface.co/manina-ai/Manina-4B-HD-1.1-GGUF

## What does 96.81% measure?

ScreenSpot-v2 checks whether a predicted click point hits an annotated target in a static screenshot. Its mobile subset has 501 items. It does not measure a complete sequence from opening an app to satisfying a multi-step goal.

The paper separately reports 26.3% full-task success and 65.5% rubric satisfaction on 133 native iOSWorld tasks under vision-only observation, using GPT-4o as planner with HD 1.0. That result belongs to the combined system, rather than the grounding model alone.

![A single screenshot hit and a multi-stage phone task have different success criteria](../../assets/images/manina-phone-ai-hd-grounding-lite-agent-model-guide-fig-02.png)

We recounted the repository's 1,272 released predictions: 485/501 mobile, 317/334 desktop and 396/437 web, totaling 1,198/1,272. Rechecking the published points against ground-truth boxes reproduced those totals. This verifies the published artifact's arithmetic, not new inference or the absence of training/evaluation overlap.

Among correct mobile predictions, 134 had `confidence` below 0.5. The 1.0 implementation combines presence and region-quality estimates for this field. It is not simply the probability of a correct tap, and an uncalibrated universal threshold can discard valid locations.

## What did we check locally?

Mycelium Protocol downloaded the 48,688,112-byte spatial-head artifact and matched its SHA-256 against the repository LFS record. All 20 tensors were finite; 12,171,522 parameters loaded strictly.

We executed only inspected head mathematics on CPU with synthetic zero hidden states, checking output shapes, finite values and ranges for three decoding modes. Four image-size cases also satisfied 32-pixel alignment and the 1,280-visual-token budget.

The Qwen backbone was not loaded. This was not screenshot understanding or complete 4B inference. We did not test Lite, GGUF quality, phone tasks, throughput or peak memory. Verification scripts, scope notes and hashes are retained; original model materials keep their own license.

## Are the downloadable weights commercially permissive?

HD 1.0, 1.1 and official GGUFs use Manina Research License 1.0, rather than MIT or Apache 2.0. Its terms limit use to non-commercial research and restrict commercial deployment, internal business uses and commercial training using the materials or outputs. Quantization or conversion does not replace that license.

The Qwen base model's Apache 2.0 license is a separate layer. Product integration requires checking the relevant authorization or hosted API terms; download availability alone does not grant commercial use.

License: https://huggingface.co/manina-ai/Manina-4B-HD-1.1/blob/main/LICENSE

## What makes the phone actually move?

The DIY ESP32-S3 route transports screen information and mouse/keyboard actions. It is not the computer running the 4B neural model. Current CLI documentation also describes boardless routes, whose availability depends on phone, computer and connection method.

A hosted model receives screenshots through the chosen service. Local HD research still needs a planner and executor. Start evaluation with your own non-sensitive pages and record localization, execution and final acceptance separately so failures can be attributed to the right layer.

![Little M keeps model, vision projector, executor and research-license checks distinct](../../assets/images/manina-phone-ai-hd-grounding-lite-agent-model-guide-fig-03.png)

Published latency conditions also differ: cards cite 84/113 ms on A100, while the current API overview lists 280/410 ms on L4. Neither is our measurement or end-to-end phone latency.

Hardware and transport: https://manina.ai/how-it-works

For task orchestration and device runners, compare our earlier mobile-testing review: https://blog.mushroom.cv/blog/mobile-agent-testers-ai-mobile-qa-emulator-evidence-review/

## FAQ

### Does Manina provide a complete offline phone agent?

HD weights enable licensed local research, primarily producing control locations. Complete tasks still need planning, device execution and feedback. Hosted Lite requires a network. We did not verify an offline phone-control loop.

### Which version should local chat runtimes use?

Check HD 1.1 and its official GGUFs, with the required vision projector and compatible runtime. Do not transfer HD 1.0 external-head scores to a generic chat conversion.

### Does96.81% establish superiority over another phone agent?

No. It measures static mobile control localization for a specific version and decoding path. Complete tasks, other datasets and other paths need separate comparisons; our prediction recount is not an independent inference evaluation.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
