---
title: "斯坦福 CS336 五份作业怎么读？从分词器到对齐评测"
titleEn: "Stanford CS336 in Five Assignments, from BPE to Alignment"
description: "对照斯坦福 CS336 2026 春季课程和 fishedCat 的公开实现，沿着训练日志、两张缩放曲线和 GSM8K 报告，分清测试通过、实验完成与评测得分，按学习目标选择作业。"
descriptionEn: "Read fishedCat’s Stanford CS336 Spring 2026 work through training logs, scaling curves and GSM8K results. See what the tests cover and which experiments are missing."
wechatTitle: "斯坦福 CS336 五份作业，时间紧先做哪三份？"
wechatDigest: "从分词器到模型对齐，跟着五份作业读日志、看曲线，弄清为什么格式通过率接近 96%，答对的题却不到两成。"
pubDate: "2027-01-01"
updatedDate: "2027-01-01"
category: "Research"
tags: ["Stanford", "CS336", "大模型训练", "FlashAttention", "Scaling Laws", "模型对齐"]
heroImage: "../../assets/images/minimind-64m-llm-training-from-scratch-guide-banner.jpg"
lastPublishedAt: "2027-01-01T01:44:52Z"
---

同一个模型做同一套数学题，**95.75% 的输出符合格式，只有 19.64% 的答案正确**。这两个数字出自 fishedCat 的斯坦福 CS336 第五份作业。读完评分脚本的说明，再回头看第一份作业里模型学着预测下一个词元，你会发现中间隔着好几道关。

> **一句话结论**　如果你想自己搭一遍语言模型，时间又有限，我赞同作者的顺序，先做 **1、2、5**。如果你负责清洗语料，第四份应当提前。如果你要决定下一笔算力预算怎么花，先读第三份的两张图。

[斯坦福 2026 春季课程主页](https://cs336.stanford.edu/)列出了五份官方作业。[fishedCat 的个人仓库](https://github.com/fishedCat/CS336_spring26)整理了自己的实现、测试截图和部分实验记录。以下按提交 `ef664c0` 静态核对，未安装或运行项目，未调用模型验证。文中三张图均来自该仓库。

## 作业一和二，跟着一个 batch 看训练

[Basics](https://github.com/fishedCat/CS336_spring26/tree/ef664c0ee4a1524aeaa05ea345ef812c44cc6edd/assignment1-basics) 里有一个值得先画在纸上的例子。假设一段故事编码后只剩四个词元 A、B、C、D。把 A、B、C 交给模型，三个位置各自要预测 B、C、D。第二个位置能看到 A 和 B，不能提前看到 C。画清这个错位关系，再去看因果注意力的遮罩，就知道哪一格填错会让模型偷看答案。

接着沿着这三个位置读 BPE 编码、RoPE 位置表示、RMSNorm 和 SwiGLU，最后看交叉熵如何接到 AdamW 和余弦学习率调度。作者保留了 11 组学习率扫描记录。挑两份日志，先核对每步处理的词元数。假如一组每步读的文本翻倍，两条曲线走到同一步时，模型见过的数据量已经不同。

到 [Systems](https://github.com/fishedCat/CS336_spring26/tree/ef664c0ee4a1524aeaa05ea345ef812c44cc6edd/assignment2-systems)，换一个问题：这一批数据究竟在哪里等？Triton 版 FlashAttention 把注意力计算分块，减少大矩阵在显存中的读写。DDP 让多张卡交换梯度，先算完的梯度可以趁后面几层还在反向计算时开始传输。

看 Nsight 时间线时，先找最后一次通信结束的位置。通信条带很长，但大部分藏在计算期间，缩短它未必能明显缩短整步。若卡在显存容量，再区分只拆分优化器状态的方案和连参数、梯度也拆分的 FSDP。两者节省的空间和需要交换的数据不同。

## 作业三，两张图要对着读

[Scaling](https://github.com/fishedCat/CS336_spring26/tree/ef664c0ee4a1524aeaa05ea345ef812c44cc6edd/assignment3-scaling) 从现成的 IsoFLOPs 数据出发。固定一次计算预算，在不同模型规模里选损失最低的那次训练。换一个预算，再选一次。把各组胜出的参数量画出来，就得到第一张图里的蓝点。

![作业三在各档计算预算下选出的模型参数量，拟合指数为 0.469](../../assets/images/stanford-cs336-spring-2026-five-assignments-guide-fig-01.png)

同一批胜出的训练还各有一个数据量。横轴不动，把纵轴换成训练词元数，得到第二张图。

![同一批最优训练对应的词元数量，拟合指数为 0.531](../../assets/images/stanford-cs336-spring-2026-five-assignments-guide-fig-02.png)

两条拟合线的指数分别是 0.469 和 0.531。按这组曲线推算，预算扩大十倍，参数量约增至 2.94 倍，训练词元数约增至 3.40 倍。这个例子能解释为什么预算增加后还得准备更多数据。图中橙线延伸到蓝点之外的部分属于外推。作者说明，受 API 和算力限制，这份作业只完成了基础拟合。

## 作业四，去重会改变你能用的数据量

假设抓到一百篇新闻，每篇末尾都有相同的订阅提示，其中二十篇还转载了同一篇报道，只改了标题。按行精确去重可以处理重复的页脚。要发现改过标题的转载稿，还得比较整篇内容的相似程度，这就是 [Data](https://github.com/fishedCat/CS336_spring26/tree/ef664c0ee4a1524aeaa05ea345ef812c44cc6edd/assignment4-data) 里 MinHash 派上用场的地方。

这份作业还包括正文抽取、语种识别、质量与有害内容过滤、个人信息脱敏和 fastText 质量分类器。读代码时可以给每道过滤规则配一条可能被误删的好样本。例如，双语技术文档可能被单一语种规则挡住。把误删样本和剩余词元数一起记下来，就能回到上一节，判断清洗后的语料能否支撑预算计划。

## 作业五，判分器究竟认出了什么？

作者的 [GSM8K 实验报告](https://github.com/fishedCat/CS336_spring26/blob/ef664c0ee4a1524aeaa05ea345ef812c44cc6edd/assignment5-alignment/res/prompting_baselines_report.md)用 OLMo-2-0425-1B 基座模型回答 1,319 道题，每题每种提示采样一次。只给题目和装箱格式要求时，判对 0 题。换成零样本 R1 模板，判对 1 题。加入三道完整示例后，判对 259 题。

![作者在 GSM8K 上记录的三种提示词结果，橙色为格式通过率，蓝色为答案准确率](../../assets/images/stanford-cs336-spring-2026-five-assignments-guide-fig-03.png)

最有用的是第三组里剩下的 1,060 题。**1,004 题格式合格但答案判错，56 题没过格式检查。** 如果接下来只修输出格式，即便把那 56 题全部救回来，也解释不了另外一千多道错题。

前两种提示使用的答案提取规则不同。第一种查找装箱答案，R1 模板则要求思考结束标签和答案开始标签之间恰好有一个空格。读这类报告，先看判分器接受什么，再解释分数变化。这组数字来自提示词对照，不能用来证明 GRPO 训练带来了提升。

## 常见问题

### 五份作业都完成了吗？

五个目录都有实现。作者报告相关测试通过，第三份仅完成基础拟合。[第五份作业说明](https://github.com/fishedCat/CS336_spring26/tree/ef664c0ee4a1524aeaa05ea345ef812c44cc6edd/assignment5-alignment)列出了 SFT、DPO、GRPO 和在线 GRPO 代码，也注明缺少 SFT 评测结果，安全补充实验没有做全。

### 下载仓库就能复现吗？

还需要准备环境与数据。作者未打包课程 PDF、依赖锁文件、训练数据或运行缓存。建议从课程主页拿到对应学期的说明和起始代码，独立完成后再对照个人实现。

### 没有 GPU，可以先读哪部分？

先看第三份作业的蓝点和第五份作业的分类统计。试着解释一个蓝点如何入选，再说明一道题为什么得零分。两件事都能靠原始记录和纸笔完成。

---

> © 2027 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

The same model followed the requested format on **95.75%** of its math responses and earned credit for **19.64%**. Both numbers come from the fifth assignment in [fishedCat’s CS336 collection](https://github.com/fishedCat/CS336_spring26). The gap makes a useful starting point for reading the whole course. What happens between predicting the next token and getting credit for solving a problem?

> **TL;DR** For a first pass through model building, I would follow the author’s recommendation and prioritize assignments **1, 2 and 5**. Move 4 forward if you own the corpus. Start with 3 if you have to budget the next training run.

[Stanford’s Spring 2026 syllabus](https://cs336.stanford.edu/) links to the official assignments. The personal repository contains implementations and selected evidence. This review covers public files at commit `ef664c0`. I did not install the project, run its tests or call a model. All three figures come from the repository.

## 1 and 2. Follow one batch through the system

Imagine a story encoded as four tokens, A through D. In [Basics](https://github.com/fishedCat/CS336_spring26/tree/ef664c0ee4a1524aeaa05ea345ef812c44cc6edd/assignment1-basics), the inputs A, B and C have targets B, C and D. The second position can see A and B. Letting it read C would reveal its target. Draw that boundary before reading the causal attention mask.

Follow those positions from BPE through rotary position embeddings, RMSNorm and SwiGLU to cross-entropy, AdamW and the cosine schedule. The author lists eleven learning-rate runs. When comparing two logs, check the token count per step. Doubling it means that at the same step one model has already seen twice as much text.

For [Systems](https://github.com/fishedCat/CS336_spring26/tree/ef664c0ee4a1524aeaa05ea345ef812c44cc6edd/assignment2-systems), ask where the batch waits. The Triton FlashAttention implementation tiles attention to reduce memory traffic. Distributed data parallelism lets workers exchange gradients as the backward pass progresses. In a profiler trace, look for the last communication that finishes after computation ends. A long transfer hidden under computation may contribute little to elapsed time. For memory pressure, distinguish sharding optimizer state alone from FSDP, which also shards parameters and gradients.

## 3. Read both scaling plots together

For each compute budget, [Scaling](https://github.com/fishedCat/CS336_spring26/tree/ef664c0ee4a1524aeaa05ea345ef812c44cc6edd/assignment3-scaling) selects the run with the lowest loss from supplied IsoFLOPs data. Each blue dot records a winner.

![Parameter counts of the selected runs with a fitted exponent of 0.469](../../assets/images/stanford-cs336-spring-2026-five-assignments-guide-fig-01.png)

Keep the same winners and plot their training token counts instead.

![Token counts for the same compute budgets with a fitted exponent of 0.531](../../assets/images/stanford-cs336-spring-2026-five-assignments-guide-fig-02.png)

The fitted exponents imply that ten times the compute would buy roughly 2.94 times the parameters and require 3.40 times the tokens. Beyond the dots, the orange lines are extrapolations. The author reports that API and compute access limited the assignment to this initial fit.

## 4. Count the tokens left after filtering

Imagine a hundred news articles with the same subscription footer. Twenty also carry the same story under different headlines. Exact line deduplication can catch the footer. MinHash helps find the near-duplicate articles.

[Data](https://github.com/fishedCat/CS336_spring26/tree/ef664c0ee4a1524aeaa05ea345ef812c44cc6edd/assignment4-data) also covers text extraction, language identification, quality and harmful-content filters, personal data masking and a fastText classifier. For each rule, keep an example of valuable material it might discard, such as a bilingual manual rejected by a language filter. Compare the surviving token count with the budget from assignment 3.

## 5. Read the grader before the score

The author’s [GSM8K report](https://github.com/fishedCat/CS336_spring26/blob/ef664c0ee4a1524aeaa05ea345ef812c44cc6edd/assignment5-alignment/res/prompting_baselines_report.md) covers 1,319 problems with one sample per prompt per problem from the OLMo-2-0425-1B base model. A question with a boxed-answer instruction earned credit on zero problems. A zero-shot R1 template earned credit on one. Adding three worked examples raised that count to 259.

![Format compliance in orange and answer accuracy in blue across three prompts](../../assets/images/stanford-cs336-spring-2026-five-assignments-guide-fig-03.png)

Of the 1,060 remaining responses in the third condition, 1,004 passed the format check but failed the answer check. Only 56 failed formatting. Fixing all 56 would still leave over a thousand errors.

The first grader looks for a boxed answer. The R1 grader requires exactly one space between the closing reasoning tag and the opening answer tag. The scores reflect extraction rules as well as generation. These are prompting baselines and provide no estimate of the effect of GRPO training.

## FAQ

### Did the author finish every experiment?

The author reports passing tests. Assignment 3 covers the basic fit. The [alignment notes](https://github.com/fishedCat/CS336_spring26/tree/ef664c0ee4a1524aeaa05ea345ef812c44cc6edd/assignment5-alignment) list SFT, DPO, GRPO and online GRPO implementations, with SFT evaluation results missing and safety experiments incomplete.

### Is the repository self-contained?

You will need the course setup and data. The repository excludes course PDFs, dependency locks, training data and caches. Begin with Stanford’s starter materials and compare implementations after doing your own work.

### Where can I start without a GPU?

Trace a blue dot back to a winning run, then explain why a response earned zero credit. Both exercises use existing records.

---

> © 2027 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
