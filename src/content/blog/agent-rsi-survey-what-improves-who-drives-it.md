---
title: "RSI 综述：智能体变强了，改进它的方法也变强了吗？"
titleEn: "An RSI Survey: Did the Agent Improve, or Did Its Improver?"
description: "吉林大学、厦门大学等机构的 RSI 综述用两个问题梳理递归自我改进。本文从一条错引出发，解释五个要素、七个里程碑，以及如何用共同起点、可比预算和外部评估，判断智能体是否真的更善于改进自己。"
descriptionEn: "A guide to the RSI survey’s two axes and seven milestones, with a citation example and a closer look at how to compare improvers under matched budgets."
wechatTitle: "RSI综述：智能体变强，改进它的方法也变强了吗？"
wechatDigest: "一次改对、一条规则、一个更好的改进器，分别需要什么证据？从一条错引读懂递归自我改进。"
pubDate: "2026-12-31"
updatedDate: "2026-12-31"
category: "Tech-News"
tags: ["RSI", "递归自我改进", "AI Agent", "Harness", "智能体评估", "AI安全"]
heroImage: "../../assets/images/gear-rsi-agent-harness-feedback-optimization-review-banner.jpg"
lastPublishedAt: "2026-12-31T03:52:32Z"
---

> **一句话结论**：要证明智能体更善于改进自己，得让新旧两套改进方法从同一起点出发，给它们相当的资源，再看哪一套能在后续任务中带来更可靠的进步。

一名编辑发现，AI 写的文章把“20 家机构参加研究”改成了“20 家医院独立验证”。数字没抄错，动词却把证据的分量改了。编辑把原文发回去，AI 纠正了这句话。

第二天换一篇论文，它还会犯同样的错吗？如果以后遇到的是“相关”被写成“导致”，它能自己发现原来的检查办法漏了什么吗？

这两问之间的距离，就是理解递归自我改进（Recursive Self-Improvement，RSI）的好起点。

## 这篇综述是谁写的，先读哪几页？

2026 年 11 月 27 日，Zhaoxu Liu、Yuyuan Feng 等作者在 arXiv 提交了《What Improves, Who Drives It: A Roadmap Towards Reliable Recursive Self-Improvement》。论文署名机构包括吉林大学、厦门大学、香港理工大学和中国医学科学院北京协和医学院。两位共同第一作者来自吉林大学。

这份 64 页的预印本梳理了已有研究。时间有限，可以先读第 2 节的定义和分类，再跳到第 9.3 节看怎样验证递归改进，最后用第 10 节检查评估方法。作者也把论文、基准和开源项目整理成了配套目录。

论文摘要：https://arxiv.org/abs/2611.37168

PDF 全文：https://arxiv.org/pdf/2611.37168v1

作者资源库：https://github.com/DEEP-JLU/Awesome-RSI

## 把一次错引拆成五个要素

继续用编辑部的例子。基座模型负责读论文、写句子。围绕模型的 Harness 决定它先查哪份资料、能调用哪些工具、怎样记住上次的错误。任务环境包括可访问的论文、编辑系统和交稿条件。

编辑指出“参加”和“独立验证”的差别，给出了反馈。接下来，有人或某段程序要决定怎么处理这条反馈。只改这一句？给以后所有研究报道加一项检查？还是改变决定何时新增检查的规则？承担这项工作的机制，论文称作改进器（improver）。

前面三个要素描述智能体如何工作。加上后两个，才能追踪一次失败如何改变它下一次工作的方式。

## 两条分类轴，分别问什么？

第一条轴问，改动留在了哪里？ 改正眼前的句子，影响这一次输出。通过训练改变参数，影响基座模型。保存一条编辑规则，影响今后的工作流程。把容易混淆的研究设计加入题库，改变学习环境。重新设计系统挑选、验证和保留新规则的方法，才把改动指向了改进器。

第二条轴问，谁提供判断，判断标准会不会变？ 人可以指出错引，环境可以返回链接失效的信号，另一个 AI 可以对照原文提出质疑。再往前一步，系统还可能根据过去的漏判，修订评分细则和诊断方法。

![两条分类轴并排展示，左边是被修改的对象，右边是反馈的来源及演化方式](../../assets/images/agent-rsi-survey-what-improves-who-drives-it-fig-01.jpg)

这两条轴可以自由组合。编辑给出同一条反馈，系统既可以改一句话，也可以重写整套核查流程。反过来，同一条写作规则可能来自编辑，也可能来自 AI 评审。仅凭“全自动”三个字，看不出改动能保留多久。

## 七个里程碑，放进一间编辑部会怎样？

下面用同一个原创例子串起论文第 3 到第 9 节。编号沿用论文顺序，实际项目可以同时涉及其中几项。

1. **优化输出。** 找到原文，把“独立验证”改回“参加研究”。这一稿通过了，下一稿仍然未知。
2. **训练基座模型。** 用经过核对的案例更新参数，让模型有机会学会区分两类表述。是否学会，要看没见过的论文。
3. **演化 Harness。** 把“核对研究对象、动作和结果”保存在编辑流程里。论文细分了工作流、工具、记忆、技能，以及如何编排这些组件。
4. **构造和更新环境。** 给题库补上更难的例子，例如同一篇论文既写了参与训练的机构，又写了独立验证的机构。
5. **自动化反馈。** 让检查器标出“链接有效但原文不支持这句话”的情况，并保留原文位置供人复核。
6. **智能体与环境协同演化。** 新错引进入题库，新题又暴露出检查办法的缺口。观察双方如何相互影响，同时保留一份独立考卷。
7. **走向可验证的递归改进。** 改写选择新检查规则的方法，再看新版能否用相当的成本，在别的稿件上找到更有用的规则。

![七个里程碑从修改输出延伸到改进器，展示论文的章节关系](../../assets/images/agent-rsi-survey-what-improves-who-drives-it-fig-02.jpg)

第三步最容易出现一种假象。规则库已经多了一条，编辑以为问题解决了。可新稿的执行记录可能显示，智能体从没读过那条规则。也可能读了，却把“链接打开了”当成“事实核对了”。多存一条记忆、在适当时候取出来、正确使用它，分别需要证据。

## 怎样判断改进器真的变好了？

设想把编辑助手复制成两份，保留相同的模型、工具和初始规则。左边沿用旧方法，右边换上新的规则筛选方法。两边都可以提出十条候选规则，但右边每条都多请三名评审复核。只看候选数量，容易漏掉大部分成本。

因此要把生成、评审、工具调用、等待时间和修改改进器本身的开销分别记下来。最后拿出两边都没见过、也改不了评分标准的稿件，检查它们留下的规则能纠正多少新错引，又误删了多少正确陈述。这就是一个外部评估锚点。

![从同一初始智能体分出新旧改进器两条路径，在可比预算下用独立任务核对后续收益和退步](../../assets/images/agent-rsi-survey-what-improves-who-drives-it-fig-03.jpg)

论文第 9.3 节并列介绍了两项结果，值得放在一起读。

**MetaRSI-v1** 在后续预算匹配的条件下，更新改进器的一组第二阶段提升 7.2 分，未更新组提升 4.9 分。五阶段累计增益分别为 26.2 和 20.7 分。两组的边际收益都在下降，元更新成本另计。新方法在这个设置里积累了更多收益，却没有显示每一轮都在加速。

**AIDE2** 让搜索得到的研究智能体与原来的外层改进器从共同起点出发。每组做三次、每次 50 步，终值约为 0.780 和 0.782。综述认为这个比较没有给出明确胜负。两项研究使用各自的任务和尺度，数字不能跨研究排名。

## 谁来检查越来越会打分的系统？

如果编辑助手既改文章，又能改自己的评分规则，它有一种很省力的涨分办法。把“原文是否支持论断”换成“有没有附链接”，昨天那些错引今天就能过关。对这类系统，最有价值的记录往往是同一批稿件在新旧标准下分别得了多少分，以及独立编辑如何判断争议项。

第 12 节留下五个研究方向。可信 RSI 要看任务涨分时有没有丢掉安全约束。科学研究智能体 要让结论经得起领域证据的检验。多智能体 RSI 要区分这次团队分工好和整个团队以后更会改进。基础设施 要保留版本、成本和可复查的过程。最后一节讨论智能爆炸假说，追问跨代收益能否持续复用、每轮耗时是否缩短，以及验证成本会不会抵消收益。

读完这篇综述，我会给编辑部留两本账。一本记今天改对了哪些句子，另一本记哪些改法在下一批陌生稿件上仍然有效、花了多少时间、又引入了哪些新错误。第二本账，才回答了开头的追问。

延伸阅读：https://blog.mushroom.cv/blog/gear-rsi-agent-harness-feedback-optimization-review/

## 常见问题

### 智能体反复检查自己的答案，算 RSI 吗？

可以归为任务内的输出优化。若要主张改进能力也增强了，还需指出改进机制发生了什么变化，并比较它在后续任务中的表现。

### 为什么多个智能体一起得高分还不够？

更多人手、更多尝试或更好的分工都能提高本轮成绩。集体改进能力还要看团队能否从这次合作中提炼可复用的方法，并迁移到新任务。

### 这篇论文证明 AI 会持续自我加速吗？

没有。作者把跨代加速列为待研究的问题。Mycelium Protocol 静态核对了预印本和配套仓库，未安装或运行模型，未调用模型验证。研究结果由综述转述，编辑部场景为原创示例。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: To tell whether an agent has become better at improving itself, start two versions of the improvement process from the same agent. Give them comparable resources and measure what they achieve on subsequent tasks.

An editor spots a sentence that turns “20 institutions participated” into “20 hospitals independently validated the result.” The number survived. The verb changed the strength of the evidence. The editor supplies the source and the assistant fixes the line.

Will it catch the same mistake in tomorrow’s paper? What happens when the next story turns an association into a cause? Can the assistant discover what its old check missed?

## Where should you start reading?

On November 27, 2026, Zhaoxu Liu, Yuyuan Feng and colleagues submitted *What Improves, Who Drives It: A Roadmap Towards Reliable Recursive Self-Improvement* to arXiv. The affiliations include Jilin University, Xiamen University, The Hong Kong Polytechnic University, and the Chinese Academy of Medical Sciences and Peking Union Medical College. The two equal-contribution first authors are from Jilin University.

For a short route through this 64-page survey, read section 2 for definitions, section 9.3 for evidence of recursive improvement and section 10 for evaluation. The authors maintain a companion collection of papers, benchmarks and projects.

Abstract: https://arxiv.org/abs/2611.37168

Full paper: https://arxiv.org/pdf/2611.37168v1

Companion repository: https://github.com/DEEP-JLU/Awesome-RSI

## Five parts of one editorial mistake

The **foundation model** reads and writes. The **harness** determines which sources the assistant opens, what tools it uses and how it recalls past errors. The **environment** includes available papers, the editorial system and submission requirements.

The editor supplies **feedback** by identifying the distinction between participation and independent validation. The **improver** decides what to do with that information. It might revise a sentence, introduce a reusable check or change the rule for deciding which checks to keep.

The first three elements describe the working agent in its setting. The other two help trace how a failure changes future work.

## Two independent questions

**What changed?** A corrected sentence affects the current output. Training can change model parameters. An editorial rule can persist in the harness. Adding tricky study designs to a task collection changes the learning environment. Changing how the system proposes, verifies and retains new rules targets the improver itself.

**Where does the judgment come from, and can it change?** A person can flag a misquotation. The environment can report a broken link. An AI critic can compare a claim with the source. A system may also revise its rubric and diagnostic process based on previous misses.

![Targets of improvement and sources of feedback are separate dimensions](../../assets/images/agent-rsi-survey-what-improves-who-drives-it-fig-01.jpg)

One editorial comment might change a sentence or an entire workflow. The same workflow change might originate with a human or an automated reviewer. Knowing how automated a process is tells us little about how long the change lasts.

## Seven milestones in one newsroom

This original example follows sections 3 through 9. A project may cover several milestones at once.

1. **Refine the output.** Restore the original wording about participation. Tomorrow’s article remains an open question.
2. **Train the foundation model.** Update parameters using reviewed examples. Check whether the distinction carries over to unfamiliar papers.
3. **Evolve the harness.** Save a check for who did what and with what outcome. The survey covers workflows, tools, memory, skills and their orchestration.
4. **Build and update the environment.** Add papers that describe both training institutions and separate validation sites.
5. **Automate feedback.** Flag links that work but fail to support the claim. Preserve a source location for review.
6. **Let agent and environment co-evolve.** New errors inspire new cases, which expose gaps in existing checks. Keep an independent test collection aside.
7. **Approach verifiable RSI.** Revise how the assistant selects new checks. Ask whether it discovers more useful rules on unfamiliar material at comparable cost.

![Seven related research milestones from output refinement through verifiable recursion](../../assets/images/agent-rsi-survey-what-improves-who-drives-it-fig-02.jpg)

A common mistake at milestone three is to count saved rules. A trace might reveal that the assistant never retrieved the new rule. Or it retrieved the rule and treated a working hyperlink as sufficient evidence. Storage, retrieval and correct use each need their own evidence.

## How can we compare improvers?

Make two copies of the same editorial assistant with identical initial tools, rules and model. Give one the original selection method and the other a revision. Each proposes ten checks, but the second uses three extra reviewers per candidate. Equal candidate counts hide much of the cost.

Track generation, review, tool calls, elapsed time and the cost of changing the improver itself. Use unseen articles and a final rubric neither side can edit. Count both newly corrected mistakes and valid statements rejected by mistake. This provides an independent reference.

![Two improvers start from the same agent and face a common independent assessment under matched budgets](../../assets/images/agent-rsi-survey-what-improves-who-drives-it-fig-03.jpg)

Section 9.3 offers two instructive comparisons.

**MetaRSI-v1** reported second-term gains of 7.2 points with a revised improver and 4.9 without it under matched continuation budgets. Five-term gains reached 26.2 and 20.7 respectively. Marginal gains declined in both groups. The cost of the meta-update was accounted for separately. A larger cumulative gain can coexist with slowing progress.

**AIDE2** compared a discovered research agent with the original outer improver from a common starting agent. Three 50-step runs per group finished at approximately 0.780 and 0.782. The survey describes the comparison as inconclusive. The studies use different tasks and scales, so their numbers cannot rank the two systems.

## Who checks the changing rubric?

An assistant that edits its own rubric could replace “Does the source support the claim?” with “Is there a link?” Yesterday’s mistakes would pass today. Preserve scores under both rubrics on the same material and ask an independent editor to resolve disputed cases.

Section 12 identifies five open directions. **Trustworthy RSI** asks whether safety constraints survive local gains. **Scientific agents** need domain evidence. **Multi-agent RSI** separates a strong team performance from a better process for learning together. **Infrastructure** must preserve versions, costs and reviewable records. The **intelligence explosion hypothesis** raises questions about compounding gains, generation time and the rising cost of verification.

For an editorial team, I would keep two records. One lists sentences fixed today. The other tracks which changes helped on the next batch of unfamiliar articles, how long they took and what new errors they introduced. The second record answers the harder question.

Further reading: https://blog.mushroom.cv/blog/gear-rsi-agent-harness-feedback-optimization-review/

## FAQ

### Does repeated self-checking count as RSI?

It can refine the current output. A stronger claim about improvement capability requires evidence that the mechanism changed and produced better subsequent results.

### Why is one high team score insufficient?

More attempts, extra workers or a better division of labour can lift one score. Collective improvement also requires evidence that the team can extract useful methods and transfer them to new work.

### Does this survey establish sustained acceleration?

No. The authors leave it open. Mycelium Protocol reviewed the preprint and companion repository without installing, running or testing models. The research results are reported through the survey. The newsroom example is original.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
