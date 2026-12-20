---
title: "Muse Glimmer 1.5：5090跑多快，百万上下文怎么算？"
titleEn: "Muse Glimmer 1.5: RTX 5090 Speed and Memory Limits"
description: "Meta Muse Glimmer 1.5 是 Apache 2.0 许可的30B稠密多模态模型。沿用旧文链接，核对RTX 5090量化与DFlash-2吞吐条件、百万上下文显存预算及muse-inference入口，区分官方数据与本次资料检查。"
descriptionEn: "Meta's Muse Glimmer 1.5 on RTX 5090: interpreting DFlash-2 throughput, million-token memory budgets, checkpoint formats and local inference prerequisites."
wechatTitle: "Muse Glimmer 1.5：5090速度与显存"
wechatDigest: "核对5090吞吐与百万上下文的条件，读清量化格式和本地部署入口。"
pubDate: "2026-08-11"
updatedDate: "2026-12-20"
category: "Tech-News"
tags: ["Meta", "Muse Glimmer", "开源模型", "AI Agent", "本地部署", "多模态", "LLM"]
heroImage: "../../assets/images/muse-glimmer-15-local-5090-banner.jpg"
author: "Mycelium Protocol"
lastPublishedAt: "2026-12-20T03:13:17Z"
---

> **一句话结论**：Muse Glimmer 1.5 把30B多模态模型带到本地编码与工具工作流；5090的高吞吐依赖具体量化、推测解码和上下文长度，不能直接换算为任务完成速度。

Muse Glimmer 1.5 是可以在兼容电脑上运行、读文字和图像视频并调用外部工具的开放权重模型。Meta Superintelligence Labs 发布，权重采用 Apache 2.0 许可；官方公告日期为2026年12月18日，本文于12月20日核对，不再使用素材中的“昨天”。

本文沿用8月11日的 Muse Glimmer 文章链接，保留初次发布日期，补充1.5资料。旧文的1.0速度与旧评测不能拿来描述1.5，以下重新注明数据来源与条件。

## 1.5更新了什么？

开发文档区分了两代：1.0来自 Muse Spark，1.5来自 Muse Wonder。1.5仍是约30B的稠密模型，增加视频输入，输出仍是文字；模型上下文上限为1,048,576 tokens，聊天格式改为 Muse Spark Open。

升级因此涉及权重、处理器、视觉编码器和聊天模板。“模型支持视频”也不代表每种导出格式与本地服务都已提供视频入口。

https://dev.meta.ai/docs/muse-glimmer

![小M把新权重、视觉编码器和聊天模板一起装入本地工作站](../../assets/images/meta-muse-glimmer-30b-local-agent-dense-multimodal-apache-fig-01.png)

## RTX 5090到底有多快？

以下为 Meta 发布页的解码数据节选，单位tok/s，属于官方报告，本文没有在5090上复测。

| 输入长度 | RTX 5090 NVFP4 | RTX 5090 INT4 |
|---|---:|---:|
| 128 tokens | 258.6 | 271.8 |
| 8K tokens | 245.6 | 251.6 |
| 128K tokens | 162.1 | 182.7 |

条件不能省：batch size为1，decode启用DFlash-2，接受率来自推理/Agent评测轨迹的平均值；5090对应的目标模型每步验证16个token。这衡量生成阶段，不是首token延迟，也不是完成代码任务的总时间。

发布页把prefill与decode分开绘制。读入提示词时的“几千或上万tok/s”不能当作持续输出速度。所选数据中NVFP4也没有始终胜过INT4，不能仅凭“50系显卡”判断某个格式必然更快。

来源及完整曲线：https://research.meta.ai/blog/muse-glimmer-1-5

![小M先读入一摞材料再逐字输出，工具执行另有计时器](../../assets/images/meta-muse-glimmer-30b-local-agent-dense-multimodal-apache-fig-02.png)

## 百万上下文，32GB够不够？

官方“权重＋1M KV cache”预算约为NVFP4的21.8 GiB、INT4的22.1 GiB，脚注明确排除约2.5–3.5 GiB的运行时计算与激活缓冲。24 GiB显卡的512K，或视觉编码器移到CPU后1M的条件，也写在脚注里。

我的判断是，先选实际任务，再安排上下文。权重、KV缓存、视觉组件、drafter与运行时需要按一致口径核对，不能把下载文件大小当作实测显存占用。并发、图像和输出余量都会改变预算。

本次检查的官方配置有52层：13层全注意力、39层2048窗口的滑动注意力。模型卡的混合KV方案只在全注意力层使用4-bit缓存，局部层保留BF16/FP16。这解释了为何不能用“每层都保存完整历史”的简单公式估算。

32GB是容量说明，不是所有引擎、所有并发都能跑满百万上下文的保证；GB与GiB也要分清。

模型卡及配置：https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B

![小M往显存箱中安排权重、缓存、运行缓冲和额外组件并留出空位](../../assets/images/meta-muse-glimmer-30b-local-agent-dense-multimodal-apache-fig-03.png)

## 本地运行，应下载哪一份？

官方Getting Started区分了几条路径，不能仅凭“4-bit”这个共同名称交换文件。

| 路径 | 对应格式与用途 |
|---|---|
| muse-inference | 预导出的ExecuTorch检查点，由pull选择变体 |
| llama.cpp类运行时 | 官方GGUF、对应mmproj与仓库中的DFlash-2 drafter |
| Blackwell上的SGLang/vLLM | NVFP4 ModelOpt检查点及匹配assistant |
| 自定义转换 | packed INT4及量化规格，不能假设标准引擎直接加载 |

截至核对时，指南仍提醒原生支持正在合入上游，并列出参考PR。因此不能把模型页面自动生成的通用示例，当作全部功能已验证的证据。

https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B/blob/main/GETTING_STARTED.md

muse-inference README给出下面的基础入口。这是官方示例，本文没有执行安装或下载模型。

```bash
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install muse-inference
muse-inference pull glimmer_1_5
muse-inference serve
```

本次读取的包版本为0.1.0rc7，要求Python 3.11+。README列出的Mac前提是Apple Silicon与macOS 26.2+；NVIDIA路径是x86-64 Linux、glibc 2.34+与支持CUDA 13.2的驱动，不能直接当作Windows原生方案。

Apple Silicon和CUDA默认pull文字版本。CUDA视觉入口另选 `cuda-nvfp4-text-vision`（SM120）或 `cuda-int4-text-vision`（SM80+）。有本地HTTP服务后，仍要配置Agent客户端、工具权限和工作目录，才形成完整工作流。

https://github.com/meta-models/muse-inference

## 如何判断它是否让Agent更快？

我更关心相同任务的总耗时、结果正确性和失败恢复。单看tok/s会漏掉长提示词处理、工具执行、编译和测试的等待；本地Agent的价值需要在完整工作流里验收。

“更高效”也要找对参照。模型卡AA每任务输出token一行，1.5（xhigh）为66.2K，1.0（high）为26.1K，推理档位不同，不能据此概括“新版总比旧版少思考、少输出”。各项成绩仍需结合harness、时间和输出预算阅读：

https://research.meta.ai/static/muse-glimmer-1-5-evaluation-methodology

本次仅进行了官方文档与配置检查，层数、注意力类型和上下文上限与下载配置一致，Hugging Face版本固定到 `4bc2b4050e6e7ea0d989131dbe55d7eb5b1a72aa`。没有下载权重，没有运行推理，也没有做5090吞吐、显存或任务质量测试。

## 常见问题

### 5090能直接达到表中速度吗？

不能保证。表中是官方batch 1、DFlash-2与指定量化条件的数据；本地版本、输入长度、接受率及任务会影响结果。

### 支持1M上下文就应该一直开到1M吗？

按任务需要设定，并为输出、视觉与运行时留余量。模型上限与某个引擎当前配置能承载的长度是两件事。

### Apache 2.0表示完整训练过程也公开了吗？

权重许可明确，不等于所有原始训练数据、配方和完整训练流水线都已交付。本文核对已发布模型、量化资料与推理入口。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Muse Glimmer 1.5 brings a 30B multimodal model to local coding workflows. RTX 5090 throughput depends on quantization, DFlash-2 and context length; it does not measure completed engineering tasks.

Muse Glimmer 1.5 is an open-weight model for local text, visual understanding and tool workflows. Meta Superintelligence Labs released it under Apache 2.0. The announcement is dated December 18, 2026; this review was checked on December 20.

This updates our August 11 article at its existing URL. The original publication date remains. Previous-generation speed and benchmark claims should not be read as 1.5 measurements.

## What changed in 1.5?

Meta's documentation distinguishes the generations: 1.0 was distilled from Muse Spark, while 1.5 comes from Muse Wonder. It remains a roughly 30B dense model, adds video input, outputs text and supports a 1,048,576-token model context. It adopts the Muse Spark Open chat format.

An upgrade involves the processor, vision encoder and message template as well as weights. Model-level video support does not establish feature parity across exported checkpoints and serving interfaces.

https://dev.meta.ai/docs/muse-glimmer

![Little M installs matching weights, vision encoder and chat template into a local workstation](../../assets/images/meta-muse-glimmer-30b-local-agent-dense-multimodal-apache-fig-01.png)

## How fast is an RTX 5090?

Selected official decode figures, in tokens per second:

| Input length | RTX 5090 NVFP4 | RTX 5090 INT4 |
|---|---:|---:|
| 128 tokens | 258.6 | 271.8 |
| 8K tokens | 245.6 | 251.6 |
| 128K tokens | 162.1 | 182.7 |

These use batch size 1 and DFlash-2, with acceptance rates averaged from reasoning/agentic traces. The 5090 target verifies 16 tokens per step. They are author-reported decode rates, not our measurements, time to first token or end-to-end task times.

The launch page plots prefill separately. Thousands of input tokens processed per second cannot be advertised as sustained output speed. INT4 also exceeds NVFP4 in these selected decode rows, so hardware branding alone does not select the fastest configuration.

https://research.meta.ai/blog/muse-glimmer-1-5

![Little M separates reading input, generating output and waiting for external tools](../../assets/images/meta-muse-glimmer-30b-local-agent-dense-multimodal-apache-fig-02.png)

## Does a million-token context fit in 32 GB?

Meta lists approximately 21.8 GiB for NVFP4 weights plus a 1M KV cache, or 22.1 GiB for INT4. Its footnote excludes roughly 2.5–3.5 GiB of runtime compute and activation buffers. The 24 GiB case has separate context/offloading conditions.

Account for weights, caches, vision components, the drafter and runtime using consistent boundaries. A downloaded file size is not a measured VRAM budget. Concurrent sessions and output headroom matter too.

We inspected the official configuration: 52 decoder layers, including 13 full-attention layers and 39 sliding-window layers with a 2,048-token window. The model card describes 4-bit global caches while local caches retain BF16/FP16. A formula that stores full history in every layer misses this distinction.

A model context limit is not a promise that every runtime can serve it on every nominally 32 GB device.

https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B

![Little M budgets a memory box for weights, cache, runtime and additional components](../../assets/images/meta-muse-glimmer-30b-local-agent-dense-multimodal-apache-fig-03.png)

## Choose a checkpoint and compatible runtime

The official Getting Started guide separates ExecuTorch exports for muse-inference, GGUF plus matching projector for llama.cpp, NVFP4 ModelOpt for Blackwell engines, and packed INT4 for custom converters. A shared bit width does not make formats interchangeable.

At this check, the guide still links upstream integration PRs and warns that native support is being added. Generic automatically generated model-page commands are insufficient evidence of complete support.

https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B/blob/main/GETTING_STARTED.md

The first-party README offers this basic path, not executed in this review:

```bash
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install muse-inference
muse-inference pull glimmer_1_5
muse-inference serve
```

The inspected package is 0.1.0rc7, requiring Python 3.11+. Its README specifies Apple Silicon/macOS 26.2+ or documented Linux GPU prerequisites. NVIDIA needs x86-64 Linux, glibc 2.34+ and a CUDA 13.2-compatible driver; this is not a native Windows recipe.

The default Apple Silicon/CUDA download is text-only. CUDA vision variants are explicit: `cuda-nvfp4-text-vision` for SM120 or `cuda-int4-text-vision` for SM80+. A local HTTP endpoint also needs an agent client and configured tools to execute tasks.

https://github.com/meta-models/muse-inference

## Measure the complete workflow

My acceptance criteria would include elapsed task time, correctness, tool failures and recovery. Faster decoding helps only the generation portion; input processing, compilation, testing and external tools remain part of the total.

Efficiency claims need a reference point. The model card lists AA output tokens per task as 66.2K for 1.5 at xhigh versus 26.1K for 1.0 at high. Different reasoning settings prevent a blanket claim that the successor always emits fewer tokens. Consult task-specific harnesses and budgets:

https://research.meta.ai/static/muse-glimmer-1-5-evaluation-methodology

Our work was limited to documentation and configuration inspection. Layer counts, attention types and context matched the config at Hugging Face revision `4bc2b4050e6e7ea0d989131dbe55d7eb5b1a72aa`. No weights were downloaded; no inference, GPU throughput, memory or task-quality benchmark was run.

## FAQ

### Will my RTX 5090 reproduce these rates?

Not necessarily. These are official batch-1 figures using DFlash-2 and specified quantization; versions, prompt length, acceptance rates and workloads affect results.

### Should every session use the full 1M context?

Choose the required context and reserve output/runtime/vision headroom. The model maximum and a serving configuration's practical capacity differ.

### Does Apache 2.0 mean the complete training process is published?

The weight license does not establish availability of every training dataset, recipe or pipeline. This review covers the released model, quantization documentation and inference entry points.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
