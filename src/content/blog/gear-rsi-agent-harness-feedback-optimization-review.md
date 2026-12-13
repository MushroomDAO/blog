---
title: "Gear：用任务反馈改进Agent外壳，RSI效果该怎么看？"
titleEn: "Gear RSI: Evolving Agent Harnesses with Task Feedback"
description: "Gear是MIT开源的Agent外壳优化框架，通过任务执行和Meta提案两层循环，改进提示词、工具与工作流。本文核对七种主要算法、公开Marketing实验、成本口径与实验性训练边界，并运行32项离线测试、校验历史外壳及本地请求助手，说明哪些结果来自作者、哪些行为由本机验证，以及如何从小型基准开始。"
descriptionEn: "Review Gear's two-loop agent harness optimization, seven recipes, public benchmark and cost limits, with offline tests and a practical evaluation starting point."
wechatTitle: "Gear：用任务反馈改进Agent外壳"
wechatDigest: "核对Gear的双环机制、七种算法与成本口径，用离线检查区分框架能力和性能宣称。"
pubDate: "2026-12-13"
updatedDate: "2026-12-13"
category: "Tech-News"
tags: ["AI", "Agent", "RSI", "开源", "Harness"]
heroImage: "../../assets/images/gear-rsi-agent-harness-feedback-optimization-review-banner.jpg"
lastPublishedAt: "2026-12-13T03:09:03Z"
---

> **一句话结论**：Gear 把任务失败变成 Agent 提示词、工具和工作流的改进候选，再用评估决定是否保留；公开成绩值得研究，但不等于无需预算、自动泛化的模型升级。

Gear 解决的是一个常见问题：模型已经能做事，Agent 却总在查资料、调用工具或组织步骤时犯相似的错。开发者通常手动修改提示词和脚本，Gear 则把这一过程组织成可记录、可比较、可恢复的实验。

项目仓库是 rsi-gear/gear，采用 MIT 许可。本次以 2026 年 12 月 13 日抓取的 0.2.5 源码为依据，固定提交 `f3304c0a624d7b7c23f13f8ecca50417ec0a0bae`。性能数字来自作者报告，本机验证集中在离线算法行为和已导出的工具实现。

源码：https://github.com/rsi-gear/gear

当前上手文档：https://rsigear.xyz/docs/gear/quickstart

## Gear 的内外两环分别做什么？

内环固定一个模型与外壳，让 Target Agent 执行任务，留下输出、轨迹和评分。Hitch 承担评估运行器的角色；任务和评分器定义什么叫完成，Gear 的目标函数再组合已声明的质量、成本或 Token 指标。

外环由 Meta Agent 阅读允许暴露的失败证据，提出候选修改，再根据配置的任务范围、约束和预算评估候选。通过筛选的版本才能进入后续迭代。Meta 与 Target 可以使用不同模型，外壳只改动被授权的资源。

![小M把任务轨迹送入内环评分，再从外环试穿不同工具外壳](../../assets/images/gear-rsi-agent-harness-feedback-optimization-review-fig-01.png)

可修改对象包括提示词、工具与钩子、技能、执行流程和上下文管理。这里的“自我改进”有具体边界：当前成熟入口是外壳优化；模型权重训练及完整联合迭代仍标为实验性，不能把它写成已经跑通的自动模型训练闭环。

## 七种算法，入口与反馈也不同

| 算法 | 当前实现的主要思路 |
| --- | --- |
| GEPA | 局部、桥接、全局三个范围分阶段评估与晋级 |
| RandomSearch | 随机选父版本，提出探索性修改并评估 |
| OPRO | 根据带分数的历史迭代提示词 |
| ACE | 增量更新有稳定条目 ID 的操作手册 |
| RRSI | 先检查编辑并由 Meta 评审，再决定是否执行任务评估 |
| DarwinX | 在提示词搜索基础上增加新采样确认 |
| Harness2 | 从有序任务的输出与轨迹持续积累指令，分数对学习算法隐藏 |

这七种都提供 Python 类入口，但当前 CLI/YAML 内置短名是 `gepa` 与 `random-search`，不能把所有类名直接当成 CLI 算法选项。0.2.5 还新增 `ReflectiveSearch` 和失败驱动练习生成组件；“七种”是主要配方表，并非源码只导出七个类。

Harness2 尤其需要单独理解：它可以使用运行器私有评分作报告，但算法与 Meta 看不到分数、答案和验证反馈。发布一版指令库也不等于完成冠军晋级。因此，“每种算法都看分数并保留最优版本”并不准确。

算法说明：https://github.com/rsi-gear/gear/blob/f3304c0a624d7b7c23f13f8ecca50417ec0a0bae/docs/guide/en/algorithms.md

## Marketing 27%→40%，是什么条件下的提升？

README 给出的同模型、同推理 effort 对比如下，均为作者报告：

| 模型与配置 | 外壳变化 | Marketing 通过率 | Support 通过率 | Terminal-Bench 2.1 |
| --- | --- | --- | --- | --- |
| GPT 5.6 Luna medium | DSH 基础版 → DSH + Gear | 27% → 40% | 17% → 25% | 52.8% → 62.9% |
| GPT 6 Astra max | Codex → DSH + Gear | 57% → 61% | 35% → 39% | 86.7% → 87.6% |

Luna 的 Marketing 提升是 13 个百分点，Terminal-Bench 是 10.1 个百分点。同模型、同 effort 有助于比较，但不能改写成“总算力和成本完全相同”：外环搜索本身消耗资源，运行时、Token 用量也可能不同。Astra 那组还同时更换了外壳运行环境。

公开的 Marketing 历史记录提供了比终点数字更有用的细节。前五轮实验从 27/100 走到保留版本 36/100，第五轮候选只有 34/100，因此被拒绝。之后的另一段分阶段搜索才得到 40/100；最终晋级还包含无效评分槽位补全与人工授权，不能概括为“一次全自动运行稳定得到 40%”。

![小M检查候选分支，只让证据完整的改动通过，较差分支被退回](../../assets/images/gear-rsi-agent-harness-feedback-optimization-review-fig-02.png)

更关键的是，这 100 个公开 Marketing 任务同时用于研究与优化，没有独立留出集。README 另列 Luna max 的 53% Marketing、84.3% Terminal-Bench 成绩，但 effort 已改变，不能全归因于外壳。项目也明确区分本地任务平均部分得分与官方榜单的目标完成率口径，不能直接拼成一个排名。

历史数据与限定：https://github.com/rsi-gear/gear/blob/f3304c0a624d7b7c23f13f8ecca50417ec0a0bae/docs/guide/assets/marketing-results.json

## 每任务约0.057美元，省在哪里？

成本文档比较两个模型在相同优化外壳 `a0740800`、max effort、各 100 次有效 Marketing 任务运行上的平均用量：

| 平均每任务 | Luna max | Astra max |
| --- | ---: | ---: |
| 总 Token | 1,230,874.82 | 450,295.58 |
| API 等价估算 | $0.0568 | $1.1858 |

按文档列出的 2026 年 9 月 18 日单价重算，结果约为 $0.05684 与 $1.18579，差约 95.21%。Luna 实际使用约 2.73 倍 Token，便宜主要来自模型单价，而非“更少 Token”。

这些运行走的是 Codex 订阅，金额是按 API 价格折算，并非真实账单。它包含记录到的子 Agent 用量，但排除了外壳优化、历史无效尝试、会话标题与基础设施成本。用于实际业务时，还应比较验收质量、重试和人工复核，而不只看每次调用价格。

成本方法：https://github.com/rsi-gear/gear/blob/f3304c0a624d7b7c23f13f8ecca50417ec0a0bae/docs/marketing-token-cost.md

## 本机究竟验证了什么？

Mycelium Protocol 在独立 Python 环境中运行了五个上游测试模块，合计 32 项全部通过，覆盖目标函数、候选约束、算法恢复、阶段晋级和生成预算。这些测试使用合成证据或替代运行结果，验证的是控制逻辑，不能当成模型任务通过率。

我们还执行了官方 Marketing 外壳检查器，确认历史保留版本的六个文件与清单摘要一致。该校验只证明导出物完整，没有重新执行历史任务。

最后，实际启动外壳中的结构化请求助手，用本机 Python 回显程序作为接收端：中文、引号、换行与嵌套 JSON 保持一致；缺失字段和编码器返回错误正文时，请求被拒绝。这个小测试说明了外壳优化的一个具体落点：把脆弱的格式传输交给程序处理。它没有验证业务规则正确性，也没有向真实业务系统写入。

本次没有调用目标或 Meta 模型，没有运行 Hitch/Docker 基准，没有安装 Refine Skill，也没有训练权重。上面的性能表因此全部保留“作者报告”的标记。

## 如何开始一次有意义的 Gear 实验？

先准备一小组真实、可验收的任务，并保留不参与优化的测试任务。固定任务版本、评分规则、Target 模型、effort 和外壳基线；再明确哪些文件可改，以及质量、成本与预算之间的取舍。

当前文档要求兼容 Node 22.19 起的 22.x 或 24+，Python 3.10+。Gear 与 Python SDK 应使用匹配源码构建；Harbor 任务还需要 Hitch、Docker 和相应运行环境。Codex Meta 要检查 Hitch 的 `isolated_agent_run` 与 `generation_budget` 能力。DSH 是一种目标运行时，当前指南也支持 Pi，不是所有项目都必须使用 DSH。

配置与预算完成后，DSH 项目的 Python 示例是：

```python
from gear import Project
from gear.algorithms import OPRO

project = Project.open("./my-benchmark")
recipe = OPRO(prompt_path="prompts/system.md")
print(project.plan_refine(algorithm=recipe, rounds=2))
run = project.refine(algorithm=recipe, rounds=2)
print(run.id, run.report.summary)
```

Pi 的提示词路径一般改为 `AGENTS.md`。`plan_refine` 不调用模型，但真正 `refine` 会消耗配置的执行预算；两轮是上限，不保证一定完成两轮或接受两次修改。Refine Skill 提供自然语言入口，仍依赖同一套任务、运行环境和预算。

![小M先把任务与评分放上秤，再给优化次数和调用费用设上限](../../assets/images/gear-rsi-agent-harness-feedback-optimization-review-fig-03.png)

Gear 最值得借鉴的是让每次修改都有可追溯的理由与比较证据。对团队来说，先建立可信评分和独立测试集，通常比立即挑选最复杂的搜索算法更有价值。它与面向特定 Agent 的模型后训练是互补路径；后者可参考我们此前的审计：https://blog.mushroom.cv/blog/atomic-qwen4-pi-lora-training-recipe-audit/

## 常见问题

### Gear 会自动训练一个更强的模型吗？

当前可直接使用的主要能力是外壳优化。仓库有训练模块和实验工作流，但完整模型训练、评估及联合迭代仍在开发，不能把外壳的收益当成权重训练收益。

### 95%的成本下降能直接套到我的业务吗？

不能。该数字来自相同外壳下两种模型的特定任务与历史 API 标价估算，未包含优化和基础设施成本。你的任务质量要求、模型价格、缓存与重试策略都会影响结果。

### 不调用模型，也能先检查 Gear 吗？

可以先检查基准、规划预算和运行离线算法测试，但这些不会证明模型可访问或优化有效。之后仍需小规模真实运行，并在未参与优化的任务上评估保留版本。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Gear proposes changes to agent instructions, tools and workflows from task feedback, then evaluates candidates before retaining them. Its reported gains are useful evidence, subject to task, effort, cost and validation limits.

Gear turns manual harness tuning into a recorded experiment. A capable model may repeatedly mishandle source discovery, tool arguments or task order. Instead of editing its instructions by intuition alone, developers can evaluate proposed changes against a declared objective and budget.

The MIT-licensed repository is rsi-gear/gear. We inspected version 0.2.5 at commit `f3304c0a624d7b7c23f13f8ecca50417ec0a0bae` on December 13, 2026. Performance numbers below are the authors' reports; our checks cover offline control logic and exported helper behavior.

Source: https://github.com/rsi-gear/gear

Current setup guide: https://rsigear.xyz/docs/gear/quickstart

## How do Gear's two loops work?

In the inner loop, a Target agent executes tasks using a fixed model and harness. Hitch runs evaluations; the task and scorer define success. Gear's objective aggregates declared quality, cost or token measurements and constraints.

In the outer loop, a Meta agent reads permitted evidence, proposes changes and evaluates candidates within configured task scopes and budgets. Meta and Target can use different models. Changes are limited to authorized resources.

![Little M connects scored task evidence to an outer loop of candidate harness changes](../../assets/images/gear-rsi-agent-harness-feedback-optimization-review-fig-01.png)

Editable components include instructions, tools, hooks, skills, workflows and context management. Harness optimization is supported today. Model-weight training and the complete joint training/evaluation loop remain experimental; they should not be presented as a finished autonomous training system.

## Seven principal recipes, with different feedback rules

| Recipe | Implemented approach |
| --- | --- |
| GEPA | Local, bridge and global evaluation stages |
| RandomSearch | Random parent selection and exploratory proposals |
| OPRO | Prompt iteration from scored history |
| ACE | Incremental playbook updates with stable entry IDs |
| RRSI | Edit validation and Meta criticism before task evaluation |
| DarwinX | Prompt search with additional fresh-sample confirmation |
| Harness2 | Instruction learning from ordered outputs and trajectories, with scores hidden |

All seven have Python class entrypoints. Current built-in CLI/YAML short names are `gepa` and `random-search`, so class names are not universally interchangeable with CLI options. Version 0.2.5 also exports `ReflectiveSearch` and adds failure-driven practice operators; the principal recipe table is not an exhaustive count of classes.

Harness2 deserves special treatment. Operator-side reports may use private scoring, while the algorithm and Meta cannot see scores, expected answers or verifier feedback. Publishing a learned instruction library is separate from champion promotion. Not every recipe is simply a scored best-version loop.

Recipe details: https://github.com/rsi-gear/gear/blob/f3304c0a624d7b7c23f13f8ecca50417ec0a0bae/docs/guide/en/algorithms.md

## What does the reported 27% to 40% gain mean?

The README reports these comparisons with model and reasoning effort held fixed within each row:

| Model and effort | Harness change | Marketing pass rate | Support pass rate | Terminal-Bench 2.1 |
| --- | --- | --- | --- | --- |
| GPT 5.6 Luna medium | Base DSH → DSH + Gear | 27% → 40% | 17% → 25% | 52.8% → 62.9% |
| GPT 6 Astra max | Codex → DSH + Gear | 57% → 61% | 35% → 39% | 86.7% → 87.6% |

The Luna gains are 13 and 10.1 percentage points for Marketing and Terminal-Bench. Fixed model and effort do not establish equal total compute, token consumption or optimization cost. The Astra comparison also changes the runtime environment.

The published Marketing history is more informative than its endpoint. Five initial rounds raised the retained version from 27/100 to 36/100. The fifth candidate scored 34/100 and was rejected. A separate staged search subsequently reached 40/100; final promotion included completion of invalid evidence slots and explicit operator authorization. This is not evidence that one unattended run reliably reaches 40%.

![Little M retains an evidence-backed candidate and sends a regressing branch back](../../assets/images/gear-rsi-agent-harness-feedback-optimization-review-fig-02.png)

These 100 public Marketing tasks were used for optimization and research, without an independent held-out set. Luna max's separately reported 53% Marketing and 84.3% Terminal-Bench results change effort, so their improvement cannot be attributed entirely to harness changes. Local per-task partial credit and official objective-completion metrics also have different definitions and should not be merged into a ranking.

Historical evidence: https://github.com/rsi-gear/gear/blob/f3304c0a624d7b7c23f13f8ecca50417ec0a0bae/docs/guide/assets/marketing-results.json

## Why is the estimated cost about 95% lower?

The cost document compares 100 valid Marketing runs per model at max effort using the same optimized DSH harness, `a0740800`:

| Average per task | Luna max | Astra max |
| --- | ---: | ---: |
| Total tokens | 1,230,874.82 | 450,295.58 |
| API-equivalent estimate | $0.0568 | $1.1858 |

Recalculating the supplied token categories using the document's September 18, 2026 prices gives approximately $0.05684 and $1.18579, a 95.21% reduction. Luna consumed approximately 2.73 times as many tokens. The lower estimate primarily reflects model pricing, rather than fewer tokens.

The runs used Codex subscriptions; these figures are API-equivalent estimates, not actual invoices. Recorded subagent usage is included. Harness optimization, historical invalid attempts, session-title generation and infrastructure are excluded. A business comparison also needs acceptance quality, retries and human review.

Cost methodology: https://github.com/rsi-gear/gear/blob/f3304c0a624d7b7c23f13f8ecca50417ec0a0bae/docs/marketing-token-cost.md

## What did we actually verify locally?

Mycelium Protocol ran five upstream Python test modules: all 32 tests passed. They cover objectives, candidate constraints, recovery, staged promotion and generation budgets using synthetic evidence or substitute outcomes. They validate control logic, not model success rates.

The official Marketing inspector verified six exported harness artifacts against their historical manifest and provenance. This confirms artifact integrity without rerunning the historical experiment.

We also executed the structured-request helper with owned local Python echo and encoder processes. Chinese text, quotes, newlines and nested JSON survived the round trip. A missing field and an encoder returning different plaintext were rejected before reaching the destination. This demonstrates one concrete improvement mechanism: delegate fragile serialization to code. It does not establish business-rule correctness or exercise a real business API.

No Target or Meta model was called. We did not run Hitch/Docker benchmarks, install the Refine Skill or train weights. All performance figures remain explicitly attributed to the authors.

## How should a team start?

Prepare representative, verifiable tasks and reserve separate tasks from optimization. Freeze task versions, scoring rules, Target model, effort and baseline. Define editable resources and budgets before searching.

Current documentation requires compatible Node 22.x from 22.19, or 24+, and Python 3.10+. Build matching Gear and Python SDK sources. Harbor evaluations also require Hitch, Docker and their runtime. Codex Meta requires the Hitch `isolated_agent_run` and `generation_budget` capabilities. DSH is one Target runtime; the guide also supports Pi.

For a configured DSH project, the SDK example is:

```python
from gear import Project
from gear.algorithms import OPRO

project = Project.open("./my-benchmark")
recipe = OPRO(prompt_path="prompts/system.md")
print(project.plan_refine(algorithm=recipe, rounds=2))
run = project.refine(algorithm=recipe, rounds=2)
print(run.id, run.report.summary)
```

Pi generally uses `AGENTS.md` instead. Planning makes no model calls; actual refinement consumes configured budgets. Two rounds is a limit, not a promise of two completed or accepted changes. The Refine Skill supplies a natural-language entrypoint to the same requirements.

![Little M balances task scoring against explicit optimization and spending limits](../../assets/images/gear-rsi-agent-harness-feedback-optimization-review-fig-03.png)

Gear's practical contribution is traceable modification and comparison evidence. Reliable scoring and a held-out test set usually deserve attention before choosing a complex search algorithm. Harness optimization also complements model post-training; our earlier audit covers the latter: https://blog.mushroom.cv/blog/atomic-qwen4-pi-lora-training-recipe-audit/

## FAQ

### Does Gear automatically train a better model?

Its supported primary workflow improves the harness. Training modules and experimental workflows exist, but the full model training, evaluation and joint iteration lifecycle remains under development. Harness gains are not weight-training gains.

### Will the 95% reduction transfer to my workload?

Not automatically. It compares specific models, tasks, a shared harness and historical API prices, excluding optimization and infrastructure. Your quality requirements, cache behavior, retries and current prices determine actual economics.

### Can I inspect Gear without calling a model?

Yes. Benchmark validation, planning and offline algorithm tests can precede model calls. They do not establish model access or optimization quality. Follow them with small real runs and evaluate the retained harness on tasks excluded from optimization.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
