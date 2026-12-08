---
title: "NovaHarness：金融Agent怎样验证自我改进"
titleEn: "NovaHarness: Testing Financial Agent Harness Evolution"
description: "NovaHarness通过对比同题运行轨迹、修改工具与提示词、随机分组评估和留出验证，研究金融Agent的执行框架自我改进。核对论文与版本代码，运行十项合成组件检查，解释作者成绩与成本，并梳理云端金融工具、模型接口、沙箱、受限数据和许可证的复现前提。组件检查尚不能代表完整金融任务效果或实际投资收益。"
descriptionEn: "NovaHarness evolves financial agent harnesses with randomized evaluation. We check ten synthetic cases and explain reported results, cloud needs and licensing."
wechatTitle: "NovaHarness：金融Agent的自我改进实验"
wechatDigest: "十项合成组件检查，核对随机评估与留出验证，分清作者成绩、云端依赖和授权范围。"
pubDate: "2026-12-08"
updatedDate: "2026-12-08"
category: "Tech-News"
tags: ["NovaHarness", "金融Agent", "AI编程", "agent skills", "随机实验"]
heroImage: "../../assets/images/novaharness-financial-agent-rsi-randomized-pool-review-banner.jpg"
lastPublishedAt: "2026-12-08T02:40:42Z"
---

> **一句话结论**：NovaHarness尝试让金融Agent修改自己的工具、提示词与执行流程，再用随机评估和留出任务筛选改动；它公开了研究代码，但完整复现仍依赖模型服务、云沙箱及部分未公开的金融工具。

## 从截断链接找到的NovaHarness是什么？

原素材的论文编号与GitHub名称被省略了。两个截断地址均返回404；本次沿前缀检索，找到相互引用的一手来源：论文 `2612.07186` 和 `NashnovaResearch/NovaHarness`。本文以这组互相确认的来源为对象，不把省略号直接补成未经核实的链接。

论文：https://arxiv.org/abs/2612.07186

代码：https://github.com/NashnovaResearch/NovaHarness

作者为Ziyang He、Yong Hu，arXiv v1提交于2026年12月4日。源码核对固定提交 `e6772395876aa2b9385d70ccaa7a5b85c3284109`；以下能力和限制以2026年12月8日读取的版本为准。

这里的harness指围绕模型组织任务的执行框架：工具、提示词、控制流程、技能、中间件、子任务协作与沙箱接口。NovaHarness改进的是这一层配置和代码，模型权重没有在这套过程中重新训练。

一个实际例子是财报问答：模型会算比例，并不保证它取对公司、报告期、财务口径和来源。改进工具或证据处理顺序，有机会减少这些流程错误。这与直接声称模型获得了更好的投资判断，是两回事。

## 为什么先比较同一道题的不同运行？

Agent的单次得分会受执行路径影响。论文在特定训练任务的重复运行中观察到明显波动，因此把同题的较好与较差轨迹放在一起分析，而不是看到一次低分就改提示词。

作者把金融分析拆成七个证据环节：实体、报告期与版本、定义与口径、来源与检索、推导、引用、判断覆盖。比较轨迹时，先定位哪一个环节让答案失去依据，再提出对应改动；证据不足时也可以不改。

例如，两次回答都给出了增长率，但较差的一次把季度数据与年度数据混用。可讨论的改动就应该围绕时间口径检查，而不是添加一句笼统的“请更认真思考”。这只是解释机制的例子，不是本次实测的金融样本。

![小M比较同一道问题的两份证据链，找到其中一处断开的连接](../../assets/images/novaharness-financial-agent-rsi-randomized-pool-review-fig-01.png)

## 多项改动一起试，怎样知道哪项有效？

候选改动多时，逐个跑完整任务集会重复花费模型调用和判分成本。NovaHarness把多项改动放入随机开关池，在同一批题目中改变哪些改动启用，再根据得分估计各项影响。

这不是随意把代码混在一起。源码处理互斥候选与依赖关系：改同一处定义的候选不能同时启用；有前置要求的候选需要先满足依赖。合成检查还确认，在没有这类约束的四次运行分组内，每个候选会开启两次、关闭两次。

随机分组有助于分离“题目本来容易”与“这个改动有效”。但如果一个候选始终开启，数据就无法识别它相对于关闭时的效果。源码会标记这种不可估计状态；不能只看一个看起来很大的统计量就宣布改进成立。

![小M给同一批问题上的候选开关分配不同组合，保留开启与关闭的对照](../../assets/images/novaharness-financial-agent-rsi-randomized-pool-review-fig-02.png)

评估池里的早期通过也不等于最终合并。候选还要通过未参与这一轮筛选的留出任务重新验证，避免把对当前样本的迎合当成可推广的能力。真实项目中，这种第二道验收比“Agent说它修好了”更有参考价值。

![小M将评估池中表现较好的改动送到另一扇留出任务检查门前，等待独立验收](../../assets/images/novaharness-financial-agent-rsi-randomized-pool-review-fig-03.png)

## 论文里的提升，具体比较了什么？

以下均为作者报告，Mycelium Protocol没有重新运行金融基准。论文比较FrontierFinance、FinFIRST、Hedge-Bench，并分别使用GLM-5.3-Flash与DeepSeek-V4.1-Flash；每个基准和模型组合独立演化，不能据此认定同一套改动已经跨领域通用。

| 作者报告的结果 | 应怎样理解 |
|---|---|
| GLM-5.3-Flash上，相对Self-Harness的平均提升为13.4% | 三个基准的相对提升平均值，不是增加13.4个百分点，也不是投资收益 |
| FrontierFinance上的GLM Mean@3由45.49升到55.69 | 相对起始Pi框架增加10.20分，评分范围为0–100 |
| 固定八候选对照中，11.95小时变为4.52小时 | 该实验墙钟时间减少62.2%，不是任意任务的保证 |
| 同一八候选实验，2600次判分变为1868次 | 判分次数减少28.2%，并不等于所有费用同比减少 |

八候选实验使用同一组候选与80道训练题；池的判定时间按已记录运行的完成顺序重放序贯规则得到，两种方法接纳同一个候选、淘汰其余七个。

Mean@3是每题三次运行得分的均值，再跨题平均。另一模型也有结果，但摘要中常被引用的13.4%对应GLM这组三基准比较，不能笼统扩大成所有设置的平均值。

论文把理想并行条件下的评估摊销复杂度描述为从O(K)走向O(1)。这里包含并行资源和统计设计前提；模型推理、沙箱、判分及留出验证仍需要真实预算。也不要把上面的62.2%与论文另一组消融实验的数字拼接成一个结论。

## 本地十项检查验证了什么？

本次在macOS ARM64、Python 3.12.15与NumPy 2.5.3环境中，导入固定版本未修改的三个上游模块：`factorial_eval.py`、`factorial_fit.py`、`minibatch/pool.py`。运行的是我们编写的十项合成组件检查，全部通过；不是上游完整测试套件。

| 检查范围 | 实际观察 |
|---|---|
| 随机调度 | 无约束候选四次内两开两关；加入新候选保留既有自由候选安排 |
| 约束处理 | 互斥候选不共启；依赖候选满足前置要求；同定义编辑被识别为冲突 |
| 回归与可识别性 | 合成数据恢复预设的+2、−1效果；始终开启的候选标为不可估计 |
| 失败与晋级 | 容量失败与框架失败分开处理；level1只表示早期门槛；预算耗尽可返回不确定 |

其中的+2、−1是人为构造的数据单位，不是金融任务得分提升。测试脚本和结果保存在本文对应的研究归档中，可用于复核这些具体行为。

本次没有调用付费模型、NashNova金融接口或E2B，没有下载受限数据，也没有运行完整RSI、留出基准、真实投资任务或沙箱安全审计。因此，本地检查支持的是组件行为与设计解释，不能背书论文成绩或端到端可靠性。

## 想复现，哪些东西还需要自己准备？

仓库包含两层东西，使用前值得分清：

- `novaharness/`是已经演化出的FrontierFinance框架。金融工具实际运行在NashNova服务器上，服务端实现未包含在代码中，需要对应token。
- `src/rsi/`是演化框架，可以接入自己的起始harness和基准，不必使用NashNova金融工具；但仍需要模型端点、沙箱和判分配置。

README的运行环境要求包括Linux、Python 3.12、Node.js 20及以上与bubblewrap；示例还需要OpenAI兼容模型服务和E2B密钥。此次Mac组件检查不代表整套流程已支持macOS原生运行。

FrontierFinance数据是受限访问数据，需要使用者手动接受条款。仓库提供101个测试任务ID，不等于已经提供全部题目和评分细则。官方测试脚本的三次运行设置会触发模型与判分调用，本次没有执行。建议先明确数据权限和调用预算，再决定是否跑完整基准。

授权方面，在固定版本仓库及元数据中未找到代码许可证，不能把“公开可读”写成“MIT开源”或擅自假设商用授权。论文标注CC BY-NC-ND 4.0；本文是独立解读，不是论文全文翻译，本文自己的许可也不覆盖第三方论文、图片或代码。

## 常见问题

### NovaHarness会训练模型权重吗？

本项目研究的是harness的递归改进，包括工具、提示词和控制流程；这里没有把模型权重训练作为改进步骤。

### 下载仓库就能完整运行金融Agent吗？

还需要准备模型服务、E2B及相关配置。演化后的金融框架使用NashNova服务端工具，代码中不包含其实现；FrontierFinance数据还需要单独取得访问许可。

### 十项检查通过，是否证明论文提升可复现？

不能。它们只检查随机调度、合成统计与晋级等局部行为，没有运行论文的模型、金融数据、完整演化和留出评估。

---

> © 2026 作者：Mycelium Protocol。本文原创分析采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 许可，允许署名分享与改编。转载须保留作者与原文链接，不得移除署名后冒充原创。第三方代码、论文与图片保留各自授权条件。

<!--EN-->

> **TL;DR**: NovaHarness evolves a financial agent's tools, prompts and execution flow, then filters changes through randomized evaluation and held-out validation. Public code does not make its hosted tools, datasets or licensing prerequisites disappear.

## What is NovaHarness?

The supplied arXiv number and GitHub name were truncated. Both literal partial URLs returned 404. We resolved them through reciprocal primary-source links: arXiv paper `2612.07186` links to `NashnovaResearch/NovaHarness`, and its README links back to that exact paper.

Paper: https://arxiv.org/abs/2612.07186

Repository: https://github.com/NashnovaResearch/NovaHarness

The paper is by Ziyang He and Yong Hu; v1 was submitted on December 4, 2026. This review pins repository commit `e6772395876aa2b9385d70ccaa7a5b85c3284109`, checked on December 8, 2026.

A harness organizes how a model works: tools, prompts, control flow, skills, middleware, subtasks and sandbox interfaces. NovaHarness changes this surrounding framework. Its improvement loop does not train model weights.

For financial questions, an otherwise capable model can still select the wrong company, reporting period, accounting definition or source. Better execution and evidence handling can address such failures without implying better real-world investment returns.

## Why compare repeated attempts at the same task?

A single low score does not necessarily identify a stable defect. The paper compares higher- and lower-scoring traces for the same task, then looks for failures along a seven-link financial evidence chain: entity, period/version, definition, source/retrieval, derivation, citation and judgment coverage.

A proposed change should target the observed failure; the proposer can also abstain. For example, inconsistent reporting periods suggest a period check rather than an unspecified instruction to think harder. This is an explanatory example, not a financial sample tested in this review.

![Little M compares two evidence chains for the same question and locates a broken link](../../assets/images/novaharness-financial-agent-rsi-randomized-pool-review-fig-01.png)

## How does the randomized candidate pool work?

Testing every proposed change independently can duplicate expensive model and grading runs. NovaHarness instead varies which candidates are enabled within shared task evaluations and estimates their effects from these comparisons.

The implementation handles mutually exclusive changes and prerequisites. Changes to the same top-level definition cannot simply be enabled together. Our synthetic checks also confirmed that an unconstrained four-run block enables each candidate twice and disables it twice.

This design helps separate task difficulty from a candidate's effect. It still needs identifiable comparisons: a candidate that is always enabled cannot provide an on-versus-off estimate. The code marks that effect as non-estimable; a large numeric statistic alone should not override that flag.

![Little M assigns candidate switch combinations to repeated questions, preserving on/off comparisons](../../assets/images/novaharness-financial-agent-rsi-randomized-pool-review-fig-02.png)

Passing an early pool threshold is not final merge approval. Candidates need validation on held-out tasks, which tests whether an apparent improvement survives beyond the samples used to select it.

![Little M carries a promising candidate from the evaluation pool to a separate held-out validation gate](../../assets/images/novaharness-financial-agent-rsi-randomized-pool-review-fig-03.png)

## What do the reported improvements mean?

These are author-reported results, not measurements reproduced by Mycelium Protocol. The paper evaluates FrontierFinance, FinFIRST and Hedge-Bench with GLM-5.3-Flash and DeepSeek-V4.1-Flash. Each model/benchmark combination evolves separately from the Pi starting harness; this is not evidence that one evolved configuration transfers universally.

| Author-reported result | Scope |
|---|---|
| 13.4% average relative gain over Self-Harness | The three GLM-5.3-Flash benchmark comparisons, not a 13.4-point gain or investment return |
| FrontierFinance GLM Mean@3: 45.49 to 55.69 | A 10.20-point increase over the starting harness on a 0–100 scale |
| Fixed eight-candidate experiment: 11.95 to 4.52 hours | 62.2% less wall time in that specific comparison |
| Same experiment: 2,600 to 1,868 graded runs | 28.2% fewer graded runs, not necessarily the same reduction in every expense |

The eight-candidate experiment uses the same candidates and 80 training tasks. Pool decision times replay the sequential rule in recorded completion order; both methods admit the same candidate and drop the other seven.

Mean@3 averages three scores per task and then averages across tasks. The other backbone has separate results; the quoted 13.4% should remain attached to its GLM comparison.

The idealized O(K)-to-O(1) amortization claim assumes parallel evaluation resources and a particular statistical design. Inference, grading, sandbox execution and held-out validation still consume resources. The eight-candidate figures should also remain separate from other ablation experiments in the paper.

## What did we actually test locally?

We imported three unmodified upstream modules, `factorial_eval.py`, `factorial_fit.py` and `minibatch/pool.py`, on macOS ARM64 with Python 3.12.15 and NumPy 2.5.3. All ten checks in our own synthetic component script passed. This was not the upstream full test suite.

Coverage included balanced free-candidate scheduling, schedule preservation when adding a candidate, exclusivity, dependencies and edit-conflict grouping. Synthetic regression recovered preset effects of +2 and −1, while an always-on candidate was marked non-estimable. Other cases checked capacity-versus-harness failure treatment, early level1 status and an inconclusive outcome at the budget limit.

Those effects use artificial data units. They are not observed financial benchmark gains. No paid model, NashNova tool, E2B execution, gated dataset, complete RSI run, held-out benchmark, investment task or sandbox security audit was performed. The script and results are retained in this article's research archive for checking the narrow claims above.

## What remains necessary for reproduction?

The repository contains two distinct layers. The evolved `novaharness/` financial harness calls NashNova-hosted tools whose server implementations are not included. It needs the relevant token. The generic `src/rsi/` framework can evolve a custom starting harness and benchmark without those financial tools, but still needs model, sandbox and judge configuration.

The documented environment includes Linux, Python 3.12, Node.js 20 or later and bubblewrap. The example setup also needs an OpenAI-compatible model endpoint and E2B credentials. Our Mac component checks do not establish native macOS support for the complete system.

FrontierFinance requires manual acceptance of dataset access terms. The 101 bundled test IDs are not the full questions and rubrics. The official three-rollout test entry point incurs inference and grading calls; we did not run it or accept dataset terms on the user's behalf.

No code license was found at the pinned revision or in repository metadata. Public readability should not be presented as MIT licensing or assumed commercial permission. The paper carries CC BY-NC-ND 4.0. This article is independent analysis, not a full translation, and its own license does not relicense third-party materials.

## FAQ

### Does NovaHarness train model weights?

Its improvement loop changes the harness, including tools, prompts and control flow. Model weight training is not the improvement step studied here.

### Can the downloaded repository run the full financial agent by itself?

Additional model and sandbox services are required. The evolved financial harness also uses NashNova server tools not implemented in the repository, and FrontierFinance requires separate data access.

### Do ten passing checks reproduce the paper's gains?

No. They cover synthetic scheduling, statistics and candidate-status behavior. They do not reproduce the models, financial tasks, full evolution loop or held-out evaluation.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted. Third-party code, papers and images retain their own licensing conditions.
