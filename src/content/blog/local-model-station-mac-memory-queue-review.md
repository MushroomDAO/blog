---
title: "Local Model Station：让Mac模型任务按内存排队"
titleEn: "Local Model Station: Memory-Aware Mac Task Queues"
description: "Local Model Station 是面向 Apple Silicon 的本地模型任务工作台，可按可用内存调度图像、视频和音频任务，并在批次结束后回调原会话。本文核对源码与配置，记录8项隔离队列测试，说明模型安装、回调验收、协议兼容和复现边界。"
descriptionEn: "Review Local Model Station's Apple Silicon task queues, memory gates and callbacks, with eight isolated tests and clear engine, protocol and validation limits."
wechatTitle: "Local Model Station：Mac任务排队"
wechatDigest: "按可用内存安排本地生成任务，批次结束再回调，模型与产物仍需分别核验。"
pubDate: "2026-12-25"
updatedDate: "2026-12-25"
category: "Tech-News"
tags: ["Local Model Station", "Apple Silicon", "本地AI", "Agent", "任务调度", "开源工具"]
heroImage: "../../assets/images/rapid-mlx-apple-silicon-local-ai-inference-banner.jpg"
lastPublishedAt: "2026-12-25T09:53:09Z"
---

> **一句话结论**：Local Model Station 把本地生成任务变成可持久化、按内存门槛排队、批次结束再回调的工作流，适合想让规划用的大模型与媒体模型轮流使用同一台 Mac 的开发者；模型和引擎仍需自己准备。

Local Model Station 是 Jamorx 维护的本地模型任务工作台，默认端口为8777。项目自有代码采用 Apache 2.0；固定提交的 Python 包版本为0.1.0，处于开发阶段，当前没有 GitHub Release。首期支持 macOS，本地生成主要面向 Apple Silicon。

本文核对日期为2026-12-25，源码固定在 `2f3272ba6fd16cccaf219794b8e9a122dd37c69e`。我们运行了8项隔离队列测试，没有安装推理引擎、下载模型或执行真实图像、视频、语音生成。

项目地址：https://github.com/Jamorx/local-model-station

快速开始：https://github.com/Jamorx/local-model-station/blob/2f3272ba6fd16cccaf219794b8e9a122dd37c69e/docs/QUICKSTART.md

## 为什么同一台Mac需要一个任务工作台？

一个常见桌面流程是：先用文本模型写分镜，再调用视频或图像模型生成候选，最后回到文本模型逐项验收。几个模型同时驻留时，统一内存可能成为限制。

项目 README 给出96 GiB Mac 的说明场景：规划模型运行时剩12 GiB，而 H3 视频 profile 的启动门槛是13 GiB，FLUX.3 图像 profile 的门槛是28 GiB。我们在固定配置中核对到了后两项数值。12 GiB 是示例余量，13与28 GiB 是配置门槛，都不是本次实测的内存峰值或设备最低配置。

它提出的流程是先提交生成任务、登记批次回调，然后让当前规划轮次结束。文本模型由自己的推理服务按空闲策略卸载；生成队列检测到可用内存达标后再执行，完成后通知原会话继续工作。

![小M让规划笔记本与视频任务轮流使用同一个工作台，表示内存分时使用](../../assets/images/local-model-station-mac-memory-queue-review-fig-01.png)

例如 README 中 oMLX 的 `ttl_seconds=180` 是外部文本推理服务的空闲卸载设置。不能把它写成“8777自动强制卸载所有模型”，也不能把等待3分钟理解成所有机器都在3分钟后拥有足够资源。

## 内存调度究竟怎样排队？

每个模型 profile 都有 `available_gib_required`。单个媒体 worker 按队列顺序寻找当前可用内存足够的任务；前面的任务不满足门槛时，后面符合条件的任务可以先运行。它兼顾了队列顺序与资源可用性，但不承诺严格先来先执行。

任务输入、状态和执行配置会持久保存，控制台与 API 操作同一条队列。用户可以重排、暂停后续调度、取消或重试。运行期间还会观察内存与交换空间变化；配置的启动门槛并不能保证所有输入都不会超出实际资源。

![小M守着单席入口，让符合当前余量的小任务先进入，大任务继续等待](../../assets/images/local-model-station-mac-memory-queue-review-fig-02.png)

这里有两个容易混淆的概念。暂停后续调度，不等于冻结正在运行的模型；项目也会拒绝某些内置运行中任务的暂停请求。取消后重试则会保留原任务并创建有来源关系的新任务，便于比较历史，而不是把旧结果覆盖掉。

我们认为它最有价值的部分，是让“等待资源”成为一个有状态、可观察的步骤。是否提高整机利用率，仍需要结合自己的模型、输入、内存压力和等待时间测量，本次没有给出吞吐提升数字。

## 批次回调是否代表产物已经验收？

不代表。文档区分任务批次达到终态、回调送达，以及代理继续检查产物这几个阶段。批次结束后可以交付产物链接和失败摘要，但生成成功不等于内容符合要求，回调成功也不等于原会话已完成验收。

对于 DSH 新版本，README 提醒旧 `dsh-web` 直连方式已不能唤醒会话，推荐适配后的 `dsh-sentinel 0.7.0` 配合 Webhook。原生回调登记使用 `POST /api/v1/callbacks`，关联任务ID和目标会话；调用方应按当前版本配置正常认证与可达地址。

![完成铃响后，小M继续检查文件，把不合格产物送回返修，区分回调和验收](../../assets/images/local-model-station-mac-memory-queue-review-fig-03.png)

因此，一个可落地的流程可以是：先生成一批候选，回调后检查每个结果，只重提不合格部分，再等待下一次批次结束。项目负责队列与回调；候选评审、制作阶段流转和多 Agent 编排仍由调用方承担。我们没有连接真实 DSH、Codex 会话或发出唤醒通知。

## 安装后是不是立刻能用所有模型？

还需要准备运行环境。源码文档要求 macOS、Python 3.12、FFmpeg，以及单独安装的权重与推理引擎；Intel Mac、Windows、Linux 暂不在支持范围。Python 发行包名为 `local-model-gateway`，命令行入口是 `lmg`，首期采用源码安装，文档没有发布 wheel 或 Homebrew 包的承诺。

默认服务监听 `127.0.0.1:8777`，只入队、不执行。明确启用执行并配好引擎后，才会实际生成。API 环境和推理环境可以分开，安装 API 依赖不会把所有模型下载到电脑上。

配置里列有 FLUX.3、Z-Image、MOSS、H3 与 Qwen3-TTS 等模型适配项，但“注册了 profile”与“本机引擎、权重、资源都就绪”是两件事。内置下载队列完成权重下载后，也仍需正确注册 profile。

局域网浏览器可以访问执行端的工作台，但模型仍在那台 Mac 上运行。项目页面没有登录界面，部署说明面向可信局域网；扩大监听范围前应按文档设置 API 与回调认证。我们的测试只使用进程内测试客户端，没有开放新的局域网端口。

## OpenAI风格接口能直接替换所有客户端吗？

需要逐项判断。项目支持文本 Chat Completions 转发，图片和视频则有特定调用方适配。兼容文档明确指出，图片接口返回异步任务ID，不能当成通用的同步生图接口；标准 `/v1/audio/speech` 尚未实现，音频走原生任务接口。

README 也将 ComfyUI 列为可扩展方向，当前没有现成执行适配器。Phosphene 暂无统一后端接入承诺。不要仅凭“OpenAI风格”几个字，把文本、图片、音频以及取消和重试语义全部视为通用兼容。

协议边界：https://github.com/Jamorx/local-model-station/blob/2f3272ba6fd16cccaf219794b8e9a122dd37c69e/docs/COMPATIBILITY.md

另一个复现边界是 `execution.json`：它记录模型目录、引擎配置和注册表版本等执行快照，却不会复制并锁住代码、二进制或权重文件。若要复现某次结果，应另记这些依赖的确切版本，以及种子、输入和参数。

## 本次8项测试验证了什么？

Mycelium Protocol 在独立虚拟环境与临时任务目录中运行了上游选定测试：队列控制类6项，加上默认只入队的健康检查，以及取消后重试保留原任务2项，合计8项全部通过。

| 范围 | 本次结果与边界 |
|---|---|
| 暂停、恢复、重排和队列容量 | 进程内 FastAPI 测试通过 |
| 手动暂停时的排队计时、历史保留 | 选定测试通过 |
| 正在运行的内置任务拒绝暂停 | 测试确认未发出进程信号 |
| 模型可用性 | 测试中模拟探测结果，没有真实模型 |
| 图像、视频、语音生成 | 未执行 |
| 真实内存压力、回调唤醒与浏览器UI | 未测试 |

测试关闭真实执行，并用测试依赖覆盖认证，因此这些结果不能证明实际鉴权、模型兼容性、生成质量或端到端回调成功。测试日志中的客户端弃用警告也已保留；本次不是完整测试套件跑分。

独立结论是：这个项目已经把可操作的队列控制做成了接口与持久状态；采用前仍应先配置一个真实引擎，用一条自己的小任务验证执行、产物与回调。先打通这一条链路，再增加更多模型和调用端，比把配置表里所有名字都当成即装即用更可靠。

## 许可证应该怎样看？

项目自有代码是 Apache 2.0；第三方声明保留了 OpenMOSS 代码来源、Bootstrap 和 Tabulator 等组件许可。外部推理引擎与权重仍各自适用其条款，不能由工作台的许可证推导模型也都可任意使用。

第三方声明：https://github.com/Jamorx/local-model-station/blob/2f3272ba6fd16cccaf219794b8e9a122dd37c69e/THIRD_PARTY_NOTICES.md

## 常见问题

### 只安装工作台就能开始生成吗？

不能。默认只入队；还要安装对应权重和引擎，检查配置与资源，并明确启用执行。

### 内存门槛就是模型的峰值占用吗？

不是。它是配置的启动条件，实际峰值随模型和输入变化；文档的96 GiB机器与12 GiB余量是说明场景。

### 收到批次回调是否意味着内容已经通过验收？

不是。回调报告终态、链接与失败摘要，内容质量和业务要求仍需后续检查；本次未测试真实会话唤醒。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Local Model Station makes local generation jobs persistent, queues them against available-memory gates and calls back after a batch finishes. It can help planning and media models take turns on one Mac, but engines and weights remain separate installations.

Local Model Station is Jamorx's local model task workbench, using port 8777 by default. Project-owned code is Apache 2.0. The pinned package is version 0.1.0 in development, with no GitHub Release at review time. Initial support is macOS, with local generation focused on Apple Silicon.

We reviewed commit `2f3272ba6fd16cccaf219794b8e9a122dd37c69e` on December 25, 2026, and ran eight isolated queue tests. No engines or model weights were installed, and no real image, video or speech generation was performed.

Repository: https://github.com/Jamorx/local-model-station

Quickstart: https://github.com/Jamorx/local-model-station/blob/2f3272ba6fd16cccaf219794b8e9a122dd37c69e/docs/QUICKSTART.md

## Why add a workbench to one Mac?

Planning, candidate generation and review may require different models that cannot remain resident together. The README illustrates a 96 GiB Mac with 12 GiB available, below the configured 13 GiB H3 and 28 GiB FLUX.3 startup gates. We confirmed those two profile values, but neither is a measured peak or a minimum device specification.

The suggested workflow submits generation jobs and a batch callback, then ends the planning turn. The text inference service can unload its idle model; the media queue starts eligible work when memory becomes available and later notifies the original session.

![XiaoM lets planning and video tasks take turns at one memory workbench](../../assets/images/local-model-station-mac-memory-queue-review-fig-01.png)

The example oMLX `ttl_seconds=180` is an external inference service's idle policy. It does not mean this gateway forcibly unloads every model or guarantees enough memory after three minutes.

## How does memory-aware queueing work?

Each profile declares `available_gib_required`. One media worker considers queue order and current eligibility: a later, smaller eligible job may run while an earlier job waits for memory. Strict first-in-first-out execution is therefore not promised.

Inputs, state and execution configuration persist. The UI and API share queue controls for reordering, pausing future work, cancellation and retry. Runtime memory/swap monitoring adds another boundary; the admission threshold is not a guarantee that every input fits.

![XiaoM admits an eligible small task into one seat while a larger task waits](../../assets/images/local-model-station-mac-memory-queue-review-fig-02.png)

Pausing scheduling differs from freezing a running model. Some running built-in tasks reject pause requests. Retrying a cancelled job creates a related new job while retaining the original. These observable states are useful, but we did not measure throughput gains under physical memory pressure.

## Does a batch callback mean the output passed review?

No. Reaching terminal job states, delivering a callback and reviewing output are separate steps. A callback supplies artifact links and failure summaries; quality and business acceptance still require inspection.

The current README says newer DSH versions cannot be resumed by the old direct `dsh-web` path. It recommends an adapted `dsh-sentinel 0.7.0` webhook workflow. Native batch registration uses `POST /api/v1/callbacks`, associating task IDs with the intended session and normal authentication configuration.

![XiaoM inspects delivered files after the completion bell and sends failed candidates back](../../assets/images/local-model-station-mac-memory-queue-review-fig-03.png)

A useful application loop generates candidates, inspects them after the callback, and resubmits only rejected parts. Candidate judging, production-stage management and multi-agent orchestration belong to the caller. We did not connect a real DSH/Codex session or send wake-up notifications.

## What must be installed separately?

The documented prerequisites include macOS, Python 3.12, FFmpeg and separately installed weights/engines. Intel Mac, Windows and Linux are outside the initial support scope. The Python package is `local-model-gateway`, with `lmg` as its CLI; initial installation is from source.

The default `127.0.0.1:8777` service queues without executing. Actual generation requires configured engines and explicit execution enablement. API and inference environments can be separate; installing API dependencies does not download every model.

Profiles include FLUX.3, Z-Image, MOSS, H3 and Qwen3-TTS, but a registry entry does not establish local readiness. Downloaded weights still need an appropriate profile. LAN browsers submit to the execution Mac rather than moving inference onto the browser device.

The UI has no login screen and targets trusted LAN deployment. Follow the documented API/callback authentication configuration before broadening access. Our tests used an in-process client, without opening a new LAN port.

## Are all OpenAI-style clients interchangeable?

No. Text Chat Completions forwarding and specific image/video compatibility routes have different semantics. Image generation returns asynchronous task IDs rather than a universal synchronous image response. Standard `/v1/audio/speech` is not implemented; audio uses native task routes.

ComfyUI is an extension direction without a current execution adapter, and Phosphene has no general backend integration commitment. Validate each client's submission, polling, cancellation and retry behavior.

Compatibility: https://github.com/Jamorx/local-model-station/blob/2f3272ba6fd16cccaf219794b8e9a122dd37c69e/docs/COMPATIBILITY.md

An `execution.json` snapshot records model paths, engine configuration and registry revision. It does not copy or pin executable code, binaries or weight contents. Reproducibility therefore also requires exact dependency versions, inputs, parameters and seeds.

## What did the eight tests establish?

Mycelium Protocol ran six upstream queue-control tests plus enqueue-only health and cancel/retry preservation checks. All eight passed in an isolated environment with temporary jobs.

They cover pause/resume persistence, ordering, partial batch results, manual-pause timeout accounting, capacity, retained history and rejecting a running built-in pause without signaling a process. Model availability was mocked and real execution disabled. Authentication was replaced by a test dependency, so these checks are not authentication validation.

No model generation, physical memory-pressure scheduling, real callback delivery or browser UI was tested. The retained log includes a client deprecation warning. This selected test run is not a full-suite or performance result.

Our conclusion is that the project exposes useful queue controls and persistent state. Before adding many models, configure one real engine and verify one small task through execution, artifact inspection and callback handling.

## Which licenses apply?

Project-owned code is Apache 2.0. Third-party notices preserve OpenMOSS provenance and vendored Bootstrap/Tabulator licenses. External engines and model weights retain their own terms; the workbench license does not relicense them.

Notices: https://github.com/Jamorx/local-model-station/blob/2f3272ba6fd16cccaf219794b8e9a122dd37c69e/THIRD_PARTY_NOTICES.md

## FAQ

### Does installation alone enable generation?

No. The default service only queues. Install and configure the appropriate weights and engine, check resources and explicitly enable execution.

### Is a memory gate the model's peak footprint?

No. It is a configured admission condition. Actual peak usage depends on model and input; the README's 96 GiB example is illustrative.

### Does a callback establish content acceptance?

No. It reports terminal states, links and failures. Quality review remains a separate step, and real session wake-up was not tested here.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
