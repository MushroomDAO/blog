---
title: "OpenTV：用Agent编排短剧工作流，本地导出到哪一步"
titleEn: "OpenTV: Agent Video Workflows and Local Export Checks"
description: "OpenTV把短剧与漫剧的脚本、画布、关键帧、生成模型和FFmpeg导出连接起来，供创作者及编码Agent使用。本文核对远端模板与本地回退的区别、开源许可和模型成本范围，运行11项导出规划与7项真实字幕合成测试，区分可验证的本地能力与尚未验证的整片质量、成本及收益。"
descriptionEn: "Review OpenTV's short-drama workflows, remote templates and local FFmpeg export, with eighteen existing tests and clear limits on generation and cost claims."
wechatTitle: "OpenTV：Agent短剧工作流与本地导出"
wechatDigest: "画布连接脚本、生成和成片，18项本地测试通过，模板、成本与整片质量仍需分开核对。"
pubDate: "2026-12-23"
updatedDate: "2026-12-23"
category: "Tech-News"
tags: ["AI Agent", "视频制作", "开源", "FFmpeg", "工作流"]
heroImage: "../../assets/images/wallstreet-explainer-agent-video-production-guide-banner.jpg"
lastPublishedAt: "2026-12-23T03:32:39Z"
---

> **一句话结论**：OpenTV把生成模型与本地成片工具组织成短剧工作流；本次18项导出与字幕测试通过，但模板目录、云端生成、整片质量、制作成本及传播收益是不同层面的验证问题。

OpenTV是面向短剧、漫剧等内容的创作工作台。它用画布连接脚本、镜头、关键帧、视频、声音与导出，也提供MCP接口，让编码Agent参与操作这些步骤。

官方仓库：https://github.com/nexu-io/opentv

本次源码固定在`3bbb59e71423a91b67afe211b2b1f972d3038841`，根包版本为`0.1.3`，代码采用Apache-2.0许可。以下介绍以该快照、官方说明和定向本地测试为依据。

## 画布的价值，是保留镜头之间的关系

制作一段短剧，常见返工不只发生在最终剪辑：角色设定变了、某张关键帧不合适、配音长度超过镜头，都会影响后续步骤。

OpenTV把这些内容放进有依赖关系的画布。产品设计中的重点，是把一次生成放回具体镜头和素材关系里，让创作者或Agent能定位下一步应处理的对象，而不是只保留一批彼此无关联的输出文件。

这对协作有意义，但保存工作流并不自动保证角色一致、表演自然或叙事成立。生成结果仍需要逐镜头检查，修改上游素材后也要重新确认下游是否适用。

![小M把脚本、关键帧、镜头与声音连接到画布，再进入本地导出](../../assets/images/opentv-agent-video-workflow-local-export-review-fig-01.png)

## “210+模板”与源码里的4份JSON，并不矛盾

README宣传210多个可复用模板。核对当前快照，`templates/workflows/`目录包含4份轻量JSON工作流；它不是整个产品的全部模板清单。

模板目录说明解释了这一区别：正常模式会读取公共CDN目录及远端项目包，离线时回退到本地模板。大型媒体使用Git LFS或另行发布的存储包，不要求普通克隆把所有视频、图片和项目资产一并下载。

因此，不能从“源码可克隆”推导出“宣传中的所有模板和媒体都已完整离线附带”。反过来，也不能只数这个目录的4个文件，就断言线上目录的数量不真实。本次没有遍历或执行全部远端模板。

对准备试用的创作者，更实用的问题是：目标模板是否可取得、媒体是否完整、依赖哪些模型，以及已有素材是否有权继续使用。

模板说明：https://github.com/nexu-io/opentv/blob/3bbb59e71423a91b67afe211b2b1f972d3038841/templates/README.md

## 本地优先，具体体现在哪里？

本地项目文件、画布状态和FFmpeg成片链路，是OpenTV的一个重要特点。桌面端采用Electron，源码服务以Node运行，并提供浏览器工作台和Headless接口。

但“本地优先”不等于所有环节离线。远端模板会使用网络，图像、视频、语音等生成任务也可能请求所选服务。自带API Key只是更换计费与配置方式，不会消除模型服务费用。

| 环节 | 应怎样理解 |
|---|---|
| 项目与画布 | 保留创作结构和本地文件，便于继续编辑 |
| 模板 | 可能来自本地回退，也可能需要远端目录和项目包 |
| 模型生成 | 取决于具体提供方、模型及任务配置 |
| FFmpeg交付 | 可在本机合成、处理音轨与字幕 |

从源码使用相关工具，需要Node.js 22.19+与FFmpeg、FFprobe等环境。源码根包另列npm 11.10+要求。本次没有安装桌面应用、启动完整Web工作台或执行会修改Agent全局配置的接入命令。

![小M区分本地项目和导出，以及需要网络的模板与模型服务](../../assets/images/opentv-agent-video-workflow-local-export-review-fig-02.png)

## 本次18项测试，真正覆盖了什么？

检查选择了两个不需要付费模型服务的现有测试文件：

- `tests/export-plan.test.ts`：11项通过，覆盖导出源的顺序、缺失镜头、默认画幅、不同素材尺寸等规划行为。
- `tests/ffmpeg-burn-subtitles.test.ts`：7项通过，实际调用本机FFmpeg与FFprobe，生成合成测试素材并检查字幕、音轨及输出。

第二组并非只检查一个计划对象。测试使用灰色视频、合成音调和中文SRT，验证H.264/AAC、可选择字幕与烧录字幕的区别、中文换行及文字像素范围等。测试生成的临时成片随后由测试清理，没有将其包装成一部已完成的短剧。

| 验证对象 | 本次结果 |
|---|---|
| 导出规划 | 11项现有测试通过 |
| 字幕与音频本地合成 | 7项现有测试通过，无跳过 |
| 全量模板、真实模型、MCP集成 | 未验证 |
| 完整Web或Electron用户流程 | 未验证 |
| 成本、生成速度、播放量与收入 | 未测量 |

检查在macOS环境完成，上游受版本控制的源码未修改。不能据此保证Windows、Linux的字体与字幕表现相同，也不能把局部测试当作整套产品验收。

## 成片检查与“爆款收益”之间还有距离

README把低成本制作、播放量和短剧收入放在醒目位置。本次没有独立核对其案例、成本基线或收益归因，因此不把相关倍数和金额作为实测结论。

一次制作的支出，取决于镜头长度、分辨率、模型、生成次数、配音和返工。FFmpeg在本地执行，并不能代表上游所有素材都免费；模型单价低，也不等于每段可用素材的成本一定低。

比起先估计一部剧能赚多少，更容易核验的起点是完成一个小样：镜头是否连贯、字幕是否正确、人物与声音是否获得必要授权，工程能否在下一次修改时继续使用。传播和收益还受到内容、平台与运营影响。

![小M分别核对本地导出、整片质量与成本记录，没有把测试通过等同于收益保证](../../assets/images/opentv-agent-video-workflow-local-export-review-fig-03.png)

## 开源许可也要按对象区分

仓库代码采用Apache-2.0，NOTICE列出上游项目和第三方依赖。这不自动替远端媒体、模型权重、服务条款、声音或人物形象完成授权。

复用一个工作流，和复用其中的视频、音乐、肖像是不同的事情。开源代码提供了检查和修改工具的条件；实际成片仍需核对所使用素材的权利。

许可与声明：https://github.com/nexu-io/opentv/blob/3bbb59e71423a91b67afe211b2b1f972d3038841/NOTICE

## 常见问题

### 克隆仓库就有全部210多个模板和媒体吗？

不能这样推断。当前轻量目录只有4份JSON，官方说明还有远端目录、项目包与本地回退。本次未验证全部线上资源。

### 不登录OpenTV，就能免费完成所有生成吗？

自带Key可以减少对统一登录入口的依赖，但生成任务仍受提供方计费、模型能力和网络条件影响。本地导出也不代表上游素材免费。

### 18项通过是否意味着已经实测自动短剧生产？

没有。检查覆盖导出规划及本地字幕、音频合成，没有运行完整工作台、真实模型生成或整部短剧制作。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: OpenTV connects generative services with local short-drama workflows and export tools. Eighteen export/subtitle tests passed here; catalog completeness, generation quality, production cost and audience revenue remain separate questions.

Repository: https://github.com/nexu-io/opentv

Snapshot: `3bbb59e71423a91b67afe211b2b1f972d3038841`, root package 0.1.3, Apache-2.0.

## Preserve the relationships between shots

OpenTV's canvas connects scripts, keyframes, video, audio and final output, with MCP interfaces for coding agents. Keeping generated assets attached to a shot and its dependencies can make revisions easier to locate.

That structure does not itself establish consistent characters, convincing performances or a coherent story. Outputs still need review, especially when earlier assets change.

![Little M connects scripts, frames, shots and sound before local export](../../assets/images/opentv-agent-video-workflow-local-export-review-fig-01.png)

## Template marketing and local source files describe different scopes

The README advertises over 210 remixable templates. The checked-out templates/workflows directory contains four lightweight JSON workflows, not the complete product catalog.

Its documentation explains the default public CDN catalog and remotely published project bundles, with local fallback offline. Large media may use Git LFS or separate storage packages.

A normal clone therefore does not establish that every advertised workflow and media file is fully included offline. Nor does counting one local directory disprove the live catalog. We did not execute or audit all remote templates.

Template documentation: https://github.com/nexu-io/opentv/blob/3bbb59e71423a91b67afe211b2b1f972d3038841/templates/README.md

## Local-first has specific boundaries

Local project files, editable canvas state and FFmpeg export are central parts of the design. Electron provides the desktop shell, with Node services, a browser workspace and headless interfaces.

Remote templates and model generation can still require network services. Bringing an API key changes configuration and billing responsibility; it does not remove provider charges.

Source tools require Node.js 22.19+, FFmpeg and ffprobe; the root package also declares npm 11.10+. We did not install the desktop app, launch the full web workspace or modify global Agent/MCP host configuration.

![Little M separates local projects/export from remote templates and generation services](../../assets/images/opentv-agent-video-workflow-local-export-review-fig-02.png)

## What the eighteen tests establish

Eleven existing export-plan tests passed, covering source ordering, missing shots, aspect-ratio defaults and asset dimensions. Seven existing subtitle/audio tests also passed without skips.

The second group invokes real local FFmpeg and ffprobe using synthetic gray footage, tones and Chinese subtitles. It checks H.264/AAC, selectable versus burned captions, wrapping and decoded text-pixel bounds. Test outputs are temporary and cleaned up; they are not a delivered short drama.

This was a macOS check with tracked source unchanged. We tested no full Electron/web user journey, model generation, complete template catalog, MCP integration, production cost, speed or revenue. Other platforms' fonts and caption behavior remain unverified.

## Export success is different from a successful production

We did not independently verify the README's savings or monetization examples, so this review reports no measured cost multiple, audience result or income figure.

Usable-output cost depends on duration, resolution, model, repeated takes, voice work and revision. Local FFmpeg does not make upstream assets free. A useful first acceptance target is a small coherent sequence with correct subtitles, usable source files and cleared materials.

![Little M checks export, film quality and cost records separately](../../assets/images/opentv-agent-video-workflow-local-export-review-fig-03.png)

## Check rights per asset

Apache-2.0 covers repository code, with upstream/dependency notices in NOTICE. It does not automatically clear remote media, model weights, service terms, music or likenesses. Reusing a graph and reusing its assets are distinct decisions.

Notices: https://github.com/nexu-io/opentv/blob/3bbb59e71423a91b67afe211b2b1f972d3038841/NOTICE

## FAQ

### Does cloning include every advertised template and media asset?

Not established. Four lightweight JSON workflows are present in that directory, with documented remote catalogs, project bundles and offline fallback.

### Does login-free BYOK mean every generation is free?

No. Provider pricing, model capability and network conditions still apply. Local export does not remove upstream production costs.

### Do eighteen passes establish automatic short-drama production?

No. They cover export planning and local caption/audio processing, not the full workspace or real-model production workflow.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
