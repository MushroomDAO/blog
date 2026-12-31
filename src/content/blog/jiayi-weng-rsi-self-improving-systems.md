---
title: "翁家翌谈 RSI：让 AI 下棋，还是让它写一个棋手？"
titleEn: "Jiayi Weng on RSI: Play a Move or Write a Go Player?"
description: "翁家翌用围棋展示了启发式学习的思路。沿着两篇原文、反馈脚本和逐轮胜率表，拆解直接落子与编写棋手的区别，解释两个 75% 各自代表什么，以及要证明递归自我改进还缺哪一组对照。"
descriptionEn: "Jiayi Weng’s Go experiment produced two 75% win rates. Read the feedback code and game counts to see what they tell us about recursive self-improvement."
wechatTitle: "翁家翌谈 RSI：让 AI 下棋，还是写一个棋手？"
wechatDigest: "同样是 75% 胜率，一组用来改程序，一组用来验收。哪组能证明 AI 更会改进自己？"
pubDate: "2026-12-31"
updatedDate: "2026-12-31"
category: "Tech-News"
tags: ["RSI", "翁家翌", "启发式学习", "AI Agent", "递归自我改进"]
heroImage: "../../assets/images/exo-self-improving-harness-runtime-boundaries-banner.jpg"
lastPublishedAt: "2026-12-31T06:32:00Z"
---

> **一句话结论**：翁家翌让编程智能体把下围棋的经验写进一个可以独立运行的程序。这个程序对阵 Pachi 500 赢了 512 局中的 384 局。要判断智能体是否越来越会改程序，还得单独考它。

假如请你花钱买一批模型调用，你愿意把钱花在每一步落子上，还是花在写一个以后都能上场的棋手上？

翁家翌（Jiayi Weng）在 2026 年 12 月 24 日的《Beating Neural Nets with Code》里，把这两种选择摆在了同一张十九路棋盘上。第一种做法很直观。每轮把盘面交给 6.3 Astra（max），让它报一个坐标。面对固定对手 Pachi 500，作者记录了 32 局，赢了 6 局。

换一种分工，模型可以在赛前看自己程序的自对弈记录、改代码，再等下一轮成绩。等程序定版，哪怕编程智能体离场，棋手也能继续下。两种选择的区别，到了第二天最明显。昨天想出的那一步只适用于当时的棋局，昨天修好的局面判断逻辑，今天还能用。

![直接落子每步调用模型，开发棋手则把修改保存在可独立运行的程序里](../../assets/images/jiayi-weng-rsi-self-improving-systems-fig-01.jpg)

## 翁家翌提出的启发式学习，和 RSI 有什么关系？

顺着作者的文章往前找，5 月 7 日的《Learning Beyond Gradients》给这条路线起了名字，叫 Heuristic Learning，简称 HL。学习过程中，反馈可以改变程序的判断规则、代码结构和参数。读者可以直接查看版本之间改了什么。比如一段棋局评估代码新增了一个判断条件，就可以追问它解决了哪类误判，又让哪些局面变糟了。

到了 12 月，作者进一步问，假如未来的通用智能也能通过改代码、跑回归检查来更新自身，递归自我改进（Recursive Self-Improvement，RSI）的周期能否缩短？这个设想有一个关键前提。系统得能改到负责提出、筛选和验证下一次修改的那部分程序。

在围棋例子里，先把两个角色分清楚。棋手负责赢棋，改进器负责决定下一版棋手怎么写。前者的胜率可以直接记在比赛表上。后者的能力要看换个起点、给定相同预算后，它还能把棋手提高多少。

## 两个 75% 是怎么来的？

读仓库时，可以先打开 go/feedback.py，再打开 results/go.csv，按对手 Pachi 500 筛选。最容易看岔的两行，轮次都写着 300，胜率也完全一样。

| 记录 | 胜局 / 总局 | 这批棋用来做什么 |
| --- | --- | --- |
| 模型直接落子，原文汇总 | 6 / 32 | 观察模型逐步决策的表现 |
| 开发第 300 轮 | 24 / 32 | 给开发过程提供反馈 |
| 最终选定程序，留出评估 | 384 / 512 | 换一批随机种子，检查定版棋力 |

作者报告的开发过程包含 300 轮迭代和 36,000 局自对弈。每轮对每个外部对手下 16 对交换执色的棋。按实验设计，编程智能体可以读自对弈棋谱，外部对手只回传三项胜率。脚本能核对输出格式，至于运行时能否读到其他文件，还取决于操作者如何隔离环境。

![Pachi 500 三组对局的分母分别是 32、32 和 512，后两组胜率同为 75%](../../assets/images/jiayi-weng-rsi-self-improving-systems-fig-02.jpg)

还有两处值得在表格旁做个记号。第 0 轮留出成绩 1/512 属于初始棋手程序，和模型直接下棋的 6/32 分属两条记录。作者还说明，最终选中的版本在第 227 轮已经出现。把第 300 轮当成它诞生的时刻，就会漏掉中间几十轮探索的成本。

换随机种子也有边界。Pachi 500 仍是开发时遇到过的对手。同一组选定程序在另外两位对手 GNU Go 10 和 KataGo S65M 面前，分别赢了 279 局和 64 局，分母都是 512。要给“胜率 75%”写个准确的图注，对手的名字不能省。

## 怎样验证改进器也在进步？

Jenny Zhang 等人的《Hyperagents》给了一个很好的参照。系统里有执行任务的智能体，也有修改程序的元智能体，两部分都能被改写。这样一来，研究者就有机会把修改前后的元智能体分别保存下来，比较它们培养下一代的能力。

另一篇综述《What Improves, Who Drives It》第 9.3 节讨论了怎样做这种比较。可以把新旧改进器各自冻结，交给它们同一批起始程序，按可比的时间和计算成本继续开发，再由独立评估方检查剩下的提升。只规定各交十版代码，仍可能让一方在每一版背后多做几十次搜索。

![单步结果、可复用程序和改进方法需要三种不同的验证](../../assets/images/jiayi-weng-rsi-self-improving-systems-fig-03.jpg)

把棋手换成处理发票的程序，这个区别就很实用。今天有人把重复导入的一张发票删掉，账对上了。明天有人把去重规则写进导入器，同一文件再传一次也能对上。到这里，团队已经获得了一项值得保留的改进。

接下来，假设团队又改了自动修复流程，让它先找出最小失败样例，再提出补丁。怎么知道这一步值不值？把旧版和新版流程分别交给一组从未见过的导入问题，比如跨月红冲、不同供应商使用相同票号。给两边同样的时间，记录各修好几项、误删几条、花了多少钱。**这次被打分的对象，才是写补丁的方法。**

## 常见问题

### RSI 是翁家翌新发布的平台吗？

此次找到的是翁家翌的两篇技术文章和配套仓库。他将自己的路线称为启发式学习。现有材料不足以认定他首创了 RSI，或发布了名为 RSI 的独立平台。

### 从 18.75% 到 75%，能说效率提高四倍吗？

不能。两个胜率相除得到四，但直接落子和开发棋手使用的资源不同。要估算投入何时能收回，还需要开发总成本、程序每局运行成本和预计对局量。

### 想读代码，最值得先看哪里？

先看反馈脚本允许哪些信息进入下一轮，再看结果表里 development 和 held_out 两种标记。这样能判断哪些数字参与了开发，哪些数字用来验收。

## 作者原文、代码与相关论文

翁家翌 5 月原文与代码

https://trinkle23897.github.io/learning-beyond-gradients/#zh

https://github.com/Trinkle23897/learning-beyond-gradients

翁家翌 12 月原文与代码

https://trinkle23897.github.io/beating-neural-nets/#zh

https://github.com/Trinkle23897/beating-neural-nets

固定版本的反馈脚本与成绩表

https://github.com/Trinkle23897/beating-neural-nets/blob/0a8b3111993b4d71584fcee4a73641dab42c0d54/go/feedback.py

https://github.com/Trinkle23897/beating-neural-nets/blob/0a8b3111993b4d71584fcee4a73641dab42c0d54/results/go.csv

其他团队的两篇预印本《Hyperagents》和《What Improves, Who Drives It》

https://arxiv.org/abs/2603.19461

https://arxiv.org/abs/2611.37168

延伸阅读 · 本站的 RSI 综述导读

https://blog.mushroom.cv/blog/agent-rsi-survey-what-improves-who-drives-it/

Mycelium Protocol 仅静态核对公开文章、源码与结果表，未安装或运行项目，未调用模型验证。对局数据均来自作者，发票示例用于说明评估设计。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Jiayi Weng’s coding agent produced a standalone Go player that won 384 of 512 held-out games against Pachi 500. Measuring whether the agent got better at developing players takes a separate comparison.

If you had a fixed sum to spend on model calls, would you buy a decision at every turn or pay for a program that can play tomorrow’s games too?

In *Beating Neural Nets with Code*, published on December 24, 2026, Jiayi Weng describes both approaches on a 19×19 board. In the first, 6.3 Astra (max) received the position and returned a coordinate at each turn. Weng reports six wins in 32 games against Pachi 500.

In the other setup, a coding agent studied its program’s self-play games, edited the code and waited for scores. Once selected, the program could play without calling the coding model. Yesterday’s move had value in one position. Yesterday’s fix to the position evaluator could keep paying off in new games.

![Direct play spends calls on moves while policy development stores decisions in a standalone player](../../assets/images/jiayi-weng-rsi-self-improving-systems-fig-01.jpg)

## Where does heuristic learning fit into RSI?

In *Learning Beyond Gradients*, dated May 7, Weng calls his approach Heuristic Learning (HL). Feedback can change rules, program structure and parameters. A new conditional in a position evaluator gives a reviewer something concrete to investigate. Which errors did it fix? Which positions did it make worse?

In December, Weng asks whether a future general intelligence could shorten the cycle of recursive self-improvement (RSI) by editing code and running regression checks. For that argument to extend to the improvement process itself, the system needs access to the machinery that proposes, selects and verifies future edits.

The player tries to win. The improver decides how to build the next player. A match record scores the former. The latter needs a fresh starting point and a budget against which to measure further gains.

## Why are there two 75% results?

Open go/feedback.py, then filter results/go.csv for Pachi 500. Two rows share a round number and a percentage.

| Record | Wins / games | Purpose |
| --- | --- | --- |
| Direct model play, reported in the essay | 6 / 32 | Observe move-by-move decisions |
| Development round 300 | 24 / 32 | Supply feedback during development |
| Selected program, held out | 384 / 512 | Evaluate the frozen player with fresh seeds |

Weng reports 300 rounds and 36,000 self-play games. Each development round included 16 color-swapped pairs per external opponent. The agent could review its own self-play records. The external matches were designed to return just three win rates. The script confirms the output format. Enforcing isolation of other files remained the operator’s responsibility.

![Three game counts against Pachi 500, with identical percentages on different samples](../../assets/images/jiayi-weng-rsi-self-improving-systems-fig-02.jpg)

The single win in 512 games at round zero belongs to the initial program. The direct model’s six wins appear separately in the essay. Weng also says the selected version first appeared in round 227. Selection continued through round 300, so the cost of exploring alternatives matters too.

Fresh seeds still leave a familiar opponent. Against GNU Go 10 and KataGo S65M, the selected program won 279 and 64 games respectively out of 512 each. A useful caption for that 75% figure has to name the opponent.

## How would we score the improver?

In *Hyperagents*, Jenny Zhang and colleagues describe a task agent and a meta-agent that edits programs. Both can change. This gives researchers a way to save successive versions of the editor and compare their ability to produce stronger successors.

Section 9.3 of *What Improves, Who Drives It* discusses how to make the comparison meaningful. Freeze each improver, give both the same starting programs and comparable time and compute budgets, then have an independent judge measure additional gains. Asking for ten candidate patches apiece still lets one side run dozens of extra searches per patch.

![One output, a reusable player and an improvement method each require different evidence](../../assets/images/jiayi-weng-rsi-self-improving-systems-fig-03.jpg)

Consider an invoice importer. Removing one duplicate fixes today’s ledger. Adding a deduplication rule lets the team import the same file again tomorrow without double-counting. That change alone is valuable.

Now suppose the team revises its automated repair process to isolate a minimal failing example before proposing a patch. Give the old and new processes identical unseen cases, including reversals across months and suppliers who reuse invoice numbers. Allow equal time. Count repairs, erroneous deletions and expenditure. This comparison finally puts the patch-writing method on the scorecard.

## FAQ

### Did Weng launch a platform called RSI?

The public materials reviewed here document two essays and companion repositories. Weng calls his approach Heuristic Learning. They establish neither priority for the term RSI nor a separate platform by that name.

### Does 18.75% to 75% imply a fourfold efficiency gain?

No. The win rates have a ratio of four, but the budgets differ. Estimating a break-even point requires total development cost, per-game cost and expected game volume.

### Where should I start reading the code?

Trace what the feedback script returns, then compare development and held_out rows in the CSV. That separates scores available during iteration from the final evaluation.

## Essays, source code and further reading

Weng’s May essay and repository

https://trinkle23897.github.io/learning-beyond-gradients/#en

https://github.com/Trinkle23897/learning-beyond-gradients

Weng’s December essay and repository

https://trinkle23897.github.io/beating-neural-nets/#en

https://github.com/Trinkle23897/beating-neural-nets

Pinned feedback script and game records

https://github.com/Trinkle23897/beating-neural-nets/blob/0a8b3111993b4d71584fcee4a73641dab42c0d54/go/feedback.py

https://github.com/Trinkle23897/beating-neural-nets/blob/0a8b3111993b4d71584fcee4a73641dab42c0d54/results/go.csv

Related preprints by other researchers, *Hyperagents* and *What Improves, Who Drives It*

https://arxiv.org/abs/2603.19461

https://arxiv.org/abs/2611.37168

Our companion guide to the RSI survey

https://blog.mushroom.cv/blog/agent-rsi-survey-what-improves-who-drives-it/

Mycelium Protocol reviewed public writing, source files and archived results only. We did not install or run the projects or call a model. The game counts come from Weng. The invoice example illustrates an evaluation design.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
