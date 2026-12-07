---
title: "Papercraft：把纸艺风格做成可运行的网页和动画"
titleEn: "Papercraft: Pop-Up Worlds, Templates and Browser Export"
description: "Papercraft把纸张厚度、折叠铰链、层叠印刷、光照和移轴镜头整理为Agent技能，并附带浏览器模板与视频导出脚本。本文固定源码，实跑十七项基础测试、二十八项抠图检查和三十四项Chrome渲染检查，说明安装指令、场景创作与导出依赖的区别。画廊方向图、真实运行模板和未经测试的引擎移植建议需分开看。"
descriptionEn: "Papercraft packages a pop-up paper style, browser templates and video capture tools. We run original tests and separate built scenes from generated concept art."
wechatTitle: "Papercraft：立体纸艺网页与动画"
wechatDigest: "实跑纸艺模板、抠图与视频导出，看看一个技能怎样把折纸视觉变成可运行场景。"
pubDate: "2026-12-07"
updatedDate: "2026-12-07"
category: "Tech-News"
tags: ["Papercraft", "agent skills", "Three.js", "AI编程", "开源"]
heroImage: "../../assets/images/papercraft-agent-skill-popup-worlds-browser-export-banner.jpg"
lastPublishedAt: "2026-12-07T03:47:53Z"
---

> **一句话结论**：Papercraft把立体纸艺的造型、材质、动作与导出方法做成Agent技能和可运行模板，适合制作纸艺风格网页、场景与动画；安装后仍需围绕自己的题材编写场景并检查结果。

## Papercraft到底能做什么？

Papercraft让编程助手制作像立体书一样展开的网页、游戏场景和动画。项目为 `xikhar/papercraft`，MIT许可，技能元数据版本0.7.0；本次核对固定提交 `30e9aaff8aa244e2237f3ea8921952dcd2e8cda8`，日期为2026年12月7日。

完整仓库：https://github.com/xikhar/papercraft

它的画面由印在厚纸上的平面零件组成：树木可以由交叉纸片构成立体感，房屋可以折成盒体，物件从折线处弹起。柔和阴影、纸边厚度、层叠色块和浅景深镜头，共同让浏览器场景接近拍摄纸模型的效果。

源码明确把用途放在屏幕上的纸艺视觉。它不提供真实折纸教学、可打印裁切图样，也不是论文或文档处理工具。素材中换行的作者主页与 `/papercraft` 应合并为上面的完整仓库地址。

## 为什么它不只是一句“画成纸艺风”？

项目同时提供视觉规则、构造函数、固定模板、参考图和检查脚本。技能要求Agent把题材拆成可切、可折、可叠放的零件，再决定印刷纹理、光照、镜头和运动方式。

比如树的体积来自纸片交叉，屋顶来自折面，而不是把普通圆柱和立方体简单染成棕色。纸面需要适当厚度与切边，前景和远景需要不同清晰度；印花也会分层，避免所有细节都像贴在单一平面上的一张图片。

![小M把印花纸片沿折线立起，用厚度、叠层和柔和阴影组成纸艺小屋](../../assets/images/papercraft-agent-skill-popup-worlds-browser-export-fig-01.png)

这套方法允许从不同主题出发：灯塔小镇、雪地村落、火星基地或品牌落地页都能用同一类纸构造表达。具体世界的内容仍由创作者和Agent设计，画廊不是拿来整套复制的素材菜单。

## 一键安装，会装好哪些东西？

README提供的指令就是：

```bash
npx skills add xikhar/papercraft
```

它用于把技能与配套资源接到支持Agent Skills的编程助手。Skills CLI文档也将 `add` 描述为下载和配置技能的入口。本轮检查了安装说明，没有向当前用户的全局技能目录执行安装，也没有实测所有客户端的自动加载。

安装说明：https://www.skills.sh/docs/cli

技能包中的文件与真正运行画面所需的环境，要分别准备：

| 层次 | 包里提供什么 | 使用者还需要什么 |
|---|---|---|
| Agent技能 | SKILL.md与按需阅读的参考文档 | 能加载技能、编写代码的客户端与模型 |
| 浏览器画面 | 3D与2D模板、纸艺库、示例场景 | HTTP服务与浏览器；3D模板默认从CDN加载Three.js |
| 辅助脚本 | 抠图、画面测量、捕获与导出脚本 | Python及相应依赖 |
| 视频成品 | 固定时钟捕获、编码与音频混合流程 | Playwright、Chrome、ffmpeg等环境 |

因此，运行这条安装命令不等于已经生成一款新游戏，也不等于视频工具链全部就绪。另一方面，生成式图片工具是可选路径；源码允许用代码绘制纸面，只有用户要求时才引入图片生成。

## 怎样从模板变成自己的作品？

浏览器实现可以按三层理解：`assets/lib/`负责纸面、折页、动作与声音；harness负责渲染器、镜头、光照、输入和时钟；`scene.js`则定义当前作品的主题、构件和编排。

3D模板使用Three.js，默认HTML将依赖固定到 `three@0.187.0` 的CDN地址；2D模板使用Canvas。模板可以通过本地HTTP服务打开，3D还提供纸构造类型的展示页。默认依赖CDN这一点，也说明“本机运行”与“完全离线”需要分开确认。

![小M将纸艺零件、舞台装置和自己设计的场景组合起来，保持底层工具与作品内容分开](../../assets/images/papercraft-agent-skill-popup-worlds-browser-export-fig-02.png)

我更看重它把创作意图变成可调的代码：纸片沿哪条线站起、摄像机怎样移动、夜晚哪些窗户发光，都有明确的控制位置。它给Agent提供了较完整的起点，后续质量仍取决于场景设计和反复查看实际画面。

## 本机实际跑通了什么？

Mycelium Protocol在隔离克隆和临时Python环境中运行原始测试，没有修改上游代码。环境为macOS ARM64、Node.js26.10.0、Python3.12.15、Chrome158.0.8127.108、Playwright1.65.3与ffmpeg9.0.2。独立的浏览器探测显示ANGLE Metal的Apple M4渲染器。

| 原始测试入口 | 本轮结果 | 检查内容 |
|---|---|---|
| tests/unit.mjs | 17项通过 | 不依赖图形引擎的运动、形状、声音等基础逻辑 |
| tests/cutouts.py | 28/28通过 | 已知图样的抠图、透明边缘、命名和错误处理 |
| tests/browser.py | 34/34通过 | 真实Chrome页面、尺寸、光照、视频帧与音频导出 |

浏览器检查包含白天、黄昏和夜晚的画面门槛、角色纸片相交检查、1080×1920竖屏、2D模板与构造展示页。视频部分分别走WebCodecs和PNG帧路径，核对帧数、步进和颜色；还检查了影片的昼夜变化、重新开始后的光照恢复，以及指定时刻静帧与视频帧的一致性。

声音检查验证了纸张音效可导出、与音乐文件混合、音量门槛和循环末尾处理。它们是脚本化的输出检查，我们没有进行主观听感评审，也没有测量宣传中的编码速度。

这些结果证明固定模板和所覆盖的输出流程在本机可运行。本轮没有让AI从零创作一款新游戏，没有用实体手机测试，也没有比较不同Agent生成作品的质量。

## 同一个世界怎样输出横屏、竖屏和视频？

`capture.py`根据固定时钟推进场景，再输出静帧或视频。它提供16:9、9:16、方形和4K等尺寸选项，另有安全区、音频与循环参数。镜头和布局还需要配合作品内容检查，不能仅靠改变分辨率保证每种画幅都好看。

![小M用同一条时间尺对齐横屏、竖屏与视频胶片，强调相同场景的可重复捕获](../../assets/images/papercraft-agent-skill-popup-worlds-browser-export-fig-03.png)

本轮实测覆盖了1080×1920竖屏和多个较小尺寸的视频测试，不代表所有分辨率、所有设备都已经验证。实际做短视频时，可先检查一个静帧，再确认时间轴、字幕安全区和音频，最后导出完整片段。

## 画廊效果图和可运行模板，如何分辨？

仓库说明，主画廊的五个世界来自作者的源游戏；`gallery/range/`下另外16张是生成的设计方向图，不是对应场景已经完成代码构建的证明。纸艺UI图可以帮助确定视觉方向，不能据此认定库里有一整套同样的交互组件。

本文封面采用仓库自带的 `autumn-farmland.jpg`，不是本轮生成的新作品。我们另外查看了本机模板的实际渲染，两者在研究记录中分别保存了来源。

Godot、Unity、Unreal和Blender也出现在文档中，但 `references/engines.md` 明确标为未经测试的移植建议，浏览器才是其主要实现路径。本轮没有运行这些引擎。

引擎说明：https://github.com/xikhar/papercraft/blob/30e9aaff8aa244e2237f3ea8921952dcd2e8cda8/skills/papercraft/references/engines.md

本机旧版quick_validate还因不认识 `compatibility` 元数据字段而报错。现行Agent Skills规范明确允许该字段，本轮按其公开字段约定检查通过；这不能替代每个客户端的实际加载验证，也不应把旧检查器的拒绝直接当成项目格式错误。

现行规范：https://agentskills.io/specification

我的判断是，它适合想用代码控制纸艺视觉的互动页面和小型动画项目。先用模板验证环境，再替换自己的场景，比只把漂亮方向图当成交付结果更容易定位问题。若关注更广泛的游戏生产流程，可继续看本站的技能工作流研究：https://blog.mushroom.cv/blog/codex-gamestudio-skill-game-production-quality-gates/

## 常见问题

### Papercraft能生成真实可打印的折纸图纸吗？

项目技能明确不以真实折纸说明或可打印图样为用途。它主要生成屏幕上的立体纸艺视觉、互动场景、网页和动画。

### 安装指令是否会自动生成一个完整游戏？

不会。该指令安装技能与资源，具体场景仍需编写和检查；视频捕获还依赖Python、Playwright、Chrome与ffmpeg等环境。

### 本文是否验证了全部引擎和客户端？

没有。本轮原始基础、抠图与Chrome测试分别通过17、28和34项；其他引擎移植、实体手机、多客户端自动加载与新游戏生成质量未测。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。第三方代码与图片保留各自许可。

<!--EN-->

> **TL;DR**: Papercraft combines a pop-up paper visual method with agent guidance, working browser templates and capture tools. Creators still design their scenes and verify the resulting images, interaction and exports.

## What does Papercraft make?

Papercraft helps a coding assistant build web pages, game scenes and animations that unfold like a pop-up book. We reviewed the MIT-licensed xikhar/papercraft repository at commit `30e9aaff8aa244e2237f3ea8921952dcd2e8cda8` on December 7, 2026; its skill metadata identifies version 0.7.0.

Repository: https://github.com/xikhar/papercraft

Its objects resemble illustrated cardstock pieces. Crossed cards give trees volume, folded faces form houses, and hinges raise pieces from the ground. Thin edges, layered prints, soft shadows and shallow focus make the scene feel like a photographed miniature.

The skill explicitly targets on-screen paper aesthetics. It is not a source of real folding instructions, printable craft patterns or document processing. The line break in the supplied link should be repaired to the full repository URL above.

## What makes it more than a style prompt?

The package includes material rules, construction functions, a harness, references and checking scripts. It guides an agent to translate a subject into cut, folded and layered pieces before choosing prints, light, framing and motion.

A tree's volume can come from intersecting cards; a roof from folded faces. Paper thickness, visible cut edges, layered artwork and a controlled focus band all contribute to the visual result. The creator's brief determines the actual world rather than turning the gallery into a menu of parts to copy.

![Little M folds printed cards into a paper house with visible thickness, layers and soft shadows](../../assets/images/papercraft-agent-skill-popup-worlds-browser-export-fig-01.png)

## What does the installation command provide?

The README gives this command:

```bash
npx skills add xikhar/papercraft
```

It installs the skill and supporting resources for a compatible agent. The Skills CLI documentation describes add as the download-and-configuration entry point. We inspected these instructions without installing into the user's global skill directories or testing automatic loading in every client.

CLI documentation: https://www.skills.sh/docs/cli

| Layer | Included | Additional requirements |
|---|---|---|
| Agent guidance | SKILL.md and reference documents | A client and model able to load and use skills |
| Browser scene | 3D/2D templates, libraries and examples | HTTP serving and a browser; the default 3D template loads Three.js from a CDN |
| Helper scripts | Cutouts, measurement and capture utilities | Python and the relevant packages |
| Video export | Fixed-clock capture, encoding and audio mixing | Playwright, Chrome and ffmpeg |

Installing guidance does not itself produce a new game or configure every export dependency. Image generation is optional: paper artwork can be drawn in code, with image tools introduced when the user requests them.

## How does a template become your own project?

The browser code has three useful layers. Assets/lib supplies paper construction, motion and sound. The harness handles the renderer, camera, lighting, input and clock. Scene.js defines a particular project's objects and choreography.

The 3D template uses Three.js and pins its default CDN dependency to version 0.187.0. The 2D template uses Canvas. Both can be served over HTTP, and the 3D package includes a structure sampler. Local execution with a CDN dependency should not be mistaken for a fully offline setup.

![Little M combines reusable paper tools, a stage harness and an original scene](../../assets/images/papercraft-agent-skill-popup-worlds-browser-export-fig-02.png)

This provides concrete places to control hinge motion, camera movement and illuminated windows. It gives an agent a substantial starting point while leaving the quality of the finished scene dependent on design and inspection.

## What did the local tests verify?

Mycelium Protocol ran unchanged upstream tests in an isolated clone and temporary Python environment. The machine used macOS ARM64, Node.js 26.10.0, Python 3.12.15, Chrome 158.0.8127.108, Playwright 1.65.3 and ffmpeg 9.0.2. A separate browser probe reported an ANGLE Metal Apple M4 renderer.

| Original test entry | Result | Coverage |
|---|---|---|
| tests/unit.mjs | 17 passed | Engine-free motion, geometry and sound logic |
| tests/cutouts.py | 28/28 passed | Known-shape cutouts, alpha edges, naming and error handling |
| tests/browser.py | 34/34 passed | Real Chrome pages, frame sizes, light, video and audio export |

The browser suite checks day, dusk and night look gates, hero-card intersections, 1080×1920 portrait output, the 2D template and structure sampler. Video checks exercise both WebCodecs and PNG paths, comparing frame counts, step order and colours. Film checks cover changing light, restart state, and agreement between a timed still and its video frame.

Audio checks cover paper sound export, mixing, level thresholds and loop-ending behavior. We did not perform subjective listening evaluation or measure the advertised encoding speed.

These results establish that the tested templates and export paths run on this machine. We did not ask an AI to build a new game from scratch, test a physical phone or compare generated project quality across agents.

## How does one world produce several formats?

Capture.py advances the scene on a fixed clock and exports stills or video. Options include landscape, portrait, square and 4K sizes, with safe-area, audio and loop controls. The camera and layout still need inspection for each composition; changing dimensions alone cannot ensure a good frame.

![Little M aligns landscape, portrait and video outputs with one shared timeline](../../assets/images/papercraft-agent-skill-popup-worlds-browser-export-fig-03.png)

Our tests include 1080×1920 portrait output and several smaller video fixtures, not every resolution or device. A practical workflow is to inspect a still, check timing and safe areas, then export the complete clip.

## Which gallery images represent built scenes?

The repository describes five main-gallery worlds as stills from the author's source game. Sixteen additional images under gallery/range are generated direction frames, not proof that the depicted scenes were implemented. The paper-UI image offers visual direction rather than a demonstrated component library.

This article's cover adopts the bundled autumn-farmland.jpg. It is not a new work generated in our test. We also inspected an actual local template capture and recorded these sources separately.

Godot, Unity, Unreal and Blender appear in the documentation, but references/engines.md explicitly calls them untested porting notes. The implemented path is browser-first; we did not run those engines.

Engine notes: https://github.com/xikhar/papercraft/blob/30e9aaff8aa244e2237f3ea8921952dcd2e8cda8/skills/papercraft/references/engines.md

Our older quick_validate utility rejected the compatibility metadata field. The current Agent Skills specification explicitly permits it; the documented field contract checked separately passes. That does not establish loading behavior in every client, and the old validator's rejection should not be treated as proof that the project violates the current format.

Current specification: https://agentskills.io/specification

Papercraft is useful for interactive pages and small animations where code-level control over a paper aesthetic matters. Start by running a template, then replace the scene and inspect the output. For broader game-production workflows, see: https://blog.mushroom.cv/blog/codex-gamestudio-skill-game-production-quality-gates/

## FAQ

### Does Papercraft generate printable folding patterns?

That is explicitly outside the skill's intended use. It targets on-screen paper-style scenes, interfaces, games and animations.

### Does installing the skill create a complete game?

No. Installation supplies guidance and resources. A project still needs scene implementation and verification, while capture and video export require the appropriate browser and Python tooling.

### Were all clients and engines tested?

No. The original unit, cutout and Chrome suites passed 17, 28 and 34 checks respectively. Other-engine ports, physical phones, multi-client loading and AI-generated new-game quality were not evaluated.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted. Third-party code and images retain their own licenses.
