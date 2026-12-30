---
title: "Decepticon：红队智能体的版本现状与审计边界"
titleEn: "Decepticon: Release Status and Audit Boundaries"
description: "Decepticon是BitterSecurity开源的自主红队智能体。本文静态核对Apache 2.0许可、已发布Python版本与Rust/Quantum迁移、桌面预览和移动端路线图，区分多智能体架构、沙箱描述与实际安全证据，并提出适合评审者保存的授权、版本和结果记录，不提供攻击操作教程。"
descriptionEn: "A static review of Decepticon: published Python versus Rust migration, preview status, provider boundaries and evidence records for defensive governance reviews."
wechatTitle: "Decepticon：先分清版本与审计边界"
wechatDigest: "核对红队智能体的发布状态、数据边界与审计证据，区分源码、预览和实际交付。"
pubDate: "2026-12-30"
updatedDate: "2026-12-30"
category: "Tech-News"
tags: ["Decepticon", "AI Agent", "安全治理", "开源工具", "MCP"]
heroImage: "../../assets/images/harness-adapters-in-loop-rl-tool-governance-banner.jpg"
lastPublishedAt: "2026-12-30T01:41:31Z"
---

> **一句话结论**：Decepticon是面向红队评估的开源自主智能体；读这个项目，首先要分清已发布版本、迁移中的源码和网站预览，再判断授权范围、数据去向与审计证据是否足够。

项目由BitterSecurity维护，根目录采用Apache 2.0许可。本次核对固定在2026年12月30日读取的提交 `4a2fe170dc0569b2229fe95cee30b06531297c57`，资料范围是README、根许可证和工作区元数据。

官方仓库：https://github.com/BitterSecurity/Decepticon

这是静态资料核对，未安装或运行项目，未调用模型验证，未执行攻击、扫描、漏洞复现、基准测试或任何目标系统交互。本文面向项目观察与防御治理评审，不是部署或攻击操作教程。

## Decepticon的“自主”描述了什么？

README把Decepticon定位为自主红队智能体，描述了多个专用智能体、模型网关、持久会话及执行环境。这说明项目的产品目标超出一次问答：它希望把较长的安全评估活动组织成有状态的系统。

这些都是项目方的架构和能力描述。读取文档可以确认作者如何定义系统，不能确认某项能力在特定版本、模型和环境中已经可靠实现，也不能据此证明结果正确或环境隔离有效。

这里值得借鉴的工程问题是：当一个任务跨越多轮交互，评审者还能否回答“使用哪个版本、依据哪份授权、产生哪份证据、由谁确认结果”？这类可追溯性，同样适用于处理敏感数据的企业智能体。

素材中的“+2514”没有附时间窗口和统计口径。本次不将它认定为总星标、单日新增或能力指标；仓库热度与任务质量是不同的信息。

## 哪些已经发布，哪些还在迁移？

当前README很明确地区分了几种状态。以下是该固定提交的文档陈述，不是我们安装后的验证结果。

| 层面 | README或元数据所述状态 | 阅读时应保留的区别 |
|---|---|---|
| 已发布版本 | README以v2.2.2说明Python CLI与Compose栈 | 源码合并不会自动更新已安装的软件 |
| 当前主分支 | Rust移植与Quantum Agent运行时迁移正在进行 | 主分支状态不等于已发布版本具备同样行为 |
| 桌面端 | Tauri工作壳已有源码，尚未进入安装器；当前开源运行时尚未完成该壳的接待交互和运行授权 | 工作壳和网站演示不能当成完整交付 |
| 移动端 | README称公共源码尚未开始，未提供移动端仓库 | 路线图没有给出可依赖的上线日期 |
| 工作区 | 根项目标为2.2.2.dev0，Python要求为3.13及以上，工作区划分为三个包 | 根工作区开发版本不是三个包的统一正式发布证明 |

![三个并列卡片区分已发布版本、迁移中的主分支和产品预览，说明它们不是同一交付状态](../../assets/images/decepticon-release-status-governance-review-fig-01.jpg)

版本迁移本身并不罕见。真正容易引发误解的是把不同层面的资料拼成一份“现在就能用”的清单：旧版安装说明、主分支的新能力和网站截图可能分别成立，却不属于同一个交付物。

对评审者更有用的读法，是把发布版本和源码提交分别记录，再让每个功能陈述注明所属状态。这样下一次文档更新时，就能判断改变的是计划、实现还是发布，而非重新猜测整个项目。

## 本地部署、沙箱和数据边界怎样分别理解？

README介绍了管理与执行环境的分隔，也列出了模型提供方及本地模型选项。本文没有检查运行中的网络、权限或数据流，因此只把它们视为设计描述，不作隔离强度判断。

需要分开看三件事：软件在哪里运行、模型请求发送到哪里、证据与日志保存在哪里。代码部署在自己的机器上，并不意味着所选模型或其他服务也在本地；提供本地选项，也不意味着每个配置都默认采用它。

同样，文档中的“沙箱”和网络分隔描述，不能单独证明宿主机权限、外部访问或日志中的敏感信息已经受到充分约束。是否满足某个组织的数据要求，需要该组织已有的配置审查和安全证据，本文没有完成这些验证。

![软件位置、模型请求去向和证据存储是三个独立问题，任何一项都不能代表另外两项](../../assets/images/decepticon-release-status-governance-review-fig-02.jpg)

开源许可回答的是代码授权问题，也不等于全部模型服务、运行成本和关联依赖都免费或采用同一许可。本次只核对了项目根许可证，没有完成依赖与服务条款的逐项审查。

## 评审记录怎样避免只剩一份漂亮报告？

README要求活动以操作者批准的目标和RoE开始。RoE即约定的参与规则；文档中的这一要求，与具体部署是否真正遵守规则，仍是两类证据。

下面是Mycelium Protocol提出的文档评审记录方式，不是Decepticon现有字段清单，也不是对自主执行系统的实现建议。

| 记录对象 | 评审者应能查到的信息 | 它解决的问题 |
|---|---|---|
| 授权记录 | 批准人、授权对象、范围、有效时间和对应文件 | 某份结果究竟属于哪次已批准活动 |
| 版本记录 | 发布标识、源码提交、配置摘要和模型提供方身份，排除密钥 | 结论针对哪个具体交付与数据边界 |
| 结果记录 | 证据引用、作者判断、人工复核意见和后续处理状态 | 模型生成的解释是否获得了独立确认 |

![授权记录、版本记录和结果记录组成可追溯的评审档案，图示为本文建议而非已实现功能](../../assets/images/decepticon-release-status-governance-review-fig-03.jpg)

关键不在于多写几列，而在于保存不同来源的判断。模型给出的描述、系统保存的事实与评审人员确认的结论，应当能分别辨认；“报告已生成”只说明有了一个产物，不等于发现已经确认或问题已经处理。

这也决定了怎样阅读项目中的基准宣传。即使作者公开了任务成绩，读者仍需要知道版本、任务边界和判定方法；有限任务集的成绩不能自动转成真实环境的可靠性承诺。本文没有执行或独立复现项目的任何基准。

## 从这个仓库可以学到什么？

对一般Agent工程，Decepticon最值得观察的是有状态系统的交付问题：文档、运行时、客户端和发布包可能以不同速度演进。把“已有源码”“进入发布”“完成验证”分开表达，比把所有路线图内容并列为功能更有用。

对防御治理评审，起点则是保留明确的版本和授权档案，再区分作者声称、静态可见事实与已有独立证据。本文的结论止于文档分析：项目具备值得研究的工程结构，但本次资料不能证明自主执行的有效性、安全性或产品完整度。

已有相关方法讨论：https://blog.mushroom.cv/blog/quantdinger-ssrn-forecast-audit-engineering-review/

## 常见问题

### Decepticon现在已经完整迁移到Rust了吗？

本次固定提交的README仍将Rust与Quantum Agent迁移列为进行中，并区分当前主分支与已发布v2.2.2的Python路径。不能把主分支变更直接当成已安装版本的能力。

### 网站上的桌面界面是不是已经发布的应用？

README明确把网站预览和开源安装器分开，并说明桌面工作壳尚未进入安装器，相关运行时交互仍有限制。本文没有安装应用，也没有验证其实际交互。

### 开源且可以本地部署，就说明所有数据都不出机器吗？

不能这样推断。模型提供方、其他服务和证据存储各有自己的数据边界；本次只做静态文档核对，没有验证真实数据流，也没有作出隐私或隔离保证。

固定版本README：https://github.com/BitterSecurity/Decepticon/blob/4a2fe170dc0569b2229fe95cee30b06531297c57/README.md

根许可证：https://github.com/BitterSecurity/Decepticon/blob/4a2fe170dc0569b2229fe95cee30b06531297c57/LICENSE

工作区元数据：https://github.com/BitterSecurity/Decepticon/blob/4a2fe170dc0569b2229fe95cee30b06531297c57/pyproject.toml

封面复用已有合格的容器与边界主题艺术图，并非项目界面；三张正文图为本文原创静态示意，不是运行截图或安全测试结果。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Decepticon is an open-source autonomous red-team agent. A useful review starts by separating its published release, migrating source branch and site preview, then examining authorization, data boundaries and evidence records.

BitterSecurity maintains the project under an Apache 2.0 root license. This review is pinned to commit `4a2fe170dc0569b2229fe95cee30b06531297c57`, read on December 30, 2026. Its scope is the README, root license and workspace metadata.

Repository: https://github.com/BitterSecurity/Decepticon

This is a static document review. We did not install or run the project, call a model, conduct scanning, exploit reproduction, benchmarks or any interaction with a target system. The article covers project status and defensive governance rather than deployment or attack procedures.

## What does Decepticon mean by autonomous?

The README describes multiple specialist agents, a model gateway, persistent conversations and an execution environment. Its product goal therefore extends beyond a single response: the authors describe a stateful system for longer security assessment activities.

These remain author descriptions. Reading documentation establishes how the project defines itself; it does not establish reliable behavior for a particular release, model and environment, or prove the correctness of results and the effectiveness of containment.

A transferable engineering question is whether reviewers can identify the release, authorization record, evidence and person responsible for confirming a result after several rounds of interaction. This question also applies to enterprise agents handling sensitive information.

The supplied “+2514” has no time window or measurement definition. We do not interpret it as total stars, daily growth or a capability metric. Repository attention and task quality measure different things.

## What has shipped, and what is still migrating?

The pinned README distinguishes several states. The following table records its statements, not installation results from this review.

| Layer | Documented state | Distinction to preserve |
|---|---|---|
| Published release | The README uses v2.2.2 to describe the Python CLI and Compose stack | A source merge does not update installed software |
| Current main | Rust port and Quantum Agent runtime migration are in progress | Main-branch behavior is not automatically released behavior |
| Desktop | A Tauri work shell exists in source but is not in the installer; intake interaction and run authorization from that shell remain incomplete in the current OSS runtime | A shell or website demonstration is not a completed delivery |
| Mobile | The README says work has not started in the public tree and no mobile repository is provided | The roadmap is not an availability date |
| Workspace | The umbrella project is 2.2.2.dev0, requires Python 3.13 or later and groups three packages | The workspace development version is not evidence of one synchronized package release |

![Published release, migrating main and product preview are three different delivery states](../../assets/images/decepticon-release-status-governance-review-fig-01.jpg)

Migration is ordinary software work. The confusing step is combining an older release guide, new main-branch capabilities and a website screenshot into one list of features available now. Each statement may be accurate while referring to a different deliverable.

For review records, identify the release and source commit separately, and attach each capability statement to its documented state. A later update can then be understood as a change in plans, implementation or delivery.

## How do local hosting, sandboxing and data boundaries differ?

The README describes separation between management and execution environments and lists hosted model providers as well as local model options. We did not inspect running networks, permissions or data flows. These are design descriptions, not verified containment properties.

Software location, model-request destination and evidence storage are separate questions. Hosting code on an owned machine does not place every selected model or service there. Providing a local option does not establish that every configuration uses it.

Likewise, sandbox and network-separation descriptions alone do not establish adequate host permissions, external-access constraints or handling of sensitive logs. A specific organization's requirements need its own configuration review and existing security evidence; this article has not supplied that validation.

![Software hosting, model-request destinations and evidence storage have separate boundaries](../../assets/images/decepticon-release-status-governance-review-fig-02.jpg)

The open-source license addresses code permissions. It does not make every model service, runtime expense or dependency free or subject to one license. Only the project's root license was checked; this is not a dependency or service-terms audit.

## What should remain after the report is generated?

The README requires operator-approved targets and rules of engagement, or RoE. That requirement is documentary evidence of the intended process. Evidence that a particular deployment followed it is a separate matter.

The following is Mycelium Protocol's proposal for document-review records. It is not a list of implemented Decepticon fields or an implementation design for autonomous execution.

| Record | Information a reviewer should be able to identify | Question it answers |
|---|---|---|
| Authorization | Approver, authorized subject, scope, validity period and source document | Which approved activity does this result belong to? |
| Version | Release identifier, commit, configuration summary and model-provider identity, excluding secrets | Which delivery and data boundaries does the conclusion concern? |
| Outcome | Evidence references, author interpretation, human review and follow-up status | Has a generated interpretation received independent confirmation? |

![Authorization, version and outcome records form a review archive; this is the article's proposal](../../assets/images/decepticon-release-status-governance-review-fig-03.jpg)

The point is to retain the origins of judgments. Model-generated descriptions, recorded facts and reviewer-confirmed conclusions should remain distinguishable. A generated report is an artifact; its existence does not establish a confirmed finding or completed remediation.

The same distinction applies to benchmark publicity. Even a public author score needs release identity, task boundaries and judgment criteria. Results on a finite task set do not automatically establish real-environment reliability. No project benchmark was executed or independently reproduced here.

## What is transferable to other agent projects?

Decepticon illustrates a delivery problem in stateful systems: documentation, runtimes, clients and released packages can evolve at different speeds. Distinguishing source availability, release inclusion and completed validation is more useful than treating every roadmap item as a delivered feature.

For defensive governance reviews, retain a clear version and authorization archive, then separate author claims, statically visible facts and independent evidence. Our conclusion stops at document analysis: the project offers engineering structure worth studying, while this review does not establish autonomous execution effectiveness, safety or product completeness.

Related evidence-method discussion: https://blog.mushroom.cv/blog/quantdinger-ssrn-forecast-audit-engineering-review/

## FAQ

### Has Decepticon fully moved to Rust?

The pinned README still lists the Rust and Quantum Agent migration as in progress and distinguishes main from the published v2.2.2 Python path. Main-branch changes do not establish the capabilities of an installed release.

### Is the website desktop interface already a released application?

The README separates the site preview from the OSS installer. It says the desktop work shell is not in that installer and documents remaining runtime interaction limits. We did not install or interact with the application.

### Does open source and local hosting mean all data stays on the machine?

No such conclusion follows. Model providers, other services and evidence storage have separate boundaries. This static review did not validate actual data flows or provide privacy or containment guarantees.

Pinned README: https://github.com/BitterSecurity/Decepticon/blob/4a2fe170dc0569b2229fe95cee30b06531297c57/README.md

Root license: https://github.com/BitterSecurity/Decepticon/blob/4a2fe170dc0569b2229fe95cee30b06531297c57/LICENSE

Workspace metadata: https://github.com/BitterSecurity/Decepticon/blob/4a2fe170dc0569b2229fe95cee30b06531297c57/pyproject.toml

The cover reuses qualified container-and-boundary artwork, not a project interface. Three original static diagrams explain the article; none is a runtime screenshot or security test result.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
