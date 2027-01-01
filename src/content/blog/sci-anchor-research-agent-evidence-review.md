---
title: "SciAnchor 科研智能体：怎样查清论文里一个数字的来历？"
titleEn: "SciAnchor and the Evidence Behind a Research Paper"
description: "从一个课程完成率的例子读懂 SciAnchor 如何追溯文献与实验数据、区分结果图和方法示意图，以及研究者何时接管返修。对照公开仓库，解读 35 页论文与 7.30 分自动审稿案例。"
descriptionEn: "Follow one result from a chart to its source with SciAnchor. Learn where researchers intervene and what a 7.30 automated review score can tell you."
wechatTitle: "SciAnchor：论文里的数字，能查回原始记录吗？"
wechatDigest: "一张图写着完成率 25%，摘要却写着 40%。沿着这个例子，看科研智能体能核对什么，哪些决定还得由作者做。"
pubDate: "2027-01-01"
updatedDate: "2027-01-01"
category: "Research"
tags: ["SciAnchor", "科研智能体", "证据溯源", "学术写作", "AI 审稿"]
heroImage: "../../assets/images/sci-anchor-research-agent-evidence-review-banner.jpg"
lastPublishedAt: "2027-01-01T01:53:44Z"
---

一篇论文的柱状图说课程完成率是 25%，摘要里却写着 40%。两边都能找到计算脚本，两次除法也都算对了。审稿人追问一句，问题才浮出来：你们到底把谁算进了分母？

> **一句话结论**　SciAnchor 把论文中的引用、实验数字和修改决定分别留档。研究者可以沿着记录找到分歧，再决定哪种统计口径回答了原来的问题。

上面的例子是为了说明核对过程而虚构的。下文依据 [SciAnchor 项目说明](https://github.com/SciAnchor/SciAnchor/tree/ea1b474c0ac356a77ddb6f527dfc3e8a2bca730f)、Research Harness 文档和审稿平台公开资料撰写。仅做静态核对，未安装或运行项目，未调用模型或提交论文。

## 查文献时，多问一句原文支持什么

SciAnchor 把选题、检索、分析、写作和审稿拆成可以分别处理的任务。手里已经有初稿的人可以从引用核查开始。项目列出的检索来源包括 OpenAlex、Semantic Scholar、Crossref、PubMed 和 arXiv。同一篇文章可能出现在多个来源，直接相加会重复计数。

举个例子，原文研究一个班级，记录了交过第一次作业的学生中有多少人完成课程。综述把它写成“全校学生的课程完成率”。标题、作者、年份和 DOI 全都正确，读者依然会被误导。

![核对引用时先定位原文，再比较研究对象与指标，最后收窄结论](../../assets/images/sci-anchor-research-agent-evidence-review-fig-01.jpg)

我会请协作者只交一张小表，每行放一句稿件原话、一段原文定位、研究对象和证据能支持的最窄结论。找不到对应段落的句子先留空。这比再补十条题名相近的参考文献更能帮助作者修改。

## 查数据时，从图上挑一根柱子往回走

回到开头的例子。40 人报名，25 人交过第一次作业，10 人完成课程。按报名人数算，10 除以 40 得到 25%。按交过作业的人数算，10 除以 25 得到 40%。两个数字相差 15 个百分点，描述的是同一批学生。

![从结果图的组别和单位追到分子分母、筛选规则、数据版本和脚本](../../assets/images/sci-anchor-research-agent-evidence-review-fig-02.jpg)

SciAnchor 的[制图规范](https://github.com/SciAnchor/SciAnchor/blob/ea1b474c0ac356a77ddb6f527dfc3e8a2bca730f/docs/FIGURE_CONTRACT.md)把结果曲线、消融比较、数据分布等交给程序按记录绘制。方法示意图可以使用生成工具，代码清单交给 LaTeX，地图可以引用外部地理信息系统的产物。因此，读者可以对结果图提出一个具体要求：给出那根柱子对应的数据版本、筛选规则和绘图脚本。

即使脚本每次都画出相同高度，也只能说明计算过程稳定。研究目标若是评估课程对全部报名者的覆盖效果，排除从未交作业的人就会漏掉最值得解释的那一组。

## 返修时，研究者在哪里接手？

[人工决策指南](https://github.com/SciAnchor/SciAnchor/blob/ea1b474c0ac356a77ddb6f527dfc3e8a2bca730f/docs/HITL_QUICK_START.md)列出自主、检查点和交互三种模式。第一次用到已有课题上，我会选检查点模式，让系统先列出两种口径分别影响哪些段落，等作者确认研究对象后再改。

![分母改变后，复核关联图表、摘要与讨论，保留决定依据并交由作者确认](../../assets/images/sci-anchor-research-agent-evidence-review-fig-03.jpg)

如果作者决定同时报告两项指标，可以把摘要改成：“40 名报名者中有 10 人完成课程，占 25%。在至少提交过一次作业的 25 人中，完成比例为 40%。” 随后检查图例、表头和讨论段，尤其要删掉“完成率提高了 15 个百分点”这样的表述。这里没有前后两次测量。

## 64 分钟、35 页和 7.30 分各说明什么？

据[项目方记录](https://github.com/SciAnchor/SciAnchor/blob/ea1b474c0ac356a77ddb6f527dfc3e8a2bca730f/README.md)，参赛论文 SciRigorBench 用时 64 分钟，生成 35 页英文稿，含 8 张数据图和 14 张表。团队称正文结果数字可追溯至生成脚本，重新计算后保持一致。这是一次案例自述，本文没有独立复现。

7.30/10 是团队披露的单篇 Stanford Agentic Reviewer 自动评分。使用 ICLR 模板、按类似尺度评分，都不能证明会议已经录用论文。[平台技术说明](https://paperreview.ai/tech-overview)还提醒，系统依赖 arXiv 上的相关工作，不同领域的文献覆盖会影响反馈质量。跨到法学或人文学科时，先请领域专家检查它遗漏了哪些核心来源。

## 常见问题

### 能确认有三亿篇文献和一百多项技能吗？

公开说明列出了多个检索来源，但我没找到三亿篇去重文献的统计口径。固定版本的完整文件树中有 41 个名为 SKILL.md 的文件，其中 39 个位于 skills 目录下。文件数、命令数和研究能力数不能直接换算。

### 已有初稿，值得从头重跑吗？

可以直接挑一条关键引用和一张结果图，分别要求原文位置和原始记录。先判断这两项材料能否帮助共同作者复核，再决定要不要扩大范围。

### 哪个判断一定要留给作者？

分母变化时，作者要决定论文研究的是所有报名者，还是已经参与课程的人。工具可以列出受影响的数字和段落，作者需要解释选择的理由。

---

> © 2027 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

A chart says 25% of students finished a course. The abstract says 40%. Both calculations are correct, and both have scripts. A reviewer asks which students counted toward the denominator.

> **TL;DR** SciAnchor links citations, numerical results and editorial decisions to supporting records. Researchers can trace a disagreement back to its source and decide which definition answers their question.

The classroom example is fictional. This article draws on the [SciAnchor repository](https://github.com/SciAnchor/SciAnchor/tree/ea1b474c0ac356a77ddb6f527dfc3e8a2bca730f), Research Harness documentation and the review platform’s technical notes. I did not install the project, run a model or submit a manuscript.

## What does the cited passage actually support?

SciAnchor separates literature search, analysis, drafting and review. A researcher with a manuscript can start by checking citations. Search providers include OpenAlex, Semantic Scholar, Crossref, PubMed and arXiv. Their catalogs overlap.

Suppose a study follows students in one class who submitted the first assignment. A review cites it as evidence about everyone enrolled across a university. Every bibliographic field could be correct while the claim reaches far beyond the sample.

![Locate a passage, compare populations and metrics, then narrow the claim](../../assets/images/sci-anchor-research-agent-evidence-review-fig-01.jpg)

For each sentence under review, ask for the source passage, the population and the narrowest conclusion the evidence supports. Leave a blank when the passage cannot be found. That gap tells a coauthor exactly where to intervene.

## Follow a bar back to the records

Forty students enrolled, 25 submitted the first assignment and ten finished. Ten out of forty gives 25%. Ten out of twenty-five gives 40%. The fifteen-point gap describes the same class at the same time.

![Trace a chart to its denominator, exclusions, data version and script](../../assets/images/sci-anchor-research-agent-evidence-review-fig-02.jpg)

The [figure contract](https://github.com/SciAnchor/SciAnchor/blob/ea1b474c0ac356a77ddb6f527dfc3e8a2bca730f/docs/FIGURE_CONTRACT.md) assigns result curves, ablations and distributions to deterministic rendering from records. Method illustrations can use generative tools. Listings use LaTeX, while maps can come from external GIS software.

For any bar, request the data version, filtering rules and plotting script. A repeatable plot still leaves a substantive question. If the study concerns everyone who enrolled, dropping students who never submitted an assignment removes a group the study should explain.

## Where should a researcher intervene?

The [human oversight guide](https://github.com/SciAnchor/SciAnchor/blob/ea1b474c0ac356a77ddb6f527dfc3e8a2bca730f/docs/HITL_QUICK_START.md) describes autonomous, checkpoint and interactive modes. For an existing paper, I would use checkpoints. Ask for a list of passages affected by each definition and settle the population before editing.

![Decide the population, check affected figures and prose, and record approval](../../assets/images/sci-anchor-research-agent-evidence-review-fig-03.jpg)

A precise abstract could report both figures. “Ten of 40 enrolled students completed the course (25%). Among the 25 who submitted the first assignment, ten finished (40%).” Check captions, tables and the discussion for any mention of an improvement. No change over time was measured.

## How much does a 7.30 score tell us?

The [project team](https://github.com/SciAnchor/SciAnchor/blob/ea1b474c0ac356a77ddb6f527dfc3e8a2bca730f/README.md) reports producing a 35-page English manuscript called SciRigorBench in 64 minutes, with eight data figures and fourteen tables. The team says it traced numerical results to scripts and reproduced them exactly. I have not independently replicated that run.

The reported 7.30 out of ten comes from one automated Stanford Agentic Reviewer assessment. An ICLR-style score does not establish conference acceptance. The [reviewer’s technical overview](https://paperreview.ai/tech-overview) notes that its reliance on arXiv affects coverage across fields. Ask a domain expert which sources are missing before applying its feedback to a humanities or law paper.

## FAQ

### Can readers verify the catalog and skill counts?

I found no deduplicated count supporting 300 million papers. The pinned tree contains 41 SKILL.md files, 39 under skills. Commands, files and research capabilities are different units.

### Can I start with an existing draft?

Yes. Pick one pivotal citation and one chart. See whether a coauthor can follow both back to the evidence before expanding the review.

### Which decision belongs to the author?

The author must explain whether the question concerns all enrolled students or those who participated. Software can identify the passages that depend on that decision.

---

> © 2027 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
