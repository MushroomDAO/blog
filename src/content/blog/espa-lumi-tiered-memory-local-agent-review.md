---
title: "ESPA与LUMI：1.6T本地推理，先看完整配置"
titleEn: "ESPA and LUMI: Local Model Capacity and Release Limits"
description: "ESPA结合LUMI分层专家缓存、增量上下文与合并检索，让超出设备内存的MoE模型参与本地助手任务。本文核对24GB显存之外的主机缓存和SSD需求、Full与Performance模式、iPhone源码缺口及许可范围，并执行10项模拟检索测试和构建输入检查，区分论文成绩与实际验证。"
descriptionEn: "Review ESPA and LUMI's tiered local inference, full hardware requirements, output modes and release limits, with ten mocked retrieval tests and iPhone input checks."
wechatTitle: "ESPA与LUMI：1.6T模型怎样本地跑"
wechatDigest: "24GB显存之外还有主机缓存与SSD；核对论文思路、发布物边界和本地检查。"
pubDate: "2026-12-21"
updatedDate: "2026-12-21"
category: "Tech-News"
tags: ["AI Agent", "本地推理", "MoE", "端侧AI", "隐私保护"]
heroImage: "../../assets/images/magnitude-yc-s25-self-optimizing-inference-engine-banner.jpg"
lastPublishedAt: "2026-12-21T14:33:20Z"
---

> **一句话结论**：ESPA与LUMI试图减少本地Agent各层重复搬运的数据；“24GB显存跑1.6T”还需要主机内存、SSD和对应执行路径，论文能力也要与当前公开源码和发布物分别核对。

ESPA是个人助手层，LUMI是本地推理引擎。论文关注的问题很具体：当MoE专家权重放不进内存，读取权重、重做上下文和反复调用工具都会变贵，单独提高计算速度未必能解决等待。

论文：https://arxiv.org/abs/2612.29160

完整项目页：https://dagroup-pku.github.io/ESPAxLUMI.github.io/

代码：https://github.com/DAGroup-PKU/ESPA

HF论文页：https://huggingface.co/papers/2612.29160

本次源码固定在`859fa38bbad28909ae43d0a89a511401f0c5a836`。我们完成了定向测试与静态构建输入检查，没有下载模型权重或运行完整助手。

## 把三种重复工作放在一起看

论文提出的三个组成部分分别处理不同位置的数据移动：

| 组成 | 处理的重复工作 |
|---|---|
| LUMI | 在SSD、主机内存与GPU之间管理专家权重，复用较快层已有的数据 |
| Log-Structured Context | 尽量保留可复用的对话前缀与KV状态，减少历史重算 |
| FusedSearch | 在一次有界工具操作内完成检索和阅读，减少模型往返与返回文本 |

这三项不是同一个“加速按钮”。推理引擎管理权重，上下文策略管理已有计算，工具层减少额外轮次。我的理解是，对于从SSD读取专家的模型，一次不必要的工具往返会带来新的上下文处理，因而应用编排也会影响体验。

这也是值得Agent开发者借鉴的思路：先观察请求实际在搬什么、重算什么，再决定优化计算、缓存还是工具工作流。

![小M在SSD、主机内存和独立GPU之间搬运专家，并复用较快层的缓存](../../assets/images/espa-lumi-tiered-memory-local-agent-review-fig-01.png)

## 24GB GPU并不是完整硬件清单

论文报告在24GB GPU笔记本上运行1.6T模型，以及在12GB内存手机上运行748B模型。这些是作者的系统结果，本次没有复跑。

在当前README中，DeepSeek V4 Pro的参考配置还列出RTX 5090 Laptop与160GiB主机RAM缓存预算；准备该NVIDIA检查点的同盘下载与转换，建议预留约1.7TiB空间。

因此，权重超出显存后仍要存放在其他层级。显存容量、系统内存、可用磁盘、SSD带宽与具体权重格式，都是配置的一部分，不能只凭“24GB”判断普通笔记本能否承担同一任务。

README还给了一个很有用的现实尺度：V4 Pro的FP4/FP8 Full配置列出约2.07 tok/s解码速度，使用K6路由和16K上下文生成请求。这个作者成绩说明，能够运行更大模型，与是否适合快速交互仍需分别评估。

硬件和存储说明：https://github.com/DAGroup-PKU/ESPA/blob/859fa38bbad28909ae43d0a89a511401f0c5a836/README.md

## Full、Performance与数值一致性不能混读

当前文档说明，Full模式保留相应基线路由设置；Performance模式可能让Token路由到更少专家，以提高吞吐，但也可能改变输出。

同一张表里的V4 Pro Full与Performance还使用不同上下文和解码协议，不能把两列直接当成严格同条件的速度对照。跨设备、跨量化和跨检查点的结果同样需要保留设置。

论文讨论的数值一致性，也应放在相同权重与参考路径下理解，不能扩展成所有量化版本都与BF16结果相同。本文没有验证logits、解码一致性、首Token时间或吞吐。

![小M复用对话前缀和已有状态，并把多次检索往返合并成较少操作](../../assets/images/espa-lumi-tiered-memory-local-agent-review-fig-02.png)

## 本地助手不自动等于所有流程离线

ESPA的项目页展示敏感信息标记、发送前的控制以及传输记录。这些机制值得关注，但是否真正满足某个工作流的数据边界，还取决于模型来源、工具实现和用户选择。

本地生成邮件可以不把提示词送到云模型；开启网页搜索、下载权重或连接外部应用，则有不同的数据路径。界面隐藏敏感片段，也不能单独充当完整安全审计结论。

项目页明确标注部分演示为加速播放，且演示使用另一款模型。不能拿这些片段的播放速度代表1.6T配置的交互速度。ResearchBoost-Agent部分则标为规划中的后续工作，本文不把它列成已经交付的完整研究助手。

## 公开仓库与可独立构建的系统还有距离

README明确说明，当前iPhone源码快照不能单独构建。我们核对XcodeGen配置，确认它引用的`LLMCore`、`LLMEngineMLX`、`LLMEngineLlama`、`LLMEngineApple`四个本地包缺失，相关`embed-qwen36-ftw.sh`构建脚本也不存在。

这是构建输入完整性检查，不是一次失败的Xcode编译；我们没有尝试安装iPhone应用。

许可也要分层看：根目录MIT覆盖项目自身代码和文档，NOTICE说明引擎实现及其独立许可包不在这份源码快照中。独立引擎下载、模型检查点和第三方组件，需要查看各自条款，不能自动套用根目录MIT。

许可边界：https://github.com/DAGroup-PKU/ESPA/blob/859fa38bbad28909ae43d0a89a511401f0c5a836/NOTICE

![小M分别核对论文能力、源码快照与构建输入，把完整模型和设备验收留空](../../assets/images/espa-lumi-tiered-memory-local-agent-review-fig-03.png)

## 本次十项测试，证明了什么？

我们用Node运行仓库已有的10项定向检索测试，覆盖论文日期解析、空白期次处理、元数据整理、结果去重与文本限长，以及取消处理。测试全部通过，源码未修改。

这些测试通过模拟HTTP响应检查工具模块，不会因此证明真实搜索结果质量，也没有运行LUMI模型。它们与上面的iPhone路径检查，一起帮助判断当前仓库有哪些可核验工件。

本次未安装应用、未下载引擎或模型、未接入私人邮件和聊天账号，也没有验证隐私授权流程、完整Agent任务或任何论文性能数字。

对于准备尝试的开发者，我建议先选文档支持且存储预算可承受的一个配置，记录权重、路由模式和硬件；跑通一个明确的小任务后，再分别测试长对话、工具检索和出网行为。这是后续验收建议，并非本文已完成的部署实验。

## 常见问题

### 24GB显存意味着整机只需要24GB内存吗？

不是。参考路径还使用主机缓存和SSD，完整预算要看模型、精度、转换空间和执行后端。

### 当前iPhone源码能直接编译出论文里的应用吗？

当前README说不能独立构建；本次静态检查也确认了四个本地包和构建脚本缺失。论文演示与源码交付要分开核对。

### 十项测试通过，是否验证了1.6T模型的速度与隐私？

没有。测试针对模拟响应下的检索模块，另有构建输入检查；模型、性能、隐私控制与完整助手任务均未实测。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: ESPA and LUMI target redundant data movement across local inference, context and tools. A 24GB-GPU model-capacity result still needs host memory, storage and a matching execution path; research results and released artifacts require separate checks.

Paper: https://arxiv.org/abs/2612.29160

Project: https://dagroup-pku.github.io/ESPAxLUMI.github.io/

Code: https://github.com/DAGroup-PKU/ESPA

HF paper: https://huggingface.co/papers/2612.29160

We inspected revision `859fa38bbad28909ae43d0a89a511401f0c5a836`, ran targeted module tests and checked build inputs. No model or complete assistant was deployed.

## Three places to avoid repeated work

LUMI manages expert weights across storage, host memory and GPU memory. Log-Structured Context aims to retain reusable prefixes and KV state. FusedSearch bounds retrieval within fewer tool/model rounds.

These optimize different resources. For a model that reads experts from storage, an unnecessary tool round can trigger more context processing. My interpretation is that application orchestration matters alongside the inference kernels: identify what is being moved or recomputed before selecting an optimization.

![Little M moves expert data across SSD, host memory and discrete-GPU caches](../../assets/images/espa-lumi-tiered-memory-local-agent-review-fig-01.png)

## Read the complete hardware requirements

The paper reports 1.6T on a laptop with a 24GB GPU and 748B on a 12GB phone. These are author results we did not reproduce.

The current README's V4 Pro reference also specifies an RTX 5090 Laptop with a 160GiB host-cache budget. Preparing that NVIDIA checkpoint on one disk calls for roughly 1.7TiB free space for download and conversion.

Weights outside VRAM still reside somewhere. Host capacity, disk space, SSD bandwidth, precision and backend all belong in a deployment budget.

As a scale reference, the README lists approximately 2.07 tok/s for a V4 Pro FP4/FP8 Full configuration using K6 routing and generated requests at 16K context. This is one author configuration, not our measurement or a guarantee of interactive speed.

Reference: https://github.com/DAGroup-PKU/ESPA/blob/859fa38bbad28909ae43d0a89a511401f0c5a836/README.md

## Full and Performance have different semantics

The documentation says Full retains the relevant baseline routing; Performance may route to fewer experts and change outputs. The V4 Pro columns also use different context/decode protocols, so they are not a controlled same-condition comparison.

Interpret numerical exactness against matching weights and reference execution, not as equivalence across all quantizations and BF16. We checked neither logits nor decoding, TTFT or throughput.

![Little M reuses conversation prefixes and state while reducing repeated retrieval rounds](../../assets/images/espa-lumi-tiered-memory-local-agent-review-fig-02.png)

## Local generation and network behavior differ

The project demonstrates sensitive-span marking, user controls and transfer records. These are mechanisms to examine, not sufficient evidence of a complete privacy guarantee.

Local drafting can avoid a cloud-model request, while web search, weight downloads and external applications have separate data paths. Hiding a detected span in an interface does not establish an audited security boundary.

The project labels accelerated demo playback and uses a different model in those clips. Playback speed is not a 1.6T interaction benchmark. ResearchBoost-Agent is explicitly planned future work, so we do not present it as a delivered research workflow.

## Check the released snapshot independently

The README says the iPhone source cannot build independently. We confirmed its XcodeGen references four absent local packages—LLMCore, LLMEngineMLX, LLMEngineLlama and LLMEngineApple—and the absent embed-qwen36-ftw.sh script. This was a static completeness check, not an attempted Xcode build.

The root MIT license covers the project's own code/documentation. NOTICE places the engine implementation and separate license bundle outside this snapshot; downloaded engines, checkpoints and dependencies need their own terms.

NOTICE: https://github.com/DAGroup-PKU/ESPA/blob/859fa38bbad28909ae43d0a89a511401f0c5a836/NOTICE

![Little M checks paper claims, source snapshots and build inputs, leaving full-device model acceptance pending](../../assets/images/espa-lumi-tiered-memory-local-agent-review-fig-03.png)

## What our tests establish

Ten existing targeted retrieval tests passed under Node, covering paper dates, empty editions, metadata, deduplication/text limits and cancellation, with source unchanged. HTTP responses were mocked.

They check module behavior, not live retrieval quality or LUMI inference. Alongside the static iPhone check, they identify a limited set of working or missing artifacts.

We installed no app, downloaded no engine/weights, connected no private account and tested no full Agent task, privacy workflow or reported performance result.

A next evaluation should choose one documented configuration within storage/memory limits, record weights and routing settings, then test a small accepted task before long conversations, retrieval and network behavior. That is a proposed sequence, not a completed deployment here.

## FAQ

### Does a 24GB GPU imply a 24GB total-memory system?

No. The reference path also uses host caches and SSD storage. Budget the actual model, precision, conversion space and backend.

### Can this iPhone checkout directly build the paper's app?

The README says it cannot build independently; our static check confirmed missing packages and a script. Treat paper demonstrations and source delivery separately.

### Did ten passing tests establish 1.6T speed or privacy?

No. They test mocked retrieval-module behavior, plus a separate build-input check. Models, performance, privacy controls and complete tasks were not tested.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
