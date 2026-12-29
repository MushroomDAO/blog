---
title: "PostRouter：把多平台草稿交给扩展，把发布留给人"
titleEn: "PostRouter: Draft Handoffs with Manual Publishing"
description: "PostRouter是MIT开源的多平台内容管理工具，通过浏览器扩展填充草稿与附件，保留人工发布。本文静态核对仓库、扩展与Cloudflare配置，拆解草稿交接、历史回收、自部署域名和可选AI评分，解释填充成功与发布成功的区别，给出内容工作流的工程借鉴。"
descriptionEn: "A static review of PostRouter's draft handoffs, manual publishing boundary, extension configuration, Cloudflare deployment and optional AI curation."
wechatTitle: "PostRouter：填好草稿，由人发布"
wechatDigest: "拆解多平台草稿交接、扩展配置与发布回执，保留最后一次人工确认。"
pubDate: "2026-12-29"
updatedDate: "2026-12-29"
category: "Tech-News"
tags: ["PostRouter", "内容工作流", "浏览器扩展", "Cloudflare", "开源工具"]
heroImage: "../../assets/images/postiz-agentic-social-media-scheduling-open-source-banner.jpg"
lastPublishedAt: "2026-12-29T07:33:36Z"
---

> **一句话结论**：PostRouter把素材、草稿和平台版本集中管理，再由浏览器扩展填入发布页；最终的发布动作仍留给用户。

对同时维护多个内容平台的人来说，重复劳动不只是复制文字，还包括找附件、改平台版本、确认哪一篇已经发出。PostRouter试图把这些步骤收进一个工作台，让机器准备内容，让人检查最终页面。

项目由bruceunx公开，采用MIT协议。本文截至2026年12月29日，只核对固定提交的README、扩展、服务端及配置；未安装或运行项目，未登录平台、安装扩展或执行发帖，未调用模型验证。下文的实现描述来自静态源码，不是跨平台成功率测试。

## 一个工作台，十个平台，都代表什么？

仓库声明覆盖X、LinkedIn、Facebook、Instagram、TikTok、Reddit、小红书、抖音、Bilibili和微信公众号，工作台包括草稿、日历、任务、媒体、素材与历史记录。这里的“十个平台”应理解为项目列出的管理与适配范围，不能直接当成十套接口都已获官方认证，或所有格式都已通过独立验证。

当前应用package.json版本是0.1.0，扩展manifest版本则是1.0.55。两者是不同构件，不应把扩展版本当成整套服务的发布版本。类似地，仓库提供的SVG界面图是项目随附展示素材，本文下载保存了原图，但没有把它们标作本机运行截图。

![工作台、浏览器填充与人工发布分别承担不同步骤](../../assets/images/postrouter-draft-fill-publishing-workflow-review-fig-01.jpg)

## 草稿如何从后台交到浏览器？

扩展文档描述了一个短期交接流程：单次使用的交接令牌有效五分钟，交换草稿时再取得两分钟有效的媒体下载授权。服务端相应代码记录交接是否已消费，并把附件读取限制在该次交接附带的媒体范围内。

浏览器侧先获取附件的实际文件数据，再打开目标编辑器并尝试填充。这与只把图片链接贴进正文不同，也意味着附件体积、上传过程和平台编辑器状态会影响操作。上述令牌时长与流程能在源码中对应，但本文没有做并发、过期或权限安全测试，不把代码阅读写成安全认证。

最终Publish按钮由用户操作。代码还包含对人工点击及发布后链接的观察，用于回收结果。这说明“有自动点击逻辑”与“自动发布”不能笼统画等号：打开编辑器、选择媒体和填写内容本来就可能需要交互，关键要看最终对外提交由谁触发。

## 为什么填充成功，不能算发布成功？

PostRouter的变体数据包含openedAt、filledAt、publishedAt和publishedUrl等字段，扩展也区分填充事件与发布链接回收。这个区分值得借鉴：打开页面、填入内容、人工提交、获得可访问链接，是四件不同的事。

平台可能仍在审核，文件可能尚未上传完，链接回收也可能失败。源码的同步记录另有under_review、private、draft等平台状态，因此“历史里出现了一条记录”也不必然等于“公众已经能看到这篇内容”。

![填充回执与发布链接应分别记录，避免把中间状态当作完成](../../assets/images/postrouter-draft-fill-publishing-workflow-review-fig-02.jpg)

Mycelium Protocol建议把“下一步由谁处理”也放进业务视图：等待填充、需要人工检查、已提交但待确认、链接已记录。这里是本文提出的产品设计，不声称项目已有完全同名的状态机。它的价值是让异常有去处，而不是用一个绿色成功提示覆盖整段流程。

还有一个明确的静态发现：wrangler.jsonc中的每日03:00 UTC定时任务，对应的是清理超过24小时软删除宽限期的媒体。它不是定时发布队列。工作台里可以安排时间，不等于服务端会在那个时间自动按下发布键。

## 自部署需要核对哪些组件？

Cloudflare路径由Workers承载服务和静态资源，D1保存结构化数据，R2保存媒体，配置还声明SELECTORS_KV。官方步骤要求创建自己的资源并替换绑定ID，设置认证密钥与APP_URL，初始化数据库后部署；Bun、Git与Wrangler构成构建和发布工具链。

这是一条作者提供的部署路径，本文没有创建任何PostRouter云资源。README的免费层定位也不等于无限容量或永远零费用，R2可能要求支付验证，可选AI调用还取决于提供方。应把资源额度、媒体留存和模型费用分别核算。

自定义域名还有一个容易漏的地方：扩展manifest里的桥接页面匹配，以及background中的可信工作台来源判断，都列出了特定主机。本次固定版本包含项目域名、run.app及本机3000端口。不能仅修改APP_URL，就假定任意workers.dev或自定义域名能完成扩展握手；部署规划应一起核对这些集成配置。

扩展申请storage、activeTab、scripting、clipboardWrite和contextMenus，并列出多个平台主机；另有可选的HTTPS主机权限。README所说“不抓取Cookie”是其设计声明，不意味着扩展没有页面访问能力，也不替代用户对实际授权范围的判断。

![后台存储、浏览器桥接与可选AI服务是分开的部署边界](../../assets/images/postrouter-draft-fill-publishing-workflow-review-fig-03.jpg)

## AI评分能解决哪一段工作？

可选AI不只是润色文本。feedCuration源码组织了两阶段处理：先对候选信息评分，再对入围内容做事件去重与整理。服务端读取工作区配置的提供方、地址、模型与密钥，交给对应调用流程。新闻与素材会流向哪里，取决于这些实际设置。

评分适合帮助安排阅读顺序，不能直接证明选题会带来流量。选题质量、来源准确性与最终发布判断仍是不同环节。本文没有配置AI密钥、发起评分或生成内容，也没有验证任何模型效果。

PostRouter最值得学习的部分，是把交接对象、用户确认和回执分开：先把一份完整草稿送到正确位置，再保留人工检查，最后记录实际结果。对于个人创作者，这比把一切叫作“一键全自动”更容易定位问题；至于账号安全或平台合规，仍不能仅凭项目自述作保证。

## 常见问题

### 日历排期会自动发帖吗？

项目明确定位为人工最终发布。当前Worker的定时任务用于媒体清理，不能把日历时间理解为自动提交承诺。

### 自部署完成，扩展就一定能连接吗？

不一定。除了服务地址和认证，还应核对扩展的页面匹配与可信来源配置。本文未实际安装或连接扩展。

### 不用AI还能理解它的价值吗？

可以。草稿组织、附件准备、人工确认与发布回执本身就是独立的内容管理流程。AI评分属于可选能力，本文未调用模型验证。

## 来源与核对范围

项目正文与部署说明：
https://github.com/bruceunx/PostRouter

扩展说明：
https://github.com/bruceunx/PostRouter/blob/81bfb1152cae6960b701bb1a069cf49157cef6c0/extension/README.md

扩展权限与匹配：
https://github.com/bruceunx/PostRouter/blob/81bfb1152cae6960b701bb1a069cf49157cef6c0/extension/manifest.json

Worker与定时任务：
https://github.com/bruceunx/PostRouter/blob/81bfb1152cae6960b701bb1a069cf49157cef6c0/worker/index.ts

本次固定提交81bfb1152cae6960b701bb1a069cf49157cef6c0。agent-reach在本机不可用，网页正文通过Jina Reader抓取，再与固定提交交叉核对。封面复用既有内容创作主题照片，正文三图为原创静态流程示意，不是项目运行结果。未做功能、平台兼容性、账号安全或模型实验。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: PostRouter organizes content and hands drafts to browser composers. The user retains the final publishing action; filling a form is not proof of publication.

Maintaining several platforms means tracking attachments, platform-specific copy and completed posts as well as writing. PostRouter puts those preparation and record-keeping tasks in one dashboard. The public repository is MIT licensed.

This review examines pinned documentation, configuration and selected source as of December 29, 2026. The application and extension were not installed or run. No platform login, posting, browser automation or model API verification was performed.

## What does platform support establish?

The project lists ten platforms, including major international networks, Xiaohongshu, Douyin, Bilibili and WeChat MP. This describes its advertised management and adaptation scope, not independent compatibility testing or official platform approval.

Application metadata reports version 0.1.0, while the extension manifest reports 1.0.55. These are separate artifacts. The repository's SVG interface artwork was downloaded as source material; it is not a screenshot of a local test.

![Dashboard preparation, browser filling and manual publication are separate steps](../../assets/images/postrouter-draft-fill-publishing-workflow-review-fig-01.jpg)

## A draft handoff with attached files

Extension documentation describes a single-use five-minute handoff token, exchanged for draft content and a two-minute scoped media token. Corresponding server code tracks consumption and restricts media access to attached items. This is a description of the implementation, not a security audit or an expiry/concurrency test.

The extension obtains actual attachment bytes before opening and filling the composer. File uploads and editor readiness consequently matter. The final Publish action remains with the user; observing that action and capturing the resulting link are distinct from filling the form.

## Completion needs more than one status

Variant fields include openedAt, filledAt, publishedAt and publishedUrl. Extension events distinguish filling from publication-link capture. Synced records also represent states such as under_review, private and draft. A history record is therefore not automatically proof of a publicly visible post.

![Keep filling receipts separate from publication evidence](../../assets/images/postrouter-draft-fill-publishing-workflow-review-fig-02.jpg)

Mycelium Protocol recommends making the next responsible actor visible: waiting for filling, awaiting human review, submitted but unconfirmed, or linked to a recorded result. These are proposed product states, not a claim that an identical state machine already exists in the application.

The scheduled Worker at 03:00 UTC removes media after a 24-hour soft-deletion grace period. It does not implement a timed publishing queue. A calendar entry and a server-triggered external submission are different capabilities.

## Self-hosting includes the browser bridge

The documented Cloudflare path uses Workers and static assets, D1, R2 and a declared SELECTORS_KV binding. Deployment requires the owner's resource identifiers, authentication secret, APP_URL and database setup. No PostRouter infrastructure was created during this review.

Free-tier positioning is not unlimited capacity or a guarantee of zero total cost. R2 may require payment verification; optional AI usage depends on the chosen provider. Media retention, infrastructure quotas and AI fees need separate accounting.

Custom domains require special attention. Manifest bridge matches and background trusted-origin logic contain specific hosts: the project's domain, run.app and local port 3000. Changing APP_URL alone does not establish that an arbitrary workers.dev or custom domain will complete the extension handshake. Review the integration configuration together.

The manifest requests storage, activeTab, scripting, clipboardWrite and contextMenus, lists platform hosts, and includes optional HTTPS host permissions. A no-cookie-scraping design statement does not mean the extension has no page access, or establish platform compliance.

![Storage, browser integration and optional AI are different deployment boundaries](../../assets/images/postrouter-draft-fill-publishing-workflow-review-fig-03.jpg)

## Optional AI ranks candidates, not guaranteed outcomes

The curation source organizes scoring followed by event deduplication and synthesis. The server uses workspace-configured provider, endpoint, model and key settings. Actual settings determine where supplied material goes.

A score can prioritize reading without proving that a topic will perform well. Source verification, editorial judgment and publication remain separate. No AI key was configured and no generation or curation call was made here.

The useful engineering lesson is the separation of draft payload, human confirmation and outcome evidence. Prepare the content, hand it to the correct surface, and record what actually happened. Repository claims alone do not guarantee account safety or compatibility.

## FAQ

### Does a calendar entry automatically publish?

The project retains manual final publication. The current Worker cron performs media cleanup, not scheduled posting.

### Will every custom deployment connect to the extension?

That has not been established. Review bridge matches and trusted-origin configuration alongside the backend URL. No extension connection was tested here.

### Is AI required for the main workflow idea?

Draft organization, attachment preparation, human confirmation and result tracking have value independently of optional AI curation. No model was run in this review.

## Primary sources

Repository: https://github.com/bruceunx/PostRouter

Extension documentation: https://github.com/bruceunx/PostRouter/blob/81bfb1152cae6960b701bb1a069cf49157cef6c0/extension/README.md

Manifest: https://github.com/bruceunx/PostRouter/blob/81bfb1152cae6960b701bb1a069cf49157cef6c0/extension/manifest.json

Worker: https://github.com/bruceunx/PostRouter/blob/81bfb1152cae6960b701bb1a069cf49157cef6c0/worker/index.ts

Pinned revision: 81bfb1152cae6960b701bb1a069cf49157cef6c0. Jina Reader fetched the page because agent-reach was unavailable; pinned GitHub files supplied cross-checks. Existing creation-themed cover artwork and three original static diagrams are explanatory, not application outputs. No functionality, platform, security or model experiment was performed.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
