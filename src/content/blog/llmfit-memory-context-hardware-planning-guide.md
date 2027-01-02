---
title: "llmfit 说模型能跑，为什么还要看上下文和速度来源？"
titleEn: "How to read llmfit memory, context and speed estimates"
description: "llmfit 会根据硬件和量化格式筛选本地模型。用一台统一内存电脑做纸面预算，读懂内存余量、首字等待、生成速度和四种证据来源，再看多卡规划为什么不能只加总显存。"
descriptionEn: "Read llmfit scores with a worked memory budget, distinguish first-token latency from generation speed and check whether a throughput figure was measured."
wechatTitle: "llmfit 说能跑，先看速度数字从哪来"
wechatDigest: "同样写着每秒生成多少 token，背后可能是本机记录，也可能只是公式估算。"
tags: ["llmfit", "本地模型", "内存预算", "推理性能", "硬件选型"]
pubDate: "2027-01-02"
updatedDate: "2027-01-02"
category: "Tech-News"
heroImage: "../../assets/images/llmfit-memory-context-hardware-planning-guide-banner.jpg"
lastPublishedAt: "2027-01-02T03:54:21Z"
---

> **一句话结论**　llmfit 根据电脑的内存、处理器和显卡给本地模型排出候选名单。看中一个结果后，先记下它采用的量化格式、上下文长度和速度数据来源，才能判断这条建议是否适合自己的工作。

一台 32 GiB 统一内存的电脑，能不能一边开着浏览器和开发工具，一边读几十页合同？如果回答只有“这个模型放得下”，你还不知道要等多久才会看到第一个字，也不知道读到合同末尾时还有多少内存余量。

AlexsJones/llmfit 是一个 MIT 许可的开源项目。本文依据官方说明、估算文档和项目截图做静态核对，未安装或运行工具，未下载、调用或评测模型。仓库地址为 https://github.com/AlexsJones/llmfit 。

## 先给正在工作的电脑留位置

![llmfit 硬件模拟画面将设备配置与模型候选列表放在一起](../../assets/images/llmfit-memory-context-hardware-planning-guide-fig-01.jpg)

项目会识别 CPU、系统内存、显卡和可用后端。这里有个容易算重的地方。Apple Silicon 上 CPU 和 GPU 共享统一内存，如果两个栏目都写着 32 GiB，预算依然只有一份。

用一笔假设账来说明。假设系统和常用软件占 10 GiB，自己希望留 4 GiB 应对波动，剩下 18 GiB 给推理进程。如果权重常驻占 14 GiB，缓存和运行时缓冲就只剩 4 GiB。这些都是举例用的整数，不能当成某台 Mac 或某个模型的实测值。

上下文越长，许多模型需要保留的注意力缓存也会增长。因此“写三句回复”和“对照合同前后的违约条款”是两份不同的需求。即使权重完全相同，也应分别记录预期输入长度和输出余量。

## 同一列速度，背后有四种证据

项目把内存适配、速度、质量和上下文分开评分。读速度时，我会先找估算说明里的 estimate_confidence 字段。

| 标记 | 数字从哪里来 | 比较时要追问什么 |
| --- | --- | --- |
| measured_local | 这台机器已有的测量记录 | 当时用的版本和设置还一样吗？ |
| measured_community | 其他人提交的匹配硬件记录 | 后端、量化和上下文能否对齐？ |
| calibrated | 依据硬件运行记录调整过的公式 | 校准样本与当前工作相似吗？ |
| estimated | 公式推算 | 哪个输入假设最容易偏离实际？ |

官方估算说明见 https://github.com/AlexsJones/llmfit/blob/5dbaede97bb8f4ac5991fd0047c5608f16c58edb/docs/how-it-works.md 。

还要分清两个时间段。读入长合同、准备给出首个 token，和之后逐个生成回答，对硬件的要求不同。项目把前者称为 prefill，后者称为 decode。哪怕两个候选的生成速度相同，也不能据此判定它们读完合同的时间相同。

## 到了多卡环境，总显存只回答了一个问题

![集群规划界面提供候选模型选择面板](../../assets/images/llmfit-memory-context-hardware-planning-guide-fig-02.jpg)

想象有两张各 24 GiB 的卡。一个部件需要连续放在同一张卡上，占 26 GiB。即使总量有 48 GiB，按这个放置要求仍然无法容纳它。只有知道模型如何切分，合计容量才有解释力。

![项目的副本规划示例同时展示设备分组和模型布局](../../assets/images/llmfit-memory-context-hardware-planning-guide-fig-03.jpg)

项目的集群文档给了一个更具体的例子。某些张量并行方案要求注意力头数能被并行度整除。如果规划器无法给出受支持的布局，表格可能显示短横线，JSON 中的 estimated_tps 却保留为 0.0。把这行当成“实测每秒零个 token”放进平均值，会扭曲整份比较。应当先读 layout_refusal，单独列出未能规划的原因。

## 常见问题

### 下载包大小可以直接当内存需求吗？

不可以。下载占用磁盘，使用时还要给缓存、缓冲区以及其他程序留位置。先统一 GB 和 GiB 的单位，再核对估算包含了哪些项目。

### 只想写短邮件，也要追求最长上下文吗？

先列出常见邮件和引用历史的长度。只要能装下这段工作内容，首字等待和可用内存余量往往更值得比较。

### 团队转发候选名单时应该附什么？

附上硬件、后端、具体模型版本、量化格式、目标上下文和速度证据类型。涉及多卡时再加上每张卡的分配方案。集群规划说明见 https://github.com/AlexsJones/llmfit/blob/5dbaede97bb8f4ac5991fd0047c5608f16c58edb/docs/cluster.md 。

---

> © 2027 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR** llmfit ranks candidate models for a computer. Before acting on a recommendation, record the quantization format, target context and source of the speed figure.

Can a computer with 32 GiB of unified memory read a long contract while a browser and development tools stay open? Knowing that the weights fit leaves two questions unanswered. How long until the first word appears? How much memory remains near the end of the document?

AlexsJones/llmfit is distributed under MIT. This static review uses its documentation and screenshots. We did not install or run the tool, download weights, call a model or conduct benchmarks. Source: https://github.com/AlexsJones/llmfit

## Reserve room for the rest of the workday

![Hardware simulation alongside candidate models in llmfit](../../assets/images/llmfit-memory-context-hardware-planning-guide-fig-01.jpg)

The project identifies the CPU, system memory, GPUs and available backends. On Apple Silicon the CPU and GPU share memory. Two fields showing 32 GiB describe a single pool.

Here is a hypothetical budget. Allow 10 GiB for the operating system and everyday applications, plus 4 GiB for fluctuations. That leaves 18 GiB for inference. If resident weights occupy 14 GiB, caches and runtime buffers share the last 4 GiB. These round numbers illustrate the arithmetic. They are not measurements of a particular Mac or model.

For many architectures, the attention cache grows with context. A three-sentence reply and a comparison of clauses at opposite ends of a contract deserve separate input and output budgets, even with identical weights.

## Four kinds of evidence in one speed column

The project scores memory fit, speed, quality and context separately. Look for the estimate_confidence field before comparing rates.

| Label | Source | Question to ask |
| --- | --- | --- |
| measured_local | Existing measurement on this machine | Are the version and settings still current? |
| measured_community | A contributor with matching hardware | Do backend, quantization and context agree? |
| calibrated | A formula adjusted using observations on the hardware | Does the calibration workload resemble this one? |
| estimated | A formula alone | Which assumption is most likely to change? |

The estimation notes are at https://github.com/AlexsJones/llmfit/blob/5dbaede97bb8f4ac5991fd0047c5608f16c58edb/docs/how-it-works.md .

Processing the contract before the first token and generating subsequent tokens place different demands on hardware. The documentation calls these phases prefill and decode. Identical generation rates do not imply identical waits for a long document.

## Why total GPU memory is only a starting point

![A model picker in the cluster planning interface](../../assets/images/llmfit-memory-context-hardware-planning-guide-fig-02.jpg)

Suppose a component must reside entirely on one GPU and requires 26 GiB. Two cards with 24 GiB each offer 48 GiB in aggregate, but neither can hold that component. The placement rule determines whether the total is meaningful.

![The replica planning view shows device groups and model placement](../../assets/images/llmfit-memory-context-hardware-planning-guide-fig-03.jpg)

The cluster documentation gives a more specific example. Some tensor-parallel layouts require attention heads to divide evenly across the selected devices. When the planner cannot represent a layout, the table may display a dash while estimated_tps remains 0.0 in JSON. Including that row in an average as a measurement of zero throughput would distort the comparison. Read layout_refusal and report unsupported plans separately.

## FAQ

### Is the download size a memory budget?

No. The download occupies storage. A running process also needs caches and buffers alongside other applications. Align GB and GiB before comparing figures.

### Do short emails need the longest available context?

Estimate the typical message and quoted history first. Once those fit, first-token latency and free memory may matter more.

### What should travel with a shortlist?

Include hardware, backend, model revision, quantization, target context and the source of the speed estimate. For multiple GPUs, add per-device placement. See https://github.com/AlexsJones/llmfit/blob/5dbaede97bb8f4ac5991fd0047c5608f16c58edb/docs/cluster.md

---

> © 2027 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
