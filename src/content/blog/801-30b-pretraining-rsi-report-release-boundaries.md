---
title: "801-30B：一次预训练里的Agent自改进，权重仍待发布"
titleEn: "801-30B: Pretraining RSI and What Is Actually Released"
description: "801-30B 报告讨论如何让 Agent 改进一场无法轻易重跑的预训练，通过调试、后训练潜力评估与经验量化建立小循环。本文核对官方仓库、论文和受限数据集的公开元数据，区分三百亿总参数与三十亿激活参数，拆解四项 Agent 评测均分，并说明权重仍待发布、成绩未经本地复现，帮助读者先借鉴工程方法，再判断部署条件。"
descriptionEn: "Explore 801-30B pretraining RSI, small feedback loops and agent benchmarks, with checks on unreleased weights, gated SFT data and limits of reported averages."
wechatTitle: "801-30B：预训练怎样用Agent改进"
wechatDigest: "看懂一次预训练的小循环、评测条件与发布边界，权重仍待上线。"
pubDate: "2026-11-29"
updatedDate: "2026-11-29"
lastPublishedAt: "2026-11-29T03:59:14.824804+00:00"
category: "Tech-News"
tags: ["预训练", "MoE", "AI Agent", "RSI", "模型评测"]
heroImage: "../../assets/images/801-30b-pretraining-rsi-report-release-boundaries-banner.jpg"
---

801-30B 最值得读的，是如何让 Agent 参与一场不能随便重跑的预训练。它报告了 30B 总参数、每 token 约 3B 激活参数的 MoE 基座，但当前官方仓库仍把权重标为 coming soon，不能当作已经能下载部署的开源模型来介绍。

项目来自 SII 与 Xinxu AI，技术报告题为《No Second Run: Does RSI Stop at Frontier Pre-training?》。arXiv v1 提交于 2026 年 11 月 7 日。我们核对了 GitHub 固定提交、完整报告、数据集公开元数据和评测表格；没有运行模型或复现训练。

官方仓库：https://github.com/GAIR-NLP/801-30B
论文：https://arxiv.org/abs/2611.10719
技术报告：https://github.com/GAIR-NLP/801-30B/blob/main/report.pdf

## 先看发布状态：现在到底能拿到什么？

本次检查的 GitHub 提交为 8b5dc7dc50abf1b896afa8e0488dc081006e243b。受版本控制的 16 个文件包括 README、Apache-2.0 LICENSE、PDF 报告，以及徽标、方法图和结果图。没有权重文件、config.json 或训练／推理实现。

| 材料 | 当前可核验状态 |
| --- | --- |
| 技术报告与项目说明 | GitHub 可公开读取，已取得并核对 |
| 模型权重 | README 的 Release 部分仍标 coming soon，未提供可核验下载入口 |
| Tiny-SFT 数据 | 当前链接指向 SII-GAIR-NLP 命名空间；公开元数据可读，gated 为 auto，原始 README 请求返回 401 |
| 数据集许可 | 可读 cardData 没有 license 字段；不能把 GitHub 的 Apache-2.0 直接套到受限数据和未发布权重 |
| 本地部署 | 缺少官方可下载模型材料，本次没有进行推理或硬件测量 |

数据集公开元数据显示申请表包含用途及条款确认等字段。我们没有提交申请、代填信息或接受条款，也没有读取 train.parquet 内容。因此，“有数据集链接”“元数据公开”和“无需条件即可下载数据”必须分开说。

数据入口：https://huggingface.co/datasets/SII-GAIR-NLP/801-30B-A3B-tiny-sft-dataset

这也解释了为什么论文里的开放承诺，不能替代对实际发布物的检查。后续如果上线权重，应再核验模型卡、配置、文件版本与许可，届时才适合写部署教程。

![小M分开查看公开报告、受访问条件约束的数据与尚待发布的模型权重](../../assets/images/801-30b-pretraining-rsi-report-release-boundaries-fig-01.png)

## 一次不能重来的训练，怎样自我改进？

常见的自改进循环是提出方案、运行、测量、更新。后训练试验相对便宜，可以试多个版本；完整预训练则可能消耗数十万 GPU 小时，团队无法为每个猜想都从头再来。

报告中的解决办法不是让整个训练无限重启，而是围绕生产系统建立能闭合的小循环。研究对象也不只是权重：数据流水线、训练基础设施、配方与团队保存证据的方式，都在改进范围内。

| 循环类型 | 报告中的具体用途 |
| --- | --- |
| Debugging | 把训练异常连到基础设施或数据原因，在较便宜的层面重新验证诊断 |
| Headroom | 不只看基座当前得分，还用统一 SFT 等方法观察后训练潜力 |
| Experience-to-metric | 把分类、网站发现、爬取覆盖等经验判断变成可量化反馈 |

三个类型下面共有六个实例，并共享 Context Infrastructure。它保存跨团队的指标、代码变化、数据混合修改和 checkpoint 评测，也保留失败结果及原因。Agent 的价值在于把这些证据串起来，减少同一个问题几周后又被从头调查。

这里的“递归”主要体现为经验进入持久上下文，并影响下一轮诊断与决策；不能扩写成模型脱离人类、自动发明下一代自身的证明。报告仍描述了研究者和各团队参与的生产过程。

## 30B-A3B 与 11.8T tokens，分别意味着什么？

报告采用 Qwen3-30B-A3B 的 MoE 架构，从随机初始化训练，而不是在 Qwen 成品权重上直接微调。约 30B 是总参数，约 3B 是每 token 的激活参数；激活量小不意味着部署时只需要存储 3B 权重。

训练先在 4,096 长度进行三个子阶段，再扩到 32,768 和 262,144。长上下文两个阶段分别约 100B 与 200B tokens，整体训练约 11.8T tokens。语料独立 token 量约 10.5T，与累计训练量不是同一种统计。

优化器采用 Muon 与 AdamW 的混合分配。报告还描述数据混合、RoPE、全局负载均衡和阶段切换的变化。这些细节值得训练团队参考，但当前发布仓库没有对应的完整可执行训练栈，不能称为一键复现配方。

对于本地用户，也不宜仅凭“A3B”承诺某张显卡、Mac 或内存配置能跑。权重量化、实际文件、KV cache、上下文长度与运行时都还要核验；本文不提供没有官方部署材料支撑的速度或显存实测。

## 为什么基座分数没涨，训练可能仍在进步？

报告特别强调后训练潜力。一个 checkpoint 的基座分数暂时停滞，并不意味着它经过相同 SFT 后的能力也停滞。作者用 Tiny-SFT、学习曲线及多种评测协议观察这种差异。

例如，报告称 8.1T 到 11.5T 的训练区间中，SFT 后 AVG13 从 70.54 升到 72.93；部分阶段的基座和 SFT 后 checkpoint 排名相关系数只有 0.44。它提示“现在会答多少”和“继续教之后学得怎样”不是同一个维度。

这里的 Tiny-SFT 也只是相对大规模后训练而言“轻量”：它仍有 6.33B tokens，并不是只喂几百条样本。报告用相同 SFT 数据适配多个基座，便于比较后训练潜力；这种受控比较也不意味着所有产品化训练成本已经一致。

![小M用相同教学数据观察不同基座的学习曲线，并保存失败证据供下一轮改进](../../assets/images/801-30b-pretraining-rsi-report-release-boundaries-fig-02.png)

## 论文成绩该怎样读，才不会被一个均分带走？

以下都是作者报告的结果，不是 Mycelium Protocol 复测。基座评测的 13 项平均分为 73.13，Qwen3.5-35B-A3B 为 76.67，Nemotron-3.5-Lightning-30B-A3B 为 73.07。与后者接近的点估计，不能在没有不确定性分析时写成稳定、显著的全面优势。

在同一份 6.33B-token SFT 数据下，报告的经典通用 AVG13 为 81.34，Qwen3.5 对应为 83.76。这组 AVG13 和基座 AVG 不是同一组测试设置，不能直接把两者相减解释成某种统一能力增幅。

Agent 评测另列为四项，表 9 中的结果如下：

| 模型及比较阶段 | SWE-bench Verified | SWE-bench Pro | CyberGym | KernelBench | 报告均分 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 801 Base+SFT | 68.95 | 48.29 | 38.90 | 77.60 | 58.43 |
| Flint-40B-A2.5B，发布后训练版 | 72.80 | 53.01 | 33.91 | 41.20 | 50.23 |
| Qwen3.6-35B-A3B，发布后训练版 | 71.65 | 45.28 | 24.22 | 37.20 | 44.59 |

801 在这张表的均分第一，但不是每项第一。Flint 在前两项更高，K2-Horizon-MoVA 的 CyberGym 为 39.35，也高于 801 的 38.90。801 的 KernelBench 优势很大，影响了四项等权平均的排序。

我们只做了一次表格算术核对：按展示分数，把前三项等权平均，801 约为 52.05，Flint 为 53.24。这个举例只是说明任务权重会改变判断，不是重新跑出的成绩，也不是替代官方榜单。做软件修复、漏洞验证和内核生成的人，不应把一个四项均分当成相同的选型答案。

比较设置也必须保留：801 是无 RL 的 Tiny-SFT 版本，对照多数是厂商发布的完整后训练模型。作者明确将它视为后训练潜力的参照，而非同阶段、同预算的严格对照。无 RL 不等于这些结果来自未经 SFT 的裸基座。

![小M把四项任务分数拆开观察，均分奖杯旁保留比较阶段和评测条件](../../assets/images/801-30b-pretraining-rsi-report-release-boundaries-fig-03.png)

## Agent 结果，还取决于哪些运行条件？

SWE-bench 两项采用 SWE-agent，最多 300 步；KernelBench 最多 20 轮交互；CyberGym 使用 Claude Code harness，每个任务尝试最长两小时。采样、输出上限和上下文压缩条件也分别设置。

因此，模型名不是完整实验单位。模型、harness、工具权限、交互预算、压缩策略和判分规则共同形成结果。把模型接入另一套工具后，不应期待同样数字自动出现。

报告的数据管线还有反作弊检查：原始 PR 经过筛选形成可执行任务，多 harness rollout 后再验证轨迹。作者称最终获得约 110 万条验证轨迹，超过 100B tokens，长上下文阶段总共纳入 134B agentic tokens。任务数、轨迹数和最终 token 量不能混成同一个规模指标。

## 我的判断：先借鉴工程方法，再等完整发布

这份报告最可迁移的部分，是把模糊问题变成能复查的小循环，并把负面结果留在组织记忆里。即使不训练 30B 模型，做数据管线、Agent 产品或评测系统，也可以要求每次修正留下假设、证据、实际验证与失败原因。

但不能从一次成功训练推导出 RSI 的独立因果增益。报告中多项数据、基础设施和配方一起改变，作者也说明部分比较无法分离单个因素；不能把从试跑到主训练的全部增幅都归到 Agent 一个变量。

本次完成的是发布物和报告核查：16 个跟踪文件的类别检查、数据集公开元数据检查，以及表格算术核对。没有权重推理、训练重跑、数据内容验收、速度、显存或耗电测量。等权重、许可和运行配置落地，再安排小样本部署验证更合适。

相关阅读：https://blog.mushroom.cv/blog/harnessrouter-uhp-unified-agent-protocol-self-hosted-codex-claude-code/

## 常见问题

### 现在可以直接下载 801 权重吗？

本次核验的官方 GitHub Release 说明仍标 coming soon，仓库没有权重或模型配置。发布承诺不等于已有可核验下载物，需以后续官方更新为准。

### A3B 是否意味着只要 3B 模型的内存？

不是。A3B 指每 token 激活参数量，模型总参数仍约 30B；实际内存还取决于权重格式、运行时与上下文缓存。

### 论文四项 Agent 均分第一，是否适合所有任务？

不能这样推断。不同任务的单项结果不同，比较阶段和 harness 条件也不同，应先看自己的任务类别，再看相应实验设置。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

801-30B is most interesting as an account of agents improving a pre-training run that cannot simply be repeated. The report describes a 30B-total, roughly 3B-active-per-token MoE base model, but the official repository still labels weights “coming soon.” It is not currently a verified downloadable deployment package.

SII and Xinxu AI published No Second Run: Does RSI Stop at Frontier Pre-training? The arXiv v1 was submitted on November 7, 2026. We inspected a pinned repository, the complete report, public dataset metadata and result tables. We did not run the model or reproduce training.

Repository: https://github.com/GAIR-NLP/801-30B
Paper: https://arxiv.org/abs/2611.10719
Report: https://github.com/GAIR-NLP/801-30B/blob/main/report.pdf

## What is actually available?

At revision 8b5dc7dc50abf1b896afa8e0488dc081006e243b, the 16 tracked files are the README, Apache-2.0 license, PDF and illustrative assets. There are no weight files, config.json, or training/inference implementations.

The current dataset link points to SII-GAIR-NLP/801-30B-A3B-tiny-sft-dataset. Its public metadata is readable, private is false, but gated is auto; our raw README request returned 401. The access form includes intended use and acceptance fields. We did not submit it, accept terms or read train.parquet.

Public metadata has no license field in cardData. The GitHub Apache-2.0 license should not be silently applied to the gated data or unreleased weights. A dataset link, visible metadata and unrestricted file access are different states.

Dataset: https://huggingface.co/datasets/SII-GAIR-NLP/801-30B-A3B-tiny-sft-dataset

Before a deployment tutorial, verify the eventual model card, exact weight/config files, revision and license. The present release is useful research material, not a runnable bundle.

![Little M separates a public report, access-controlled data and still-unreleased model weights](../../assets/images/801-30b-pretraining-rsi-report-release-boundaries-fig-01.png)

## How can an unrepeatable run improve itself?

The familiar loop is propose, run, measure, update. Post-training trials can be relatively cheap. Full pre-training can consume hundreds of thousands of GPU-hours, making a full rerun for every hypothesis impractical.

The report instead places smaller repeatable loops around the production system. Debugging loops connect anomalies to infrastructure and data causes. Headroom loops examine what checkpoints learn after adaptation, rather than only their immediate base scores. Experience-to-metric loops turn classification, site discovery and crawl coverage judgments into measurable feedback.

The three types have six practical instances, sharing a context infrastructure. It retains metrics, code changes, data-mixture edits, checkpoint evaluations and negative results with their reasons. Agents connect evidence across teams so previously resolved questions are not endlessly reinvestigated.

This is an organizational and engineering form of recursion: remembered evidence changes subsequent work. It does not demonstrate a model independently inventing its successor without researchers or human teams.

## What do 30B-A3B and 11.8T tokens mean?

The authors adopt the Qwen3-30B-A3B architecture but train from random initialization rather than fine-tuning the released Qwen weights. Roughly 30B describes total parameters; 3B describes active parameters per token. Active computation does not make total weight storage equivalent to a 3B model.

Three initial sub-stages use sequence length 4,096, followed by extensions to 32,768 and 262,144. The extensions account for approximately 100B and 200B tokens; total training is about 11.8T tokens. The approximately 10.5T unique-token corpus is a different accounting quantity.

The recipe combines Muon and AdamW allocations, changing mixtures, RoPE and balancing settings across stages. These details can inform training research, but the current repository does not include the full executable stack. No GPU, Mac, memory or throughput recommendation is established by the A3B label alone.

## Why can a flat base score hide progress?

The report focuses on post-training headroom. A checkpoint with a stagnant immediate base score may still improve after identical SFT. Tiny-SFT, learning curves and protocol comparisons attempt to reveal that difference.

The authors report post-SFT AVG13 rising from 70.54 to 72.93 over 8.1T–11.5T training tokens, and a base-versus-post-SFT ranking correlation of 0.44 in selected stages. Current task accuracy and ability to learn under adaptation are distinct questions.

“Tiny” is relative: the SFT mix still contains 6.33B tokens, not a few hundred examples. Applying the same SFT data to multiple bases offers a more controlled headroom comparison; it does not equalize every productization cost.

![Little M compares learning curves under matched training data and preserves failed experiments as evidence](../../assets/images/801-30b-pretraining-rsi-report-release-boundaries-fig-02.png)

## What do the benchmark averages establish?

All figures below are author-reported, not Mycelium Protocol reproductions. The base-model 13-benchmark average is 73.13, against 76.67 for Qwen3.5-35B-A3B and 73.07 for Nemotron-3.5-Lightning-30B-A3B. A nearby point estimate does not demonstrate a stable, statistically significant general advantage.

After matched 6.33B-token SFT, the classic general AVG13 is 81.34, against Qwen3.5’s 83.76. That AVG13 and the base average use different benchmark sets/settings; subtracting them is not a universal capability-gain metric.

| Model/stage in report | SWE-bench Verified | SWE-bench Pro | CyberGym | KernelBench | Report AVG |
| --- | ---: | ---: | ---: | ---: | ---: |
| 801 Base+SFT | 68.95 | 48.29 | 38.90 | 77.60 | 58.43 |
| Flint-40B-A2.5B, released post-trained | 72.80 | 53.01 | 33.91 | 41.20 | 50.23 |
| Qwen3.6-35B-A3B, released post-trained | 71.65 | 45.28 | 24.22 | 37.20 | 44.59 |

801 leads the four-task average, not every task. Flint is higher on the first two; K2-Horizon-MoVA’s CyberGym score of 39.35 exceeds 38.90. A large KernelBench advantage materially affects the equal-weight average.

Our independent work here is arithmetic only: averaging just the first three displayed columns gives about 52.05 for 801 and 53.24 for Flint. This illustrates sensitivity to task weighting; it is neither a rerun nor a substitute leaderboard. Software repair and kernel generation users should not treat one aggregate as an identical buying signal.

801 has SFT without RL, while the comparison models are generally provider-released fully post-trained systems. The authors explicitly frame this as a headroom reference, not a matched-stage or matched-budget comparison. “No RL” does not mean these scores belong to the untouched base checkpoint.

![Little M inspects individual task scores alongside the aggregate and the comparison-stage notes](../../assets/images/801-30b-pretraining-rsi-report-release-boundaries-fig-03.png)

## Which harness and budget conditions matter?

The SWE-bench evaluations use SWE-agent with at most 300 interaction steps. KernelBench allows at most 20 rounds. CyberGym uses the Claude Code harness with a two-hour task-attempt limit. Sampling, output limits and context compression differ by task.

A model name is therefore not the entire experimental unit. Harness, tool access, interaction budget, compression and grading contribute to the result. Moving a model into a different agent stack does not automatically reproduce the table.

The training-data account also separates raw PRs, executable tasks, generated trajectories and verified trajectories. The authors report around 1.1 million verified trajectories exceeding 100B tokens, with 134B agentic tokens in the long-context stage overall. Those are different quantities, not interchangeable scale claims.

## What is useful before the weights arrive?

The transferable idea is to turn ambiguous problems into small verifiable loops and retain failures in shared institutional memory. Data and agent-product teams can preserve hypotheses, evidence, actual checks and failure explanations without training a 30B model.

One successful training account does not isolate RSI’s causal contribution. Infrastructure, data and recipe factors changed together; the report acknowledges that some comparisons do not isolate individual causes. Assigning the entire pilot-to-main improvement to an agent would overstate the evidence.

Our audit covered the 16 tracked files, public release metadata and table arithmetic. There was no weight inference, training rerun, gated-data inspection, latency, memory or energy measurement. Deployment testing should follow actual weights, licensing and runtime configuration.

Related reading: https://blog.mushroom.cv/blog/harnessrouter-uhp-unified-agent-protocol-self-hosted-codex-claude-code/

## FAQ

### Can I download and run official 801 weights now?

The checked official README still says coming soon, and the repository contains no model weights or configuration. Verify subsequent official updates before planning deployment.

### Does A3B imply 3B-model memory use?

No. It describes active parameters per token, not total stored parameters. Weight format, runtime and context cache still matter.

### Does the leading four-task average imply the best agent for every job?

No. Individual tasks differ, as do comparison stages and harness conditions. Inspect the relevant task and experimental setup first.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
