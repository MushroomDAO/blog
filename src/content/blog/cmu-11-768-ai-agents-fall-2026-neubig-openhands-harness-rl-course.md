---
title: "CMU 11-768《AI Agents》：六张图读懂开发、训练与上线"
titleEn: "CMU 11-768 AI Agents: Six Maps from Harness to Production"
description: "读卡内基梅隆大学 2026 秋季 AI Agents 课程，用一个重复退款案例串起 Harness、技能、编码智能体、SFT、分布式强化学习与生产安全。六张双语速查图附官方讲义、三次作业和三条选读路线。"
descriptionEn: "Six bilingual maps for CMU’s Fall 2026 AI Agents course, with a refund example, lecture links and study paths for developers, researchers and leads."
wechatTitle: "CMU 智能体课：六张图读懂开发、训练与上线"
wechatDigest: "一笔退款为何执行了两次？沿着同一条任务轨迹，读懂智能体的开发、训练和生产验收。"
pubDate: "2026-09-16"
updatedDate: "2027-01-01"
category: "Research"
tags: ["CMU", "AI Agents", "Harness", "OpenHands", "强化学习", "智能体评测", "生产安全"]
heroImage: "../../assets/images/cmu-11-768-ai-agents-fall-2026-neubig-openhands-harness-rl-course-banner.jpg"
lastPublishedAt: "2027-01-01T01:35:40Z"
---

> **一句话结论**：读完 CMU 11-768《AI Agents》，最值得带走的习惯是给每一步动作留证据。开发时用它定位错误，训练时用它区分谁做了什么，上线时用它判断哪些决定可以交给智能体。

客服智能体替一位顾客退款。支付服务已经收到了请求，但返回结果时网络超时。智能体看到错误，重试一次，然后很有礼貌地说：“退款已完成。”

如果你只读最后一句，任务似乎成功了。翻开支付流水，却发现同一笔订单退了两次。问题出在哪儿？模型没读懂超时，工具没提供查询入口，还是验收程序只检查了“至少有一笔退款”？

这是本文设计的贯穿案例。卡内基梅隆大学语言技术研究所 2026 年秋季研究生课 11-768 由 Daniel Fried 和 Graham Neubig 主讲。三次作业分别搭建编码智能体的运行框架、设计评测、实现训练流程。沿着这个顺序读，你会发现，同一份执行记录在三个阶段能回答完全不同的问题。

下文六张图是根据公开讲义重新整理的速查图。讲次以官网为准，深度研究在第 10 讲，进阶强化学习和训练系统在第 11、12 讲。文末按岗位列出三条选读路线。

课程表、讲义与录像入口

https://www.cmu-agents.com/

## 图一｜先让智能体的一次决定可以回放

![第 1 至 5 讲，观察、行动和检查组成可回放的智能体循环](../../assets/images/cmu-11-768-ai-agents-fall-2026-neubig-openhands-harness-rl-course-fig-01.jpg)

第 1 至 5 讲可以围绕一个问题读：**模型每次被叫回来时，究竟看到了什么？**

在退款例子里，模型给出一个工具请求，外层程序执行，环境返回超时，程序再把结果放进下一轮上下文。这层负责连接模型、工具、状态与停止条件的程序，通常叫 Harness。把“超时”改写成“退款失败”，下一轮就从一条错误事实出发了。

工具接入可以用 MCP 统一描述和调用方式。业务上还需区分查询与写入。查询订单、查询支付状态可以并行；发起退款要等前置条件满足。进入 Plan Mode 时，先写清依赖和需要人批准的动作。对这笔订单，最重要的一条依赖是先弄清上一次写入的结果。

长任务还有两个经常混在一起的问题。KV 缓存能复用相同前缀的计算，压缩上下文则决定后续还能读到哪些信息。前者省下了计算，后者可能丢掉订单号、请求标识和“结果未知”这三个决定下一步的事实。

第 4 讲把同样的取舍带到了技能文件。先加载技能名和简短描述，需要时再读 SKILL.md 正文。按讲义引用的 SkillsBench，人工整理的技能让平均通过率从 33.9% 升至 50.5%，增加 16.6 个百分点，但 87 项任务中有 13 项退步。团队给退款流程加技能后，值得单独检查它有没有把“失败就重试”机械地套用到状态未知的写操作上。

## 图二｜代码、电脑操作和深度研究，分别拿什么交差？

![第 6、7、10 讲对应代码修改、界面操作和研究报告的三种验收证据](../../assets/images/cmu-11-768-ai-agents-fall-2026-neubig-openhands-harness-rl-course-fig-02.jpg)

| 场景 | 可观察的动作 | 更有说服力的证据 |
| --- | --- | --- |
| 第 6 讲，编码智能体 | 找到重试逻辑并提交补丁 | 首次请求成功但回执丢失时，测试仍只产生一笔退款 |
| 第 7 讲，电脑操作 | 在后台点了确认 | 刷新后，订单流水和退款金额符合预期 |
| 第 10 讲，深度研究 | 找到退款政策 | 引用适用地区、日期和版本都对应这笔订单的条款 |

编码智能体常走定位、编辑、验证三个步骤。其中连“怎样把改动交给编辑器”都能影响结果。Aider 在 89 个 Python 重构任务上，用 GPT-4 Turbo 的特定版本比较两套编辑格式，搜索替换块得分 20%，简化统一差异格式得分 61%。这组题专门考察重构时省略代码的问题，不能把 41 个百分点直接套到日常开发上。

它给调试带来的启发很具体。拿到一次失败记录，先看模型有没有找到正确位置，再看补丁是否成功应用，最后看测试是否覆盖了原来的错误。三处都写成“任务失败”，下一版就不知道该改哪里。

继续阅读电脑操作与研究材料时，可以拿 OSWorld、CUA-Gym 和 DR Tulu、AgentIR 做对照。前一组适合追问界面状态如何判定，后一组适合追问检索结果怎样支撑结论。

## 图三｜训练前，先给轨迹里的每句话标上来源

![第 8、9 讲，区分模型动作、环境观察与任务奖励](../../assets/images/cmu-11-768-ai-agents-fall-2026-neubig-openhands-harness-rl-course-fig-03.jpg)

把退款记录摊开，至少要标出四行。下面采用只监督助手输出的 SFT 配置。

| 记录 | 来源 | 是否计入助手预测损失 |
| --- | --- | --- |
| 请退回这笔订单 | 用户 | 否 |
| 发起退款请求 | 助手 | 是，前提是动作符合示范要求 |
| 请求超时，最终状态未知 | 环境 | 否，保留作上下文 |
| 根据原请求标识查询结果 | 助手 | 是 |

损失掩码（loss mask）做的就是标出哪些 token 的预测要计分。环境返回的超时信息仍在场，助手需要利用它选择下一步。若把环境的回执也当作助手应该写出的内容，就混淆了动作和证据。

第 8 讲第 47 页特别值得读。讲义引用 OpenThoughts-Agent 表 11 等材料，在所讨论的设置中，直接对基座模型做 RL 收益很小。后续表现最好的组合，反而从一个尚未达到自身最佳分数的 SFT 检查点开始。讲义也提到直接做 RL 的其他研究。这组结果支持一个更窄、也更实用的判断：选冷启动检查点时，要看它接上 RL 之后的表现。

## 图四｜分布式强化学习中，同一条轨迹能否原样抵达训练端？

![第 11、12 讲，采样、传输与更新要核对词元、掩码和策略版本](../../assets/images/cmu-11-768-ai-agents-fall-2026-neubig-openhands-harness-rl-course-fig-04.jpg)

读第 9、11 讲时，建议把 PPO、GRPO、DAPO、CISPO 放在同一张纸上，逐项问三个问题。某个动作比什么参考值好？新旧策略的差异如何进入更新？差异太大时，哪些更新会被限制？

以同一笔订单的多个处理过程为例，组内比较可以区分直接重试、先查询、转人工等不同做法。但如果奖励只检查“用户最终收到了退款”，多退一次也可能拿到高分。要先给验收程序加上金额、次数与授权约束，再讨论怎样用奖励训练。

到了第 12 讲，问题转向数据传输。采样端把 token 解码为字符串，训练端重新套聊天模板、再分词，哪怕只改变空格，也可能让动作位置与原来的概率记录错开。TITO（Token-In, Token-Out）让两端直接传递词元编号，减少中途转换造成的差异。工程上还要把动作掩码、奖励和采样时的策略版本一起对应起来。

当环境返回速度不一致，某些轨迹刚采完，另一些已经等了好几轮更新。只看机器每秒生成多少 token，很容易漏掉一个问题：训练端收到的经验距离当前策略有多远？

## 图五｜上线前，分开判断权限、可靠性和信任

![安全与监控路线，先限制可执行动作，再核查失败轨迹，最后确定授权范围](../../assets/images/cmu-11-768-ai-agents-fall-2026-neubig-openhands-harness-rl-course-fig-05.jpg)

第 13 讲开头列了五个案例，涉及误删邮件、生产数据丢失、私密信息外泄风险、软件供应链和支付数据盗窃。其中包含研究人员演示并已修复的问题。把五例都写成已发生的大规模泄露，会误读课件。

回到退款，沙箱负责隔离运行环境，凭证代理负责限制可以调用的业务操作。即使智能体能读订单，也未必有权退款。我的设计会把查询开放给助手，把金额上限、审批和同一请求只执行一次的规则放在服务端。发生超时时，工作流先进入“待核对”，直到找到原请求的状态。

第 15 讲讨论单智能体和显式工作流如何分工。解释顾客提出的特殊情况可以留给模型，涉及金额的状态转换则适合写成明确规则。排查时，可用 Docent 对照一条成功轨迹和一条失败轨迹，找出第一次分歧；再借鉴 Hodoscope 的方法，把大量动作摘要按相似性分组，检查同一类错误是否集中出现。

11 月 19 日，Karthik Narasimhan 的信任专题给出了一架有意留空的验证阶梯。

1. 人工标签，逐项付出标注成本。
2. 环境奖励，先把能自动反馈的环境搭起来。
3. 开发者测试，复用已有检查，也继承测试盲区。
4. 模拟用户加最终状态检查，既看对话，也查数据库。
5. **问号。** 长任务缺乏现成的正确性检查，谁来验证、要花多久，仍待解决。

课件还区分了系统可靠性和人对系统的信任。下面这张选用表把可靠性与核验难度放在两条轴上。

| 任务表现 | 结果容易核验 | 结果难以核验 |
| --- | --- | --- |
| 多次执行都稳定 | 在授权范围内委派，保留证据 | 警惕盲信，增加独立复核 |
| 表现不稳定 | 限制范围，逐步检查 | 暂不交给智能体独立完成 |

同一个助手可以自动解释退款政策，也可以只起草大额退款申请。合理的授权范围会随动作的后果和核验成本变化。

## 图六｜按岗位选一条路，最后在第二次作业汇合

![应用工程师、训练工程师与技术负责人的三条选读路线及建议交付物](../../assets/images/cmu-11-768-ai-agents-fall-2026-neubig-openhands-harness-rl-course-fig-06.jpg)

| 你的角色 | 建议选读 | 读完留下什么 |
| --- | --- | --- |
| 应用工程师 | 第 1–7、10、14–15 讲 | 一条能回放的失败轨迹，以及防止同类错误重现的测试 |
| 算法与训练工程师 | 第 8–9、11–12 讲 | 一份标明 token 来源、损失掩码、奖励和策略版本的轨迹 |
| 技术负责人 | 第 13、15 讲及 11 月 19 日专题 | 一张列明权限、验收证据、审批人和回退方式的上线清单 |

三条路线都建议读第二次作业。让开发者、训练人员和业务负责人各自写一句“退款成功”的定义，再把答案放在一起。只要还有人认为看到成功提示就够了，这个团队就值得先把评测补完。

作业一 · 搭建编码智能体的 Harness

https://github.com/cmu-agents/assignment-1

作业二 · 设计正确性与功能评测

https://github.com/cmu-agents/assignment-2

作业三 · 实现智能体训练流程

https://github.com/cmu-agents/assignment-3

## 常见问题

### 整门课只有 11 讲吗？

11 篇是素材的拆解口径。官方课表还包含 OpenHands、多智能体、人机交互、搜索和客座专题。六张图按学习目标重组，选读时可直接查官网讲次。

### 做应用需要先学完强化学习吗？

可以先从第一次和第二次作业入手。把一次失败拆到工具、上下文、编辑和验收环节，再判断是否有必要调整训练。

### 只能抽一晚，先看什么？

先看第 6 讲第 43 页，再读第二次作业，最后看信任讲义第 12、16 页。找一件手里的真实任务，写清楚怎样证明它完成了，又怎样证明它没有多做一步。

## 讲义与原始研究

技能与记忆 · 第 4 讲和 SkillsBench

https://www.cmu-agents.com/slides/lecture-04-memory-and-skills.pdf

https://arxiv.org/abs/2602.12670

Aider 原始重构实验

https://aider.chat/docs/unified-diffs.html

监督微调与强化学习系统 · 第 8、12 讲

https://www.cmu-agents.com/slides/lecture-08-sft.pdf

https://www.cmu-agents.com/slides/lecture-12-rl-systems.pdf

生产安全、编排监控与信任专题

https://www.cmu-agents.com/slides/lecture-13-agent-safety.pdf

https://www.cmu-agents.com/slides/lecture-15-orchestration-and-monitoring.pdf

https://www.cmu-agents.com/slides/2026-11-19-karthik-narasimhan.pdf

Mycelium Protocol 于 2027 年 1 月 1 日按学期末公开资料更新。本文静态核对课表、讲义和研究报告，未安装或运行模型，未复现实验。退款案例和速查图由本站整理，非课程原题。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Keep evidence for each action. A developer can use it to locate a failure, a training engineer to identify who produced each token, and a lead to decide how much authority an agent should have.

A support agent requests a refund. The payment service accepts it, but the acknowledgement times out. The agent retries and politely reports success. The ledger shows two refunds for one order.

Did the model misinterpret the timeout? Did the tool lack a status lookup? Did the evaluator merely check for at least one refund?

This invented case connects three assignments from Carnegie Mellon’s Fall 2026 graduate course 11-768, taught by Daniel Fried and Graham Neubig. Students build a coding harness, design an evaluation and implement training procedures. The same trace answers a different question at each stage.

Our six maps regroup the public materials. Lecture numbers follow the official schedule, including deep research in lecture 10, advanced RL in 11 and RL systems in 12.

https://www.cmu-agents.com/

## 1. Build a loop you can inspect

![Observe, act and verify across lectures one through five](../../assets/images/cmu-11-768-ai-agents-fall-2026-neubig-openhands-harness-rl-course-fig-01.jpg)

Read lectures 1–5 with one question in mind. What can the model see when it gets another turn?

The harness executes the requested operation, collects the result and prepares the next context. If it converts a timeout into “refund failed,” the next decision starts from a false premise.

MCP can standardize tool descriptions and calls. The application still decides which actions depend on earlier results. Independent reads can run together. A second payment must wait for reconciliation. Planning is a good time to identify those dependencies and approval points.

KV caching reuses computation for a shared prefix. Context compression determines which facts survive. A summary that loses the request identifier and the unresolved status can turn a cheap next turn into an expensive mistake.

Lecture 4 applies progressive disclosure to skills. Load names and descriptions first, then read SKILL.md when needed. The lecture cites SkillsBench’s mean pass rate rising from 33.9% to 50.5% with curated skills, a gain of 16.6 percentage points. Thirteen of 87 tasks regressed. A generic instruction to retry failures deserves special scrutiny when the previous write has an unknown outcome.

## 2. Choose evidence by task

![Evidence for code changes, interface actions and research claims](../../assets/images/cmu-11-768-ai-agents-fall-2026-neubig-openhands-harness-rl-course-fig-02.jpg)

| Domain | Action | Evidence |
| --- | --- | --- |
| Coding, lecture 6 | Patch retry logic | A lost acknowledgement still produces exactly one refund |
| Computer use, lecture 7 | Click confirm | Reload and verify the amount and ledger entry |
| Deep research, lecture 10 | Find a policy | Cite the terms applicable to the order’s date and region |

A coding agent locates, edits and verifies. The interface between those steps matters. Aider compared edit formats on 89 Python refactoring tasks with a specific GPT-4 Turbo release. Search-and-replace blocks scored 20% and simplified unified diffs scored 61%. The benchmark targeted omitted code during refactoring. Its 41-point difference should stay attached to that setting.

Inspect a failed trace in order. Did the model locate the right code? Did its patch apply? Did the tests cover the original defect? Each answer suggests a different fix.

For further study, compare OSWorld and CUA-Gym on observable interface state, then DR Tulu and AgentIR on the connection between retrieval and supporting evidence.

## 3. Label the source of each training token

![Assistant-only supervision keeps environment output visible as context](../../assets/images/cmu-11-768-ai-agents-fall-2026-neubig-openhands-harness-rl-course-fig-03.jpg)

In an assistant-only supervised fine-tuning setup, the user request provides context. The initial authorized refund request is an assistant action. The timeout comes from the environment. Looking up the original request is another assistant action. A loss mask marks which predictions count toward training. The timeout remains visible even though its tokens carry no assistant prediction loss.

Lecture 8, slide 47, cites OpenThoughts-Agent Table 11 and related work. In the setting discussed, direct RL made little progress from the base model. The strongest combination started RL from an SFT checkpoint deliberately stopped short of its own peak score. The lecture also discusses other direct-RL research. Evaluate a starting checkpoint by what happens after RL under comparable budgets.

## 4. Follow a trajectory across machines

![Track token IDs, masks, rewards and policy versions between rollout workers and trainers](../../assets/images/cmu-11-768-ai-agents-fall-2026-neubig-openhands-harness-rl-course-fig-04.jpg)

For PPO, GRPO, DAPO and CISPO, ask what establishes the baseline for a good action, how policy changes enter the update and what happens when the change gets too large.

Consider several attempts at the same order. A reward that only checks whether money reached the customer could score a double refund highly. Specify amount, count and authorization before using that reward to optimize anything.

Lecture 12 follows the handoff from rollout workers to trainers. Decoding tokens to text, reapplying a chat template and tokenizing again can shift positions through a small whitespace change. Token-In, Token-Out (TITO) transfers token IDs directly. Keep action masks, rewards and the generating policy version aligned with them. A slow environment can leave some trajectories several updates behind. Throughput alone hides that lag.

## 5. Decide how much to delegate

![Permissions, monitoring and calibrated reliance in production](../../assets/images/cmu-11-768-ai-agents-fall-2026-neubig-openhands-harness-rl-course-fig-05.jpg)

Lecture 13 opens with five cases covering unintended email deletion, production data loss, disclosure risk, software supply chains and payment data theft. They include a research demonstration that was subsequently patched. The cases differ in what actually occurred.

A sandbox isolates the workspace. A credential broker limits permitted operations. In our example, the service should enforce amount limits, approval and one execution per request identifier. After a timeout, an explicit reconciliation state keeps a second write on hold.

Lecture 15 examines how to divide work between an agent and a workflow. Let the model interpret unusual circumstances while explicit rules govern payment transitions. Compare successful and failed traces in Docent to locate the first divergence. Hodoscope illustrates how grouping action summaries can expose recurring patterns worth checking against original actions.

Karthik Narasimhan’s November 19 lecture lays out a verification ladder. Human labels cost time per example. Environment rewards require an environment. Developer tests inherit gaps in coverage. Simulated users plus final-state checks connect dialogue to database outcomes. The fifth rung is a question mark. Long tasks with no ready-made check leave the cost and responsibility of verification unresolved.

The lecturer distinguishes reliability, a system property, from the user’s ability to judge when reliance is warranted. Here is our adaptation of the decision matrix.

| Observed performance | Easy to verify | Hard to verify |
| --- | --- | --- |
| Consistent | Delegate within limits and retain evidence | Add independent review to avoid blind trust |
| Inconsistent | Constrain scope and check intermediate results | Withhold independent authority |

The same assistant might explain policy automatically but only draft large refund requests.

## 6. Pick a route and meet at Assignment 2

![Three reading routes with a concrete deliverable for each role](../../assets/images/cmu-11-768-ai-agents-fall-2026-neubig-openhands-harness-rl-course-fig-06.jpg)

| Role | Suggested lectures | Deliverable |
| --- | --- | --- |
| Application engineer | 1–7, 10, 14–15 | Replayable failure and regression test |
| Training engineer | 8–9, 11–12 | A trajectory annotated with sources, masks, rewards and policy versions |
| Technical lead | 13, 15 and November 19 | Release checklist with permissions, evidence, owners and rollback |

All three routes meet at the evaluation assignment. Ask each person to define a successful refund independently. If anyone considers a confirmation message sufficient, start by improving the evaluator.

Assignment 1 · Build the harness

https://github.com/cmu-agents/assignment-1

Assignment 2 · Evaluate correctness and functionality

https://github.com/cmu-agents/assignment-2

Assignment 3 · Implement training procedures

https://github.com/cmu-agents/assignment-3

## FAQ

### Does the course have only eleven lectures?

Eleven refers to the supplied commentary series. The official calendar also covers OpenHands, multi-agent interaction, human interaction, search and guest lectures.

### Must application developers finish RL first?

Start with the harness and evaluation assignments. Trace failures through tools, context, editing and verification before deciding whether training would address them.

### What should I read in one evening?

Read slide 43 of lecture 6, Assignment 2 and slides 12 and 16 of the trust lecture. Define what proves a task succeeded and what proves it did nothing extra.

## Slides and original studies

Skills and memory, including SkillsBench

https://www.cmu-agents.com/slides/lecture-04-memory-and-skills.pdf

https://arxiv.org/abs/2602.12670

Aider’s refactoring experiment

https://aider.chat/docs/unified-diffs.html

Supervised fine-tuning and RL systems

https://www.cmu-agents.com/slides/lecture-08-sft.pdf

https://www.cmu-agents.com/slides/lecture-12-rl-systems.pdf

Safety, orchestration and trust

https://www.cmu-agents.com/slides/lecture-13-agent-safety.pdf

https://www.cmu-agents.com/slides/lecture-15-orchestration-and-monitoring.pdf

https://www.cmu-agents.com/slides/2026-11-19-karthik-narasimhan.pdf

Updated January 1, 2027. Mycelium Protocol reviewed the public schedule, slides and research reports. We ran no models or experiments. The refund case and maps are editorial illustrations.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
