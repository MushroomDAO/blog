---
title: "Magnitude：把MoE分层放进显存、内存和SSD，边界在哪？"
titleEn: "Magnitude: MoE Across GPU, RAM and SSD"
description: "Magnitude用Rust引擎与Seismic编译运行时，把稀疏MoE专家分层放在GPU、RAM和NVMe。本文核对热点缓存、预取、本机算子优化、只读权重流、平台兼容及Agent连接，解释为什么约5%激活、只读和跨平台都需要具体条件，官方吞吐也不等于任务完成速度。"
descriptionEn: "Magnitude streams MoE experts across GPU, RAM and SSD. We check caching, kernel tuning, read-only weight access, hardware floors and agent integration limits."
wechatTitle: "Magnitude：显存、内存与SSD分层跑MoE"
wechatDigest: "用专家缓存与预取扩大本地模型容量，同时读清带宽、平台和只读的边界。"
pubDate: "2026-10-04"
updatedDate: "2026-12-20"
heroImage: "../../assets/images/magnitude-yc-s25-self-optimizing-inference-engine-banner.jpg"
category: "Tech-News"
tags: ["本地推理", "Rust", "MoE", "Apple Silicon", "CUDA", "AI Agent", "本地部署"]
lastPublishedAt: "2026-12-20T04:31:48Z"
---

> **一句话结论**：Magnitude用专家缓存和预取，把部分MoE权重放到RAM与NVMe，扩大本地可运行模型的容量；实际速度仍取决于模型稀疏性、缓存命中、带宽与完整工作流。

Magnitude是让普通Mac和PC利用整台机器运行本地模型的推理引擎。仓库为 `magnitudedev/magnitude`，Apache-2.0许可；12月20日GitHub接口快照为23,013星，素材里的22.3k属于动态历史数字。

本文沿用10月4日的文章链接更新。旧文标题里的“Metal快92%”等历史比较，没有在本次重新验证，不继续作为当前版本的普遍承诺。以下是固定源码与官方文档的核对，不是新一次性能实测。

https://github.com/magnitudedev/magnitude

## 三层放置，究竟搬的是什么？

MoE模型不是每个token都使用所有专家。Magnitude利用这种访问模式，让不同热度的权重留在不同层级，尽量在需要之前把下一批专家送上来。

| 层级 | 官方描述的主要用途 | 需要考虑的代价 |
|---|---|---|
| GPU显存 | 共享层与最常用专家 | 容量有限，还要给运行状态留空间 |
| 系统RAM | 下一层高频专家 | CPU—GPU传输与内存带宽 |
| NVMe SSD | 其余冷专家，按需读取和预取 | 读延迟、有效吞吐、未命中等待 |

这里搬的是模型需要的权重数据，不是把SSD变成了同速显存。预取命中可以隐藏部分等待；若专家访问变得难预测、缓存不足或磁盘较慢，计算就可能等待数据。模型文件仍要有完整的磁盘空间。

Apple Silicon还要单独理解：CPU和GPU共享统一内存池。表里的“GPU层”和“RAM层”是便于解释的逻辑分工，不能把一台48GB Mac算成48GB显存再加48GB系统内存。

https://magnitude.dev/

![小M把冷专家从SSD仓库提前运到RAM候车区和GPU工作台](../../assets/images/magnitude-yc-s25-self-optimizing-inference-engine-fig-01.png)

## “每个token只激活5%”是固定规则吗？

不是。它是某些高度稀疏模型的近似描述，必须回到具体架构。每token选择的专家数量占比，也不等于整个模型的激活参数占比；共享层、嵌入、注意力和KV缓存仍会占用资源。

例如官方基准页写Qwen 3.8 Flash Next为180B总参数、6B激活参数，简单相除约3.3%；这已经不是固定5%。更不能把相同的容量缩减想象直接套到稠密模型上。

因此，选模型时至少同时看总权重、量化格式、活跃计算、可缓存专家和上下文预算。“激活参数少”说明单步计算可能减少，不代表只需下载或存放那一小部分权重。

## 本机编译，优化了哪一层？

源码把职责分开：Rust引擎管理模型解释、生成、调度和状态；Seismic负责数值编译、设备资源与CPU、Metal、CUDA、Vulkan上的执行。按机器调优的是算子执行方式，不是现场重新训练模型。

从源码分层看，硬件事实决定默认配置，调优搜索负责具体微架构的取舍。这个方向有价值，但不能据此声称其他所有推理引擎都只有“一刀切”内核，或者任何模型都会自动变成最快。

推测解码、量化、缓存和专家流式读取也会影响最终吞吐；看到一个速度提升数字，不能把收益全部归到“Rust”或“本机编译”一个因素上。

https://github.com/magnitudedev/magnitude/blob/main/inference/docs/overview.md

## 只读SSD，是否等于整机零写入？

官方“零闪存磨损”说法针对模型权重流式读取。本次检查了Seismic的磁盘读取实现：Linux路径以只读方式重新打开文件并可使用 `O_DIRECT`；macOS使用只读文件与 `F_NOCACHE`。源码也保留文件系统不支持直接I/O时的回退。

这支持的是较窄的结论：权重读取路径不靠反复改写权重完成换入。安装下载、编译缓存、应用状态、日志，以及内存不足时操作系统可能产生的swap，都不在这个只读承诺的统计范围里。

所以，不能把它转述成“运行期间整块SSD不写任何数据”，也不能据此给出实测寿命保证。我们没有测SSD写入量或耐久度。

源码位置：`inference/seismic/io/src/disk/platform.rs` 与 `file.rs`。

![小M只从权重书架取书，另一个区域单独记录下载、缓存和系统写入](../../assets/images/magnitude-yc-s25-self-optimizing-inference-engine-fig-02.png)

## 跨平台，是不是任意硬件都行？

兼容文档给出了明确门槛，而不是只列品牌名字。

| 后端 | 固定源码中的主要条件 |
|---|---|
| Metal | Apple Silicon，macOS 15+ |
| CUDA | Ampere/计算能力8.0起，按系统和编译路线核对驱动要求 |
| Vulkan | Vulkan 1.3及文档要求的一组能力 |
| CPU | x86-64-v2或AArch64，并满足平台系统条件 |

Intel Mac走CPU；AMD或Intel GPU需要满足具体后端能力。低于某条GPU路径门槛的设备可能走另一条路径或CPU，这与“同样快”“同样支持所有量化”是不同问题。

模型也有边界：当前README支持的是已支持家族里的GGUF，包括相关微调和社区量化，不是任意GGUF都能加载。

https://github.com/magnitudedev/magnitude/blob/main/inference/docs/compatibility.md

## 官方速度表应该怎样读？

12月20日读取的基准页标记为v0.3.40、12月18日。以下只取同一个Qwen 3.8 Flash Next的两行，均为官方报告，未由我们复测。

| 硬件 | 解码速度 |
|---|---:|
| Mac mini M5 Pro，48GB统一内存、内置SSD | 56 tok/s |
| RTX 5090 32GB＋64GB系统RAM、PCIe 5.0 SSD | 179 tok/s |

该模型条目列出Q2_0、66GB磁盘大小，配MTP head。方法是4k-token的BigCodeBench编码提示词、单流、关闭提示缓存、启用默认推测解码，取多次测量的中位吞吐；上下文按提示词与输出设置。

它没有证明长上下文、多Agent并发和任何个人电脑都达到同一速度，也不是代码任务通过率。尤其不要把这些条件与旧文的跨引擎百分比混成一张统一排行榜。

https://magnitude.dev/benchmarks

## 接Agent以后，什么留在本地？

Connections可以配置Pi、Hermes、Claude Code、Codex、OpenCode、Cline等客户端。它主要接通模型服务和客户端配置，不会把本地模型变成这些工具原本使用的云端模型。

当前API文档里的基础地址是：

```text
OpenAI-compatible: http://127.0.0.1:10100/inference/v1
Anthropic-compatible: http://127.0.0.1:10100/inference/anthropic
```

安装桌面端后可在Discover选模型，再到Connections连接。CLI-only是另一条安装路径；本文没有执行安装器，也没有修改现有Agent配置。

还要区分本地模型和云端网关：Claude Code集成文档说明，连接后托管模型请求仍会经网关发给对应提供商。想要全本地工作流，必须检查实际选中的模型，以及Agent调用的搜索、外部服务和工具，而不只看网关地址是不是localhost。

https://docs.magnitude.dev/api/overview
https://docs.magnitude.dev/integrations/claude-code

![小M把本地模型接到Agent工具与测试验收，区分生成速度和最终任务结果](../../assets/images/magnitude-yc-s25-self-optimizing-inference-engine-fig-03.png)

## 本次核验与我们的判断

源码固定到 `66365ee0d7192c51ca20e4e7f340203d92780439`。我们核对了兼容门槛、API地址、磁盘只读入口与回退，以及官方基准条件；没有运行引擎、下载模型、执行上游测试，也没有测吞吐、质量或SSD寿命。

我的判断是，Magnitude值得关注的地方是把有限内存、存储和本地Agent入口做成一个整体产品。真正要验收的仍是你使用的模型与量化、磁盘空间、提示词长度，以及任务总耗时和正确性。容量变大解决“装不下”，并不自动解决“每次都快且做得对”。

## 常见问题

### SSD足够大，就能跑任意模型吗？

还要满足模型家族、量化和后端支持，活跃计算与运行状态需要内存，速度受带宽与缓存影响。磁盘容量不是唯一门槛。

### 模型权重只读，会完全没有磁盘写入吗？

不会由此得到这个结论。只读指权重流式读取路径；下载、缓存、状态文件与操作系统行为需要另外核对。

### 接上Codex或Claude Code，就保证完全离线吗？

只有选用本地模型且工作流没有外部依赖时才可能。云端模型请求及搜索等工具仍可访问网络，应检查实际路由。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Magnitude uses expert caching and prefetching across GPU, RAM and NVMe to increase local MoE capacity. Speed still depends on model sparsity, cache hits, bandwidth and the complete workflow.

Magnitude is a local inference engine for ordinary Macs and PCs. The Apache-2.0 repository is `magnitudedev/magnitude`; a December 20 GitHub API snapshot showed 23,013 stars. This updates our October 4 article at the same URL, retaining its original publication date.

Earlier percentage comparisons, including the old title's 92% Metal claim, were not revalidated here and are not treated as current universal promises. This is a pinned-source/documentation review, not a performance run.

https://github.com/magnitudedev/magnitude

## What moves between the three tiers?

The project's design keeps shared layers and the busiest experts in GPU memory, the next tier in RAM and colder experts on NVMe. It predicts and prefetches needed weights ahead of execution.

That is a capacity/bandwidth tradeoff. A successful prefetch can hide waiting; misses and slow storage can stall computation. SSD storage does not acquire GPU-memory latency, and the complete model still needs disk space.

Apple Silicon requires a further distinction: GPU and CPU share one unified-memory pool. A 48 GB Mac does not have 48 GB of VRAM plus another 48 GB of independent RAM.

https://magnitude.dev/

![Little M moves cold experts from SSD storage through RAM toward a GPU workbench](../../assets/images/magnitude-yc-s25-self-optimizing-inference-engine-fig-01.png)

## Is five percent a fixed MoE rule?

No. Sparsity varies by architecture. The fraction of experts selected is not necessarily the fraction of total parameters activated; shared computation and runtime state remain.

For example, the benchmark page lists Qwen 3.8 Flash Next as 180B total and 6B active, roughly 3.3% by division. A small active count does not mean only that fraction of the weights must be downloaded or stored, and the same assumption cannot be applied to a dense model.

## What does per-chip compilation optimize?

The Rust engine owns model interpretation, generation, scheduling and state. Seismic owns numerical compilation, device resources and CPU/Metal/CUDA/Vulkan execution. Tuning changes how operations run, not the model's learned weights.

The source distinguishes capability-derived defaults from microarchitecture-specific tuning. This is useful engineering, but it does not establish that all other engines lack specialization or that every model will become fastest automatically. Quantization, speculative decoding and caching also affect throughput.

https://github.com/magnitudedev/magnitude/blob/main/inference/docs/overview.md

## Read-only weights do not mean a write-free computer

We inspected the disk-reader source. Its Linux reopen path requests read access with optional O_DIRECT; macOS opens read-only files and can apply F_NOCACHE. Fallbacks exist when direct I/O is unavailable.

This supports a narrow interpretation: streaming weights does not require repeatedly rewriting those weights. Downloads, installation, compilation caches, application state, logs and possible OS swap are outside that boundary. We measured neither device writes nor SSD lifetime.

Source: `inference/seismic/io/src/disk/platform.rs` and `file.rs`.

![Little M only reads the weight shelf while other system writes remain a separate category](../../assets/images/magnitude-yc-s25-self-optimizing-inference-engine-fig-02.png)

## Cross-platform still has hardware floors

The pinned compatibility document lists Apple Silicon/macOS 15+ for Metal; Ampere compute capability 8.0+ with documented driver conditions for CUDA; Vulkan 1.3 plus required features for Vulkan; and platform-specific CPU floors including x86-64-v2 or AArch64.

Intel Macs use CPU execution. AMD and Intel GPUs must satisfy an actual backend's capabilities. A supported vendor name is not a qualification of every device or quantization format. Likewise, the README promises GGUF loading within supported model families, not arbitrary GGUF compatibility.

https://github.com/magnitudedev/magnitude/blob/main/inference/docs/compatibility.md

## Read performance with its conditions

The page inspected on December 20 is labeled v0.3.40, December 18. For Qwen 3.8 Flash Next, it reports 56 tok/s on a Mac mini M5 Pro with 48 GB unified memory/internal SSD, versus 179 tok/s on an RTX 5090 with 32 GB VRAM, 64 GB system RAM and PCIe 5.0 SSD.

The model entry specifies Q2_0, a 66 GB disk footprint and an MTP head. Methodology uses a 4k-token BigCodeBench prompt, one stream, prompt cache off and default speculative decoding. Speeds are median measured-pass throughput, with context sized for prompt and output.

These author-reported numbers are not our measurements, long-context/concurrency results or coding-task pass rates. They should not be combined with old cross-engine percentages as if they shared one protocol.

https://magnitude.dev/benchmarks

## Connecting an agent does not decide where every request goes

Connections configures clients including Pi, Hermes, Claude Code, Codex, OpenCode and Cline. Current API base URLs are:

```text
OpenAI-compatible: http://127.0.0.1:10100/inference/v1
Anthropic-compatible: http://127.0.0.1:10100/inference/anthropic
```

The desktop flow is to pick a model in Discover, then connect the client. CLI-only installation is also available. We ran neither an installer nor a connection command and changed no existing agent configuration.

The Claude Code guide explicitly says hosted-model requests still go through the gateway to their providers. Fully local work requires selecting a local model and checking the tools and external services involved. A localhost gateway alone does not establish that boundary.

https://docs.magnitude.dev/api/overview
https://docs.magnitude.dev/integrations/claude-code

![Little M connects local inference to agent tools and test acceptance, separating tokens from task results](../../assets/images/magnitude-yc-s25-self-optimizing-inference-engine-fig-03.png)

## What we verified

Source was pinned to `66365ee0d7192c51ca20e4e7f340203d92780439`. We checked compatibility floors, API paths, read-only disk entry points/fallbacks and published benchmark conditions. No engine, model, upstream test suite, throughput, quality or SSD-endurance test was run.

My assessment is that the product's value lies in bringing capacity planning, storage and agent connections together. Acceptance still needs your model, quantization, disk, context and actual task correctness. Fitting a model and reliably completing work are separate results.

## FAQ

### Can enough SSD storage run any model?

No. Family, quantization and backend support still matter, active computation/state need memory, and storage bandwidth affects speed.

### Does read-only streaming eliminate every disk write?

No. It describes the weight-reading path; installation, caches, state and OS activity have separate behavior.

### Does connecting Codex or Claude Code guarantee offline operation?

Only an entirely local model-and-tool workflow can do that. Hosted models and network tools may still send requests externally; inspect the actual routing.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
