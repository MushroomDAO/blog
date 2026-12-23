---
title: "NovaNova Studio：短剧工作流与许可边界"
titleEn: "NovaNova Studio: Agent Workflows and License Limits"
description: "NovaNova Studio 已在 README 中标注转向 NanaiTV，用无限画布、Agent 和分阶段工程连接小说、剧本、定妆与分镜。5项本地画布功能测试通过；当前许可带转售与代部署限制，模型生成费用、完整成片和任务恢复仍需另行验证。"
descriptionEn: "NovaNova Studio connects agents, canvases and short-drama stages. Five local functional tests passed; current license restrictions and model costs need separate review."
wechatTitle: "NovaNova Studio：短剧工作流与许可"
wechatDigest: "用画布与Agent串起短剧制作，5项功能测试通过，当前源码许可带转售与代部署限制。"
pubDate: "2026-12-23"
updatedDate: "2026-12-23"
category: "Tech-News"
tags: ["AI Agent", "视频生成", "工作流", "无限画布", "自托管"]
heroImage: "../../assets/images/wallstreet-explainer-agent-video-production-guide-banner.jpg"
lastPublishedAt: "2026-12-23T03:44:54Z"
---

> **一句话结论**：NovaNova Studio 把图片、视频和短剧制作放进可持续修改的画布工作流，适合研究团队创作平台；当前采用带转售限制的源码可用许可，不能当作标准 MIT 项目直接套用。

NovaNova Studio 是让创作者围绕同一份项目、素材和生成记录持续工作的 AI 视觉创作工作台。仓库为 Swayingleaves/novanova-studio，当前 README 标题已写为“Novanova Studio → NanaiTV”，在线入口指向 nanai.tv。本文核对的是 2026 年 12 月 23 日取得的提交 `d234f571`。

这个项目值得关注的地方，是把创作上下文留在制作流程里。角色参考图、修改意见、镜头结果和阶段产物能够相互引用，下一次改稿不必从一个空白输入框重新开始。

## 无限画布怎样减少反复搬运素材？

官方 README 描述了文字、图片、视频、参考素材与连线组成的无限画布，Agent 可以读取画布状态，并执行节点创建、移动、更新和连线等操作。它还列出了历史结果引用、资产沉淀与多版本比较能力。这些是项目宣称的功能范围，本次没有逐页登录验收。

例如，制作一段人物进入房间的镜头，参考图、构图方案和生成结果可以保留在同一张画布。要求“把下一镜改成近景”时，已有上下文有机会继续使用。真正需要评估的是修改后能否保留正确引用、替换对应镜头，而不是单看生成按钮的数量。

![小M把小说、人物参考与镜头结果放在同一张创作画布上](../../assets/images/novanova-studio-nanaitv-agent-canvas-review-fig-01.png)

项目还提供 3D 导演台。按 README 的说明，它通过人物姿态、相机轨迹和构图预演，把 PNG 或 MP4 结果回填成画布节点，供后续生成参考。这类控制更接近给模型准备拍摄方案，不能单凭它推导出跨镜头人物必然一致。

## 小说到短剧，哪些步骤值得留下人工判断？

官方将漫剧、短剧制作组织为五个阶段：`plan → script → cast → shot → 视频`，分别处理制作方案、剧本、角色与场景定妆、分镜及后续视频结果。另有小说解析、世界观、人物关系和分集分场等工作台能力。

这种分阶段结构的价值，在于把错误留在较便宜的环节修正。人物动机不成立，先改剧本；造型不合适，先改定妆；运动关系不清楚，先改分镜。直接让所有镜头一起生成，通常只会把前面的问题带进更昂贵的返工。

对小团队，我更建议先用两个镜头做验收：固定一位角色、一个场景，保留一次改稿，再观察角色参考、首尾帧和镜头顺序是否按预期延续。记录失败重试和人工修整，才有依据判断它是否减少了实际制作负担。

## 自托管以后，模型和任务在哪里运行？

文档列出的工程栈包括 Java 21、Spring Boot 3.5、WebFlux、AgentScope Java，以及 Next.js 16、React 19。任务和资产通过 PostgreSQL 保存，长任务使用 Redis Stream，进度由 SSE 推送到前端；模型渠道与对象存储需要另行配置。

这里应分清工作台和生成能力：自己管理服务、项目与任务，不等于图像和视频模型已经全部在本机运行。提示词和参考素材是否发送给外部服务，取决于选择的渠道；模型调用、存储和网络也可能产生费用。README 中的渠道折扣不属于本次实测成本。

![小M管理本地工作台和任务，模型渠道与对象存储位于独立的一侧](../../assets/images/novanova-studio-nanaitv-agent-canvas-review-fig-02.png)

部署也不是打开单个网页文件。仓库提供 Docker Compose 和源码开发文档；源码环境还涉及数据库、Redis、JDK、Maven、Node 与 pnpm。`.env.example` 将 Compose 配置档设为 `local`，再由本地 Nginx 入口接入服务。本文没有启动整套容器，也没有验证队列恢复、并发处理或支付流程。

## 本地核验实际证明了什么？

Mycelium Protocol 运行了仓库已有的两份画布测试文件，共 **5 项通过、0 项跳过**。两项检查首尾帧模板：图片节点的排版、比例、连线先后和整体居中；三项检查视频合成规划：直接视频输入、重复与最多 20 段限制、输入顺序同步，以及素材成功且持久化后才允许合成。

首次运行因缺少 `next-intl` 而未能加载测试。随后在独立临时依赖目录安装 `next-intl` 与 React，使用仓库原有 Node 测试加载器重新运行，通过上述检查；没有改动上游受版本控制的源码、依赖清单或锁文件。

这些检查针对画布数据和状态逻辑，没有调用付费 API，也没有真正编码一段视频。它们不能证明 3D 导演台导出、模型出图、跨镜头一致性或整片质量，更不能替代一次真实项目试做。源码快照、测试日志与初次依赖失败均保留在本次研究记录中。

## 当前许可和旧介绍有什么不同？

当前 `LICENSE` 的名称是 **Source-Available License，基于 MIT 修改并增加 No-Resale 限制**。它允许按条款学习、内部使用与修改，也列出了由使用方自行部署并运营在线商业服务的用途；但源码、软件和镜像的收费转售，以及面向第三方的收费代部署、外包改造或运维交付，需要作者书面商业授权。

因此，研究团队自建工作台，与拿它包装成收费安装包或替客户有偿交付，是两种不同的使用方式。不能把“源码可以下载”简化成“标准 MIT、任意二次销售”。对于具体交易，应直接核对所用提交的许可及书面授权范围。

![小M分别核对自用、在线运营与收费交付三种用途的许可条件](../../assets/images/novanova-studio-nanaitv-agent-canvas-review-fig-03.png)

许可同时说明，以前按标准 MIT 发布的历史版本仍受当时条款约束。这不代表当前分支全部代码可自动视为 MIT；第三方依赖、模型与素材也各自遵循原有许可。网上旧页面出现 MIT 或 GPL 标签时，先看它对应哪个版本。

NovaNova Studio 给我的启发是：AI 创作工具的长期价值，很可能落在项目状态、可追踪修改和资产复用上。值得先试一个能反复修改的小项目，再决定是否把它接进团队生产链路。

## 常见问题

### NovaNova Studio 和 NanaiTV 是什么关系？

当前仓库 README 将标题写为 Novanova Studio → NanaiTV，并把在线入口指向 nanai.tv。本文以该仓库固定提交为研究对象，不把旧名称对应的介绍自动视为当前版本事实。

### 自托管就能免费离线生成视频吗？

不能据此判断。工作台可自行部署，但生成依赖配置的模型渠道，存储也需要配置。本次未验证离线模型方案、渠道价格或完整视频生成成本。

### 当前源码可以直接拿来收费代部署吗？

当前自定义许可对收费代部署、外包、镜像和源码转售设有限制，需要按具体用途核对作者书面授权。自行运营在线服务的许可条款，与收费交付软件的条款不同。

## 来源与延伸阅读

仓库：https://github.com/Swayingleaves/novanova-studio

当前许可：https://github.com/Swayingleaves/novanova-studio/blob/d234f571a675b54d5d75516f591247d33f50a7d5/LICENSE

部署文档：https://github.com/Swayingleaves/novanova-studio/blob/d234f571a675b54d5d75516f591247d33f50a7d5/deploy_docs/docker-deploy.md

在线文档：https://nanai.tv/docs/zh-cn

相关工作流分析：https://blog.mushroom.cv/blog/opentv-agent-video-workflow-local-export-review/

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: NovaNova Studio connects image, video and short-drama work through an agent-driven canvas. Its current source-available license restricts resale and paid third-party deployment; it is not standard MIT.

NovaNova Studio keeps creative assets, generation history and project context in one visual workspace. The Swayingleaves/novanova-studio README now labels the product “Novanova Studio → NanaiTV” and points to nanai.tv. This review uses commit `d234f571`, retrieved on December 23, 2026.

## How does the canvas help with revisions?

The README describes connected text, reference images, videos and generated results. Agents can inspect the canvas and create, update or connect nodes. Asset reuse and result comparison are documented capabilities; this review did not validate every screen in a running application.

For a two-shot scene, keeping the character reference, composition and generated clip together may reduce repeated uploads and prompt reconstruction. The useful question is whether a revision preserves the right references and replaces the intended shot. Counting model buttons tells us less about that workflow.

![LittleM keeps story material, character references and shot results on one creative canvas](../../assets/images/novanova-studio-nanaitv-agent-canvas-review-fig-01.png)

The documented 3D director desk adds pose and camera planning, with PNG or MP4 output returned to the canvas. This supplies composition references; it does not by itself establish consistent identities across generated shots.

## Which stages should retain human judgment?

The short-drama workflow separates five stages: plan, script, cast, shot and video. The README also describes novel analysis, world-building, character relationships and episodic scripts.

The practical benefit is catching errors before expensive generation. Revise motivation in the script, appearance during casting and movement in the storyboard. Start with one character, one location and two shots, then deliberately revise one shot. Track rejected outputs and manual repairs before deciding whether the system improves production work.

## What does self-hosting actually cover?

The documented stack uses Java 21, Spring Boot 3.5, WebFlux and AgentScope Java, with Next.js 16 and React 19. PostgreSQL stores task and asset state; Redis Streams handle asynchronous jobs, while SSE reports progress. Model channels and object storage require configuration.

![LittleM manages the workspace and task state separately from model channels and object storage](../../assets/images/novanova-studio-nanaitv-agent-canvas-review-fig-02.png)

Running that workspace yourself does not place every image or video model on your computer. Data transfers and fees depend on configured providers, storage and networking. Advertised channel discounts were not measured here.

The repository supplies Compose and source-development guides, rather than a single standalone HTML application. Its environment example selects the local Compose profile and a local Nginx entry point. No containers, database, queue recovery, concurrency or payment flow were tested in this review.

## What did the local checks establish?

Mycelium Protocol ran two existing canvas test files: **five tests passed, none skipped**. Two check first/last-frame node layout, aspect ratios, connection order and centering. Three cover composition inputs, duplicates and the 20-video limit, stable ordering, and readiness after successful persisted inputs.

The initial run could not load because `next-intl` was absent. After installing only `next-intl` and React in an isolated temporary dependency directory, the repository's existing Node loader ran the tests successfully. Tracked upstream files, manifests and lockfiles remained unchanged.

These are functional data-and-state checks. They did not invoke a model or encode media. They establish neither browser director-desk export nor complete film quality, identity consistency, provider costs or production reliability. Both the initial dependency failure and successful run were retained as evidence.

## Why does the current license matter?

The current LICENSE is a custom MIT-based Source-Available license with No-Resale restrictions. It lists internal use, modification and self-operated hosted commercial services among permitted uses. Paid resale of source, software or images, and paid third-party deployment, outsourcing or maintenance require written commercial authorization.

Self-operating a hosted service and selling a packaged installation are therefore different cases. Check the exact version and authorization for the intended use; source visibility is not equivalent to unrestricted MIT licensing.

![LittleM checks different license conditions for internal use, hosted operation and paid delivery](../../assets/images/novanova-studio-nanaitv-agent-canvas-review-fig-03.png)

The license states that earlier versions released under standard MIT retain those terms. That statement does not automatically make all current-branch code MIT. Third-party components, models and media retain their own terms as well.

The project's strongest idea is keeping revisions and reusable assets attached to project state. A small repeatable production trial is a better next step than assuming an end-to-end automated studio is already proven.

## FAQ

### How are NovaNova Studio and NanaiTV related?

The current repository README labels the product Novanova Studio → NanaiTV and links to nanai.tv. This review refers to the pinned repository snapshot rather than assuming older product descriptions remain current.

### Does self-hosting mean free offline video generation?

No such conclusion follows. The workspace is self-hostable, but configured model providers and storage may be external and charge fees. Offline generation and total production cost were not tested.

### Can I sell deployment services using the current source?

The current custom license restricts paid third-party deployment, outsourcing and source or image resale without written authorization. Those terms differ from the provisions for self-operated hosted services.

## Sources

Repository: https://github.com/Swayingleaves/novanova-studio

Pinned license: https://github.com/Swayingleaves/novanova-studio/blob/d234f571a675b54d5d75516f591247d33f50a7d5/LICENSE

Deployment guide: https://github.com/Swayingleaves/novanova-studio/blob/d234f571a675b54d5d75516f591247d33f50a7d5/deploy_docs/docker-deploy.md

Documentation: https://nanai.tv/docs/zh-cn

Related review: https://blog.mushroom.cv/blog/opentv-agent-video-workflow-local-export-review/

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
