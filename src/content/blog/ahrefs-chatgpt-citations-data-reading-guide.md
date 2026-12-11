---
title: "想被ChatGPT引用？读Ahrefs研究后的判断与行动"
titleEn: "Ahrefs on ChatGPT Citations: Data, Limits and Next Steps"
description: "读Ahrefs的ChatGPT引用研究，区分被发现、被引用与品牌提及，核对直接回答、标题相关性、BLUF、内容新鲜度、schema及llms.txt的证据边界，再给出适合普通网站的检查顺序。文中保留研究样本与限定条件，所有数据均标注出处，不把相关性写成因果，也不把发布后的单次引用当作优化成功。"
descriptionEn: "A reading of Ahrefs' ChatGPT citation research: discovery, answer quality, freshness and evidence limits, with a practical plan for testing website improvements."
wechatTitle: "想被ChatGPT引用？先读懂Ahrefs的数据"
wechatDigest: "保留原文核心判断，区分引用研究的证据与网站可以实际执行的改进。"
pubDate: "2026-12-11"
updatedDate: "2026-12-11"
category: "Tech-News"
tags: ["SEO", "GEO", "AI Research", "ChatGPT", "Ahrefs"]
heroImage: "../../assets/images/ahrefs-chatgpt-citations-data-reading-guide-banner.jpg"
lastPublishedAt: "2026-12-11T15:18:02Z"
---

> **一句话结论**：Ahrefs这篇文章最有用的地方，是让网站把“能否进入候选来源”和“候选中是否提供了更好的答案”分开检查；我的建议是先修访问与内容，再用持续观测判断效果。

找到的原文是 Louise Linehan 于2026年12月8日在 Ahrefs 发表的《How to Get Cited by ChatGPT (Based on Our Data)》：[1]。下文是保留核心判断的读后感，另回查它引用的研究，不是全文翻译。

## 原文最值得保留的是什么？

它先区分发现与引用，再讨论可访问的正文、准确回答、相关标题、事实更新、品牌自己的说明页；BLUF为读者服务，schema与llms.txt不是引用保证，效果需要反复观察。在10—11月收集、用模型评分的约760个回答和约3000个页面中，已引用与跳过页面含直接答案的比例为54%与22%；最佳答案页面被引71%，同列表平均48%。这都是样本观察，不是网站改写后的承诺。[1]

我读完最强烈的感受是：很多所谓“让AI喜欢你”的技巧，应该先接受一个更朴素的问题——页面能否让一个带着具体问题来的读者，在一段话里获得可以核对的答案？但这种直觉必须经过测量，不能只靠写作习惯替它背书。

![小M先为文档找入口，再从候选文档里挑选能回答问题的证据](../../assets/images/ahrefs-chatgpt-citations-data-reading-guide-fig-01.png)

## 第一关：页面能读到，和页面值得引用，是两件事

OpenAI官方文档分别说明 OAI-SearchBot、GPTBot 与 ChatGPT-User 的用途：搜索发现、潜在训练数据收集，以及用户触发的访问。[2] 对网站运营者来说，这意味着不能把“允许搜索”与“允许训练”当成一个配置项，更不能只看到一次用户访问，就认定搜索系统已稳定收录。

我会先保存一次普通HTTP响应，检查主标题、答案段落和重要事实是否已经存在于返回的HTML中；再检查robots规则与CDN/WAF拦截记录。浏览器里看起来正常，只说明浏览器能完成渲染，不说明另一条抓取路径得到相同正文。

这里有三个容易混淆的证据层级：服务器收到请求，只证明发生访问；一次搜索找到了URL，只证明那次检索返回了它；最终答案出现可点击来源，才是那次回答中的引用。把三者分栏记录，比追求一个“AI收录分数”更便于定位问题。

我也不会用伪造User-Agent的本地请求证明真正的OpenAI爬虫已经来过。它只能测试网站面对某个请求头时的行为；真实访问还要结合官方IP信息、服务器日志和时间范围核验。

## 第二关：标题说明问题，正文交付证据

Ahrefs另一项覆盖140万提示的研究，比较了检索数据与问题之间的语义相关性，观察到被引用页面的标题更贴近问题及扩展查询。[3] OpenAI也说明搜索可能把用户的问题改写成多个查询。[4] 我的理解是：标题负责让读者知道这里能解决什么，正文必须兑现这个承诺。

以一个本地转写工具为例，“重新定义语音工作流”几乎不提供判断线索；“8GB Mac能否离线转写中文会议？”至少界定了设备、任务和隐私要求。这是本文自拟示例，不是Ahrefs实验材料。

对应正文应包含测试的芯片与内存、模型版本、录音时长、是否联网、失败样本，以及结果适用的边界。如果没有实测，就清楚写作者报告了什么、自己尚未测什么。不要为了匹配搜索词，在页面里制造并不存在的测试结果。

品牌页面也有相似机会。Ahrefs回顾的4000提示研究中，品牌问题的回答有83%引用品牌官网，70%将其列为第一来源。[5] 这个观察适用于“关于某品牌的事实问题”，不能直接外推成“官网能赢所有行业推荐”。

我的行动顺序因此很具体：先补价格、兼容性、退款、数据处理与集成限制等自己最有资格回答的事实。一个产品介绍页若回避这些问题，即使排版很漂亮，也把解释权留给了第三方。

## 三个常见捷径，应该怎样重新排序？

### BLUF值得保留，但理由要说对

Ahrefs的BLUF独立研究，在相关页面中比较开篇直接回答的比例：ChatGPT引用与跳过两组都是42%；这项跨平台分析涉及1900个问题。[6] “许多引用位于文章前部”和“把答案搬到前部就提高入选率”，不是同一个命题。

我仍会把结论放在开头，因为它降低阅读成本，也方便读者决定是否继续。这是编辑选择。若要声称它提高引用率，还需要另外的证据。尤其是已进入候选的页面比较，不能单独回答BLUF是否帮助进入候选。

### schema按真实实体填写，不把百分比当承诺

Ahrefs跟踪1885个新增JSON-LD的页面，并匹配4000个对照页面；匹配双重差分分析中，ChatGPT引用变化估计为+2.2%，统计上不能与零区分。[7]

我的解读是：研究没有证明一个可靠的短期引用增益，也没有证明任何场景下永远无效。产品、作者、日期等结构化信息仍应与可见正文一致；不能为了填满schema，给页面添加用户看不到或无法证实的评价、功能与资质。

### llms.txt先查使用量，再决定投入

另一项研究覆盖137210个站点，其中约38000个有有效llms.txt；在2026年5月，97%的这些文件没有请求。[8] 分母是研究中已存在的文件，结论不能改写成“97%的所有网站都被AI忽视”。

我的取舍是：若文档用户确实通过编程助手消费它，低成本维护可能合理；如果正文还藏在客户端脚本后面，就应先修正文。文件能被读取，也不等于它影响了最终引用。

![小M把可读取的答案放在桌面，把BLUF、schema和llms.txt作为各有用途的小工具](../../assets/images/ahrefs-chatgpt-citations-data-reading-guide-fig-02.png)

## 怎样读这些数字，才不会把研究用反？

首先保留条件概率的方向。前文54%与22%描述的是“已经被引用或被跳过的页面里，有多少含直接答案”，不是“写了直接答案的页面，有多少会被引用”。32个百分点的差值可以算出来，单靠这两个比例却算不出某个站点改写后的成功率。本文只复算了这类算术，没有重跑ChatGPT引用实验。

其次区分研究设计。观察到标题、日期或答案质量存在关联，不足以排除页面主题、网站资源与品牌知名度等共同影响。匹配对照比单纯相关更接近效果评估，但仍需要检查对照选择、趋势和观察窗口。

最后核对时间与任务。Ahrefs分析约1700万引用的独立研究里，ChatGPT引用URL的发布时间平均比有机Google结果新458天。[9] 这也不意味着新页面会立即获得引用。它不是“每隔458天更新一次”的规则，也不能把只改日期当作内容更新。我的建议是给事实变化留下记录：哪条价格、哪个版本、哪项限制发生了变化，证据是什么。

来源同样有商业背景：Ahrefs提供引用监测与站点审计产品，原文中的产品操作有助于理解它怎样取得数据，但不意味着必须购买相同工具才可以验证一个页面。公开方法与自己的日志、页面快照、重复观测，都值得保留。

本文把引用限定为答案中的来源链接；只出现品牌名另记为提及，不混作同一个指标。

## 一套普通网站可以执行的观测计划

下面是我的建议，不是原文已经验证有效的固定周期实验。先选一小组重要页面和对应问题，例如10个页面、20个问题；这个数量只是控制工作量，不能据此宣称有统计代表性。

| 检查阶段 | 保存什么 | 暂时不能下什么结论 |
|---|---|---|
| HTTP与正文 | 状态码、返回HTML、答案段、robots与拦截记录 | 不能据此认定已收录或会被引 |
| 检索与候选 | 实际查询、返回URL、运行时间与账户环境 | 找到不等于最终采用 |
| 最终答案 | 问题、模型/模式、是否搜索、完整引用URL | 一次命中不等于稳定表现 |
| 改版对照 | 改了什么、何时改、未改页面、持续结果 | 一次回升不证明改版造成提升 |

如果条件允许，先连续记录一周基线，再一次改一个主要因素，随后持续观察数周。把品牌事实问题、一般知识问题和比较推荐问题分别看；如果某些回答根本没有搜索，也应单独记录，不能全部算成内容质量失败。

为什么不能看一次结果就下结论？Ahrefs对五个工具约37500条引用跟踪20天，在ChatGPT子样本里有59%的引用次日消失。[10] 这不意味着对应网页被删除，也不意味着随后一次返回就是优化奏效。

我会同时看“过去七天出现过几天”“哪些问题一直没有覆盖”和“真实点击是否带来有价值的访问”。对于低频问题，即使一个月也可能不足以判定效果，应报告不确定，而不是用漂亮百分比补齐故事。

![小M在多日记录纸上比较改动前后与未改页面，没有用单日出现的引用宣布成功](../../assets/images/ahrefs-chatgpt-citations-data-reading-guide-fig-03.png)

## 常见问题

### 这篇读后感提供了提高引用率的保证吗？

没有。这里保留研究的观察边界，并提出可执行的检查顺序；没有完成本站改版前后的ChatGPT引用效果实验。

### 应该立即删除schema或llms.txt吗？

我的建议是按用途和维护成本决定。不要因为没有确定的引用收益就删除仍在服务真实用户的资料，也不要让它们挤占修复正文与事实的优先级。

### 发布文章或修好访问问题，就能认定成功了吗？

发布与可访问是交付检查，引用是另一项外部结果。本文只验证文章及其资源的发布状态；实际引用需要另行持续观测。

## 原文与回查资料

1. Louise Linehan，How to Get Cited by ChatGPT (Based on Our Data)，2026-12-08：https://ahrefs.com/blog/how-to-get-cited-by-chatgpt/
2. OpenAI爬虫用途与访问规则：https://developers.openai.com/api/docs/bots
3. Ahrefs，Why ChatGPT Cites One Page Over Another：https://ahrefs.com/blog/why-chatgpt-cites-pages/
4. OpenAI，ChatGPT Search：https://help.openai.com/en/articles/9237897-searching-the-web-with-chatgpt
5. Ahrefs，Where Does ChatGPT Get Its Information?：https://ahrefs.com/blog/where-does-chatgpt-get-its-information/
6. Ahrefs，BLUF研究与写作方法：https://ahrefs.com/blog/bluf/
7. Ahrefs，Schema与引用变化研究：https://ahrefs.com/blog/schema-ai-citations/
8. Ahrefs，llms.txt访问研究：https://ahrefs.com/blog/llmstxt-study/
9. Ahrefs，约1700万引用的新鲜度研究：https://ahrefs.com/blog/do-ai-assistants-prefer-to-cite-fresh-content/
10. Ahrefs，引用稳定性研究：https://ahrefs.com/blog/how-stable-are-ai-citations/

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Treat discovery and citation selection as separate problems. My recommendation after reading Ahrefs is to fix access and answer quality first, then measure repeated outcomes instead of promising citation gains from formatting.

## What should we retain from the original?

Louise Linehan's December 8 Ahrefs guide [1] separates discovery from selection: readable answers, relevant titles, current facts, official brand information, and repeated measurement. BLUF serves readers; schema and llms.txt are not guarantees. Its October–November, model-graded comparison of roughly 760 answers/3000 pages found direct answers on 54% of cited versus 22% of skipped pages; best-answer pages were cited 71% versus a 48% list average. These are observations, not promised treatment effects.

This is a commentary with checks of the underlying studies, not a translation. My central question for a publisher is practical: can someone with a specific problem find a passage that answers it, and independently check the supporting facts?

![Little M separates finding a document from choosing evidence that answers the question](../../assets/images/ahrefs-chatgpt-citations-data-reading-guide-fig-01.png)

## Can the page be read before its answer is evaluated?

OpenAI documents separate purposes for OAI-SearchBot, GPTBot and ChatGPT-User: search discovery, potential training-data collection and user-triggered visits [2]. Search access and training permissions should therefore be considered separately. A user-triggered fetch is not evidence of persistent search inclusion.

I would save a normal HTTP response, check whether the heading and answer exist in its HTML, then inspect robots rules and CDN/WAF events. A working browser view proves that browser's rendering path works; it does not prove a crawler received the same content.

Keep three records separate: a server request, a returned search result and a citation in the final answer. Each supports a different claim. Changing a local request's User-Agent can test response behavior, but cannot establish that an authentic OpenAI crawler visited; use logs and official IP information for that check.

## A useful title makes a promise the page must keep

Ahrefs' separate 1.4-million-prompt study associated citations with titles that were semantically closer to questions and expanded searches [3]. OpenAI also describes rewriting questions into targeted searches [4]. My reading is simple: describe the actual problem in the title and supply the promised evidence in the body.

Consider an invented example: “Can an 8 GB Mac transcribe a Chinese meeting offline?” communicates hardware, task and privacy requirements. “Reinventing voice workflows” does not. The answer should identify model and hardware versions, recording length, connectivity, failures and limitations. If no test was performed, distinguish the author's report from your own verification.

Brand facts deserve particular attention. A 4000-prompt study discussed by Ahrefs found official brand sites cited in 83% of answers to brand questions, and cited first in 70% [5]. That is not a claim about winning every category recommendation. I would prioritize clear pages for pricing, compatibility, refunds, data handling and integration limits before publishing another vague positioning page.

## How should BLUF, schema and llms.txt be prioritized?

Ahrefs' independent BLUF analysis covered 1900 questions across platforms. Among relevant pages,42% of both ChatGPT's cited and skipped groups answered immediately [6]. Citation placement near the top is a different measurement from whether moving an answer upward improves selection.

I still prefer an answer-first opening because it saves readers time. That editorial benefit does not establish a citation effect. Comparisons confined to already-discovered pages also leave the discovery effect unresolved.

The schema study followed 1885 pages adding JSON-LD and matched 4000 controls. Its matched difference-in-differences estimate for ChatGPT was+2.2%, statistically indistinguishable from zero [7]. That neither establishes a dependable short-term gain nor proves universal ineffectiveness. My recommendation is accurate markup that agrees with visible facts, without invented reviews or qualifications.

The llms.txt study covered 137210 sites, approximately 38000 with valid files;97% of those files received no requests during May 2026 [8]. The denominator matters: this does not mean 97% of all websites were ignored by AI. I would inspect actual usage before investing, particularly when the file serves coding-assistant users. A fetch still does not prove influence on citations.

![Little M places a readable answer first while treating BLUF, schema and llms.txt as tools with different jobs](../../assets/images/ahrefs-chatgpt-citations-data-reading-guide-fig-02.png)

## Read the evidence without reversing its meaning

The original direct-answer percentages describe P(answer present | cited or skipped), not P(cited | answer present). Their 32-percentage-point difference is arithmetic; it cannot determine a site's improvement after editing. We recomputed aggregate arithmetic only, without running a ChatGPT citation experiment.

Also separate association from intervention. Topic, publishing resources and brand recognition may affect both page characteristics and citation outcomes. Matching controls is stronger than an unadjusted correlation, but still requires attention to group selection, trends and observation windows.

A separate analysis of approximately 17 million citations found ChatGPT's cited URLs were published 458 days more recently on average than organic Google results [9]. That does not imply immediate citations for a new page, and it is not an update interval. My recommendation is to document changed facts and their evidence, rather than merely replacing a date.

Ahrefs sells monitoring and auditing products. Its product walkthroughs clarify its workflow, but using those products is not a prerequisite for checking a page. Keep methods, raw responses, logs and repeated observations wherever practical.

Here, a citation means a source link in the answer. A brand name appearing without that link belongs in a separate mention metric.

## A workable observation plan

The following is my proposal, not a proven experimental schedule from the source. Start with a manageable set, perhaps 10 pages and 20 questions. Those counts control workload; they do not make a representative sample.

| Stage | Save | What it cannot establish alone |
|---|---|---|
| HTTP and content | Response, answer HTML, robots and blocking events | Index inclusion or citations |
| Retrieval | Actual query, returned URL, time and account environment | Final selection |
| Answer | Question, model/mode, search use, full citation URLs | Stable performance |
| Editing comparison | Exact change, timing, unchanged pages, repeated outcomes | Causation from one comeback |

If feasible, record a week of baseline observations, change one main factor and observe for several more weeks. Separate brand facts, general knowledge and comparisons. Record answers that never searched as a separate category, rather than treating every absence as a content failure.

Ahrefs followed approximately 37500 citations across five tools for 20 days;59% in its ChatGPT sample disappeared the next day [10]. A missing citation need not mean a deleted page, and a returning citation need not validate an edit.

I would track days cited within a rolling week, recurring coverage gaps and useful referral visits. Low-volume topics may remain inconclusive even after a month. Report that uncertainty rather than supplying a persuasive-looking percentage.

![Little M compares repeated observations and unchanged pages instead of declaring success from a single citation](../../assets/images/ahrefs-chatgpt-citations-data-reading-guide-fig-03.png)

## FAQ

### Does this commentary guarantee more citations?

No. It distinguishes evidence from proposed actions. We have not tested a before-and-after citation effect on this website.

### Should schema or llms.txt be deleted immediately?

My recommendation is to consider their actual users and maintenance cost. An uncertain citation payoff alone is not a reason to remove useful documentation, or to prioritize it ahead of readable, accurate answers.

### Does successful publication prove the optimization worked?

No. Publication and accessibility are delivery checks. ChatGPT citations are a separate external outcome requiring continued observation.

## Original and supporting sources

1. Original, Louise Linehan, December 8,2026: https://ahrefs.com/blog/how-to-get-cited-by-chatgpt/
2. OpenAI crawlers: https://developers.openai.com/api/docs/bots
3. Title and query relevance: https://ahrefs.com/blog/why-chatgpt-cites-pages/
4. ChatGPT Search: https://help.openai.com/en/articles/9237897-searching-the-web-with-chatgpt
5. Brand questions: https://ahrefs.com/blog/where-does-chatgpt-get-its-information/
6. BLUF: https://ahrefs.com/blog/bluf/
7. Schema: https://ahrefs.com/blog/schema-ai-citations/
8. llms.txt: https://ahrefs.com/blog/llmstxt-study/
9. Freshness: https://ahrefs.com/blog/do-ai-assistants-prefer-to-cite-fresh-content/
10. Stability: https://ahrefs.com/blog/how-stable-are-ai-citations/

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
