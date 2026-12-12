---
title: "Inkling Pi 适配器：更省工具调用，本地部署先算内存"
titleEn: "Inkling Pi Adapter: Local Setup and Evaluation Limits"
description: "Inkling的Pi适配器用强化学习改善执行效率。本文核对限时评测、avg@3与pass@3，实际检查F32和F16适配器的张量及体积，解释27MB增量、28GB完整权重与运行内存的区别，并整理llama.cpp连接Pi的路径及离线使用边界。"
descriptionEn: "Inspect Inkling's Pi adapter, benchmark budgets and LoRA files; follow the GGUF setup while separating model storage, runtime memory and offline tool use."
wechatTitle: "Inkling Pi：本地部署先算内存"
wechatDigest: "它改善限时任务效率，但27MB只是适配器，量化后的本地成绩仍需验证。"
pubDate: "2026-12-12"
updatedDate: "2026-12-12"
category: "Tech-News"
tags: ["AI Agent", "本地模型", "Pi", "LoRA", "强化学习", "MoE"]
heroImage: "../../assets/images/inkling-pi-adapter-local-agent-evaluation-guide-banner.jpg"
lastPublishedAt: "2026-12-12T02:18:55Z"
---
> **一句话结论**：Inkling 的 Pi 适配器改善了限时任务效率；27MB 只是增量权重，本地量化成绩和整机内存需求仍要另测。

它给 Pi 编程智能体提供了一种经过强化学习训练的模型适配方案，目标是少走重复步骤。Harness Hub 发布的 Inkling-2-Mini-pi-adapted 基于 Thinking Machines Lab 的模型，底座、适配器与 GGUF 仓库均标注 Apache 2.0；它不是把完整模型压进一个小插件。

本文在 2026 年 12 月 12 日检查模型卡与权重文件。适配器版本固定为 `4e7750385d9ca0354f6dcdfb0cd58e1ffb30e68c`，GGUF 版本为 `610e917bb610be98cbfd0873ad1f28c56775cea5`。我们下载并检查了适配器，没有加载完整底座，也没有复现任务通过率。

模型卡：https://huggingface.co/harness-hub/Inkling-2-Mini-pi-adapted

## 通过率提高，究竟提高了什么？

发布方把它定位为执行效率优化。以下都是模型卡报告的配对评测，不能写成我们的本地实测。

| Terminal-Bench 2.1 条件 | 底座 | 适配后 | 如何理解 |
|---|---:|---:|---|
| 每任务一小时，avg@3 | 44.2% | 56.9% | 增加 12.7 个百分点，配对差值 95% 区间为 ±6.4 |
| 每任务一小时，pass@3 | 56.2% | 70.8% | 三次中任一次成功就算该任务成功 |
| 每任务四小时，avg@3 | 58.1% | 61.0% | 差值 ±4.7 个百分点，不显著 |

avg@3 是三次尝试的平均成功率；pass@3 是三次中至少成功一次的任务比例。“25 分钟达到底座 60 分钟成绩”对应后一种曲线，不能拿它解释前一种指标，也不是所有任务都加速到相同比例。

测试覆盖 89 个任务，每个尝试三次。运行环境为 Pi 1.7.0、vLLM nightly、HF Sandboxes，推理努力为 `high`，温度 1.0，约 131k 上下文、每轮最多 32k 输出、每次最多 100 步。底座自己模型卡里的另一组分数采用不同环境，不能跨表拼成排名。

减少工具调用和输出的统计，也有筛选条件：它比较的是双方都做成功的任务。Terminal-Bench 的效率子集为 33 个任务，SWE-bench Pro 的相关记录覆盖 13 个任务。模型卡给出的调用减少 22%～33%、输出减少 38%～40%，不代表所有失败任务或所有办公流程都能达到相同降幅。

![小M把重复的工具步骤绕开，在限时沙漏结束前交付同一份任务](../../assets/images/inkling-pi-adapter-local-agent-evaluation-guide-fig-01.png)

我的判断是，这比“模型突然变聪明”更适合工程实践：让已经有能力解决的任务少消耗几轮调用，就能降低超时。但效率不能单独当验收标准；若少调用一次验证工具却漏掉错误，就没有获得业务收益。

## 27MB 为什么不等于低内存模型？

底座标注总参数 26.4B、激活参数 3.4B，同时说明中间层重复三次后，每 token 的有效激活计算量约为 5.4B。MoE 的激活参数描述参与计算的规模，不能用它替代整套权重的存储预算。

我们实际读取两份适配器文件，检查了张量头、字节范围、秩、参数数量和数值是否有限：

| 文件 | 实际体积 | 内容 |
|---|---:|---|
| 根目录 adapter_model.safetensors | 53,507,400 字节 | F32，192 个张量 |
| 单独 LoRA F16 GGUF | 26,752,000 字节 | F16，同为 13,369,344 个参数 |
| 合并 Q8_0 GGUF | 27,820,099,264 字节 | HF 文件元数据；没有下载完整文件 |

适配器覆盖 24 层注意力的 q/k/v/o 投影，秩为 32、alpha 为 64。这说明“小文件”主要来自低秩增量和精度变化，不能脱离底座独立使用。结构检查通过也不证明两种格式的推理输出一致。

合并 Q8 文件约 27.82GB，即 25.91GiB。运行时还需要 KV cache、计算缓冲、系统和其他应用的内存。官方示例的 131k 上下文会进一步影响资源预算；映射文件也不会消除内存带宽与缓存压力。

因此，我不把“16GB 二位、32GB 四位、48GB 八位、PC 24GB 显存”列为验证过的采购表。当前适配仓库列出的是合并 Q8 与单独 F16 LoRA；更低位底座是否兼容、适配效果是否保留，需要逐项验证。我们的 M4/16GB 机器没有做完整模型加载测试。

![小M把小适配器装到大底座上，并为缓存和系统另外留出空间](../../assets/images/inkling-pi-adapter-local-agent-evaluation-guide-fig-02.png)

底座：https://huggingface.co/thinkingmachines/Inkling-2-Mini
GGUF：https://huggingface.co/harness-hub/Inkling-2-Mini-pi-adapted-GGUF

## 如何连接 llama.cpp 与 Pi？

以下是发布方给出的部署路径，不是本文已经跑通的步骤。先确认所用 llama.cpp 版本支持 `inkling2_loop` 架构和 LoRA；本机没有安装 `llama` 或 `llama-server`，本次没有启动服务。

合并 Q8 路径最少涉及两件事：下载完整权重，并提供模型服务。模型卡使用的命令如下：

```sh
llama serve -hf harness-hub/Inkling-2-Mini-pi-adapted-GGUF:Q8_0 \
  -c 131072 --alias inkling-pi
```

随后通过发布方的 Pi 集成发现该服务：

```sh
pi install git:github.com/huggingface/pi-llama
pi --model llama-cpp/inkling-pi
```

这条命令会安装扩展；应先审阅它，再在测试环境执行。若机器容不下该上下文，可从较短上下文、小任务和单并发开始评估，但那已经改变评测条件，不能声称复现 56.9%。

另一条路径是已有兼容底座 GGUF，再加载单独的 F16 LoRA。确认底座与架构匹配后，按模型卡下载对应文件：

```sh
hf download ggml-org/Inkling-2-Mini-GGUF \
  Inkling-2-Mini-Q8_0.gguf --local-dir .
hf download harness-hub/Inkling-2-Mini-pi-adapted-GGUF \
  Inkling-2-Mini-pi-adapted-lora-F16.gguf --local-dir .
llama serve -m Inkling-2-Mini-Q8_0.gguf \
  --lora Inkling-2-Mini-pi-adapted-lora-F16.gguf \
  -c 131072 --alias inkling-pi
```

保留训练时的 `high` 推理模式。`none` 对应另一个 preview 适配器，不能只改一个参数就假定成绩仍成立。GGUF 尚未重新评测；当前模型卡中的 transformers 服务和合并示例还留有未验证的 TODO，不建议把它们当成已经通过验证的备用方案。

若采用 vLLM 的 OpenAI 兼容接口，模型卡强调 Pi 的 `api` 字段要用 `openai-completions`，避免默认走 Responses API。接口、工具调用解析、推理模板和服务端模型名都是部署的一部分，成功返回一段文字不足以证明工具循环正常。

## 本地部署如何变成可用的业务流程？

我会先选十个可判定结果的小任务，例如修复一个指定测试、整理复制出来的文件夹、从本地资料生成带出处的报告。每个任务都保留输入、验收脚本或人工标准、调用轨迹与最终差异，再比较底座和适配器。

记录成功率之外，还要记录完成时间、输出量、工具失败、重复调用和峰值内存。仅在结果同样正确时，讨论哪一种更省。这个十任务方案是我们的建议，本次尚未执行。

本地模型可以减少提示词上传外部推理服务的需要，但搜索工具、SaaS 连接器、扩展更新和云端回退仍可能联网。首次下载也需要网络。“离线运行”应在依赖预备齐全后，检查端点与网络日志再验收。

把工具限制在测试目录、使用最小权限账户，并给写入、删除和外发设置审批或隔离，是把文件管理与企业流程接上智能体的前提。云端回退也需要明确的数据范围和触发规则，不是本模型自带的自动保密机制。没有云 API 账单，不代表没有电力、设备、维护与等待成本。

![小M把本地文件留在边界内，在外发通道前设置人工许可的门](../../assets/images/inkling-pi-adapter-local-agent-evaluation-guide-fig-03.png)

关于“激活参数与内存”的背景，可参阅我们此前对底座 EXL3 格式的核对；它讨论的是另一种量化格式，不等于本次 Pi 适配器验证：
https://blog.mushroom.cv/blog/inkling-2-mini-exl3-quants-runtime-memory-guide/

## 常见问题

### 这是 27MB 的完整智能体模型吗？

不是。约 27MB 对应 F16 GGUF LoRA，仍需完整底座。当前官方合并 Q8 文件约 27.82GB，运行内存还要加缓存、缓冲和系统开销。

### 本地 GGUF 能达到 56.9% 吗？

尚未得到证明。56.9% 是特定 vLLM 与 Pi 条件下的一小时 avg@3，发布方明确写明 GGUF 没有重新评测；本文也未执行完整模型推理。

### 可以直接替代办公自动化系统吗？

它提供模型侧的任务执行适配，不是完整的权限、审计、数据同步和验收系统。应先用隔离的小任务验证工具循环和结果，再逐步接入业务数据。

## 来源与验证范围

我们检查了固定版本的原始模型卡、配置、适配器张量和 HF 文件元数据。192 个张量的结构与有限数值检查通过；没有测试工具执行、任务通过率、生成速度、峰值内存或量化质量。图片中的效率数据属于发布方研究，不能视为本地复测结果。

Pi：https://github.com/earendil-works/pi
发布方解读：https://huggingface.co/blog/harness-adapters-at-scale

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->
> **TL;DR**: The Pi adapter improves efficiency under a task deadline. Its small LoRA file still needs the full base model, and local GGUF results remain unverified.

Inkling-2-Mini-pi-adapted is a reinforcement-learning adaptation for Pi's coding workflow. Harness Hub publishes it on top of Thinking Machines Lab's model. The base, adapter and GGUF repositories declare Apache 2.0. A compact adapter is an incremental change to the model, rather than an independently runnable miniature agent.

We checked the sources on December 12, 2026, pinning adapter revision 4e7750385d9ca0354f6dcdfb0cd58e1ffb30e68c and GGUF revision 610e917bb610be98cbfd0873ad1f28c56775cea5. We inspected adapter files without loading the full base or reproducing the benchmark.

Source: https://huggingface.co/harness-hub/Inkling-2-Mini-pi-adapted

## What improved under the deadline?

The publisher reports these paired Terminal-Bench 2.1 results:

| Budget and metric | Base | Adapted | Interpretation |
|---|---:|---:|---|
| One hour, avg@3 | 44.2% | 56.9% | +12.7 percentage points; paired 95% interval ±6.4 |
| One hour, pass@3 | 56.2% | 70.8% | A task counts if any of three attempts succeeds |
| Four hours, avg@3 | 58.1% | 61.0% | Difference not significant; interval ±4.7 points |

The 25-minute comparison uses the pass@3 curve, rather than avg@3. It does not mean every task finishes proportionally faster. The study uses 89 tasks with three attempts each, Pi 1.7.0, vLLM nightly and HF Sandboxes: high reasoning effort, temperature 1.0, roughly 131k context, 32k output tokens per turn and 100 steps per attempt. Scores on the original base card use a different setup and should not be combined into a ranking.

Efficiency figures select tasks both models solve: 33 Terminal-Bench tasks and 13 SWE-bench Pro tasks with the relevant records. The reported 22–33% reduction in calls and 38–40% reduction in output are conditional comparisons, rather than guarantees for arbitrary workflows or failures.

![Little M bypasses redundant tool steps and delivers the same task before the timer runs out](../../assets/images/inkling-pi-adapter-local-agent-evaluation-guide-fig-01.png)

My practical reading is that avoiding repeated work can reduce deadline failures without establishing a higher capability ceiling. Efficiency must remain subordinate to correctness: skipping a useful verification step would erase the benefit.

## Why does the adapter not determine memory needs?

The base lists 26.4B total and 3.4B active parameters, while its three loop passes bring effective active computation to about 5.4B per token. Active compute is not a substitute for a full weight-storage budget.

Our file inspection found:

| Artifact | Bytes | Scope |
|---|---:|---|
| Root Safetensors adapter | 53,507,400 | F32, 192 tensors |
| Separate F16 GGUF adapter | 26,752,000 | Same 13,369,344 parameters |
| Merged Q8_0 model | 27,820,099,264 | HF metadata only; full file not downloaded |

The adapter uses rank 32 and alpha 64 across q/k/v/o attention projections in 24 layers. Tensor ranges, shapes and finite values passed our structural checks. This does not establish output equivalence between formats.

The complete Q8 model is about 27.82GB or 25.91GiB before cache, buffers, the operating system and other applications. A 131k context affects that budget. Memory mapping does not remove bandwidth or working-set pressure.

I would therefore treat the proposed 16/32/48GB hardware tiers and 24GB GPU recommendation as estimates requiring validation. The adapter repository currently provides merged Q8 and a separate F16 LoRA. Lower-bit base compatibility and retained task quality need independent checks. No full-model load was attempted on our M4 with 16GB memory.

![Little M attaches a small adapter to the full base and leaves additional room for runtime memory](../../assets/images/inkling-pi-adapter-local-agent-evaluation-guide-fig-02.png)

Base: https://huggingface.co/thinkingmachines/Inkling-2-Mini
GGUF: https://huggingface.co/harness-hub/Inkling-2-Mini-pi-adapted-GGUF

## How do llama.cpp and Pi connect?

These are the publisher's instructions, not a locally validated deployment. Confirm that the chosen runtime supports inkling2_loop and LoRA. Neither llama nor llama-server is installed on our test machine; we did not start a service.

The merged route downloads and serves the complete Q8 model:

```sh
llama serve -hf harness-hub/Inkling-2-Mini-pi-adapted-GGUF:Q8_0 \
  -c 131072 --alias inkling-pi
pi install git:github.com/huggingface/pi-llama
pi --model llama-cpp/inkling-pi
```

Review the extension before installation in a test environment. A shorter context and single small task can be a sensible initial resource check, but changing context changes the evaluation conditions. It cannot establish reproduction of the reported score.

Alternatively, the card pairs the base Q8 GGUF with the separate adapter:

```sh
hf download ggml-org/Inkling-2-Mini-GGUF \
  Inkling-2-Mini-Q8_0.gguf --local-dir .
hf download harness-hub/Inkling-2-Mini-pi-adapted-GGUF \
  Inkling-2-Mini-pi-adapted-lora-F16.gguf --local-dir .
llama serve -m Inkling-2-Mini-Q8_0.gguf \
  --lora Inkling-2-Mini-pi-adapted-lora-F16.gguf \
  -c 131072 --alias inkling-pi
```

Keep high reasoning effort. The none-effort preview is a different adapter. The card explicitly says the GGUF has not been re-evaluated; its transformers serving and merging examples also retain untested TODO notes. Those should not be represented as confirmed fallbacks.

For vLLM's compatible API, the card requires Pi's api field to be openai-completions, rather than its default Responses API. Model naming, reasoning templates and tool parsing all belong to the integration. Receiving plain text is not sufficient proof of a working agent loop.

## How should a team validate a local workflow?

Start with ten small tasks whose outcomes can be judged: fix a specific test, reorganize a copied directory, or produce a sourced report from local documents. Preserve inputs, acceptance criteria, traces and final diffs for both base and adapter. This is our proposed evaluation, not an experiment already performed.

Record correctness, completion time, output size, tool errors, repeated calls and peak memory. Compare efficiency only where the outcome remains acceptable. A local coding benchmark cannot establish readiness for every office or IT workflow.

Local inference reduces the need to upload prompts to an external model service. Search tools, SaaS connectors, extensions and cloud fallback may still send data outside the machine. Download dependencies first, then inspect endpoints and network logs before accepting an offline claim.

Use isolated working copies, least-privilege accounts and approval or isolation for destructive writes and outbound actions. Define what data a cloud fallback may receive. Avoiding cloud inference fees also leaves electricity, equipment, maintenance and waiting costs.

![Little M keeps local files inside a boundary and places an approval gate on outbound actions](../../assets/images/inkling-pi-adapter-local-agent-evaluation-guide-fig-03.png)

Our previous EXL3 review addresses the base model's different quantization format, rather than this Pi adapter:
https://blog.mushroom.cv/blog/inkling-2-mini-exl3-quants-runtime-memory-guide/

## FAQ

### Is this a complete 27MB agent model?

No. The small F16 GGUF is a LoRA adapter requiring the complete base. The merged Q8 file is about 27.82GB, with additional runtime memory requirements.

### Does the local GGUF achieve 56.9%?

That has not been established. The figure is one-hour avg@3 under the publisher's vLLM and Pi setup. GGUF evaluation and our own full inference remain undone.

### Can it replace an office automation system?

It adapts model behavior. Permissions, audit trails, data integration and outcome checks still need implementation and validation before business access is expanded.

## Sources and verification scope

Mycelium Protocol checked pinned model cards, configuration, adapter tensors and file metadata. We did not measure task success, tool execution, generation speed, peak runtime memory or quantization quality. The file audit is not a model benchmark.

Pi: https://github.com/earendil-works/pi
Publisher's discussion: https://huggingface.co/blog/harness-adapters-at-scale

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
