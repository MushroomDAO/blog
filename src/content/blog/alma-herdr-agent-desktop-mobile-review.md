---
title: "Alma：把编程 Agent 带到桌面和手机，先分清界面与执行端"
titleEn: "Alma: Coding Agents Across Desktop and Phone"
description: "Alma 是 yetone 开源的 Agent 工作台和 herdr 图形客户端，把编程会话、待确认事项与手机访问集中管理。本文依据固定提交介绍 Go 原生桌面、内置助手、Skills、MCP 与本地记忆，并区分手机控制、远端执行、模型费用和数据去向，说明主项目与第三方许可边界；仅作静态核对。"
descriptionEn: "A source-based review of Alma's herdr GUI, native desktop, mobile access, Skills, MCP and local memory, with clear runtime, privacy and provider-cost boundaries."
wechatTitle: "Alma：桌面与手机共管编程Agent"
wechatDigest: "Alma集中管理编程会话与远程访问，但本地存储不等于离线推理，手机也需要在线执行端。"
pubDate: "2026-12-26"
updatedDate: "2026-12-26"
category: "Tech-News"
tags: ["AI编程", "Agent", "MCP", "开源工具"]
heroImage: "../../assets/images/dsh-remote-deepseek-harness-mobile-tailscale-pwa-mac-banner.jpg"
lastPublishedAt: "2026-12-26T02:33:13Z"
---

> **一句话结论**：Alma 把编程 Agent 的会话、等待确认的事项和手机访问集中到一个工作台，适合需要来回照看多个任务的开发者。

项目地址是 https://github.com/yetone/alma ，主项目采用 MIT 协议。本文按 2026 年 12 月 26 日读取的提交 `6e4518df14e74b78171f7e0e3c5b63aa5782fdc7` 核对 README、功能文档、平台说明和许可，没有安装或运行 Alma，没有调用模型验证功能，也没有做性能或安全测试。

## Alma 解决的是哪一种开发负担？

一个终端在改接口，另一个 Agent 在排查测试，第三个任务等待授权。实际拖慢人的往往是判断哪个任务需要自己，以及找到正确的窗口继续对话。Alma 的 herdr 界面将这些会话整理成聊天，区分需要输入、正在工作和已经完成的状态。

官方文档列出 Claude Code、Codex、pi 等 Agent 的转录与交互支持；不认识的程序仍可显示为终端。已有 Agent 继续在 herdr 的运行环境里工作，Alma 负责呈现内容、状态和输入。现有运行环境、凭证与提供商的使用条件仍然存在。

这个分工决定了它的主要价值：降低人切换任务的成本。把多个任务摆在一起，并不直接证明任务成功率提高，也不意味着可以无限并行。需要多少人工确认，仍取决于具体任务、权限设置和底层 Agent。

![Alma 官方 herdr 桌面截图：任务状态列表与会话输入区](../../assets/images/alma-herdr-agent-desktop-mobile-review-fig-02.webp)

*图：项目官方截图，用于说明布局；不是本文运行结果。截图中的操作与测试文字属于项目演示。*

## 先分清两套能力：herdr 客户端和内置助手

除了接入已有编程 Agent，Alma 还有自己的 Agent harness，文档列有模型供应商配置、Skills、MCP、内置浏览器和本地记忆。两种使用方式可以在同一产品里共存，但依赖不同。

| 使用方式 | Alma 负责什么 | 还需要什么 |
| --- | --- | --- |
| herdr 会话管理 | 展示 Agent 输出、任务状态与输入 | herdr、对应 Agent 及其凭证 |
| Alma 内置助手 | 组织对话、模型调用和工具能力 | 已配置的模型服务与相关权限 |
| 手机访问 | 展示会话、接收通知和发送操作 | 在线的桌面或服务器执行端 |

Skills 可以承载重复工作说明，MCP 可以连接外部工具。它们扩展助手能做的事，同时也引入工具端的访问范围。安装一个技能或连接一个服务，并不会自动消除模型费用、服务鉴权或操作确认。

本地记忆也要拆开看：保存位置与处理位置是两个问题。记忆提取、向量化、查询改写等后台步骤可能使用配置的模型。即便聊天和记忆保存在本机，接入在线模型后仍可能产生请求和费用。

![Alma 官方桌面助手截图：聊天、侧栏与工具入口](../../assets/images/alma-herdr-agent-desktop-mobile-review-fig-01.webp)

*图：官方桌面助手示意。画面中的模型名称与回答仅为演示，不代表推荐或实测。*

## 手机上能继续工作，执行端需要满足什么条件？

官网提供 macOS、Windows、Linux 桌面入口，iPhone/iPad 通过 TestFlight 测试版分发，Android 提供 APK。移动端可以访问聊天和 herdr 会话，其作用主要是把远端正在进行的工作带到手机屏幕上。

因此，“离开桌面仍能回复”有一个前提：真正运行任务的电脑或服务器仍然可用。文档明确指出，工作期间保持电脑唤醒的开关可以避免空闲休眠，但关闭笔记本盖子仍会休眠。不能据此宣称合盖后本机 Agent 一定继续运行。

多电脑连接支持 Alma 配对，能直接走局域网时优先直连，否则使用中继。另一条 SSH 路径要求免密 SSH 与 Herdr Core，文档目前将远端目标限定为 macOS、Linux，且部分工作树和模型选择功能尚未提供。远端主机持续工作时，本地客户端休眠才不必等同于任务停止。

![Alma 官方 iPhone 截图：按待处理、工作中和已完成分组的 Agent 会话](../../assets/images/alma-herdr-agent-desktop-mobile-review-fig-03.webp)

*图：官方移动端示意，不能据此推断手机在本地执行大模型推理。*

## 本地优先的数据，究竟会去哪里？

Alma 的浏览器扩展隐私政策把数据流分成三个方向：扩展连接本机 Alma；完成任务所需的页面内容可能交给所选模型提供商；配对后的设备通过直连或中继交换内容。登录页面中的个人信息也可能出现在任务所读取的内容里。

这里应分别判断本地存储、模型处理和设备间传输。项目对中继默认端到端加密的描述，是作者的产品与文档声明，本文没有做密码协议或实现安全验证；这种传输声明也不能推导出模型供应商不会收到请求内容。

另一个容易误读的细节是：这份政策主要覆盖 **Alma Browser 扩展**。扩展称自身没有分析服务，但政策另行说明 Alma 应用可以发送匿名使用统计，并可在 Settings → Privacy 关闭。不能把扩展的陈述扩大成整个应用“绝无遥测”。

实际选用时，先明确哪些目录、网页和服务会成为任务上下文，再决定对应模型与工具能接触哪些信息。远程配对链接同样需要妥善保存，文档将它视作访问凭证，而不只是一个方便分享的网址。

## 当前架构与下载入口，哪些信息容易看错？

当前 README 将 `desktop-native/` 定义为 Go + Mygo 原生桌面端；`electron/` 目录现在承载无界面的 Node.js `alma-server` 侧车。`server-go/` 正在承接服务端能力，尚未迁移的部分继续交给 Node 子进程。仅凭旧目录名判断“整个桌面端仍是 Electron”会失真。

固定提交的包元数据版本为 `0.4.3079`；本次独立查询安装包仓库时，最近公开 release 是 `v0.4.3078`，有 34 个发布附件。源码元数据和安装包发布节奏可以不同。主仓库没有 release 条目也不等于没有安装包，分发入口是官网及独立的 `yetone/alma-releases` 仓库。

对普通使用者，更实际的入口是官网选择平台，而非先按源码构建。MIT 适用于主项目；打包的第三方代码保留各自许可证，应一并看 `THIRD_PARTY_NOTICES.md`。本文未下载或检查安装包签名，也不对各平台运行效果作保证。

## 常见问题

### Alma 是一个新的大模型吗？

不是。Alma 是 Agent 工作台和 herdr 图形客户端，也提供自己的助手运行框架。回答质量与费用仍受底层模型、Agent 和服务配置影响。

### 使用手机端，电脑可以关机吗？

如果任务运行在这台电脑，关机后无法继续依赖它执行。只有另一个仍在线的远端执行端承接工作时，本地客户端离线才不必让任务停止。

### 开源和本地记忆是否意味着完全免费、完全离线？

不能这样推断。MIT 开源不提供免费的第三方模型额度；本地保存聊天或记忆，也不阻止已配置的在线模型处理相关请求。应分别确认存储、模型调用和远程连接设置。

## 一手资料与延伸阅读

官网及下载：https://alma.now/#download

源码与 MIT 许可：https://github.com/yetone/alma

固定版本 README：https://github.com/yetone/alma/blob/6e4518df14e74b78171f7e0e3c5b63aa5782fdc7/README.md

功能与平台文档：https://github.com/yetone/alma/tree/6e4518df14e74b78171f7e0e3c5b63aa5782fdc7/website/docs-src

安装包发布：https://github.com/yetone/alma-releases/releases

浏览器扩展隐私说明：https://github.com/yetone/alma/blob/6e4518df14e74b78171f7e0e3c5b63aa5782fdc7/website/docs-src/privacy.md

相关工程背景：https://blog.mushroom.cv/blog/stanford-cs146s-modern-software-developer-ai-coding-agent-mcp-course/

封面复用既有网络连接主题图片；正文三图来自该固定提交中的 `website/assets/site/`，按 MIT 项目素材采用并标注，第三方权利仍归相应权利人。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Alma brings coding-agent conversations, approval queues and phone access into one workspace for developers who need to supervise several tasks.

Alma is the MIT-licensed project at https://github.com/yetone/alma . This review reads public documentation and source at commit `6e4518df14e74b78171f7e0e3c5b63aa5782fdc7`, checked on December 26, 2026. We did not install or run Alma, invoke models to validate it, or perform performance or security tests.

## What development overhead does Alma address?

When several agents are running, finding the task that needs attention becomes work of its own. Alma's herdr interface presents conversations and distinguishes tasks that need input, are working, or have finished. Documentation names agents including Claude Code, Codex and pi; unrecognized programs can still appear as terminals.

The underlying agents continue to run in herdr. Alma presents their output and status and forwards input. Existing agent runtimes, credentials and provider conditions still matter. The practical benefit is a more manageable queue of human attention. A consolidated interface alone does not establish higher task success rates or unlimited useful concurrency.

![Official Alma herdr desktop screenshot showing task status and conversation input](../../assets/images/alma-herdr-agent-desktop-mobile-review-fig-02.webp)

*Official project screenshot, not a result from our execution. Commands shown inside it are part of the author's demonstration.*

## Separate the herdr client from Alma's own assistant

Alma also includes its own agent harness, with provider settings, Skills, MCP, a browser and local memory. These are related but distinct ways to use the same application.

| Mode | What Alma provides | Additional dependency |
| --- | --- | --- |
| herdr conversation management | Agent transcripts, status and input | herdr, the relevant agent and credentials |
| Alma assistant | Conversation, model requests and tools | Configured model service and permissions |
| Phone access | Conversation views, notifications and input | An available desktop or server host |

Skills package reusable instructions, while MCP connects tools and services. Neither removes provider charges, authentication requirements or the need to decide which operations a tool may perform.

Local memory has a similar distinction: storage location and processing location are separate. Extraction, embeddings and query rewriting may use configured models. Chats can stay in a local database while related processing still makes online requests and incurs costs.

![Official Alma desktop assistant screenshot with chat, sidebar and tool controls](../../assets/images/alma-herdr-agent-desktop-mobile-review-fig-01.webp)

*Official illustrative screen. Its model label and answer are not recommendations or results measured for this review.*

## What must remain available for phone access?

The website offers desktop downloads for macOS, Windows and Linux, an iPhone/iPad TestFlight beta, and an Android APK. Mobile access brings conversations and herdr sessions to a smaller screen; it does not establish that the phone runs the underlying model.

The host doing the work must remain available. Documentation explicitly says the keep-awake setting prevents idle sleep but does not prevent laptop lid closure from putting the computer to sleep. Phone access therefore does not imply that a task on a closed or powered-off laptop will continue.

Multi-computer pairing uses a direct LAN connection when possible and a relay otherwise. A separate SSH path needs passwordless SSH and Herdr Core. The documented remote targets for that path are macOS and Linux, with some worktree and model-selection options not yet available. A remote task can outlive the local client's sleep when its remote host keeps running.

![Official Alma iPhone screenshot grouping agent sessions by attention and progress](../../assets/images/alma-herdr-agent-desktop-mobile-review-fig-03.webp)

*Official mobile illustration, not evidence of on-phone model inference.*

## Where can locally stored data go?

The browser-extension policy describes three flows: the extension talks to Alma on the same computer; task-relevant page content may go to the selected AI provider; paired devices exchange content directly or through a relay. Content read from signed-in pages can include personal information.

Local storage, model processing and device transport need separate decisions. The project's description of default end-to-end encryption is an author claim, not a security result independently established here. Transport encryption also does not mean that a model provider receives no task content.

The policy principally covers the Alma Browser extension. Although the extension says it has no analytics, the document separately says the Alma app can send anonymous usage statistics, which can be disabled in Settings → Privacy. Extending the extension's statement to a blanket claim of no application telemetry would be inaccurate.

Before adopting the tool, identify which folders, pages and services become task context, then decide which providers and tools may receive that context. Pairing links should also be treated as access credentials, as the documentation describes, rather than ordinary shareable links.

## Architecture and download details worth checking

The current README identifies `desktop-native/` as the Go + Mygo native desktop app. The `electron/` directory now contains the headless Node.js `alma-server` sidecar. `server-go/` is taking over server functions while running remaining Node functionality as a child process. The old directory name alone is insufficient to classify the current desktop architecture.

Package metadata at the pinned commit says `0.4.3079`. Our separate installer-repository lookup returned public release `v0.4.3078` with 34 assets. Source metadata and packaged releases can progress on different schedules. An empty release list in the main repository does not mean installers are unavailable: distribution is linked from the website and `yetone/alma-releases`.

For ordinary users, the website's platform downloads are the relevant entry point. MIT covers the main project; bundled third-party code retains its own licenses, described in `THIRD_PARTY_NOTICES.md`. We did not download installers, inspect signatures or establish platform compatibility through execution.

## FAQ

### Is Alma a new language model?

No. It is an agent workspace and herdr GUI client, with an additional assistant harness. Capabilities and charges still depend on the selected models, agents and services.

### Can I turn off my computer and keep working from my phone?

Not when that computer is the execution host. Another available remote host must be doing the work for the task to continue independently of the local client.

### Does open source with local memory mean free and offline?

No. MIT licensing does not include third-party model credits. Local storage does not prevent configured online models from processing requests. Review storage, provider and remote-access settings separately.

## Sources and related reading

Website and downloads: https://alma.now/#download

Source and MIT license: https://github.com/yetone/alma

Pinned README: https://github.com/yetone/alma/blob/6e4518df14e74b78171f7e0e3c5b63aa5782fdc7/README.md

Feature and platform documentation: https://github.com/yetone/alma/tree/6e4518df14e74b78171f7e0e3c5b63aa5782fdc7/website/docs-src

Installer releases: https://github.com/yetone/alma-releases/releases

Browser-extension privacy policy: https://github.com/yetone/alma/blob/6e4518df14e74b78171f7e0e3c5b63aa5782fdc7/website/docs-src/privacy.md

Related engineering context: https://blog.mushroom.cv/blog/stanford-cs146s-modern-software-developer-ai-coding-agent-mcp-course/

The cover reuses existing network-themed artwork. The three body images come from `website/assets/site/` at the pinned commit, credited as project material under MIT; third-party rights remain with their owners.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
