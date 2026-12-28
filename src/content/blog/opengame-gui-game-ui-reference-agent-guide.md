---
title: "OpenGame GUI：为游戏界面找参考，免费但有限流"
titleEn: "OpenGame GUI: Game UI References for Coding Agents"
description: "OpenGame GUI 提供可按界面类型、风格与题材检索的游戏UI参考。本文定位官方仓库，静态统计1,574套、15,112张界面，说明AI生成素材、MCP与CLI接入、收藏登录、每IP每分钟300次限流及独立素材许可，并给出从参考图到交互规格的工程使用路线。"
descriptionEn: "Explore OpenGame GUI's 15,112 AI-made UI references, MCP and CLI access, library login, rate limits and asset licence, with a practical design-to-code workflow."
wechatTitle: "OpenGame GUI：游戏界面参考怎么用"
wechatDigest: "找到官方仓库，核对素材规模、登录与限流，讲清从界面参考到交互规格的使用路线。"
pubDate: "2026-12-28"
updatedDate: "2026-12-28"
category: "Tech-News"
tags: ["OpenGame GUI", "游戏开发", "UI设计", "mcp", "coding agent"]
heroImage: "../../assets/images/opengame-gui-game-ui-reference-agent-guide-banner.jpg"
lastPublishedAt: "2026-12-28T01:00:27Z"
---

> **一句话结论**：OpenGame GUI 是供创作者和编程 Agent 检索的游戏界面参考库。官方仓库已找到，目录包含 15,112 张 AI 生成参考；公共检索免账号，但收藏库需登录，API 也有明确限流。

它解决一个很具体的问题：让编程 Agent 设计游戏背包、HUD 或暂停菜单时，有合适的游戏界面可供参照，减少“游戏菜单做成网页后台”的偏差。Rishi Prasad 的官方发布文章与 GitHub 相互链接，定位到的是 opengamehq/game-ui-database。

仓库：https://github.com/opengamehq/game-ui-database
在线图库：https://opengame.io/gui
发布介绍：https://opengame.io/blog/introducing-opengame-gui

本文按 2026-12-28 可见的固定提交 d2b55f4 核对 README、目录、分类与许可。静态资料核对，未安装或运行项目，未调用模型验证，也未连接 MCP、安装 CLI 或下载音视频。下文接入示例来自文档，不代表本机已经接通。

## 15,112 张素材是什么，是真实游戏截图吗？

官方说明，图片由 Nano Banana 2 制作，短片由 Veo 3.1 Fast 制作；它们是受已发行游戏启发的原创概念，不是那些游戏的截图或实录。“Inspired by”表示风格参照，不能读成原厂素材、官方授权或真实玩法证据。

我们对仓库自带的 data/catalogue.json 做普通 JSON 统计，结果与 README 总量一致。目录生成时间为 2026-12-20，属于版本快照，并非对在线服务实时库存的全量验证。

| 项目 | 固定目录统计 | 应当怎样理解 |
| --- | --- | --- |
| 成套 UI | 1,574 套 | 每套对应一种概念与统一视觉方向 |
| 界面图片 | 15,112 条 | 图片元数据条数，不是游戏数量 |
| 片段信息 | 1,574 条 | 有视频元数据，不代表本次下载或验证了视频 |
| 类型 | 29 种，分 8 类 | 包括标题、HUD、背包、地图、技能、设置等 |
| 每套图片 | 5–15 张 | 不保证每套覆盖全部 29 种类型 |

README 将图片规格标为 1920×1080 WebP，片段标为六秒。该规格是作者说明；本次仅读取两张静态图片做选图，没有遍历 15,112 个媒体文件确认尺寸或可用性。

封面采用库中 Shrine Breakers 概念的地图参考局部，原始图片标注灵感来自 Fire Emblem: Three Houses。它是 AI 参考图的裁剪，不是任天堂游戏截图，也不是我们制作或试玩的游戏画面。素材保留 OpenGame 数据库自身许可。

## GitHub 仓库能做什么，能直接私有部署吗？

这个仓库主要保存说明文档、分类表和目录快照。固定提交的文件树里没有完整图库前端、API 服务端或 MCP 服务端实现，也没有“一键自建整套服务”的部署工程。

因此，克隆仓库可以得到本地可检索的元数据；图片和短片仍由地址指向托管服务。拥有 catalogue.json，不等于已经把全部素材下载到本地，更不等于拥有可运行的完整游戏 UI。

站内以前介绍过的 nexu-io/opengame 是另一款游戏工作台。这次组织名、源地址和产品用途都不同；不能借用那篇文章的 Apache-2.0、模板试玩或安装结论。

## MCP、CLI 和 API 怎样选择？

三种入口访问同一个参考库，选自己现有工作流需要的即可。

| 入口 | 适合用途 | 文档里的关键边界 |
| --- | --- | --- |
| 网页 | 人工浏览并挑选同一套风格 | 公共浏览免账号，持久收藏需登录 |
| MCP | 已使用的 Agent 按条件找界面 | 公共工具免 API key，个人库另需 token |
| CLI | 将检索接进终端工作流 | npm 包名为 @opengamehq/cli，不是本仓库里的服务源码 |
| JSON API | 自己管理检索、缓存和引用清单 | 公共只读接口；分页与限流仍需处理 |

README 给出的远程 HTTP MCP 地址是：

```text
https://gui.opengame.io/mcp
```

工具覆盖 search_screens、search_sets、get_set、get_screen 和 list_types 等。工程上优先找整套，再读取所需界面，比让 Agent 从不同游戏风格里随机拼图更容易保持一致。个人库工具 get_my_library 则有单独的鉴权条件。

如果只想先理解接口形状，下面是文档检索示例，本文没有执行：

```sh
curl "https://gui.opengame.io/v1/search?q=zelda&type=inventory"
npx @opengamehq/cli gui search inventory --style pixel-art
```

这里的关键词用于寻找受相关游戏启发的参考，不会把结果变成原作素材。把 MCP 地址填进自己的工具，也不表示模型订阅、图像理解能力或调用费用由 OpenGame 一并提供。

## “免账号、没限制”需要怎样修正？

公共浏览与检索不要求账号或 API key；保存到 Your library 以及跨设备访问收藏需要 OpenGame 登录。读取个人库的 API 需要带 read scope 的 OpenGame token，不宜把 token 写进项目或公开的 MCP 配置。

更重要的是，固定提交 README 明确写了每地址每分钟 300 次请求的限流。因此不能把“免费开放”写成无限吞吐、无限并发或永远可用的承诺。共享出口的团队还应按 IP 限流来规划，而不是假设每位成员都有独立额度。

文档提供 limit/offset 分页、分类枚举，以及 not_understood、did_you_mean、hint 等参数纠错信息。客户端应检查这些反馈；不能把拼错筛选条件后的结果直接当成精准命中。本次未对服务做限流测试，具体响应与运维策略仍应以使用时的文档为准。

![公共检索、登录后的个人库，以及文档明确的限流是三个不同边界](../../assets/images/opengame-gui-game-ui-reference-agent-guide-fig-02.jpg)

图示为 Mycelium Protocol 原创的文档关系整理，并非已运行的接入截图。

## 从参考图到可维护 UI，工程上怎么做？

Mycelium Protocol 建议把它用在“明确设计要求”这一段。参考图能展示信息密度、布局和风格，但不能替你定义焦点移动、错误提示、输入映射或状态机。

第一步，先写一个有限场景。例如“手柄操作的像素 RPG 背包”，明确目标分辨率、最小字号、物品数量和是否支持触屏。随后按 inventory 等类型与风格筛选，选同一套中的相关界面；缺少的屏幕和状态单独补规格。

第二步，提取可实现的结构，而不是逐像素照搬。记录物品网格、详情区、货币栏、排序入口和返回路径。给出选中、禁用、空列表、背包已满、长文本与确认弹窗的处理规则，这些往往比一张静态参考图更决定体验。

第三步，保留一个简短的参考清单：set ID、screen ID、来源 URL、图片版本标识、采用的布局规律，以及不采用的角色、标识和文案。图像地址里的 hash 可用于标识版本，但本文没有据此验证服务端内容完整性。

第四步，把实现限制交给已有开发流程：组件化布局、自有图标与文案、可访问的焦点提示，以及目标屏幕的缩放策略。下面是一份可改写的规格样例，不是已执行的 Agent 指令：

```text
目标：手柄优先的像素 RPG 背包。
参考：选定同一套的背包、设置与暂停界面，缺项明确列出。
提取：网格、详情区、信息层级与色彩关系。
实现：使用自己的图标和文案；定义焦点、禁用及确认状态。
验收：小屏与长中文不溢出；返回路径清晰；焦点始终可见。
交付：组件源码、状态清单、来源清单和未解决项。
```

这套顺序的价值在于，参考图只负责帮助表达方向，实现和交互仍有可审查的规格。它也避免把“看起来像一个游戏界面”误当成“已经可以交付给玩家”。

![选一套参考，提取布局和状态规则，再实现自己的组件与交互](../../assets/images/opengame-gui-game-ui-reference-agent-guide-fig-01.jpg)

## 免费使用，是否等于所有内容都是 MIT？

不是。代码在存在时适用单独的 LICENSE-CODE.md（MIT）；图片、片段、目录与数据适用 OpenGame Game UI Database License v1.1。GitHub 的许可摘要不能替代这两份文本。

数据库许可允许免费使用、修改、组合和展示，也列举了参考板、文章、模型输入及成品中的使用。但它禁止单独出售或以微小修改出售素材、目录，亦限制将其重打包为收费素材库、数据集或用来吸引用户购买付费产品的竞争数据库。

大量再分发时要保留许可与 NOTICE，并注明修改。许可没有授予原游戏的角色、美术、名称、商标或背书权利，也不提供不侵权担保。把它放进商业项目之前，仍需检查具体素材和最终使用方式；不能把“免费”理解成原作 IP 已经开放。

![数据库的允许用途、再分发义务与未授予的原游戏权利分别核对](../../assets/images/opengame-gui-game-ui-reference-agent-guide-fig-03.jpg)

## 常见问题

### OpenGame GUI 包含经典游戏的原始截图吗？

官方说明图片和片段由 AI 生成，并标明灵感来源；不是已发行游戏的原始截图或实录。它适合做视觉方向参考，不适合据此研究原游戏的真实交互行为。

### 不注册账号能否使用 MCP、CLI 与 API？

公共参考检索可以免账号、免 API key。个人收藏与跨设备保存需要登录，工具读取个人库还需 read scope token；公共 API 文档另有每 IP 每分钟 300 次限流。

### 克隆 GitHub 仓库后是否可以完全离线使用？

可离线读取已经取得的分类和目录快照，但媒体文件及托管服务实现并未因此完整落地。本次未做离线部署或可用性验证，也没有运行模型或 Agent。

## 一手来源与相关阅读

固定版本：https://github.com/opengamehq/game-ui-database/tree/d2b55f490131ac4d45cd65257290bf29654dd85d
目录字段：https://github.com/opengamehq/game-ui-database/blob/d2b55f490131ac4d45cd65257290bf29654dd85d/docs/catalogue.md
数据库许可：https://github.com/opengamehq/game-ui-database/blob/d2b55f490131ac4d45cd65257290bf29654dd85d/LICENSE.md
权利说明：https://github.com/opengamehq/game-ui-database/blob/d2b55f490131ac4d45cd65257290bf29654dd85d/NOTICE.md
另一款同名工作台：https://blog.mushroom.cv/blog/opengame-agent-game-studio-remix-verification-guide/

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。封面中的第三方素材保留其原有许可。

<!--EN-->

> **TL;DR**: OpenGame GUI gives creators and coding agents searchable game-interface references. Its pinned catalogue contains 15,112 AI-generated screens. Public discovery needs no account, but saved libraries require authentication and the API documents an IP rate limit.

It addresses a practical design problem: helping an agent produce a game inventory, HUD or pause menu rather than another web dashboard. Rishi Prasad's official announcement links to opengamehq/game-ui-database, and the repository links back to the gallery.

Repository: https://github.com/opengamehq/game-ui-database
Gallery: https://opengame.io/gui
Announcement: https://opengame.io/blog/introducing-opengame-gui

This is a static review of commit d2b55f4 as available on December 28, 2026. We read documents, metadata and licensing; we did not install or run the project, call models, connect an MCP session, install its CLI, or retrieve audio/video. Configuration examples below are documentation examples, not tested integrations.

## Are these screenshots from released games?

No. OpenGame says its screens were made with Nano Banana 2 and clips with Veo 3.1 Fast. Each set is an original concept inspired by a named released game. An inspiration label does not establish original-game provenance, endorsement, authorization or working gameplay.

We parsed the repository's data/catalogue.json as ordinary JSON. The snapshot is dated December 20, 2026, and the counts agree with the README:

| Item | Static catalogue result | What it establishes |
| --- | --- | --- |
| UI sets | 1,574 | Metadata for concepts with a shared visual direction |
| Screen entries | 15,112 | Image records, not a count of playable games |
| Clip entries | 1,574 | Video metadata, not verified video contents |
| Screen types | 29 across 8 categories | HUD, inventory, maps, settings and other interface roles |
| Screens per set | 5–15 | A set need not include every possible type |

The README describes 1920×1080 WebP images and six-second clips. We did not inspect every media file or verify current hosted inventory. Only two still images were retrieved for image selection.

The cover crops a map panel from the library's Shrine Breakers concept, labelled as inspired by Fire Emblem: Three Houses. It is an AI-made reference, not a Nintendo screenshot or a game we built or tested. Its source licence remains applicable.

## What does cloning the repository give you?

The pinned tree holds documentation, taxonomy and a catalogue snapshot. It does not include a complete gallery frontend, API implementation, MCP server or full self-hosting deployment.

A clone therefore provides metadata that can be examined locally. Media addresses still point to hosted files; a catalogue is neither a complete offline asset installation nor executable UI components.

Our older article about nexu-io/opengame covers a different game studio. Its Apache-2.0 licence, templates and historical tests cannot be applied to this organization's reference database.

## Which access path fits your workflow?

| Entry | Useful for | Boundary |
| --- | --- | --- |
| Website | Human selection of a coherent reference set | Saving a personal library requires sign-in |
| MCP | Existing agents retrieving relevant screens | Public tools need no key; personal collections need a token |
| CLI | Terminal-based discovery and asset workflows | Package is @opengamehq/cli, separate from this catalogue repository |
| JSON API | Your own search, caching and reference manifests | Public and read-only, with pagination and rate limits |

The documented remote HTTP MCP address is:

```text
https://gui.opengame.io/mcp
```

Tools include search_screens, search_sets, get_set, get_screen and list_types. Starting with one set and then selecting its required screens helps preserve a coherent direction. Reading a personal collection through get_my_library has separate authentication requirements.

These unexecuted examples show the documented interface shape:

```sh
curl "https://gui.opengame.io/v1/search?q=zelda&type=inventory"
npx @opengamehq/cli gui search inventory --style pixel-art
```

A game-name search finds inspired references, not original assets. Connecting a reference service also does not supply an agent's model subscription, vision capability or inference budget.

## What does free, account-free access actually cover?

Public discovery needs neither an account nor an API key. Saving sets and screens to Your library across devices requires an OpenGame account. Programmatic access to that library uses a read-scoped token, which should stay outside source control and public configuration.

The pinned README explicitly documents 300 requests per minute per address. Free access is not unlimited throughput, unlimited concurrency or an availability guarantee. Teams sharing an outbound IP should plan around the address-level limit.

The API documents limit/offset pagination and parameter feedback through not_understood, did_you_mean and hint. A client should inspect that feedback rather than treating a misspelled filter as a precise match. We did not test rate limiting or service behavior.

![Public discovery, authenticated collections and documented service limits are separate access boundaries](../../assets/images/opengame-gui-game-ui-reference-agent-guide-fig-02.jpg)

This is an original Mycelium Protocol documentation diagram, not a screenshot of a tested integration.

## How do references become maintainable game UI?

Use the library to improve design requirements. Images can communicate hierarchy, density and visual direction; they cannot define focus movement, error messages, input mapping or a state machine for you.

First, constrain the task: a controller-first pixel RPG inventory, for example. State the viewport, minimum text size, item count and touch requirements. Filter by screen type and style, choose a coherent set, and explicitly list missing screens and states.

Second, extract implementable rules rather than copying pixels. Identify the item grid, details panel, currency display, sorting and return path. Specify selected, disabled, empty, full, long-text and confirmation states. A static picture rarely establishes these behaviors.

Third, keep a small reference manifest: set ID, screen ID, source URL, image version identifier, adopted layout principles, and characters, marks or wording you will replace. The hash in an image filename identifies a version; we did not use it to verify hosted file integrity.

Fourth, implement owned components, copy and icons with visible focus and a target-screen scaling policy. An example specification for an existing development workflow is:

```text
Goal: controller-first pixel RPG inventory.
References: inventory, settings and pause screens from one set; list gaps.
Extract: grid structure, detail panel, hierarchy and colour relationships.
Implement: own icons and copy; selected, disabled and confirmation states.
Review: small screens, long translations, visible focus and clear return paths.
Deliver: components, state list, source manifest and unresolved items.
```

This proposed workflow was not executed. It keeps visual direction separate from the specification needed to deliver working player interactions.

![Choose a coherent reference set, extract layout and state rules, then build owned UI components](../../assets/images/opengame-gui-game-ui-reference-agent-guide-fig-01.jpg)

## Is everything MIT-licensed?

No. LICENSE-CODE.md applies MIT terms to code where present. The pictures, clips, catalogue and other data use the separate OpenGame Game UI Database License v1.1. A repository licence badge does not replace those texts.

The database terms allow free use, modification, combination and display, including reference boards, articles and shipped products. They prohibit selling or renting the pictures, clips or catalogue alone or with trivial changes, and restrict repackaging into paid asset libraries, datasets or competing databases used to draw people to a paid product.

Redistribution of a substantial part must retain the licence and NOTICE and identify changes. The terms grant no rights in the inspiring games' art, characters, names or trademarks, imply no endorsement and provide no non-infringement warranty. Review the chosen material and final use rather than assuming free access clears original-game IP.

![Review permitted uses, redistribution obligations and original-game rights separately](../../assets/images/opengame-gui-game-ui-reference-agent-guide-fig-03.jpg)

## FAQ

### Does OpenGame GUI provide authentic game screenshots?

The official description says its images and clips are AI-generated concepts inspired by released games. They are useful visual references, not evidence of those games' actual screens or interaction behavior.

### Can MCP, CLI and API be used without registering?

Public discovery needs no account or API key. Saved personal collections require sign-in and programmatic read access uses a token. The public API also documents a limit of 300 requests per minute per IP address.

### Is a GitHub clone fully offline-ready?

A clone allows local reading of the supplied metadata and taxonomy. It does not automatically include all media files or the complete hosted service implementation. We did not test an offline deployment or run models or agents.

## Primary sources and related reading

Pinned repository: https://github.com/opengamehq/game-ui-database/tree/d2b55f490131ac4d45cd65257290bf29654dd85d
Catalogue fields: https://github.com/opengamehq/game-ui-database/blob/d2b55f490131ac4d45cd65257290bf29654dd85d/docs/catalogue.md
Database licence: https://github.com/opengamehq/game-ui-database/blob/d2b55f490131ac4d45cd65257290bf29654dd85d/LICENSE.md
Third-party rights notice: https://github.com/opengamehq/game-ui-database/blob/d2b55f490131ac4d45cd65257290bf29654dd85d/NOTICE.md
Different OpenGame studio: https://blog.mushroom.cv/blog/opengame-agent-game-studio-remix-verification-guide/

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted. Third-party imagery retains its source licence.
