---
title: "iDoris e-Staff：12个AI角色，企业知识库怎样变成工作流？"
titleEn: "iDoris e-Staff: AI Roles, Knowledge and Pilot Boundaries"
description: "iDoris e-Staff把AI服务按市场推广、客服和内容制作组织成12个虚构角色，并分为Bot、Pilothouse和Agent24三档责任层级。本文核对官网与脚本，梳理企业知识库入职、六阶段GTM、人工审批和泰铢试点报价，核对前端组合价格，同时区分展示页、规划中的RSI与尚未验证的实际交付效果。"
descriptionEn: "Read iDoris e-Staff's 12 AI roles, company-knowledge onboarding, six-stage GTM workflow and estimated pilot fees, with clear limits on what we verified."
wechatTitle: "iDoris e-Staff：AI员工先读企业知识库"
wechatDigest: "从12个角色看知识库、责任层级与人工审批，核对试点报价，并区分页面承诺和实际交付。"
pubDate: "2026-12-14"
updatedDate: "2026-12-14"
category: "Tech-News"
tags: ["AI", "企业知识库", "AI Agent", "工作流", "GTM"]
heroImage: "../../assets/images/idoris-estaff-ai-team-knowledge-base-pilot-review-banner.jpg"
lastPublishedAt: "2026-12-14T13:55:42Z"
---

> **一句话结论**：iDoris e-Staff把AI服务组织成岗位、知识资源和审批流程；看懂它的关键，是明确每个角色能交付什么、读哪些资料，以及哪些决定仍由人批准。

e-Staff面向需要助理或缺少某个岗位的小团队，展示市场推广、客户服务和内容制作三组共12个AI角色。人物档案是虚构的，经验年限用来类比责任范围，不是模型拥有真实职业履历。

本文基于2026年12月14日的官网正文、角色数据和客户端脚本。费用与服务范围均按页面展示记录，不是第三方效果认证。本机没有运行其客户业务、调用模型或验证交付质量。

官网：https://e.idoris.ai/

## 三档“员工”，交付物有什么不同？

| 层级 | 页面对应产品 | 交付方式 | 展示试点月费 |
| --- | --- | --- | ---: |
| 实习生 | Bot | 一条清晰指令与一组工具处理重复任务，例外交给人 | ฿990 |
| 专员 | Pilothouse | 岗位技能、模板、示例与来源清单，由操作者启动、修改和验收 | ฿2,490 |
| 经理 | Agent24 | 对持续流程设置权限、预算、审批和企业知识库 | ฿5,900 |

单位均为泰铢/月，页面注明试点费用受范围影响。三个层级主要区分责任和工作方式，不只是给同一个聊天框换三个名字。例如，Pilothouse的资源包仍需要同事操作，不能把它理解为已经托管全部岗位工作。

页面还说明，Bot档全天接收、每月最多300次请求；专员档对应一个工作区与月度资源包更新。模型和工具额度需要在试点前界定，不能仅凭月费推断无限使用。

![小M把一次指令、岗位资源包和带审批的持续工作流放在不同责任层级](../../assets/images/idoris-estaff-ai-team-knowledge-base-pilot-review-fig-01.png)

## 入职材料为什么比角色头像更重要？

网站要求先确认企业名称、地址、业务、客户、产品优势与必读资料，再补齐核准来源、品牌规范、Logo、颜色、语气、限制和审批人。每个角色只读取获准使用的材料；过期或冲突的信息需要复核。

不同岗位需要不同知识。例如，线索助理Ice需要线索标准与有效套餐；设计角色Mint需要品牌素材和图片授权；研究角色Niran需要产品证据、替代方案与脱敏访谈。经理角色Mali还需要经营目标、资源容量、历史决定和审批政策。

这意味着知识库不只是把文件上传到一个目录。我的判断是，至少要给重要事实标注版本、负责人和可用范围，并让角色知道遇到冲突时找谁。否则，12个角色共享同一份过期价目表，只会把一个错误传播得更快。

![小M按岗位发放不同资料，冲突事实先交给负责人确认](../../assets/images/idoris-estaff-ai-team-knowledge-base-pilot-review-fig-02.png)

## 六阶段GTM怎样连成一条线？

页面的市场推广流程从S0到S5，既有执行步骤，也有停下来的条件：

| 阶段 | 主要角色 | 要解决的问题 |
| --- | --- | --- |
| S0 | Mali | 目标、企业事实、权限与品牌规则是否明确？ |
| S1 | Niran | 买方是否真的有这个问题，替代方案是什么？ |
| S2 | Beam与Mali | 选择哪个人群、信息、渠道和预算，何时停止？ |
| S3 | Mint与Ice | 准备海报，经人工批准后记录回复和首次实际试用 |
| S4 | Pim | 结果与异议是否支持继续，问题该退回研究还是交付？ |
| S5 | Mali | 是否有复用、付费与服务容量证据，需要修改还是申请扩展？ |

核心三人组合是Ice、Niran、Mali。页面明确：未加入其他角色时，渠道规划、海报制作和反馈分析要由客户团队承担。因此，选“核心三人”并不等于自动拥有六人整组的分工。

这条流程值得借鉴的地方，是把“做出素材”和“验证需求”分开。海报交付是中间产物，实际试用、复用与付费才是下一阶段的证据。团队也应保留“不继续”的选择，而不是每轮都默认加预算。

## ฿7,900核心组合，价格如何计算？

抓取到的Jina正文给出角色单价，客户端脚本还定义了组合报价。我们执行了下载脚本中经过检查的纯分组与计价部分，核对结果如下：

| 选择 | 前端计算结果 |
| --- | ---: |
| GTM核心三人逐个单价之和 | ฿9,380/月 |
| Ice、Niran、Mali核心组合 | ฿7,900/月 |
| GTM六人整组 | ฿13,870/月 |

网站说明，额外角色单独计价，Pilothouse托管、第三方订阅、定制集成和超额用量另行报价，页面本身不收款。上述数值是当日脚本的展示计算，不是我们支付过的账单，也不是未来合同的固定价格。

页面并列的人类工资来自参考资料，且对应更广泛的职责。把AI试点费与整个人类岗位月薪直接相减，不能得到真实节省额。更有用的比较是：同样一个明确任务，包含整理资料、启动、复核和返工后，花了多少时间、交付了什么。

## RSI现在到了哪一步？

页面把Agent24层的RSI明确写为“规划中”：从反馈提出修改，经过回测和人工批准后生效。它表达的是改进流程的方向，不是本次已经验证的自动进化系统。

一个可检验的做法，是保留当前版本、固定任务和验收规则，对新方案做小范围比较，再决定是否采用。我们此前对Gear的分析也讨论了任务反馈与候选筛选，但本页面没有因此自动获得Gear的实现或实验结果：https://blog.mushroom.cv/blog/gear-rsi-agent-harness-feedback-optimization-review/

![小M先比较新旧方案，再把变更交给人批准，未批准的方案留在试验区](../../assets/images/idoris-estaff-ai-team-knowledge-base-pilot-review-fig-03.png)

## 本次检查能说明什么？

本机缺少agent-reach，因此按素材允许的Jina Reader路径抓取正文，并直接读取HTML、角色数据、应用脚本和样式。页面图片已下载留存；人物素材未用于封面，封面复用主题匹配、通过验证的企业知识工作示意图。

离线检查确认了12个角色名称唯一、六个流程阶段、三档费用及三语角色字段；还检查了空选择、核心组合和整组计价。检查使用受限Node上下文和最小DOM替身，没有执行完整浏览器界面。

这些检查证明的是公开展示内容和部分前端计算。LINE或Telegram接入、模型调用、岗位协作、审批执行、知识库隔离、RSI及实际经营效果，均未在本次测试中验证。

对准备试点的团队，我建议先挑一个边界清楚的交付物，例如一张线索卡或一份竞品比较，确认资料负责人、人工验收和失败回退。把这条小链路跑通，再决定是否增加岗位，比一次把12个角色都加入需求更容易判断价值。

## 常见问题

### 页面上的12个人是真实雇员吗？

不是，网站明确标注为虚构角色档案。经验等级和人类薪资用于描述责任与提供参考，不是AI具备真实职业年资或能完全替代雇员的证明。

### 试点费包含全部模型、托管和第三方费用吗？

不能这样推断。额度需要在试点前确认，托管、第三方订阅、定制集成及超额用量另行报价。页面月费是受范围影响的估算，且该页面不收款。

### 本文验证了AI员工已经能自主运营公司吗？

没有。本次验证了网页内容与部分客户端计算，没有测试真实客户流程。页面保留人工审批，并将RSI列为规划；实际交付仍需单独验收。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: iDoris e-Staff packages AI services as roles, knowledge resources and approval-bound workflows. Evaluate what each role delivers, which company facts it may use and which decisions remain human-owned.

The website presents 12 fictional AI profiles across go-to-market, customer care and content production. Experience levels describe responsibility by analogy, rather than real employment histories.

This review records the public page, role data and client scripts retrieved on December 14, 2026. Fees and service descriptions are the site's statements, not independent proof of delivery. We did not run a customer workflow or call a model.

Website: https://e.idoris.ai/

## Three levels, three delivery patterns

| Level | Product label | Delivery pattern | Estimated monthly pilot fee |
| --- | --- | --- | ---: |
| Intern | Bot | A clear instruction and tools for repeatable tasks; exceptions reach a person | ฿990 |
| Specialist | Pilothouse | Role-specific skills, templates, examples and sources operated and reviewed by your team | ฿2,490 |
| Manager | Agent24 | A continuing workflow with permissions, budgets, approvals and company knowledge | ฿5,900 |

All figures are Thai baht per month and subject to scope. The tiers describe different responsibilities, not three interchangeable chat subscriptions. A specialist resource pack still requires an operator.

Bot intake is described as available around the clock with up to 300 requests monthly. The specialist tier lists one workspace and monthly resource updates. Model and tool quotas are agreed before a pilot, so the headline fee does not establish unlimited use.

![Little M separates a single instruction, a role resource pack and an approval-bound workflow](../../assets/images/idoris-estaff-ai-team-knowledge-base-pilot-review-fig-01.png)

## Company knowledge comes before the profile

Onboarding asks for company facts, customers, product strengths and required reading, followed by approved sources, brand rules, visual assets, restrictions and approvers. Role access is limited to permitted material; stale or conflicting facts need review.

Ice needs lead criteria and current offers. Mint needs authorized brand assets. Niran needs product evidence, alternatives and anonymized interviews. Mali also needs business goals, available capacity, past decisions and approval policy.

My practical conclusion is that a shared folder is insufficient. Important facts need an owner, version and permitted scope, with a clear conflict-resolution path. Giving many roles the same stale price list can multiply the error rather than improve the work.

![Little M distributes permitted knowledge by role and returns conflicting facts to an owner](../../assets/images/idoris-estaff-ai-team-knowledge-base-pilot-review-fig-02.png)

## A six-stage GTM loop

The published sequence starts by checking scope and authority, then researching buyers and alternatives. Next come audience, message, channel, budget and stop conditions. Approved artwork and outreach feed actual trial evidence; analysis routes problems back to research or delivery. Repeat use, paid orders and capacity inform proposals to change or expand.

The core trio is Ice, Niran and Mali. Planning, artwork and feedback analysis remain the customer's responsibility unless additional roles are selected. The trio therefore does not include every responsibility of the six-person GTM group.

The useful distinction is between making an artifact and validating demand. A poster is an intermediate output. Trials and repeat use provide different evidence, and a review should retain the option to stop.

## What does the core bundle cost?

The reader text lists role fees; the client script also defines bundle pricing. We executed the inspected grouping and pricing prefix with downloaded role data:

| Selection | Frontend calculation |
| --- | ---: |
| Individual fees for the GTM core trio | ฿9,380/month |
| Ice, Niran and Mali bundle | ฿7,900/month |
| All six GTM roles | ฿13,870/month |

Additional roles are priced separately. Hosting, third-party subscriptions, integration and extra usage are separately quoted. The page takes no payment. These are snapshot calculations, not invoices or fixed future contracts.

Human salary references cover broader responsibilities. Subtracting an AI pilot fee from a full employee salary does not establish savings. Compare a defined deliverable while including preparation, review and rework.

## Planned RSI needs its own evidence

The Agent24 tier explicitly describes recursive self-improvement as planned: feedback proposes changes for testing and human approval. We did not verify an implemented improvement loop.

A useful experiment would retain a baseline, fixed tasks and acceptance rules before comparing a candidate. Our Gear review discusses that method, but its implementation and results should not be attributed to e-Staff: https://blog.mushroom.cv/blog/gear-rsi-agent-harness-feedback-optimization-review/

![Little M compares a proposed change and waits for human approval before adoption](../../assets/images/idoris-estaff-ai-team-knowledge-base-pilot-review-fig-03.png)

## What our checks cover

The requested agent-reach skill and command were unavailable. We used the permitted Jina Reader route and fetched the HTML, role data, application script and stylesheet directly. Source images were saved. The cover reuses a verified, relevant enterprise-knowledge illustration rather than profile portraits.

Offline checks confirmed 12 unique roles, six stages, tier fees and three-language role fields, plus empty, core-bundle and full-group price calculations. They used a restricted Node context with a minimal DOM stub, not a full browser session.

We did not test live messaging integrations, model calls, collaboration, approval enforcement, knowledge isolation, RSI or business outcomes. A sensible pilot starts with one clear artifact, an information owner, a reviewer and a fallback. That is easier to evaluate than assembling every role at once.

## FAQ

### Are these twelve real employees?

No. The website labels the profiles fictional. Experience and salary comparisons describe scope and reference jobs; they do not prove equivalent capability or employee replacement.

### Does the fee include every operating cost?

No such assumption is supported. Quotas require scoping, while hosting, subscriptions, custom integrations and extra usage are separately quoted. The page presents pilot estimates and does not collect payment.

### Did this review verify autonomous business operation?

No. It checked public descriptions and client-side calculations. Human approval remains part of the proposed workflow, RSI is marked planned, and delivery quality needs separate acceptance tests.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
