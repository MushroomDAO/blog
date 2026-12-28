---
title: "斯坦福CS193T：公开作业怎样训练判断力？"
titleEn: "Stanford CS193T: What Its Public Assignments Teach"
description: "斯坦福CS193T Thinking with AI由Cynthia Bailey主讲，2026年秋季课程资料已公开。本文核对11个作业条目，梳理提示词、资料管理、编程智能体、评判标准与个人技能反思的教学设计，说明校外自学、助教支持、工具授权和学分之间的区别，并给出不运行模型的阅读分析路线。"
descriptionEn: "Explore Stanford CS193T's public assignments, human judgment and project rubric, with clear boundaries between free study materials and enrolled-student support."
wechatTitle: "斯坦福CS193T：公开作业教什么？"
wechatDigest: "公开的不只是课件：从11个作业条目看怎样保留判断力，并分清自学与学分边界。"
pubDate: "2026-12-28"
updatedDate: "2026-12-28"
category: "Tech-News"
tags: ["Stanford", "AI Agent", "AI课程", "批判性思维", "人机协作"]
heroImage: "../../assets/images/rlhf-book-chinese-post-training-learning-guide-banner.jpg"
lastPublishedAt: "2026-12-28T14:30:03Z"
---

> **一句话结论**：斯坦福CS193T公开了作业说明，值得借鉴的是它如何要求学生解释目标、检查证据、记录失败，并保留自己的判断；公开自学材料与校内助教、成绩和学分是不同的事。

CS193T是一门面向跨专业学习者的AI使用课程，关注怎样把工具用于实际工作，以及使用过程中仍由人承担哪些决定。斯坦福计算机科学系高级讲师Cynthia Bailey主讲的2026年秋季版本，课程站和官方新闻均可核实。

课程主页：https://web.stanford.edu/class/cs193t/

作业目录：https://web.stanford.edu/class/cs193t/assignments/

截至2026年12月28日，本次核对了官方介绍、课程大纲、作业目录、部分详细说明与项目评价标准。**全程仅做静态资料研究，未运行模型、Agent、课程实验或评测，也没有代做作业。**

## 公开到什么程度？

课程主页的旁听说明标注2026年11月11日更新，说明讲座录像和作业材料公开；斯坦福12月16日的新闻也介绍了校外学习方式。因此，这不只是第三方整理的一张课表。

我们逐个检查了作业索引链接的11个HTML页面，均可公开访问。它们按1至9编号，其中4和5分别有A、B条目，所以不能据此称为“11周课程”。页面内还提供全文PDF入口；本次抽查了两条PDF链接的访问响应，没有下载或审阅PDF正文。

| 作业编号 | 内容方向概括 |
| --- | --- |
| 1 | AI基础与学习边界 |
| 2 | 任务描述、提示方式与结果判断 |
| 3 | 资料选择与上下文管理 |
| 4A、4B | 深入研究与科研工具使用 |
| 5A、5B | 办公协作和浏览器智能体 |
| 6 | 编程智能体与结果核查 |
| 7 | 设计评判标准，检查打分器 |
| 8 | 外部服务连接与API密钥 |
| 9 | 个人表达、技能与项目反思 |

这个表是主题导航，不是完整题目翻译、作业答案或工具推荐清单。站点部分链接进入2026年秋季归档，可用于查阅这一学期的材料：

https://web.stanford.edu/class/archive/cs/cs193t/cs193t.1272/

官方新闻：https://news.stanford.edu/stories/2026/12/thinking-with-ai-course-cynthia-bailey

![课程公开材料、校内教学支持与学分安排分别属于不同范围的示意图](../../assets/images/stanford-cs193t-thinking-with-ai-assignments-guide-fig-01.jpg)

## 几份作业里，哪些设计值得注意？

提示词相关作业要求学生在比较回答之前先确定成功标准。这里值得带走的学习方法是：先问这项任务需要什么，再判断一段回答是否满足它。语气流畅、篇幅很长、看起来专业，都不能独自充当任务完成的证据。

资料管理作业则把注意力转向信息选择。它讨论哪些材料进入上下文、资料能回答什么、遗漏和不可靠来源会造成什么影响。对学习者而言，资料库的规模只是一个表面指标，来源能否支持具体判断才更关键。

编程智能体作业不仅关注做出了什么，还要求记录意外、失败，或尚未检查的部分。这个要求能让“已经生成了代码”和“已经理解并核查了结果”保持清楚的区分。

后面的评判作业又把问题推进一步：用于检查答案的打分器，本身也需要接受检验。第9份作业进一步追问，使用AI之后，哪些能力得到练习，哪些能力被搁置，以及作品中的选择还有多少来自自己。

这些是对教学设计的概括，不是我们执行课程实验后的观察。相关原文可直接查看：

https://web.stanford.edu/class/archive/cs/cs193t/cs193t.1272/assignments/3-managing-sources/

https://web.stanford.edu/class/archive/cs/cs193t/cs193t.1272/assignments/6-coding-agents/

https://web.stanford.edu/class/archive/cs/cs193t/cs193t.1272/assignments/7-evals/

## 为什么“反思”会成为作业的一部分？

我的理解是，这门课把学习成果分成了几层：完成任务、提供可检查的依据，以及解释自己做了什么决定。每一层都需要不同的证据。一份整洁的输出只能说明某个产物存在，不能替学生说明它为什么适用、哪些地方不确定。

这种设计也让失败记录有了用途。若只保留最终版本，下次遇到同类问题时，往往看不出原先是资料过时、要求含糊，还是检查遗漏。把预期、实际情况和尚未确认的部分留下来，才能让经验进入下一次工作。

期末项目的评价标准与此一致：它分别看技术工具的使用、伦理反思，以及问题、使用者和场景的匹配。课程还要求项目审阅、海报和简短口头展示。这里公开的是评价框架，不意味着校外读者提交一份笔记就能获得正式成绩。

评价标准：https://web.stanford.edu/class/archive/cs/cs193t/cs193t.1272/final_project/rubric/

![任务标准、产物证据与人的解释责任组成学习闭环的原创示意图](../../assets/images/stanford-cs193t-thinking-with-ai-assignments-guide-fig-02.jpg)

## 不运行模型，也能怎样阅读这些作业？

官方实践作业包含真实工具操作、模型比较和课堂活动。本次没有执行这些要求。若当前只想理解课程设计，可以把它当作一套问题框架来阅读，但这不能代替完成官方作业。

例如，为“研究小组的每周公开资料简报”写一份设计说明。这个例子是本文提出的阅读练习，没有实现或试跑。

| 留下的材料 | 需要写清的内容 |
| --- | --- |
| 任务说明 | 简报给谁读，要帮助对方作出什么决定，哪些内容不在范围内 |
| 来源目录 | 原文位置、发布日期、适用范围、更新人，以及相互矛盾的材料 |
| 检查规则 | 哪些属于事实、意见或推断；缺乏证据时如何标记；什么情况需要人工核对 |
| 责任记录 | 谁决定取舍、谁确认发布、谁维护资料，以及哪些能力仍需人自己练习 |

阅读时，尝试为每项要求寻找理由：为什么这个来源有用？为什么这一步要保留人工判断？哪一种失败会让读者作出错误决定？如果这些问题还解释不清，增加更多工具往往只是让流程更难理解。

这条路线的产物是文档与分析，不是新的模型成绩、已验证的AI系统，也不是课程认证。它适合先看清问题，再独立决定是否、何时以及以什么范围开展实践。

![以任务、证据、检查规则和责任记录形成阅读成果的原创路线图](../../assets/images/stanford-cs193t-thinking-with-ai-assignments-guide-fig-03.jpg)

## 免费材料、校内支持和学分怎样区分？

课程主页说明，普通旁听者不参加线下教学，也不获得课程团队指导。公开题目并未开放它所依赖的课堂加入码和提交系统；例如，评判作业需要课堂提供的加入码，本次没有尝试获取或使用。

大纲中的高级AI工具授权属于校园教学安排。校外读者仍需核对所选服务的账号、费用和数据规则。

官方课程目录列为2学分、S/NC；正式参与另有出勤和作业要求。学分学习通道的开放时间与条件应查看官方当期说明，公开自学本身不会自动获得斯坦福学分。

课程大纲：https://web.stanford.edu/class/cs193t/course/syllabus/

课程目录：https://bulletin.stanford.edu/courses/cs-193t

## 这门课适合放在什么学习位置？

官方选课指南把CS193T的重点放在结构化AI使用、工作流和审计责任，适合希望把日常对话工具用得更有条理的学习者。它不要求技术背景，也不把AI编程作为唯一中心。

如果下一步关注软件开发流程，可以继续读本站的CS146S课程介绍；若需要进入语言模型、视觉、音频或机器人等专业方向，可用Hugging Face课程地图选择分支。

https://blog.mushroom.cv/blog/stanford-cs146s-modern-software-developer-ai-coding-agent-mcp-course/

https://blog.mushroom.cv/blog/hugging-face-learn-free-courses-learning-map/

## 常见问题

### 没有编程基础能读吗？

可以。官方说明没有先修要求，课程面向跨专业的AI使用与工作流设计。具体实践活动仍可能需要相应账号、工具环境或课堂支持，阅读门槛与完成活动的条件应分开看。

### 作业公开，就能参加评分或拿学分吗？

不能这样推断。公开说明可供自学，正式成绩和学分仍受注册、出勤、助教审阅及官方学习通道要求约束。本篇没有替读者报名或访问提交系统。

### 本篇有没有试跑课程里的模型和评判工具？

没有。这里只分析公开作业与评价设计，未进行推理、模型比较、评测、API试调或Agent执行，也没有进入课堂评判平台。文中的简报设计是未执行的阅读建议。

## 核对范围与来源

主要入口为课程主页、作业索引、2026年秋季归档、大纲与官方新闻。11个作业HTML链接可公开访问；详细阅读集中在基础、提示词、资料管理、编程智能体、评判、API和个人技能等说明及期末项目标准，不代表完整审计每项练习、全部课件或外部工具。

抽查两条PDF链接只验证了访问响应，未审阅正文。未下载或播放讲座音视频，未登录Canvas、Gradescope、课堂共享文档或评判平台，未调用模型与外部工具。公开材料不等同于整套内容采用开放转载许可；本文分享原文入口，正文分析和示意图为原创。封面复用已有合格学习主题图片。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Stanford CS193T makes its assignment instructions public. Their useful lesson is to explain goals, inspect evidence, record failures and retain human judgment. Public materials and enrolled-student support are separate forms of access.

Thinking with AI is a cross-disciplinary course taught by Cynthia Bailey, a senior lecturer in Stanford's Computer Science department. The official site identifies the Autumn2026 offering, and a December16 Stanford report confirms the public learning resources.

https://web.stanford.edu/class/cs193t/

https://web.stanford.edu/class/cs193t/assignments/

This review, dated December28,2026, reads public documentation only. No models, agents, course experiments, benchmarks or homework submissions were run.

## What is publicly accessible?

We checked eleven assignment HTML links. They are numbered1–9, with A/B entries for4 and5, rather than describing eleven weeks of instruction. Pages include PDF links; two selected links returned PDF headers, but their bodies were not downloaded or reviewed.

The subjects span foundations, task specification, sources, research, office and browser workflows, coding, judging, external services and reflection on personal skills. This is a topic map, not a translation of all questions or a set of completed solutions.

The homepage's auditor notice is marked November11, while the university news article appeared December16. Some course links point into the Autumn2026 archive:

https://web.stanford.edu/class/archive/cs/cs193t/cs193t.1272/

https://news.stanford.edu/stories/2026/12/thinking-with-ai-course-cynthia-bailey

![Public materials, campus teaching support and academic credit have different access conditions](../../assets/images/stanford-cs193t-thinking-with-ai-assignments-guide-fig-01.jpg)

## What can we learn from the assignment design?

The prompting assignment asks students to establish success criteria before comparing outputs. That makes the task's requirements the starting point for judgment, rather than polished language alone.

The context assignment examines source selection and the limits of a collection. The coding assignment asks for a failure, surprise or something not yet checked. The judging activity brings attention to the reliability of a grader itself. Later reflection considers which personal skills and choices remain the student's own.

These are descriptions of teaching methods, not outcomes reproduced in this review.

https://web.stanford.edu/class/archive/cs/cs193t/cs193t.1272/assignments/3-managing-sources/

https://web.stanford.edu/class/archive/cs/cs193t/cs193t.1272/assignments/6-coding-agents/

https://web.stanford.edu/class/archive/cs/cs193t/cs193t.1272/assignments/7-evals/

Our interpretation is that a learning record needs more than an artifact: it needs inspectable evidence and an explanation of the learner's decisions. Keeping expectations, observed problems and uncertainties can make a later revision easier to understand. A finished-looking answer cannot supply that explanation by itself.

The final rubric separately addresses tool use, ethical reflection and fit to the problem and setting. Formal delivery also involves project review, a poster and an oral presentation. Reading that framework does not establish academic completion.

https://web.stanford.edu/class/archive/cs/cs193t/cs193t.1272/final_project/rubric/

![An original learning loop connecting goals, artifact evidence and human explanation](../../assets/images/stanford-cs193t-thinking-with-ai-assignments-guide-fig-02.jpg)

## A documentation-only reading exercise

Official practical assignments involve tools and classroom activities. We did not execute them. The following is our proposed reading exercise, not an equivalent way to complete those assignments.

Design the documentation for a research group's weekly public-source briefing. Write four records:

1. Purpose: intended readers, decisions to support and exclusions.
2. Sources: original locations, dates, scope, update ownership and conflicting material.
3. Checking rules: facts versus opinions or inferences, missing evidence and escalation to a person.
4. Responsibility: who chooses, approves and maintains the work, and which abilities people should continue practising.

For each requirement, explain why it exists and which failure it would help a reader notice. The result is a design note, not a tested AI system, a model evaluation or a course credential. Implementation and any use of external tools remain separate decisions.

![A proposed reading exercise producing purpose, evidence, checking rules and responsibility records](../../assets/images/stanford-cs193t-thinking-with-ai-assignments-guide-fig-03.jpg)

## Free materials are different from campus support

The public notice excludes ordinary auditors from in-person participation and staff support. The judging activity needs a classroom join code. No attempt was made to obtain or use one.

Campus tool licenses do not establish free outside subscriptions. The official course catalog lists two units and S/NC grading; formal participation has additional requirements. Check current official study arrangements rather than treating public viewing as automatic Stanford credit.

https://web.stanford.edu/class/cs193t/course/syllabus/

https://bulletin.stanford.edu/courses/cs-193t

The official placement guide emphasizes structured workflows and accountability across use cases. For further study, our CS146S introduction covers software-development workflows, while the Hugging Face map offers domain-specific branches.

https://blog.mushroom.cv/blog/stanford-cs146s-modern-software-developer-ai-coding-agent-mcp-course/

https://blog.mushroom.cv/blog/hugging-face-learn-free-courses-learning-map/

## FAQ

### Is a programming background required?

The official course states no prerequisites. Individual practical activities can still require accounts, tools or classroom resources. Reading access and activity requirements are separate questions.

### Do public assignments grant access to grading or credit?

No automatic entitlement follows from public instructions. Formal participation depends on the official enrollment, attendance and review arrangements. No application or submission was made here.

### Did this review run any course models or judging tools?

No. It was a static review, without inference, model comparisons, evaluations, API probes, agent runs or access to the classroom judging platform. The briefing example is an unexecuted design proposal.

## Scope and sources

We checked official pages, assignment-link access and selected detailed instructions, plus the project rubric. This does not audit every exercise, slide deck, PDF or external tool. Two PDF checks were headers only. No lecture audio/video was fetched or played, and no Canvas, Gradescope, shared student documents or evaluation service was entered.

Public availability does not establish an open redistribution license for the whole course. This article links to original resources and uses original analysis and static diagrams, with an existing qualified learning-themed cover.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
