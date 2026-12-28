---
title: "OpenHack：本地安全审查，源码仍可能出机"
titleEn: "OpenHack: Local Security Review and Data Boundaries"
description: "OpenHack 把安全审查记录、发现与配置保存在本机，但模型供应商仍会处理所需源码片段。本文核对官方仓库、v2.1.1发布信息和固定版本文档，拆解本地与离线、AI发现与运行证据、开源与推理成本、AGPL与历史MIT版本的区别，为团队评估源码审查工具提供数据治理和整改记录框架。"
descriptionEn: "Review OpenHack's local storage, provider data flow, source-finding evidence, cost controls and AGPL licensing through a static, defensive engineering assessment."
wechatTitle: "OpenHack：本地审查的数据边界"
wechatDigest: "核对本地存储、源码出机、审查证据和版本许可，讲清团队选型需要确认的工程边界。"
pubDate: "2026-12-28"
updatedDate: "2026-12-28"
category: "Tech-News"
tags: ["OpenHack", "代码审查", "数据隐私", "coding agent", "开源工具"]
heroImage: "../../assets/images/code-review-graph-tirth8205-blast-radius-token-reduction-banner.jpg"
lastPublishedAt: "2026-12-28T01:11:04Z"
---

> **一句话结论**：OpenHack 是把安全审查与发现管理放在本机的 AI 工具，但“本地”不等于源码不出机，也不等于审查结论已经被运行证实。团队评估时，应先确认数据流、证据等级、费用与版本许可。

它让开发者在浏览器或终端查看项目审查记录、发现、备注和处理状态。官方仓库为 openhackai/OpenHack；当前主线采用 AGPL-3.0-only，而不是把历史 MIT 许可延续到所有新版本。

官方仓库：https://github.com/openhackai/OpenHack
版本页面：https://github.com/openhackai/OpenHack/releases/tag/v2.1.1

本文以 2026-12-28 可见的主线提交 4204fad 为文档快照，核对 README、package.json、许可文本与发布元数据。静态资料核对，未安装或运行，未调用模型验证；没有执行扫描、访问测试目标、运行 Agent 或获取漏洞验证材料。

## OpenHack 是哪一种工具？

README 描述了源码审查与独立的动态安全测试两类能力。前者读取代码、组织审查并汇总发现；后者面对运行中的应用，性质和风险边界不同。本文讨论本地工具的数据管理、源码审查结论与团队选型，不展开主动测试的操作流程。

这个区别首先影响证据解读。官方明确说，源码审查读取项目代码，不执行或修改代码；其发现来自 AI 对源码的判断，不能据此认定已经发生运行时利用。界面里的确认状态，仍需放回具体审查方法中理解。

还要区分产品。README 将企业版 OpenHack Pro 的业务影响评估、自动修复和 Slack 等能力列为独立产品；搜索结果中的 openhackai/cli 又是面向云平台的另一个仓库。不能把它们的数据路径、账号条件和功能表合并成一个“免费本地版”。

## “本地”到底指哪些数据，哪些仍可能出机？

官方文档说，扫描历史、发现、备注和设置保存在本地工作区；所需源码片段与路径则会交给选定的 AI 供应商处理。因此，“报告在本地”和“分析完全离线”是两个问题。

| 数据或环节 | 文档说明 | 团队应确认的事项 |
| --- | --- | --- |
| 历史记录、发现与备注 | 保存在本地工作区 | 谁能读磁盘、备份保留多久 |
| 源码片段及路径 | 可能发给模型供应商 | 代码分类、供应商处理与保留政策 |
| 模型凭据 | credentials.json 中明文保存，支持时限制为所有者访问 | 文件权限、备份范围与密钥轮换 |
| 忽略规则 | 尊重 .gitignore、.openhackignore，并跳过部分敏感目录 | 规则是否覆盖本项目的实际敏感文件 |
| 本地看板 | 文档称默认只监听回环地址 | 远程桌面、转发与团队共享另行评估 |

“所有者可读”是文件访问控制，不是凭据已经加密；忽略常见敏感路径，也不等于自动理解公司的数据分级。某个源码文件即便没有密钥，仍可能包含尚未公开的业务规则、客户字段或内部系统地址。

README 还提到 OpenAI API 请求设置 store: false，但这不能代替对具体供应商合同、日志和保留条件的确认，更不能推成所有供应商都零保留。自定义模型服务同样要核对部署位置与日志策略。

![本地工作区保存记录，模型供应商可能接收源码片段，数据治理需要分别核对](../../assets/images/openhack-local-security-review-data-boundaries-fig-01.jpg)

图示为 Mycelium Protocol 根据文档绘制的数据关系，不是实测网络抓包或隔离验证结果。封面为既有代码关系主题视觉素材，也不是 OpenHack 的产品截图。

## “Validated”能否直接进入修复结论？

不能只看一个标签。源码分析可能缺少部署配置、调用约束、访问控制上下文或运行环境。审查者应知道结论对应哪个提交、哪个文件、什么前提，以及还有哪些未确认信息。

README 允许筛选已确认发现，也强调 partial 表示还有未完成的审查工作。部分结果可供人工使用，但“本轮没有返回高风险发现”与“整个代码库已检查且没有问题”不是同一句话。

团队可以采用更明确的记录方式：保留“源码观察”“人工待确认”“已接受整改”“修复后复核”等状态，而不是让模型置信度代替责任人的判断。给每条记录关联提交版本、代码位置、相关上下文、负责人和未检查范围。

Mycelium Protocol 更看重的是整改链条是否可追踪。修复合并后，应由现有开发流程检查相关功能、权限和回归行为，并把结果回填到记录中。关掉一条工单本身不构成修复有效的证据。

![源码观察、人工判断和修复记录分别保存，审查标签不自动升级为运行时证据](../../assets/images/openhack-local-security-review-data-boundaries-fig-02.jpg)

## 开源是否意味着没有推理费用？

不意味着。OpenHack 连接外部模型供应商或已有订阅，模型调用的计费与软件许可是两层关系。兼容某个接口，也不代表所有模型都提供足够的工具能力、稳定性或相同价格。

README 写明，已知模型单价时，审查会按支出上限停止，默认值为 50 美元；订阅及未定价模型的成本可能显示 unknown。因此不能把界面上的预算数字理解成覆盖全部供应商、订阅、并发和外部资源的统一财务保证。

对团队更有用的做法，是把预算记录与供应商账单分开：注明价格来源、估计范围和未计入项。文档中的估算成本是管理信息；它既不代表安全覆盖率，也不能拿来证明不同工具之间的单位效果。

本文没有测试模型兼容性、工具调用、计费精度、耗时或发现率。README 链接到的基准也未在这里复现，不能据此写成“我们验证了排名第一”。

## v2.1.1、当前主线和旧 MIT 版本怎么区分？

本次查看到的最新 GitHub release 为 v2.1.1，发布时间是 2026-12-18；当前主线 package.json 的版本字段也是 2.1.1。但版本号相同，不证明主线所有后续提交都包含在那个已发布归档里。

因此，本文关于数据处理与功能的描述以固定主线 README 为准，发布包信息则只用于核对版本与平台清单。发布页列有 macOS 的 ARM64、x64，以及 Linux 的 ARM64、x64 四个归档，不能把这份清单当成本机安装、签名或兼容性已经验证。

README 另称 Windows 通过 WSL 2 使用，原生 Windows 下载仍待签名安排；Linux 构建需要 glibc，不支持 Alpine/musl。这些是当前文档要求，本次没有在任何平台运行安装包。

许可也应锁定版本。当前 package.json 标为 AGPL-3.0-only，根目录有相应许可文本；v2.0.0 标签下的 LICENSE 则确实是 MIT。旧版本保留原许可，不表示可以把新版本描述为 MIT。

再分发、修改后提供网络服务以及第三方组件各有需要核对的条款。评估记录应保存所用提交、对应许可及组件声明，而不是只截取 GitHub 的许可徽章，也不应把 AGPL 简化成“任何内部使用都要公开全部公司源码”。

![本地开源应用、模型服务与企业云产品分别对应版本、费用和数据条件](../../assets/images/openhack-local-security-review-data-boundaries-fig-03.jpg)

## 团队可以借鉴哪些工程设计？

第一是持久化的人工作业记录。把发现、处理状态与项目版本关联起来，有助于避免每轮审查都产生一批脱离历史的结论。重复出现的发现应说明是代码回归、上下文改变，还是此前判断需要修正。

第二是显式表达不完整性。覆盖缺口、失败的审查任务、未知成本和待确认信息，应与已经得到的结论一起展示。一个诚实的“未完成”，比没有依据的全绿状态更有利于安排开发工作。

第三是拆开本地体验与外部依赖。工具可以在本机保存状态，但模型处理、更新检查、匿名遥测与可选账号功能仍有各自边界。README 描述了安装和更新事件以及关闭遥测的选项；这不应与模型供应商收到的源码混为一条数据流。

这篇文章可作为选型讨论清单：团队能接受哪些代码离开设备，谁拥有整改决定权，怎样保存证据与未完成项，以及具体版本的许可是否符合使用方式。它不替代对产品实际行为和供应商条款的独立确认。

## 常见问题

### OpenHack 的本地版本是否完全离线？

不是默认如此。官方说明记录与设置保存在本地，但审查所需源码片段和路径会交给选定模型供应商。数据保留条件仍需按具体供应商与部署方式确认。

### 源码审查确认的发现是否等于漏洞已经被运行证实？

不等于。README 明确区分 AI 源码审查与运行时证据。团队应保留版本、前提、覆盖缺口及人工判断，不能仅凭标签认定实际影响或修复已经有效。

### OpenHack 现在还是 MIT 许可吗？

本次固定主线的包元数据标为 AGPL-3.0-only；v2.0.0 标签的许可文本为 MIT。应按实际采用的版本核对许可，不能把历史 MIT 条款套到整个新主线上。

## 一手资料与相关阅读

固定版本：https://github.com/openhackai/OpenHack/tree/4204fad3a37d3714e378f8d6c07e3db4c98c54e6
使用与数据说明：https://github.com/openhackai/OpenHack/blob/4204fad3a37d3714e378f8d6c07e3db4c98c54e6/README.md
当前许可：https://github.com/openhackai/OpenHack/blob/4204fad3a37d3714e378f8d6c07e3db4c98c54e6/LICENSE
历史许可：https://github.com/openhackai/OpenHack/blob/v2.0.0/LICENSE
另一个云平台 CLI：https://github.com/openhackai/cli
代码关系与审查范围：https://blog.mushroom.cv/blog/code-review-graph-tirth8205-blast-radius-token-reduction/

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: OpenHack keeps security-review records on your computer, but local storage does not establish offline analysis or runtime proof. Evaluate provider data flows, evidence quality, costs and version-specific licensing before adopting it.

The application presents projects, findings, notes and review status through a browser or terminal. Its repository is openhackai/OpenHack. The current main branch declares AGPL-3.0-only; historical MIT terms do not automatically extend to later revisions.

Repository: https://github.com/openhackai/OpenHack
Release: https://github.com/openhackai/OpenHack/releases/tag/v2.1.1

This is a static review of main commit 4204fad as available on December 28, 2026. We read the README, package metadata, licences and release metadata. We did not install or run the project, call models, execute scans, contact testing targets, run agents or retrieve exploit-validation material.

## What kind of product is OpenHack?

The README distinguishes source review from a separate active-testing capability for running applications. Their methods and evidence boundaries differ. This article covers defensive product evaluation, data governance and source-finding review, without operational instructions for active testing.

For source review, the documentation says project code is read rather than executed or modified. Findings are AI assessments of source and do not establish successful runtime exploitation. A confirmation label must be interpreted in the context of the method that produced it.

Product boundaries matter too. The README describes OpenHack Pro's business-impact analysis, automatic fixes and Slack integration as separate enterprise features. The openhackai/cli repository serves the cloud platform. These products should not be combined into one free local feature or privacy promise.

## Which data stays local, and which can leave?

Official documentation says scan history, findings, notes and settings live in a local workspace. Necessary source excerpts and paths are processed by the selected AI provider. Local reports and offline analysis are different properties.

| Item | Documentation description | Adoption question |
| --- | --- | --- |
| Review history and findings | Local workspace | Who can access the disk and backups? |
| Source excerpts and paths | Sent as needed to the provider | Which code categories and retention terms are acceptable? |
| Credentials | Plaintext credentials.json, owner-only where supported | How are permissions, backups and key rotation handled? |
| Exclusions | Ignore files and common sensitive-path exclusions | Do the rules cover this project's actual sensitive material? |
| Dashboard | Documented loopback-only listener | Are forwarding or shared-access arrangements separately reviewed? |

Owner-only permissions are access controls, not encryption. A file can also contain sensitive business rules or customer structure without containing a recognizable API secret. Common-path exclusions do not replace an organization's data classification.

The README says OpenAI API requests use store: false. That does not substitute for reviewing provider-specific contracts, logs and retention conditions, nor establish zero retention across every provider. Custom endpoints require the same attention to deployment location and logging.

![Local records, provider processing and organizational data governance are distinct boundaries](../../assets/images/openhack-local-security-review-data-boundaries-fig-01.jpg)

This original Mycelium Protocol diagram summarizes documentation; it is not a network capture or an isolation test. The cover is existing code-relationship artwork rather than an OpenHack screenshot.

## Does a validated label settle the finding?

A source review may lack deployment configuration, calling constraints, authorization context or runtime conditions. Reviewers need the exact revision, location, assumptions and missing information behind a conclusion.

The README allows filtering confirmed findings and explicitly distinguishes partial scans from completed work. Partial results can still be useful, but no returned high-severity result is not equivalent to a fully examined, clean codebase.

A defensive team can keep explicit states such as source observation, awaiting human confirmation, accepted remediation and post-fix review. Associate each item with a commit, context, owner and coverage gaps rather than replacing accountability with model confidence.

The useful engineering outcome is a traceable remediation record. Existing development checks should assess relevant functionality and access behavior after a fix, with results attached to the record. Closing a ticket alone does not demonstrate an effective fix.

![Source observations, human decisions and remediation evidence remain separate records](../../assets/images/openhack-local-security-review-data-boundaries-fig-02.jpg)

## Does open source mean zero inference costs?

No. External model services or existing subscriptions have their own billing arrangements. Software licensing and inference charges are separate. Interface compatibility also does not establish equal capability, reliability or pricing across models.

The README describes a default USD50 spend limit when model prices are known. Subscriptions and unpriced models can show unknown costs. A displayed budget is therefore not a universal financial guarantee covering every provider and external resource.

Record price sources, estimation scope and excluded costs separately from provider invoices. Estimated spend does not measure security coverage or establish comparable effectiveness between tools.

We did not test model compatibility, tool calls, accounting accuracy, latency or detection rates, and did not reproduce the linked benchmarks. Repository ranking language is not an independently verified result here.

## How do main, v2.1.1 and historical MIT differ?

The latest listed release observed was v2.1.1, published December 18, 2026. Main package metadata also reports 2.1.1, but matching version strings do not prove later main commits are present in an older release archive.

Feature and data-handling descriptions here refer to the pinned main README. Release metadata lists four archives: macOS ARM64 and x64, and Linux ARM64 and x64. That inventory does not establish local installation, signature verification or compatibility testing.

The README describes Windows use through WSL2, with native downloads deferred pending signing arrangements. Linux requires glibc and does not support Alpine/musl. We did not execute packages on any platform.

Current package metadata declares AGPL-3.0-only and the root contains the corresponding licence. The v2.0.0 tag's LICENSE is MIT. Older revisions keep their terms; that does not make the current main branch MIT.

Review the actual revision, licence and third-party notices for distribution, modifications and network-service use. Do not rely solely on a repository badge, or reduce AGPL to a claim that every internal use requires publishing all company source.

![The local application, model service and hosted products have separate licensing, billing and data terms](../../assets/images/openhack-local-security-review-data-boundaries-fig-03.jpg)

## What engineering ideas are worth borrowing?

Persist human-owned review history alongside project revisions. Repeated findings should explain whether code regressed, context changed or a previous judgment was revised, rather than appearing as disconnected new warnings every time.

Make incomplete work explicit. Coverage gaps, failed review tasks, unknown costs and unresolved assumptions should be visible with the useful findings. An honest incomplete status supports better planning than an unsupported all-green summary.

Separate the local experience from external dependencies. Model processing, update checks, anonymous telemetry and optional account features each have their own data paths. The README describes install/update telemetry and opt-out options; those events should not be conflated with source sent to a model provider.

Use these points for an adoption discussion: acceptable code disclosure, ownership of remediation decisions, durable evidence and gaps, and the exact revision's licence. This static review does not replace confirmation of product behavior or provider terms.

## FAQ

### Is the local application completely offline?

Not by default. The documentation says records and settings stay local, while necessary source excerpts and paths go to the selected AI provider. Retention conditions depend on that provider and deployment.

### Does a confirmed source finding establish runtime impact?

No. The README distinguishes AI source review from runtime evidence. Preserve revisions, assumptions, coverage gaps and human decisions rather than inferring impact or effective remediation from a label alone.

### Is OpenHack still MIT-licensed?

The pinned main package metadata declares AGPL-3.0-only. The v2.0.0 tag's licence is MIT. Check the revision actually being adopted instead of applying historical MIT terms to the current main branch.

## Primary sources and related reading

Pinned source: https://github.com/openhackai/OpenHack/tree/4204fad3a37d3714e378f8d6c07e3db4c98c54e6
README and data handling: https://github.com/openhackai/OpenHack/blob/4204fad3a37d3714e378f8d6c07e3db4c98c54e6/README.md
Current licence: https://github.com/openhackai/OpenHack/blob/4204fad3a37d3714e378f8d6c07e3db4c98c54e6/LICENSE
Historical licence: https://github.com/openhackai/OpenHack/blob/v2.0.0/LICENSE
Separate cloud-platform CLI: https://github.com/openhackai/cli
Code relationships and review scope: https://blog.mushroom.cv/blog/code-review-graph-tirth8205-blast-radius-token-reduction/

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
