---
title: "AI Infer RSI 的 27 个项目，推理慢了先看哪一层？"
titleEn: "AI Infer RSI: Where to Start Among 27 Inference Projects"
description: "对照 tom-zju 的 AI Infer RSI 全景图和项目清单，按服务调度、现有引擎、专用引擎、算子和独立评测梳理 27 个项目。用一笔延迟账解释为什么算子快一倍，用户可能只少等 5%，以及怎样判断优化器自己有没有进步。"
descriptionEn: "Navigate 27 AI Infer RSI projects by bottleneck, from queues to kernels. A latency example shows how to separate faster inference from better optimizers."
wechatTitle: "AI Infer RSI：27 个推理优化项目怎么选？"
wechatDigest: "算子快了一倍，用户可能只少等 5%。从请求耗时出发，读懂推理优化的 27 个项目。"
pubDate: "2026-12-31"
updatedDate: "2026-12-31"
category: "Tech-News"
tags: ["AI Infer RSI", "推理优化", "递归自我改进", "推理引擎", "GPU 算子"]
heroImage: "../../assets/images/magnitude-yc-s25-self-optimizing-inference-engine-banner.jpg"
lastPublishedAt: "2026-12-31T12:09:30Z"
---

> **一句话结论**：读 tom-zju 的 AI Infer RSI 全景图，先找请求在哪儿花掉了时间，再看哪个项目能改动那一段。要证明优化器自己也进步了，还要看它带着同样的预算，能否解决新的问题。

一个聊天服务，凌晨用起来很顺，午饭前却要等好几秒才冒出第一个字。有人提议换推理引擎，有人找到了能把某个算子提速一倍的项目。轮到你决定，第一件事应该索要哪张图？

我会先要一条慢请求的时间线。标出请求到达、结束排队、开始处理输入、返回首个 token 的时刻，再看同一时间段有多少请求在等。假如主要差异出现在排队期间，先翻全景图最上面那一行，就能省掉一大半选型工作。

## 27 个项目，分别能改什么？

在 2026 年 12 月 31 日的仓库快照中，README 和项目数据文件列出了相同的 27 个项目入口。按全景图的显示名称，推理栈分三层，引擎层又有两条路线。另有六项独立评测，横跨整套系统。

![服务系统 4 项、现有引擎 6 项、专用引擎 5 项、算子 6 项、跨层评测 6 项](../../assets/images/ai-infer-rsi-infrastructure-project-map-fig-01.jpg)

| 从哪个问题开始 | 图中位置 | 项目索引 |
| --- | --- | --- |
| 高峰期请求堵在哪儿？ | L3 服务系统 · 4 | EvolvingInfra、RedRSI-Serve、RedRSI-RL、AISimulate |
| 已有引擎的哪些路径值得改？ | L2 A 现有引擎 · 6 | Hyperloom、InferRSI、GEAK V5、ResearchBoost-Agent、EvoInfer、CANNBot |
| 固定模型和硬件后，哪些通用功能可以省？ | L2 B 专用引擎 · 5 | SkyDiscover / SkySynth、EvoEngine、crit、ApxInf、JITEngine |
| 哪个具体计算拖慢了请求？ | L1 算子 · 6 | KDA、ForgeKernel、EvoKernel、CAKE2、KernelAgent、AKO4X |
| 用什么任务衡量结果？ | 跨层评测 · 6 | OpenRSI AI Infra Bench、InferenceBench、AgentKernelArena、FlashInfer Bench、HLS、SOL-ExecBench |

找源码时有两个小细节。SkyDiscover / SkySynth 在索引里占一个条目。25 个入口指向 GitHub，另两个在 GitCode，分别是 CANNBot 和它内部的 CAKE2 插件。按独立仓库数去凑 27，很容易以为自己漏了一项。

在线全景图可以按硬件、引擎和上游合并记录筛选。点开项目后，建议先读限制条件，再看成绩。

https://tom-zju.github.io/awesome-ai-infer-rsi/

## 算子快了一倍，用户为什么只少等 5%？

假设一条请求串行执行，排队 60 毫秒，其他工作 30 毫秒，目标算子只调用一次，用了 10 毫秒。算子耗时减半，整条请求就从 100 毫秒缩到 95 毫秒。哪怕把这次计算完全省掉，在其他条件不变时也只能省 10 毫秒。

![假设排队时间不变，算子从 10 毫秒降到 5 毫秒，总耗时从 100 降至 95 毫秒](../../assets/images/ai-infer-rsi-infrastructure-project-map-fig-02.jpg)

这笔账有个重要假设，排队时间保持不变。繁忙的服务器上，如果算子恰好占用了大家都在等的资源，早一点释放它，后面的请求也可能受益。上面的 5% 只是单条请求的算术示例。要回答午饭前的用户能少等多久，还得有相同到达流量下的排队分布和首字延迟。

对应到项目清单，想理解多智能体请求如何调度，可以从 EvolvingInfra 的资料入手。要比较几种集群部署方案，先读 AISimulate 的仿真假设。只有当时间线已经指向某个 CUDA 算子，KDA 的设计和 SOL-ExecBench 的硬件上限参照才直接对应眼前的问题。

## 同样叫引擎优化，什么时候值得另写一个？

假如团队维护着一套多租户服务，客户会换模型，运维还要接收上游修复，改动越容易跟着上游走，长期维护就越轻。可以先从 Hyperloom、InferRSI 等项目里看候选修改如何被验证、如何进入已有引擎。看到合并记录时，顺手查一下变更涉及哪款设备、哪个版本、哪种输入形状。

反过来，一台边缘设备长期只跑一个模型，模型版本和设备都能锁定，专用引擎就有了用武之地。读 EvoEngine 或 JITEngine 时，我会把第二次交付也算进去。下次换模型，谁负责重新生成、排查数值差异、验证回退路径？这笔维护费会改变第一次选型的答案。

## 怎样看出优化器自己也进步了？

全景图右侧的两个循环给了一个很实用的分法。第一轮改服务，把符合质量要求的改动留下来。第二轮改的是找出这些改动的方法，比如记住无效配置、调整诊断顺序、给候选方案增加检查。

![分别评估服务本身和负责产生改动的优化器，后者需要新任务和相同预算](../../assets/images/ai-infer-rsi-infrastructure-project-map-fig-03.jpg)

假设优化器记住了“短请求优先”，在原来的流量回放上很快找回优胜配置。现在换成少量长文档夹着大量短问答的负载。如果短请求的平均等待下降了，最长的那批请求却迟迟无法开始，这条经验就有代价。

一份有用的评估记录应该把新旧优化器分开保存，给它们相同的初始配置、时间和算力额度，再交给它们没见过的负载。把搜索失败和复核成本一起记账，同时列出达到质量门槛的任务数、长短请求各自的尾延迟和总成本。这样才看得出，下一轮究竟少走了多少弯路。

## 常见问题

### 这 27 项都实现了递归自我改进吗？

不能这样推断。索引还包含仿真工具和评测基准。单次提速、跨任务复用经验、持续改进优化方法，分别需要不同的证据。

### 为什么数据文件里的 L1 和图上的 L1 对不上？

项目文件开头保留了内部编号映射。内部 L4 对应图上服务层，L3A 和 L3B 对应两条引擎路线，L2 对应算子，L1 对应跨层评测。自己做表时按这份映射转换，就能避免把评测项目算进算子层。

### 在哪里找全部源码和原图？

下面依次是项目总表、本文核对的固定版本数据和原图。各项目沿用自己的许可，使用代码前要看对应仓库的授权范围。

https://github.com/tom-zju/awesome-ai-infer-rsi

https://github.com/tom-zju/awesome-ai-infer-rsi/blob/623411835ddf5343c25e9dd19601527d053d2f92/data/projects.yaml

https://github.com/tom-zju/awesome-ai-infer-rsi/blob/623411835ddf5343c25e9dd19601527d053d2f92/assets/ai-infer-rsi-panorama.png

延伸阅读 · 单个项目如何检查输出质量

https://blog.mushroom.cv/blog/inferrsi-inference-optimization-quality-gates-review/

Mycelium Protocol 静态核对了索引、全景图和项目数据文件，未安装或运行收录项目，未调用模型验证，也未逐项复现性能数据。文中耗时均为假设值。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Start with the part of a request that consumes the most time. The AI Infer RSI map helps locate projects that can change it. To evaluate the optimizer itself, compare how much it achieves on fresh tasks with the same budget.

A chat service responds quickly at dawn. Just before lunch, several seconds pass before the first word appears. One engineer proposes switching engines. Another has found a project that can double the speed of a kernel. Which chart would you ask for first?

I would ask for a trace of one slow request. Mark its arrival, queue exit, start of input processing and first token. Check the number of requests waiting at the same time. If queueing accounts for most of the difference, start at the top of the map.

## What can each of the 27 projects change?

The December 31, 2026 snapshot lists the same 27 project destinations in the README and the data file. The public diagram groups them into three layers, with two paths at the engine layer. Six evaluation projects span the stack.

![Four service projects, six existing-engine projects, five specialized engines, six kernel projects and six benchmarks](../../assets/images/ai-infer-rsi-infrastructure-project-map-fig-01.jpg)

| Question | Map location | Projects |
| --- | --- | --- |
| Where do requests wait at peak load? | L3 services · 4 | EvolvingInfra, RedRSI-Serve, RedRSI-RL, AISimulate |
| What can change inside an existing engine? | L2 A · 6 | Hyperloom, InferRSI, GEAK V5, ResearchBoost-Agent, EvoInfer, CANNBot |
| Which general features can a fixed target omit? | L2 B · 5 | SkyDiscover / SkySynth, EvoEngine, crit, ApxInf, JITEngine |
| Which operation dominates compute time? | L1 kernels · 6 | KDA, ForgeKernel, EvoKernel, CAKE2, KernelAgent, AKO4X |
| Which task measures the result? | Independent evaluation · 6 | OpenRSI AI Infra Bench, InferenceBench, AgentKernelArena, FlashInfer Bench, HLS, SOL-ExecBench |

SkyDiscover / SkySynth counts as one entry. Twenty-five links point to GitHub. Two point to GitCode, where CAKE2 lives inside CANNBot as a plugin. Counting independent repositories will give a different total.

The interactive map filters by hardware, engine and upstream merges. Read each project’s limitations before comparing results.

https://tom-zju.github.io/awesome-ai-infer-rsi/

## How can a twice-as-fast kernel cut latency by only 5%?

Take a serial request that spends 60 milliseconds waiting, 30 on other work and 10 in one invocation of a kernel. Halving kernel time takes total latency from 100 to 95 milliseconds. Removing that invocation entirely would save at most 10 milliseconds if everything else stayed fixed.

![With a fixed queue, reducing kernel time from ten to five milliseconds saves five milliseconds overall](../../assets/images/ai-infer-rsi-infrastructure-project-map-fig-02.jpg)

That last condition matters. On a busy server the kernel might occupy a resource that many requests need. Releasing it earlier could help the next requests too. The 5% is arithmetic for a single request. Estimating the lunchtime effect takes queue and first-token latency distributions under comparable arrival patterns.

For scheduling across agent workloads, start with EvolvingInfra. For deployment comparisons, examine the simulation assumptions in AISimulate. Once the trace points to a CUDA operation, KDA and the hardware ceilings in SOL-ExecBench become directly relevant.

## When does a specialized engine make sense?

A team operating a multi-tenant service may change models frequently and depend on upstream fixes. Look at how Hyperloom or InferRSI validates changes to existing engines. For a merged patch, check the affected device, release and input shapes.

An edge device serving one stable model presents a different trade-off. When reading about EvoEngine or JITEngine, budget for the second delivery. Who regenerates the engine, investigates numerical discrepancies and checks rollback when the model changes? Those costs can alter the initial decision.

## Did the optimizer improve too?

The first loop in the map changes the service and retains changes that meet quality requirements. The second changes how the optimizer finds those improvements. It might remember invalid configurations, reorder diagnostics or add checks to its selection procedure.

![The serving system and its optimizer need separate comparisons, with fresh workloads for the optimizer](../../assets/images/ai-infer-rsi-infrastructure-project-map-fig-03.jpg)

Suppose an optimizer remembers to prioritize short requests. It quickly recovers the winning configuration on an old trace. Now mix a few long documents into a stream of short questions. A lower average wait could conceal long documents that barely get a chance to start.

Save the old and new optimizers separately. Give both identical starting configurations, time and compute budgets, then introduce unseen workloads. Include failed searches and verification costs. Report how many tasks cleared the quality threshold, tail latency for each request class and total expenditure. That comparison shows whether experience helped on the next assignment.

## FAQ

### Do all 27 entries demonstrate recursive self-improvement?

No. The directory includes simulators and benchmarks. A single speedup, transfer across tasks and sustained improvement of an optimization method require different evidence.

### Why does L1 mean something different in the data file?

The opening comment maps internal IDs to public labels. L4 denotes services, L3A and L3B represent the two engine paths, L2 denotes kernels and L1 denotes evaluation. Apply that mapping before grouping rows.

### Where are the code links and the original map?

See the directory, pinned data and original diagram below. Each project retains its own license.

https://github.com/tom-zju/awesome-ai-infer-rsi

https://github.com/tom-zju/awesome-ai-infer-rsi/blob/623411835ddf5343c25e9dd19601527d053d2f92/data/projects.yaml

https://github.com/tom-zju/awesome-ai-infer-rsi/blob/623411835ddf5343c25e9dd19601527d053d2f92/assets/ai-infer-rsi-panorama.png

Further reading on quality checks in InferRSI

https://blog.mushroom.cv/blog/inferrsi-inference-optimization-quality-gates-review/

Mycelium Protocol reviewed the index, diagram and data file statically. We did not install or run the projects, invoke models or reproduce performance claims. All latency numbers are illustrative.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
