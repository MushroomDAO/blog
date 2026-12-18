---
title: "InferRSI：让 Agent 优化推理引擎，把速度与质量一起验收"
titleEn: "InferRSI: Inference Optimization With Quality Gates"
description: "InferRSI 把 Agent 提出的推理优化变成可复核实验：冻结基线与工作负载，分别检查输出质量和性能，再独立复测候选方案。本文核对双循环、部署前提、历史加速案例，并完成 128 项离线测试，说明为什么速度变快仍可能不能采纳。"
descriptionEn: "InferRSI turns agent-written inference changes into reproducible experiments. We examine quality gates, historical gains and 128 offline control-logic tests."
wechatTitle: "InferRSI：推理变快，也要质量过关"
wechatDigest: "用冻结协议、独立复测和质量门槛，判断 Agent 提出的推理优化是否值得采纳。"
pubDate: "2026-12-18"
updatedDate: "2026-12-18"
category: "Tech-News"
tags: ["InferRSI", "推理优化", "AI Agent", "vLLM", "本地推理", "RSI"]
heroImage: "../../assets/images/magnitude-yc-s25-self-optimizing-inference-engine-banner.jpg"
lastPublishedAt: "2026-12-18T15:01:18Z"
---

> **一句话结论**：InferRSI 把 Agent 的推理优化建议变成有基线、有质量门槛、有独立复测的实验；真正值得保留的，是在同一协议下证明有效的改动。

InferRSI 帮助工程师和编码 Agent 找到模型推理的瓶颈，测试改动，再判断是否采用。项目仓库为 InferMatrixLab/InferRSI，采用 Apache-2.0 许可，控制包要求 Python 3.10 及以上；本次核对固定提交 `5447f12841030335dffa33bcbca83f05c6c9fb88`。

如果你曾经遇到“换一个算子快了，但输出有细微变化”或者“昨天快、今天不快”的情况，就能理解它要补哪一段工程能力。写出候选代码只是开始，后面还要回答：基线是否一致，比较是否公平，质量有没有退化，退出后资源是否收干净。

## InferRSI 的双循环到底改进什么？

外循环面向推理引擎。Agent 分析工作负载和 profile，提出代码或配置改动；框架在冻结的协议下执行基线和候选方案，保留证据并给出判断。优化轮次结束后，最佳候选还要由新进程重新测试。

内循环面向优化方法。项目用知识库开启与关闭的配对 campaign，比较资料是否确实帮助 Agent 完成优化。经过审阅的贡献再进入知识库，供后续任务参考。这是一条工程知识改进路径，不能直接等同于模型权重训练，也不能仅凭一次成功案例证明通用的递归改进能力。

![小M让候选引擎与经验笔记在两条反馈环中循环](../../assets/images/inferrsi-inference-optimization-quality-gates-review-fig-01.png)

仓库把职责拆成几个部分：Knowledge 提供带来源的技能和历史记录；Harness 管理协议、轮次、执行与证据；Benchmark 提供具体任务和判定规则；Apps 把它们组装成命令行、客户端集成与结果视图。

这种拆分有一个实际好处：可以更换任务或引擎，而不必把验收标准藏在 Agent 的临时判断里。架构文档也明确，普通项目与打包任务都需要明确的检查规则，框架不会从一句自然语言目标里自动推导出可靠的质量标准。

## 为什么“更快”还不够？

性能、质量与测量有效性是不同的问题。一个候选可能更快，但质量检查失败；也可能结果看起来不错，采样、退出清理或证据不完整，因而只能保持待定。缺失的检查不能自动算作通过。

以图像生成为例，把去噪步数减少，通常会缩短运行时间，但是否满足原任务质量是另一项判断。更严格的比较还要固定模型版本、输出分辨率、精度、并行方式、预热、并发量和计时起止点。

![小M把同一个候选分别放到速度与质量两道检查口](../../assets/images/inferrsi-inference-optimization-quality-gates-review-fig-02.png)

本次运行的上游评估测试也体现了这种分离：候选自己的“通过”声明不能替代证据，矛盾记录需要处理，未终结的运行不能凭缺失终态材料获得确定结论。这些是有限测试覆盖到的行为，并非对整个系统正确性的证明。

## 一个历史案例：30.60% 是在哪些条件下得到的？

项目的 Qwen-Image-2.1-Turbo B300 记录报告，HTTP 端到端延迟从 384.16 毫秒降至 266.60 毫秒，降低约 30.60%，44 份正式或留出输出文件的 RGB 与 alpha 像素与规范参考完全一致。

这组数字有明确的实验边界：四张 B300、1280×704 输出、并发 1、BF16、固定采样设置，以及预热后的重复提示词工作负载。计时从 POST 到完整 JSON/base64 响应下载完成，不包含后续解析和文件写入。

作者还区分了不同设备组和分母。较早一组结果被其他活动打断，最终比较在重新选定的相同设备组上测量双方。相对于最早基线算出的 30.76%，不是最终正式结果使用的分母。

| 阅读结果时要保留的条件 | 这个案例能支持什么 |
|---|---|
| 固定模型、引擎与运行设置 | 对应配置下的历史比较 |
| 热态、重复提示词、并发 1 | 对应负载的延迟改善 |
| 44 份像素一致输出 | 被检查样本的输出一致性 |
| 没有冷启动和生产尾延迟结论 | 不能外推任意请求或 p99 |

README 同时保留了不合格记录。例如 MiniCPM-o 4.5 的一组历史结果报告 C16/C32 吞吐提升 20.5%/25.4%，但语音质量检查失败。把这一行只截成“最高提升 25.4%”，就丢掉了决定能否采用的关键信息。

以上均为作者及其引用记录公开的结果。我们没有这些 GPU/NPU 环境，也没有下载相关模型权重，因此没有复现这些性能与质量成绩。

## 本地使用前，需要准备哪些东西？

InferRSI 的控制包可以在 CPU 环境读取知识、发现任务和做准备检查。真正的优化实验仍需要已经可用的目标引擎、模型、驱动、运行库和设备。Quickstart 明确说明：当前执行器在准备好的机器上本地运行，不负责替你安装 CUDA/ROCm/CANN、配置 SSH worker 或提供自主编码 Agent。

README 列出 CPU、CUDA、ROCm、Ascend 和 MLX 后端选项。选项存在并不代表每个模型都已在这些后端完成性能资格验证。例如 MLX 的 doctor 会读取芯片和依赖元数据，文档特意说明这不等于 Metal 或性能验证。

可以先在隔离的 Python 环境完成安装与任务发现：

```bash
git clone https://github.com/InferMatrixLab/InferRSI.git
cd InferRSI
python -m venv .venv
source .venv/bin/activate
python -m pip install .
inferrsi benchmarks list
```

文档要求从干净 checkout 构建，使用 Git 2.45 及以上验证技能来源。离线或旧版 Git 环境可用发布 wheel 并预先准备依赖；重建源码则需要带知识目录校验信息的 sdist，GitHub 自动打包的源码归档不能直接当作等价替代品。

![小M拿着实验协议检查基线、工作负载和质量标准，再走向算力设备](../../assets/images/inferrsi-inference-optimization-quality-gates-review-fig-03.png)

我的建议是先选择一个已经稳定运行、能重复产生输出的负载。写下你要改善的指标、不能退让的质量条件和资源限制，再让 Agent 搜索候选改动。否则，优化过程可能悄悄改变任务，最后得到的只是一条更好看的曲线。

## 我们实际验证到了哪一层？

Mycelium Protocol 在固定源码上运行两个上游模块：`tests/benchmark/test_benchmark_assessment.py` 和 `tests/harness/test_round_budget.py`，合计 128 项测试全部通过。前者检查离线证据与评估判定，后者检查 lane 尝试额度、截止时间、重试记账和绑定约束。

预算测试的文件注释特意说明，其中成本是计划字段，不等同于整个 campaign 的费用闸门。因此不能据此声称系统已证明能够准确限制真实 API 或 GPU 账单。

我们还从源码执行了 `python -m inferrsi benchmarks list`，确认任务发现命令能读取打包任务。上述检查没有启动推理 worker，没有模型调用、GPU/NPU 运算或自主优化 campaign；也没有验证 wheel 构建、发布包来源校验或全部客户端插件。

项目提供了可从 run 目录生成的 dashboard，但 README 中展示的交互样例使用合成数据。界面可以帮助理解实验记录，截图里的曲线本身不构成性能证据。

我更看重 InferRSI 把失败、待定与未执行留下来的做法。推理优化的价值，来自让另一位工程师在明确条件下重做比较，并得到足以作出相同决定的证据。

## 常见问题

### InferRSI 是新的推理引擎吗？

它主要提供优化实验、知识与验收流程，面向已有引擎和工作负载。仓库关联独立引擎案例，但安装控制包不会自动得到可运行的模型服务。

### RSI 意味着会自动训练模型权重吗？

当前介绍的主要路径是改进引擎候选方案，以及通过配对实验和审阅贡献改善优化知识。不能把它直接理解为自动训练基础模型或无限自我改进。

### 在 Mac 上能验证所有加速结果吗？

不能。CPU 上的控制逻辑测试与任务发现不等于推理性能验证。历史 B300、Ascend 或其他设备的结果，需要相应环境；MLX 探测也只说明有限的准备状态。

## 来源与延伸阅读

仓库与 Apache-2.0 许可：https://github.com/InferMatrixLab/InferRSI

固定版本 Quickstart：https://github.com/InferMatrixLab/InferRSI/blob/5447f12841030335dffa33bcbca83f05c6c9fb88/docs/quickstart.md

Qwen B300 历史实验条件：https://github.com/InferMatrixLab/InferRSI/blob/5447f12841030335dffa33bcbca83f05c6c9fb88/docs/field-notes/qwen-image-2.1-turbo-b300.md

架构与判定边界：https://github.com/InferMatrixLab/InferRSI/blob/5447f12841030335dffa33bcbca83f05c6c9fb88/docs/architecture.md

另一种面向 Agent 外壳的优化路径，可参阅 Gear：https://blog.mushroom.cv/blog/gear-rsi-agent-harness-feedback-optimization-review/

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: InferRSI turns agent-proposed inference changes into experiments with baselines, quality gates and independent final reruns. Adoption depends on evidence under a fixed protocol.

InferRSI helps engineers and coding agents profile inference workloads, test changes and decide what to adopt. InferMatrixLab/InferRSI is Apache-2.0 licensed, with a Python 3.10+ control package. This review fixes source commit `5447f12841030335dffa33bcbca83f05c6c9fb88`.

A faster operator can change output. A result measured yesterday can disappear today. Candidate code therefore needs more than a successful run: comparable baselines, quality checks, reproducible measurement and confirmed resource cleanup.

## What do its two improvement loops change?

The outer loop targets the inference engine. An agent profiles a workload and proposes code or configuration changes. InferRSI runs baselines and candidates under a frozen protocol, retains evidence and issues verdicts. A fresh process retests the best candidate at the campaign's end.

The inner loop targets optimization knowledge. Paired campaigns with library access enabled and disabled measure whether knowledge helps. Reviewed contributions become material for future agents. This is an engineering-knowledge improvement path; it does not by itself mean weight training or establish general recursive improvement from one success.

![Little M circulates engine candidates and reviewed knowledge through separate feedback loops](../../assets/images/inferrsi-inference-optimization-quality-gates-review-fig-01.png)

Knowledge supplies sourced skills and prior records. Harness owns experiment protocols, rounds, execution and evidence. Benchmark supplies tasks and acceptance rules. Apps assembles the CLI, client integrations and result views.

This separation makes acceptance criteria explicit when changing tasks or engines. The architecture states that the framework does not derive reliable quality criteria from a natural-language goal. Ordinary projects must bring their own checks.

## Why is faster insufficient?

Performance, quality and measurement validity are separate questions. A faster candidate may fail quality checks. A promising result may remain inconclusive because sampling, cleanup or evidence is incomplete. An unperformed check cannot count as passing.

Reducing denoising steps, for example, may shorten generation while changing the task's quality. Fair comparisons also fix model revision, resolution, precision, parallelism, warmup, concurrency and timing boundaries.

![Little M checks the same candidate against speed and quality independently](../../assets/images/inferrsi-inference-optimization-quality-gates-review-fig-02.png)

The upstream assessment tests exercise related distinctions: self-declared success cannot replace proof, conflicting records require treatment, and running snapshots do not earn a terminal conclusion merely because terminal evidence is absent. Passing those cases provides bounded evidence, rather than proof of the entire system.

## What does a historical 30.60% improvement mean?

The Qwen-Image-2.1-Turbo B300 field note reports HTTP end-to-end latency falling from 384.16 to 266.60 ms, approximately 30.60% lower. All 44 formal or held-out output files matched canonical RGB and alpha pixels exactly.

The workload used four B300 GPUs, 1280×704 output, concurrency one, BF16, fixed sampling settings and warm repeated prompts. Timing ran from POST through complete JSON/base64 response download, excluding subsequent parsing and file writes.

The author also distinguishes device cohorts and denominators. Foreign activity interrupted an earlier cohort; both arms were freshly measured on the same final selected devices. A 30.76% comparison against the earliest baseline is not the final formal denominator.

| Condition retained with the result | Supported interpretation |
|---|---|
| Fixed model, engine and runtime settings | A historical comparison of those configurations |
| Warm repeated prompts, concurrency one | Latency improvement on that workload |
| 44 pixel-identical output files | Output equality for inspected samples |
| No cold-start or production-tail qualification | No general claim about arbitrary requests or p99 |

The README also retains failed qualifications. One historical MiniCPM-o 4.5 row reports 20.5%/25.4% throughput gains at C16/C32 while its speech-quality check failed. Quoting only the larger percentage would omit the condition that determines whether to adopt the change.

These are author-reported results and linked records. We did not download the models or reproduce GPU/NPU performance and quality measurements.

## What must be prepared before using InferRSI?

The control package can read knowledge, discover tasks and perform readiness checks on CPU. Actual experiments require an already working target engine, model, runtime, drivers and devices. Quickstart describes a local executor on a prepared machine: it does not provision CUDA/ROCm/CANN, SSH workers or an autonomous coding agent.

CPU, CUDA, ROCm, Ascend and MLX are selectable backends. That does not establish model qualification across all of them. MLX doctor, for example, reads chip and dependency metadata; its documentation explicitly distinguishes discovery from Metal and performance qualification.

A first installation and task-discovery path is:

```bash
git clone https://github.com/InferMatrixLab/InferRSI.git
cd InferRSI
python -m venv .venv
source .venv/bin/activate
python -m pip install .
inferrsi benchmarks list
```

Build instructions require a clean checkout and Git 2.45+ for skill-source verification. Older Git or offline installations can use release wheels with staged dependencies. Rebuilding source needs a sealed sdist; GitHub's automatic source archives are not equivalent.

![Little M checks the baseline, workload and quality protocol before approaching compute devices](../../assets/images/inferrsi-inference-optimization-quality-gates-review-fig-03.png)

Start with a stable workload that produces repeatable output. Define the metric to improve, non-negotiable quality conditions and resource limits before asking the agent to search. Otherwise, the optimization can silently change the task while producing a better-looking chart.

## What did we verify locally?

Mycelium Protocol ran `tests/benchmark/test_benchmark_assessment.py` and `tests/harness/test_round_budget.py` at the pinned commit: all 128 tests passed. They exercise offline assessment evidence and verdicts, plus lane attempt allowances, deadlines, retry accounting and binding constraints.

The budget module explicitly says its costs are plan fields rather than campaign gates. These tests therefore do not establish accurate enforcement of real API or GPU bills.

We also ran `python -m inferrsi benchmarks list` from source and confirmed packaged task discovery. These checks launched no inference worker, model request, GPU/NPU workload or autonomous optimization campaign. They did not qualify wheel builds, release provenance or every client plugin.

A dashboard can be generated from a run directory. The README's interactive dashboard example uses synthetic data: its curves explain the interface but are not performance evidence.

InferRSI's useful contribution is retaining failed, inconclusive and unperformed states alongside successes. A practical optimization should leave enough evidence for another engineer to repeat the comparison under stated conditions and reach the same adoption decision.

## FAQ

### Is InferRSI a new inference engine?

It primarily supplies optimization experiments, knowledge and acceptance workflows for existing engines and workloads. Related standalone engine examples do not make a working model service appear when the control package is installed.

### Does RSI mean automatic model-weight training?

The main path described here improves engine candidates and optimization knowledge through paired campaigns and reviewed contributions. It should not be read as automatic foundation-model training or unlimited self-improvement.

### Can a Mac validate every reported speedup?

No. CPU control tests and task discovery are separate from inference performance. Historical B300, Ascend and other hardware results need their corresponding environments. MLX discovery establishes only a limited readiness state.

## Sources

Repository and license: https://github.com/InferMatrixLab/InferRSI

Pinned Quickstart: https://github.com/InferMatrixLab/InferRSI/blob/5447f12841030335dffa33bcbca83f05c6c9fb88/docs/quickstart.md

Historical Qwen B300 experiment: https://github.com/InferMatrixLab/InferRSI/blob/5447f12841030335dffa33bcbca83f05c6c9fb88/docs/field-notes/qwen-image-2.1-turbo-b300.md

Architecture and assessment boundaries: https://github.com/InferMatrixLab/InferRSI/blob/5447f12841030335dffa33bcbca83f05c6c9fb88/docs/architecture.md

Related agent-harness optimization with Gear: https://blog.mushroom.cv/blog/gear-rsi-agent-harness-feedback-optimization-review/

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
