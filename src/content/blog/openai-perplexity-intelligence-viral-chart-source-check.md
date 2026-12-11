---
title: "OpenAI困惑度图：原始测量如何变成能力时间表"
titleEn: "OpenAI's Perplexity Chart: Evidence Versus AI Timelines"
description: "一张拼接 Sam Altman 发帖的中文图，把模型困惑度延伸成未来能力时间表。本文追溯原文并提取官网图表数据，区分历史测量、研究判断和来源未核实的预测，再用可复核算例解释损失、准确率与能力的边界。"
descriptionEn: "Trace a viral OpenAI perplexity chart to its source, separate measured data from added forecasts, and use reproducible examples to explain evaluation limits."
wechatTitle: "OpenAI困惑度图：哪些是测量，哪些是预测"
wechatDigest: "追溯原始图表，用可复核算例拆清模型损失与未来能力时间表的边界。"
pubDate: "2026-12-11"
updatedDate: "2026-12-11"
category: "Tech-News"
tags: ["AI", "Research", "Evaluation", "OpenAI", "Fact Check"]
heroImage: "../../assets/images/openai-perplexity-intelligence-viral-chart-source-check-banner.jpg"
lastPublishedAt: "2026-12-11T12:38:36Z"
---

> **一句话结论**：截图中的发帖有可追溯出处，但右侧多年能力时间表不在我们提取的 OpenAI 原始图表中；困惑度可以描述预测表现，不能单凭一条下降曲线推出某年必然出现某种能力。

这张流传图把三种内容拼在一起：Sam Altman 的发帖、模型历史数据，以及延伸到遥远未来的彩色预测。最需要核对的是各部分的证据身份：同处一张图，不代表由同一作者发布，也不代表采用相同的方法得到。

## 我们追到了什么来源？

对应原文是 OpenAI 于 2026 年 11 月 22 日发布、Jakub Pachocki 署名的《Perplexity and Intelligence》。它提出用预训练测量辅助讨论共同安全边界。文中确有对最早 2027 年研究进展的条件式判断，不能将其改写成整张逐年能力日历。

原文：https://openai.com/index/perplexity-and-intelligence/

截图中的 Sam Altman 帖文对应以下地址。直接读取 X 未成功；我们通过公开来源定位帖子 ID，并与 Nitter 镜像中的正文核对一致。因此可以说明转发文字有出处，但不把镜像读取说成对 X 原站的直接核验。

https://x.com/sama/status/2124551594691932405

两张用户提供的文件经 SHA-256 和逐字节比较，确认内容完全相同，本次只作为一份素材处理。

## 原始图里有没有那些未来曲线？

我们没有只看网页截图，而是从官网 HTML 中提取了嵌入的 Vega-Lite 图表定义，保存原始数据和校验脚本。结果如下：

| 核对对象 | 提取结果 | 读者应怎样使用 |
| --- | --- | --- |
| points 数据集 | 14 个点，分为已发布模型与内部模型两类 | 当作发布方提供的数据，本文未复现模型测量 |
| 时间范围 | 点数据止于 2026 年 | 不据此填入未来模型的发布日期 |
| 阴影带 | 标示 0.68–0.70 区间 | 区间本身不包含逐项能力承诺 |
| 转发图中的多年预测线 | 在该官网嵌入图中未找到对应数据系列 | 来源与推导方法仍待核实 |

这些检查说明图表版本不同，并不足以证明截图中的所有内容都是伪造。历史点、发帖和后来加上的推演，应分别判断。目前不能确认彩色预测线的制作者，也不能将其归为 OpenAI 官方承诺。

![小M把发帖、历史测量和增补预测分开摆放，逐一检查出处](../../assets/images/openai-perplexity-intelligence-viral-chart-source-check-fig-01.png)

## 对数困惑度究竟量了什么？

对给定文本，模型会为下一个 token 分配概率。把实际出现的 token 的负对数概率取平均，就得到一种预测损失。若采用自然对数约定，困惑度是该平均损失的指数：

```text
H   = -(1/N) * sum(log p(actual_token | prefix))
PPL = exp(H)
```

这个定义涉及文本、切分方法和上下文，不是直接询问模型会不会解决某一道数学题。Hugging Face 的技术文档特别说明，tokenization 会影响困惑度；有限上下文的评估切分方式也会改变结果。比较模型时，不能只拿裸分数排队。

定义与计算说明：https://huggingface.co/docs/transformers/en/perplexity

下面的算例使用自然对数，只解释指标关系，不用于反算或复现 OpenAI 的内部实验。

## 同一个平均损失，可以对应不同结果吗？

可以。设有两个二选一预测位置，每一行给出模型对正确答案分配的概率。另一个选项的概率为一减去该值，因此正确答案概率大于 0.5 时，top-1 选择就是正确的。

| 假想模型 | 两个正确答案的概率 | 平均负对数损失 H | PPL | top-1 正确率 |
| --- | --- | --- | --- | --- |
| A | 0.9、0.4 | 0.510826 | 1.666667 | 50% |
| B | 0.6、0.6 | 0.510826 | 1.666667 | 100% |
| C | 0.9、0.9 | 0.105361 | 1.111111 | 100% |

A 与 B 的平均损失相同，正确率却不同；B 与 C 的正确率相同，损失又不同。我们用 Python 实际计算并保存了结果，脚本同时检查这些关系。

这不反驳损失与能力之间可能存在有用的经验关联。它说明一个平均值不会唯一确定另一个指标，更不会自动确定长任务成功率、工具权限判断、科学成果质量或达到能力的年份。

![小M对照相同刻度下的不同任务结果，说明一个分数不能唯一决定能力](../../assets/images/openai-perplexity-intelligence-viral-chart-source-check-fig-02.png)

同样，不能把纵轴的 0 当成“全知全能”的终点。按定义，零损失只对应给定计分数据上正确 token 的概率都为 1；它没有定义创造物理实体、操纵自然规律或解决所有问题的能力。

## 从损失曲线到能力日历，中间缺什么？

至少缺三层推导。

第一层是从时间到分数。需要说明计算资源、算法改进、数据组成等假设，以及预测区间如何估计。把有限历史点连成线，再将线延长，并没有自动获得这些条件。

第二层是从分数到任务。需要在独立评估中检验：某一分数范围的模型，在什么任务、预算和环境下能做成什么。若把结果写为“可自主科研”，还要进一步说明问题选择、实验执行、结果验证和失败处理分别由谁完成。

第三层是从任务演示到可靠系统。一次成功与稳定运行之间，还隔着复现、错误恢复、资源限制和监督条件。能力日历若把这三层压成一条曲线，图形会比证据显得确定得多。

因此，遇到“某年解决某类重大问题”的标注，我会先寻找对应任务集、成功标准、样本数与不确定性说明。没有这些材料，可以把它当成待讨论的情景，不能拿来安排产品承诺或研究验收节点。

## 如果想把这个指标用进评估，应记录什么？

不必先寻找一个能解释一切的总分。先把比较条件写清楚，再看数字能回答哪个问题。

| 记录项 | 作用 |
| --- | --- |
| 评估集版本、领域与排除规则 | 确认分数比较的是哪类数据 |
| tokenizer 与计分单位 | 避免 token 长短差异被误当成模型差异 |
| 上下文长度、窗口和 stride | 说明每个预测位置可看到多少历史 |
| prompt、工具与推理预算 | 将基础预测与系统配置的影响分开 |
| 下游任务与验收条件 | 核对分数变化是否转化成所需行为 |
| 失败案例和重复运行结果 | 保留平均值可能遮住的差异 |

这是本文建议的记录方式，不是声称已经建立跨实验室通用协议。对应用团队，更有用的结果可能是“这个版本在我们的固定任务上减少了哪类失败”，而不是替某个综合分数寻找一个宏大能力名称。

![小M把评估尺、任务样本和失败记录放在一起，再决定如何解释分数](../../assets/images/openai-perplexity-intelligence-viral-chart-source-check-fig-03.png)

## 这次核验能证明到哪里？

我们实际完成了原文与图表结构提取、14 个数据点的时间和系列检查、两张输入图的文件同一性校验，以及三个透明算例的计算。它们支持来源区分与指标解释，不构成对任何闭源模型得分的复现。

图中长期预测线的制作者、推导方法和概率含义没有核实。X 原站未能直接读取，镜像仅用于交叉核对帖文；本地 Mage-VL 后端因启动文件缺失未能运行，图片内容由直接查看和官网数据对照处理。对这些限制，不能用看起来像官方图的排版来补齐。

我的判断是：公开可比较的测量值得关注，但每多画一层未来解释，就多承担一层举证责任。保留测量、研究判断与增补推演各自的来源，比简单宣布整张图“真”或“假”更有帮助。

## 常见问题

### 这张图全部是假的吗？

不能这样概括。发帖文字有可追溯出处，官网也有历史测量图；但我们没有在原始嵌入图中找到截图右侧的多年预测线，不能把它们直接归给官方。

### 困惑度越低，是否就知道模型能完成什么？

更好的预测得分可以提供信息，但不会唯一确定具体任务行为。本文的简单算例表明，相同平均损失可对应不同 top-1 正确率；复杂能力仍需对应评估。

### 能把图中的未来年份当成部署规划吗？

不宜。未经核实的情景年份缺少可用作验收条件的任务定义和不确定性说明。规划应依据可以验证的当前任务表现，并为版本与环境变化保留余量。

来源：

https://openai.com/index/perplexity-and-intelligence/

https://huggingface.co/docs/transformers/en/perplexity

https://x.com/sama/status/2124551594691932405

镜像核对：https://nitter.gq/sama/status/2124551594691932405

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: The screenshot's post has a traceable source, but its long-range capability timelines are absent from the OpenAI chart data we extracted. A falling prediction loss alone cannot establish which capability will arrive in which year.

The image combines a social post, historical measurements and colored future scenarios. Sharing a canvas does not establish shared authorship or methodology.

## What did we trace?

The associated essay is OpenAI's November 22, 2026 Perplexity and Intelligence, by Jakub Pachocki. It discusses pretraining measurements and shared safety limits, including a conditional possibility of research progress as early as 2027. That is not a dated schedule of every capability in the viral image.

https://openai.com/index/perplexity-and-intelligence/

We located the Sam Altman post ID through public sources and matched its wording against a Nitter mirror. Direct X retrieval failed, so this is not a claim of direct first-party verification of the post.

https://x.com/sama/status/2124551594691932405

The two supplied image files are byte-identical, as verified by SHA-256 and comparison. We treated them as one item.

## Are the future curves in the original chart?

We extracted the embedded Vega-Lite specification from the official HTML. Its points dataset contains fourteen entries, split between released and internal models, ending in 2026. The chart also marks a 0.68–0.70 band. We found no corresponding multi-decade prediction series from the screenshot.

That establishes a version difference. It does not make every part of the screenshot fabricated. The added scenarios' creator and method remain unverified, and should not be attributed to OpenAI as commitments.

![Little M separates the post, measured data and added forecasts before checking their sources](../../assets/images/openai-perplexity-intelligence-viral-chart-source-check-fig-01.png)

## What does log-perplexity measure?

For a given token sequence, average the negative log probability assigned to the observed token. Under the natural-log convention, perplexity is the exponential of that average loss:

```text
H   = -(1/N) * sum(log p(actual_token | prefix))
PPL = exp(H)
```

The calculation depends on text, tokenization and available context. Hugging Face documents the effects of tokenization and fixed-context evaluation strategies. A bare score is therefore insufficient for a meaningful cross-model comparison.

https://huggingface.co/docs/transformers/en/perplexity

Our examples use natural logarithms to illustrate metric relationships, not to reconstruct OpenAI's private evaluation protocol.

## Can equal loss produce different outcomes?

Consider two binary prediction positions. Each number below is the probability assigned to the correct option; the alternative has the remaining probability. With no ties, top-1 is correct when the assigned probability exceeds 0.5.

| Toy model | Correct-option probabilities | Mean NLL | Perplexity | Top-1 accuracy |
| --- | --- | --- | --- | --- |
| A | 0.9, 0.4 | 0.510826 | 1.666667 | 50% |
| B | 0.6, 0.6 | 0.510826 | 1.666667 | 100% |
| C | 0.9, 0.9 | 0.105361 | 1.111111 | 100% |

We computed and saved these values with Python. A and B have equal mean loss but different accuracy; B and C have equal accuracy but different loss.

This does not refute useful empirical correlations between loss and capabilities. It shows that one average does not uniquely determine another metric, much less long-task reliability, scientific quality or arrival dates.

![Little M compares different task outcomes under the same score](../../assets/images/openai-perplexity-intelligence-viral-chart-source-check-fig-02.png)

Zero loss likewise does not define omniscience. It means assigning probability one to the observed tokens in the scored data, under that protocol. The formula contains no measure of physical control or the ability to solve every problem.

## What is missing between a loss curve and a capability calendar?

Three mappings require separate evidence.

First, time to score: compute, algorithms, data composition and uncertainty assumptions. Extending a line does not supply them.

Second, score to task: independent evaluation under specified tasks, budgets and environments. A phrase such as autonomous research still needs definitions for selecting problems, running experiments, checking results and handling failure.

Third, demonstration to dependable system: repeatability, recovery, resource constraints and supervision. A single success and a reliable deployment are different claims.

For a dated capability annotation, look for its task set, success definition, sample count and uncertainty model. Without them, treat it as a scenario for discussion rather than an acceptance milestone.

## What should an evaluation record include?

Our suggested record combines dataset version and exclusions, tokenizer and scoring unit, context window and stride, prompting and inference budget, downstream acceptance criteria, repeated runs and failure examples.

This is a practical reporting proposal, not a claim that a universal cross-lab protocol already exists. An application team can learn more from a documented reduction in failures on its own fixed tasks than from assigning a sweeping capability label to one score.

![Little M combines a measurement scale, task samples and failure records before interpreting the number](../../assets/images/openai-perplexity-intelligence-viral-chart-source-check-fig-03.png)

## What are this check's limits?

We extracted the source chart, checked its fourteen point records and series, verified the two image files were identical, and calculated the transparent toy examples. We did not reproduce closed-model scores or validate future forecasts.

The long-range overlay's authorship and probability semantics remain unknown. X was accessible only through cross-referencing a mirror. The local Mage-VL helper could not run because its startup file was missing; we used direct image inspection and source-data comparison.

Our conclusion is about evidence handling: every added interpretation needs its own support. Keeping measurements, research judgments and later scenarios separately attributed is more useful than giving the entire composite one true-or-false label.

## FAQ

### Is the whole screenshot fake?

That is too broad. The post has a traceable source and an official historical chart exists. We did not find the multi-decade scenarios in the embedded chart and cannot assign them official authorship.

### Does lower perplexity reveal exactly what a model can do?

No single average uniquely determines task behavior. Our toy example gives equal mean loss with different top-1 accuracy. Specific capabilities still need relevant evaluations.

### Should the future dates guide deployment commitments?

Unverified scenario dates lack the task definitions and uncertainty needed for acceptance criteria. Plan against measured current behavior and allow for changes in versions and environments.

Sources:

https://openai.com/index/perplexity-and-intelligence/

https://huggingface.co/docs/transformers/en/perplexity

https://x.com/sama/status/2124551594691932405

Mirror cross-check: https://nitter.gq/sama/status/2124551594691932405

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
