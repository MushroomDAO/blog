---
title: "Hilary Mason 的大模型预训练手册，为什么先读第 20 章？"
titleEn: "Hilary Mason’s LLM Pre-Training Handbook: Start at Chapter 20"
description: "从两个分词器排名反转的案例，读懂 Hilary Mason 预训练手册里的数据、架构、缩放、训练恢复与发布验收。附英文原仓库、实验记录、三档硬件的证据范围和 15 个 Agent 技能索引。"
descriptionEn: "A tokenizer ranking flips under two budgets. Use that case to navigate Hilary Mason’s handbook, its hardware assumptions, recorded CPU labs and 15 agent skills."
wechatTitle: "大模型预训练手册，为什么先读第 20 章？"
wechatDigest: "同一份语料，读一遍和固定训练步数，胜出的分词器竟然不同。附英文原仓库、三档硬件说明与完整技能清单。"
pubDate: "2027-01-01"
updatedDate: "2027-01-01"
category: "Research"
tags: ["Hilary Mason", "大模型预训练", "分词器", "缩放定律", "分布式训练", "Agent Skills"]
heroImage: "../../assets/images/801-30b-pretraining-rsi-report-release-boundaries-banner.jpg"
lastPublishedAt: "2027-01-01T02:14:04Z"
---

同一批英文短文和 Python 代码，换一张稍大的词表，训练序列就短了约 11%。如果只够读一遍语料，你会选它吗？

[Hilary Mason 发布的英文手册](https://github.com/hmason/pretraining-handbook)给出的案例里，选它就输了。可把预算改成固定更新 30 次，它又赢了。两次用的是同一批留出文档。

> **一句话结论**　先读[第 20 章](https://github.com/hmason/pretraining-handbook/blob/d6e31b88db1adaafec2bce5c6188493092a8736f/20-experiments.md)，写下你要做的决定、能花的预算，以及什么结果会让你改主意。再带着这个问题去读数据、架构和训练章节。

这本书全名是 *Training an LLM from scratch: a pre-training handbook*。Mason 在前言说明，她让 Opus 5.5 生成初稿，再由 Astra 6.3 审阅和补充。她本人强调，每次实验都应该让研究者学到新东西。下面依据仓库版本 `d6e31b8` 的文档与既有记录整理，未安装或运行项目，未调用模型验证。

## 先猜一次，再看分词器的两份成绩单

[分词案例](https://github.com/hmason/pretraining-handbook/blob/d6e31b88db1adaafec2bce5c6188493092a8736f/agent/tokenizer-case.md)只有 11,694 字节的材料。320 项词表把训练文本切成 4,671 个位置，384 项词表只用 4,174 个位置，均计入边界。序列变短，很容易让人以为大词表占了便宜。

先看评分单位。同一句话经两种分词器处理，词元数会不同。直接比较每个词元的平均损失，相当于拿两把刻度不同的尺子量长度。作者用同样的 40 篇留出文档，比较模型描述每个原始字节平均需要多少比特，也就是 bits per byte，越低越好。

**第一份预算让两边都读完一遍。** 每次更新容纳 128 个位置，末尾不足一批也算一次。小词表更新 37 次，大词表更新 33 次。两个随机种子的平均分分别是 1.387 和 1.510。小词表多得到了四次调整参数的机会，输出层大小也不同，单凭这组结果还分不清各自贡献。

**第二份预算只给双方各 30 次更新。** 固定计算形状和输出层行数后，320 项词表读到 9,668 字节，384 项词表读到 10,767 字节。得分变成 1.689 和 1.599。现在，切得更短让大词表在同样多的位置里多读了 1,099 字节。

![两种预算下分词器排名反转，以及屏蔽多余输出行后的差距](../../assets/images/hilary-mason-llm-pretraining-handbook-guide-fig-01.jpg)

还有一个细节值得追。为了让输出层一样大，两边都留了 384 行，小词表却永远用不到其中 64 行。计算概率时，这些行仍可能分走一部分概率。它们能解释全部差距吗？

[后续研究记录](https://github.com/hmason/pretraining-handbook/blob/d6e31b88db1adaafec2bce5c6188493092a8736f/agent/research/masking.md)给出了更干净的对照。换成四组配对随机种子，在训练和评分时都屏蔽多余的行，平均差距从 0.0880 缩至 0.0559 bits/byte。大词表仍然领先。最初的案例是教学回放，后续研究则先记下预测，再公开结果。读这两份记录，可以看出一个解释如何被检验，又留下哪些疑问。

如果你的限制是今晚只能用一小时机器，前面两张成绩单都无法直接替你选词表。每次更新可能耗时不同，读数据、保存进度和评测也要花时间。你关心的是同一小时内，各自读了多少有效文本，最后在相同留出集上表现如何。

## 三档硬件，先分清哪些数字量过

手册以 RTX 3090 为单卡参考机。[第 12 章](https://github.com/hmason/pretraining-handbook/blob/d6e31b88db1adaafec2bce5c6188493092a8736f/12-mac-studio.md)把 512 GB 的 Mac Studio M5 Ultra 列为规划假设，明确说明没有这套配置的本地测量。[第 13 章](https://github.com/hmason/pretraining-handbook/blob/d6e31b88db1adaafec2bce5c6188493092a8736f/13-gpu-cluster.md)的 NVIDIA 集群价格和吞吐也只是预算示例。上面的分词数据则来自仓库的 [CPU 实验记录](https://github.com/hmason/pretraining-handbook/blob/d6e31b88db1adaafec2bce5c6188493092a8736f/results/cpu.md)。

![单卡看持续吞吐，统一内存机器区分容量与速度，租用集群还要计入通信与恢复](../../assets/images/hilary-mason-llm-pretraining-handbook-guide-fig-02.jpg)

单卡先看长时间能保持的处理速度。统一内存机器多问一句，模型和优化器状态都装得下，是否来得及在截止时间前读完计划中的数据？租用集群还要把最慢的进程、通信等待和中断后重复计算的时间算进账单。

这也解释了第 6 章缩放定律的用途。先用代表性任务的持续速度把时间换成计算预算，再用一组规模逐步增大的可比记录估算模型大小和数据量。把设备的理论峰值直接填进去，后面每一步都会继承这个过于乐观的假设。

## 从数据到发布，按手头的问题挑章节

**语料够不够用？读第 3、4、21、22 章。** 清洗前有多少 GB，回答不了这个问题。网页转载去重、低质文本过滤和隐私处理都会改变剩余材料。再按网页、代码、数学和多语言等来源分别统计分词后的占比。配比表最好写清按文档数、字节数还是词元数计算。

**为什么换了架构，速度和质量一起变了？读第 5 至 8、23、24 章。** 早期硬件章节沿用 GPT-2 案例，配套训练器支持 RoPE 和 GQA。比较两份日志前，先核对位置编码、注意力配置、学习率和有效批量。一次改了四处，单看最后一行损失很难解释原因。

**训练中断后，究竟从哪里继续？读第 9、10、17、25 章。** 想象模型恢复到了第 8,000 步，数据读取却回到第一篇文档。日志里的步数还在增加，部分语料已经读了两遍。检查点需要能说明模型、优化器、随机状态和数据读取位置如何对应。留出集损失和固定任务表现则能帮助发现恢复前后的异常。

**模型交付后，用户拿到的是哪一个版本？读第 11、18、26、27 章。** 基座模型经过监督微调、偏好训练或可验证奖励训练后，评价目标也会变化。到[发布验收](https://github.com/hmason/pretraining-handbook/blob/d6e31b88db1adaafec2bce5c6188493092a8736f/27-release.md)，先对照同一句输入的词元编号，再看输出分数、缓存生成和服务行为。第一步就不同，应该先查分词器及其配置。

## 15 个 Agent 技能，按任务找入口

[技能目录](https://github.com/hmason/pretraining-handbook/tree/d6e31b88db1adaafec2bce5c6188493092a8736f/agent/skills)中可以核对到 15 份 SKILL.md。下面按阅读需要分组，省略目录共有的 `llm-` 前缀。

![研究与输入、架构与训练、评估与交付三组共十五个技能](../../assets/images/hilary-mason-llm-pretraining-handbook-guide-fig-03.jpg)

- 研究与输入用 `research`、`plan`、`data-audit`、`data-clean`、`tokenizer`。
- 设计与训练用 `architecture`、`scaling`、`train`、`monitor`、`debug`。
- 比较与交付用 `evaluate`、`ablation`、`posttrain`、`export`、`release`。

只读书也能用这份目录。回到开头的问题，用 plan 写下预算，用 tokenizer 解释为什么位置数会变，用 ablation 检查多余的输出行。最后用 evaluate 写一条有适用范围的结论：在这份小型 CPU 案例中，读一遍选 320，固定 30 次更新选 384。

## 常见问题

### 一共有 27 章吗？

文件编号从 01 到 27，其中 19 是参考附录。目录另有序言和一篇通俗导读。找实验材料可以直接打开[实验指南](https://github.com/hmason/pretraining-handbook/blob/d6e31b88db1adaafec2bce5c6188493092a8736f/LABS.md)。

### 没有显卡，从哪里开始？

先读第 20 章，再打开分词案例。每次展开答案前，先写下你认为哪边会赢，以及哪个变量可能推翻这个判断。仓库提供了已有记录，可以全程只读。

### 能把这套材料直接打包进商业课程吗？

本次核对的仓库根目录未见明确的 LICENSE 文件。公开可读本身不能说明转载、改编和再分发的授权范围。本文提供原文入口和独立导读。

---

> © 2027 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

A larger vocabulary shortens the training sequence for a collection of prose and Python by about 11%. Would you choose it if you could afford one pass through the text?

In [Hilary Mason’s handbook](https://github.com/hmason/pretraining-handbook), that choice loses. Give both candidates exactly 30 updates and it wins. The held-out documents stay the same.

> **TL;DR** Start with [Chapter 20](https://github.com/hmason/pretraining-handbook/blob/d6e31b88db1adaafec2bce5c6188493092a8736f/20-experiments.md). Write down the decision, the budget and the evidence that would change your mind. Use those questions to choose the next chapter.

In the introduction to *Training an LLM from scratch: a pre-training handbook*, Mason credits Opus 5.5 with generating the text and Astra 6.3 with reviewing and expanding it. Her guiding idea is that each experiment should teach the human something. I reviewed the documents and recorded results at `d6e31b8` without installing the project, running experiments or calling a model.

## Two budgets, two winners

The [tokenizer case](https://github.com/hmason/pretraining-handbook/blob/d6e31b88db1adaafec2bce5c6188493092a8736f/agent/tokenizer-case.md) starts with 11,694 bytes of short prose and Python. A 320-entry vocabulary takes 4,671 training positions including boundaries. A 384-entry vocabulary needs 4,174.

The tokenizers split the same text differently, so an average loss per token would use a different unit for each candidate. The exercise scores the same 40 held-out documents in bits per byte. A lower score means the model needs fewer bits to describe the original text.

**One pass through the corpus.** Each update holds 128 positions. Counting a partial final batch, the smaller vocabulary gets 37 updates and the larger one gets 33. Average scores across two seeds are 1.387 and 1.510 respectively. The smaller vocabulary gets four more opportunities to adjust its weights. Output head sizes also differ, so the comparison cannot isolate either effect.

**Thirty updates each.** Holding matrix shapes and output rows constant lets the smaller vocabulary cover 9,668 bytes and the larger one 10,767. The scores flip to 1.689 and 1.599. Shorter sequences now buy the larger vocabulary 1,099 extra bytes of exposure.

![The ranking reverses when the constraint changes from one pass to thirty updates](../../assets/images/hilary-mason-llm-pretraining-handbook-guide-fig-01.jpg)

There is a catch. Both models now have 384 output rows. The smaller tokenizer can never emit 64 of them, yet those rows can still take probability mass. Could that account for the whole gap?

The [follow-up](https://github.com/hmason/pretraining-handbook/blob/d6e31b88db1adaafec2bce5c6188493092a8736f/agent/research/masking.md) masked those rows during training and scoring. Across four paired seeds the mean gap fell from 0.0880 to 0.0559 bits per byte. The larger vocabulary retained its lead. The initial teaching example reconstructs predictions after the fact. The follow-up records a prediction before presenting the results.

A one-hour deadline poses a third question. Updates can take different amounts of time. Loading, evaluation and checkpointing also consume the hour. Compare how much usable text each candidate sees and how well it scores at the same elapsed time.

## Which hardware figures were measured?

The RTX 3090 is the reference machine. [Chapter 12](https://github.com/hmason/pretraining-handbook/blob/d6e31b88db1adaafec2bce5c6188493092a8736f/12-mac-studio.md) explicitly treats a 512 GB M5 Ultra Mac Studio as a planning scenario without local measurements. [Chapter 13](https://github.com/hmason/pretraining-handbook/blob/d6e31b88db1adaafec2bce5c6188493092a8736f/13-gpu-cluster.md) uses illustrative prices and throughput for rented NVIDIA clusters. The tokenizer case comes from [recorded CPU trials](https://github.com/hmason/pretraining-handbook/blob/d6e31b88db1adaafec2bce5c6188493092a8736f/results/cpu.md).

![Single-card throughput, unified memory capacity and cluster recovery costs](../../assets/images/hilary-mason-llm-pretraining-handbook-guide-fig-02.jpg)

For a single card, look at sustained throughput. For unified memory, ask whether a model that fits can finish before the deadline. For a cluster, include slow workers, communication and repeated work after interruption. Chapter 6 uses a compute budget to reason about model size and data volume. A peak hardware figure can make every downstream estimate optimistic.

## Choose chapters by the decision you face

**How much text survives? Chapters 3, 4, 21 and 22.** Deduplication, quality filters and privacy processing change the corpus. Break down web pages, code, math and languages after tokenization. Label each mixture by documents, bytes or tokens.

**Why did quality and speed move together? Chapters 5–8, 23 and 24.** The historical hardware example uses GPT-2. The companion trainer supports RoPE and GQA. Check position encoding, attention, learning rate and effective batch size before attributing a change to one architectural choice.

**Where does a restart resume? Chapters 9, 10, 17 and 25.** A model could resume at step 8,000 while the input reader starts at document one. Check how weights, optimizer state, randomness and the data cursor line up. Compare held-out loss and fixed tasks across the interruption.

**What reaches the user? Chapters 11, 18, 26 and 27.** Supervised fine-tuning, preferences and verifiable rewards change what counts as success. At [release](https://github.com/hmason/pretraining-handbook/blob/d6e31b88db1adaafec2bce5c6188493092a8736f/27-release.md), compare token IDs for identical input before inspecting logits, cached generation and serving behavior. An early mismatch points back to tokenization.

## A map of the 15 agent skills

The [skills directory](https://github.com/hmason/pretraining-handbook/tree/d6e31b88db1adaafec2bce5c6188493092a8736f/agent/skills) contains 15 SKILL.md files. These editorial groups omit the shared `llm-` prefix.

![All fifteen skills grouped by research, training and delivery](../../assets/images/hilary-mason-llm-pretraining-handbook-guide-fig-03.jpg)

- Research and inputs cover `research`, `plan`, `data-audit`, `data-clean` and `tokenizer`.
- Design and training cover `architecture`, `scaling`, `train`, `monitor` and `debug`.
- Decisions and delivery cover `evaluate`, `ablation`, `posttrain`, `export` and `release`.

Use the names as reading prompts. Plan identifies the constraint. Tokenizer explains the position count. Ablation tests the unused rows. Evaluation limits the conclusion to this CPU fixture and its two budgets.

## FAQ

### Are there 27 chapters?

The numbering reaches 27. Number 19 is a reference appendix. A preface and a plain-language introduction appear separately. The [lab guide](https://github.com/hmason/pretraining-handbook/blob/d6e31b88db1adaafec2bce5c6188493092a8736f/LABS.md) collects the executable material.

### Can I start without a GPU?

Read Chapter 20 and predict each outcome before expanding the tokenizer case. The published records are sufficient for that exercise.

### Does the repository specify reuse terms?

I found no explicit root LICENSE file at the reviewed revision. Public access alone does not establish redistribution terms. This guide links to the original material.

---

> © 2027 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
