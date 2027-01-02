---
title: "Google OSV-Scanner 的依赖告警，谁来修？"
titleEn: "Who owns a dependency alert from Google OSV-Scanner?"
description: "一条依赖告警进了代码评审，谁来确认受影响版本，谁来决定升级范围？从 Google OSV-Scanner 的官方报告出发，拆解锁文件、镜像、离线数据和修复验收各自能回答的问题。"
descriptionEn: "Use Google OSV-Scanner reports to assign dependency updates, distinguish lockfile evidence from image contents and decide when a fix is ready to close."
wechatTitle: "OSV-Scanner 报了警，谁来修？"
wechatDigest: "从锁文件到交付镜像，沿着一次依赖升级看清修复责任。"
tags: ["OSV-Scanner", "Google", "软件供应链", "依赖管理", "开源软件"]
pubDate: "2027-01-02"
updatedDate: "2027-01-02"
category: "Tech-News"
heroImage: "../../assets/images/google-osv-scanner-dependency-maintenance-guide-banner.jpg"
---

> **一句话结论**　Google OSV-Scanner 能把项目使用的软件包版本和已知安全公告对应起来。交给维护者时，最有用的三条信息是受影响的交付物、引入依赖的路径和负责升级的人。

假设周五下午，前端同事只改了按钮文案，合并请求却亮起红灯。告警提到一个没人记得装过的包。把工单直接分给改按钮的人，很可能让他花一下午证明自己的改动与那条告警无关。

Google 维护的 google/osv-scanner 采用 Apache-2.0 许可。本文依据项目文档和官方截图做静态核对，未运行扫描或模型。仓库地址为 https://github.com/google/osv-scanner 。

## 先把红灯放回时间线

![项目示例中，合并请求的检查状态出现红色提示](../../assets/images/google-osv-scanner-dependency-maintenance-guide-fig-01.jpg)

先看两份记录。上一版已经交付的锁文件里有没有这个版本？这次改动有没有改变解析后的依赖树？如果版本没变，公告却刚刚发布，那么需要维护的是已有版本。把“首次被报告”和“首次被引入”分成两列，评审者就能解释为什么今天才看到它。

举个虚构的依赖关系。网店依赖一个报表组件，报表组件又依赖一个日期库。日期库出现在告警标题里，网店团队能直接调整的却可能只有报表组件。把这条路径写在工单首行，维护者就知道该找谁确认版本约束。

## 锁文件和交付镜像各能证明什么

![官方容器报告按软件包和来源展示结果](../../assets/images/google-osv-scanner-dependency-maintenance-guide-fig-02.jpg)

锁文件记录某次依赖解析的结果。最终镜像还可能带着基础系统提供的软件包，构建阶段用过的工具也可能没有进入成品。两份清单有差异时，先写清它们分别对应哪个提交和哪份镜像，再讨论差异。

| 已有证据 | 建议接手的人 | 关单前保留什么 |
| --- | --- | --- |
| 应用直接声明的包 | 应用维护者 | 版本差异和业务回归结果 |
| 上游组件带入的包 | 该组件的集成人员 | 依赖路径和更新后的锁文件 |
| 基础镜像提供的包 | 镜像维护者 | 新镜像标识和实际部署记录 |

这是一个分工示例。若同一个包同时存在于应用和基础镜像中，两位负责人都需要说明各自交付了什么。只写“升级完成”，值班人员很难判断线上还剩哪一份。

## 修复建议值得单独评审

![项目引导式修复结果展示候选改动与版本差异](../../assets/images/google-osv-scanner-dependency-maintenance-guide-fig-03.jpg)

官方文档把引导式修复标为实验功能。以 npm 为例，项目区分针对现有锁文件的局部调整和从清单重新解析依赖。两者的评审成本可能差很多。如果修一个日期库顺带换了几十个包，评审者应当知道哪些变化确实必要。项目还提醒，包管理器可能执行项目脚本，来源不明的材料不宜直接交给自动修复流程。

我会把验收写成一句能回查的话。“报表导出的跨月日期样例已通过，包含新版本的镜像已部署到目标环境，旧镜像的处置记录见发布单。”这里的日期样例是为虚构网店设计的回归条件。它回答了一个告警数无法回答的问题，用户明天还能不能正常导出上个月的账单。

## 常见问题

### 一条公告对应一个工单吗？

同一个公共组件如果由一支团队统一发布，可以共用一张升级单。各个下游应用仍需要分别记录自己何时采用了新版本。

### 在线查询会传出什么信息？

项目列出的 OSV.dev 查询数据包括包名、版本、生态和文件哈希。补充服务也可能收到包名和版本。内部包的命名本身可能包含业务信息，评审时应把它列入数据清单。

### 离线报告需要多记什么？

记录本地公告库的同步时间。今天生成的报告如果使用了上周的快照，结论只能覆盖那次同步之前收录的信息。项目说明见 https://github.com/google/osv-scanner/blob/b480ca7ea5bb4f5fcc155cdb7195fce44191ddb6/README.md 。

---

> © 2027 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR** Google OSV-Scanner connects package versions with known advisories. Give maintainers the affected artifact, the dependency path and a person who owns the upgrade.

Imagine a Friday pull request that changes a button label. A check turns red over a package nobody recalls installing. Assigning the ticket to the person who edited the label could cost an afternoon just to establish that the dependency predates the change.

Google maintains google/osv-scanner under Apache-2.0. This static review uses project documentation and screenshots. We ran no scans or models. Source: https://github.com/google/osv-scanner

## Put the alert on a timeline

![A red check appears on the sample pull request](../../assets/images/google-osv-scanner-dependency-maintenance-guide-fig-01.jpg)

Was this version already in the last release lockfile? Did the change alter the resolved dependency tree? An unchanged version can draw attention when a new advisory appears. Separate the date the package entered the product from the date someone first reported the issue.

Consider a fictional shop that depends on a reporting component, which in turn depends on a date library. The alert names the library. The shop team may only control the reporting component. Putting this chain at the top of the ticket tells reviewers who can explain the version constraints.

## Compare the lockfile with the delivered image

![The project’s container report groups packages and their origins](../../assets/images/google-osv-scanner-dependency-maintenance-guide-fig-02.jpg)

A lockfile records a resolution decision. The image can also include operating system packages, while build tools may never reach the final artifact. Record the commit and image identity before comparing the inventories.

| Evidence | Suggested owner | Completion record |
| --- | --- | --- |
| Direct application dependency | Application maintainer | Version diff and regression results |
| Transitive package | Component integrator | Dependency path and updated lockfile |
| Base image package | Image maintainer | Replacement image identity and deployment record |

These assignments are suggestions. A package can appear in both the application and its base image. Each owner should record what shipped so the on-call team can tell which copy remains.

## Review proposed fixes separately

![Guided remediation results show proposed package changes](../../assets/images/google-osv-scanner-dependency-maintenance-guide-fig-03.jpg)

The project labels guided remediation experimental. For npm it distinguishes local changes to an existing lockfile from resolving dependencies again from a manifest. A date library update that changes dozens of packages deserves an explanation of which changes were necessary. The documentation also warns that package managers can execute project scripts. Keep untrusted artifacts out of automatic remediation.

For our shop, a useful acceptance note would say that month-boundary exports passed, the replacement image reached its intended environment and the release ticket records what happened to the old image. This example checks something an alert count cannot tell us. Can a customer still export last month’s statement?

## FAQ

### Does each advisory need a separate ticket?

A central component team can track one upgrade. Downstream applications should each record when they adopted it.

### What information leaves the organization?

The project lists package names, versions, ecosystems and file hashes for OSV.dev queries. Supplementary services may receive names and versions too. Internal package names can reveal business information.

### What belongs in an offline report?

Include the local database synchronization date. A report prepared today from last week’s snapshot covers only information available in that snapshot. See https://github.com/google/osv-scanner/blob/b480ca7ea5bb4f5fcc155cdb7195fce44191ddb6/README.md

---

> © 2027 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
