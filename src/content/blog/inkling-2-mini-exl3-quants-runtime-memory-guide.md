---
title: "Inkling 2 Mini EXL3：六档量化上架，先核对加载器与显存"
titleEn: "Inkling 2 Mini EXL3: Quants, Runtime and Memory"
description: "Inkling 2 Mini的EXL3量化已由turboderp上架，提供六档SC分支。本文核对原模型与量化发布方、循环MoE结构、各分支权重文件大小及ExLlamaV3的main和dev源码，说明为何文件体积不等于显存、激活参数不等于全部权重，并区分配置检查与尚未完成的推理、视觉、长上下文及速度实测。"
descriptionEn: "Audit Inkling 2 Mini EXL3: six quant branches, model-file sizes, looped MoE compute and ExLlamaV3 support, separating metadata from unmeasured runtime use."
wechatTitle: "Inkling 2 Mini EXL3：量化怎么选？"
wechatDigest: "六档权重已上架，但加载器版本、循环架构和运行内存仍要分别核对。"
pubDate: "2026-11-30"
updatedDate: "2026-11-30"
lastPublishedAt: "2026-11-30T05:09:53.024494+00:00"
category: "Tech-News"
tags: ["Inkling 2 Mini", "EXL3", "Thinking Machines Lab", "量化", "本地推理", "MoE"]
heroImage: "../../assets/images/inkling-2-mini-exl3-quants-runtime-memory-guide-banner.jpg"
---

Inkling 2 Mini已有turboderp发布的EXL3量化权重，提供六档SC分支。选档时，先确认加载器能识别循环架构，再估算权重之外的运行内存；下载文件更小，不代表任意显卡都能直接跑。

原模型由Thinking Machines Lab发布，官方模型卡日期为2026年11月20日；这份EXL3仓库由turboderp转换并发布，Hugging Face仓库创建于11月28日。两份模型卡均标注Apache-2.0，官方卡另列模型使用政策链接。

> 核对日期：2026年11月30日。原模型固定提交`c9d028302cd0f035fdf8e7e91f089a4ce94d2195`，EXL3主卡固定提交`7d67c4bbd71e59a8b58a732617a49f218da6bce5`，六档权重分别固定分支提交。本次检查API文件清单、配置和加载器源码，没有下载完整权重或运行模型。

原模型：https://huggingface.co/thinkingmachines/Inkling-2-Mini
量化仓库：https://huggingface.co/turboderp/Inkling-2-Mini-exl3
加载器：https://github.com/turboderp-org/exllamav3

## 六档量化，实际要下载多大的权重？

模型卡把量化放在独立分支，main主要提供说明。下载时若只取main，不能据此判断模型文件已经齐全。下面按各分支API列出的model Safetensors权重文件求和，使用十进制GB，不包含校准轨迹、tokenizer和其他辅助文件。

| 分支 | 权重文件合计 | 权重分片数 |
|---|---:|---:|
| sc_2.10bpw | 7.83 GB | 1 |
| sc_2.60bpw | 9.39 GB | 2 |
| sc_3.10bpw | 11.06 GB | 2 |
| sc_3.60bpw | 12.62 GB | 2 |
| sc_4.10bpw | 14.29 GB | 2 |
| sc_5.10bpw | 17.35 GB | 3 |

这是我们对远程文件清单的字节数核算，不是本机加载结果。表里排除了cal_trace.safetensors，避免把校准记录误算成部署权重。分支名也是档位标签，不能当作所有张量都采用同一位宽：配置里还有独立的head、vision和MTP量化设置。

例如，sc_3.10bpw的配置写明主量化bits为3.1、head_bits为5、vision_bits为6、mtp_bits为3。不同部分混合编码，不能只拿26.4B乘一个位宽，就认定得到了准确的下载量或显存需求。

![小M分别整理六档权重包，并把文件体积与运行内存分开计算](../../assets/images/inkling-2-mini-exl3-quants-runtime-memory-guide-fig-01.png)

## 为什么3.4B激活参数，不等于3.4B模型的开销？

官方架构是26.4B总参数的循环MoE。每层从128个专家中选8个，但模型不只按常规24层前向一次：中间12层共享权重运行三遍，形成每个token共48次层应用。

我们核对六档配置中的core_start=6、core_end=18、num_passes=3，与官方说明一致。共享权重减少了重复存储的需要，重复计算仍然存在。官方把常规激活量记为3.4B，并说明额外两遍各增加约1.0B有效激活计算量，合计约5.4B effective active。

这也解释了两个常见误读：路由稀疏不等于只需存下8个固定专家；循环计算没有变成三套独立权重，但也不会因为参数复用就免费执行。判断速度需要实际引擎、内核、批次与上下文数据。

模型接收文本和图像、输出文本。官方上限1M上下文属于原模型规格，不是对每个EXL3位宽、显卡与运行时都已完成1M验收的承诺。

![小M沿着同一段中间层绕行三次，保留一套权重但记录重复计算](../../assets/images/inkling-2-mini-exl3-quants-runtime-memory-guide-fig-02.png)

## 权重发布了，稳定加载器是否也准备好了？

量化模型卡明确要求ExLlamaV3 v1.6.8或dev分支。这里要按源码核对，而不只看“正式发布”四个字。

截至本次检查，ExLlamaV3 main提交`8c593e4e5c88da76a4aaf8f1b1838bb7c1fce4e0`仍报告1.6.7，没有Inkling2Loop架构实现；dev提交`58ae302767e128f24b1debfc70e67a0d36159de4`已加入循环模型、视觉与MTP相关代码，但版本字符串也仍是1.6.7。远程tag查询没有找到匹配1.6.8的tag。

所以，当前已核对到的支持路径是指定dev源码，而不是任意一个显示1.6.7的安装包。我们没有在CUDA机器上加载模型，源码中出现实现也不等于所有输入、量化档位与推测解码组合都已实测通过。

dev架构源码：https://github.com/turboderp-org/exllamav3/blob/58ae302767e128f24b1debfc70e67a0d36159de4/exllamav3/architecture/inkling2_loop.py

## 文件能放下，为什么还可能缺显存？

权重只是内存预算的一部分。KV cache、计算工作区、图像输入与视觉中间结果、推测解码组件、并发请求，都可能增加运行占用。官方支持1M上下文，也不能被压缩成“最低档权重7.83GB，所以某张卡可以满上下文运行”。

当前配置保留vision_config与mtp_config，dev加载器还会检查实际张量是否存在，决定是否启用对应组件。本次只核对配置与文件清单，没有读取权重张量，不能把“配置字段存在”写成视觉识别或MTP加速已经验证。

ExLlamaV3安装文档主要围绕CUDA版PyTorch与CUDA工具链。本次环境没有执行CUDA推理，也没有验证这份turboderp checkpoint在Apple Silicon上的加载。其他EXL3转换或Metal移植项目的结果，不能自动移植到这套权重与加载器组合。

![小M先核对加载器与权重匹配，再把缓存、视觉和并发加入内存预算](../../assets/images/inkling-2-mini-exl3-quants-runtime-memory-guide-fig-03.png)

## 本次核验能支持哪些结论？

我们检查了六档分支的固定提交、config.json与Git blob标识一致性、循环和量化字段、模型分片字节数，并比较main与dev的架构注册和实现文件。这个过程没有执行任何张量计算，也没有得到生成速度、峰值显存或量化质量数据。

Mycelium Protocol建议先固定一档分支和加载器提交，短文本验证通过后，再逐项增加图像、上下文和并发。验收记录里应同时写首次输出时间、持续生成速度、峰值占用与输出质量，不能只保留一个最好看的tokens/s。

本次未将其他社区量化仓库的容量、速度或质量分数并入这份发布介绍。它们可能采用不同的稠密层精度、草稿模型与运行时，应独立核对。

官方配置：https://huggingface.co/thinkingmachines/Inkling-2-Mini/blob/c9d028302cd0f035fdf8e7e91f089a4ce94d2195/config.json
示例量化分支：https://huggingface.co/turboderp/Inkling-2-Mini-exl3/tree/2af67b34f142f9bbea330dd506acedf23d475803
相关推理部署阅读：https://blog.mushroom.cv/blog/openvino-inference-deployment-device-boundaries-guide/

## 常见问题

### EXL3是Thinking Machines又训练了一个新模型吗？

这里是turboderp对Inkling 2 Mini的量化发布。它改变权重的存储与执行格式，不能据此理解为新增训练、能力升级或新的官方模型版本。

### 7.83GB权重是否意味着8GB显存就够？

不能这样判断。这是十进制文件大小，运行还需要缓存、工作区等空间；实际峰值需要在指定硬件和上下文配置下测量。

### 已验证1M上下文、视觉和MTP了吗？

没有。本次是配置、文件清单和源码核对，不是完整权重加载或功能测试。官方规格与代码支持线索，应和实际运行结果分开记录。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

Inkling 2 Mini now has EXL3 quantizations published by turboderp, with six SC branches. Choose a compatible loader before budgeting memory beyond the weights. Smaller files alone do not establish that a particular GPU can run the model.

Thinking Machines Lab released the original model on November 20, 2026. The turboderp conversion repository was created on November 28. Both cards declare Apache-2.0; the official card additionally links its model-use policy.

We checked the official checkpoint at c9d028302cd0f035fdf8e7e91f089a4ce94d2195, the quantization main card at 7d67c4bbd71e59a8b58a732617a49f218da6bce5 and separate pinned revisions for all six branches on November 30, 2026. This was a metadata and source audit, not full-weight loading or inference.

Original model: https://huggingface.co/thinkingmachines/Inkling-2-Mini
Quantization: https://huggingface.co/turboderp/Inkling-2-Mini-exl3
Loader: https://github.com/turboderp-org/exllamav3

## How large are the six weight sets?

Quants live on separate branches; main primarily contains the card. Our table sums model Safetensors files from each branch’s API listing in decimal GB, excluding calibration traces, the tokenizer and other auxiliary files.

| Branch | Model-weight files | Shards |
|---|---:|---:|
| sc_2.10bpw | 7.83 GB | 1 |
| sc_2.60bpw | 9.39 GB | 2 |
| sc_3.10bpw | 11.06 GB | 2 |
| sc_3.60bpw | 12.62 GB | 2 |
| sc_4.10bpw | 14.29 GB | 2 |
| sc_5.10bpw | 17.35 GB | 3 |

These are remote file-byte sums, not measured memory use. We excluded cal_trace.safetensors rather than counting calibration records as deployment weights. Branch names are quantization labels, not a promise that every tensor has that precision.

For example, sc_3.10bpw declares bits=3.1, head_bits=5, vision_bits=6 and mtp_bits=3. Mixed component encoding means multiplying 26.4B by one bit width does not yield an exact download or VRAM requirement.

![Little M sorts six weight packages while keeping file sizes separate from runtime memory](../../assets/images/inkling-2-mini-exl3-quants-runtime-memory-guide-fig-01.png)

## Why does 3.4B active not imply 3.4B-model compute?

The original is a 26.4B looped MoE, routing each token to 8 of 128 experts per layer. Its middle 12 physical layers share weights across three passes: 24 stored layers produce 48 layer applications per token.

All six configs agree on core_start=6, core_end=18 and num_passes=3. Weight sharing avoids storing three independent copies; the repeated computation remains. The official card calls 3.4B active, with about 1.0B additional effective active computation for each extra pass, giving 5.4B effective active per token.

Sparse routing does not mean that only eight fixed experts need storage. Reused weights also do not make repeated computation free. Speed depends on the engine, kernels, batching and context.

The model accepts text and images and produces text. The original 1M context specification is not an independent validation of every EXL3 branch, GPU and runtime at that length.

![Little M revisits the same middle layers three times, retaining shared weights and counting repeated computation](../../assets/images/inkling-2-mini-exl3-quants-runtime-memory-guide-fig-02.png)

## Does the release include a ready stable loader?

The quantization card requires ExLlamaV3 v1.6.8 or dev. At our check, main commit 8c593e4e5c88da76a4aaf8f1b1838bb7c1fce4e0 reported 1.6.7 and lacked the Inkling2Loop implementation. Dev commit 58ae302767e128f24b1debfc70e67a0d36159de4 contained looped-model, vision and MTP code while also reporting 1.6.7. The remote tag query returned no matching 1.6.8 tag.

The support path we could establish is the pinned dev source, not any installed package with a 1.6.7 version string. We did not load the model on CUDA. Implementation files are not a runtime validation of every input, bit rate or speculative-decoding combination.

Dev implementation: https://github.com/turboderp-org/exllamav3/blob/58ae302767e128f24b1debfc70e67a0d36159de4/exllamav3/architecture/inkling2_loop.py

## Why can files fit while runtime memory does not?

Weights are only one part of the budget. KV cache, workspaces, vision intermediates, speculative-decoding components and concurrent requests can add memory. A 7.83 GB file set does not establish full-context operation on a given GPU.

Configs retain vision_config and mtp_config; the dev loader also checks whether their tensors exist before enabling components. We did not inspect weight tensors, so configuration presence is not proof of image understanding or MTP speedup.

ExLlamaV3’s installation documentation centers on CUDA PyTorch and toolchains. We performed neither CUDA inference nor Apple Silicon loading of this turboderp checkpoint. Results from other conversions or Metal ports do not automatically apply to this weight-and-loader combination.

![Little M matches the loader and weights before adding cache, vision and concurrency to the memory budget](../../assets/images/inkling-2-mini-exl3-quants-runtime-memory-guide-fig-03.png)

## What does our audit establish?

We checked six pinned branches, config Git-blob identity, loop and quantization fields, model-shard byte totals, and main/dev architecture registration and source files. No tensors were evaluated. We measured no generation speed, peak VRAM or quantization quality.

Mycelium Protocol recommends pinning a branch and loader, validating short text first, then adding images, context and concurrency separately. Record time to first output, sustained decode speed, peak memory and output quality together.

We did not combine size or speed claims from other community repos. Different dense precision, draft models and engines require separate evaluation.

Official config: https://huggingface.co/thinkingmachines/Inkling-2-Mini/blob/c9d028302cd0f035fdf8e7e91f089a4ce94d2195/config.json
Example quant revision: https://huggingface.co/turboderp/Inkling-2-Mini-exl3/tree/2af67b34f142f9bbea330dd506acedf23d475803
Related deployment: https://blog.mushroom.cv/blog/openvino-inference-deployment-device-boundaries-guide/

## FAQ

### Is this a newly trained official model?

This is turboderp’s quantization of Inkling 2 Mini. A different storage and execution format does not establish new training, improved capability or a new official model version.

### Do 7.83 GB of files imply 8 GB VRAM is sufficient?

No. These are decimal file bytes; cache, workspaces and other allocations also matter. Measure the exact hardware and context configuration.

### Were 1M context, vision and MTP verified?

No. We audited configuration, file listings and source, not full-weight loading or those runtime features. Keep model specifications and code support separate from observed execution.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
