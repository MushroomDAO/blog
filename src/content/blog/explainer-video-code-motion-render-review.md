---
title: "Explainer Video：用代码做讲解短片，实际导出横竖两版"
titleEn: "Explainer Video: Code-Based Films and a Local Render Test"
description: "doorlessai/explainer-video提供132种Three.js、WebGL和Canvas动画模板，可接入编程Agent并在本地导出视频。本文实际检查一个模板的横竖比例、导出两段H.264样片，说明132种风格与仓库一键生成的区别，以及零视频API成本、自动质检和配音能力的实际边界。"
descriptionEn: "Explore explainer-video's 132 code-based templates, local H.264 exports in two aspects, visual QA, repo-launch limits and the scope of its zero-video-API-cost claim."
wechatTitle: "Explainer Video：代码也能拍短片"
wechatDigest: "132种代码动画模板，实际导出横竖两版，核对本地渲染、自动质检与成本边界。"
pubDate: "2026-12-21"
updatedDate: "2026-12-21"
category: "Tech-News"
tags: ["AI Agent", "视频生成", "Three.js", "开源工具", "创作工具"]
heroImage: "../../assets/images/explainer-video-code-motion-render-review-banner.jpg"
lastPublishedAt: "2026-12-21T02:09:29Z"
---

> **一句话结论**：Explainer Video把讲解动画做成可修改、可按时间重渲染的代码模板；本次跑通了一个模板的横竖版静音短片导出，配音、完整成片和全部风格仍需分别验收。

如果你要介绍一个开源项目，片中的命令、版本号或产品名称经常变化。能否只改这些内容，再稳定导出相同镜头，往往比一次生成惊艳画面更实用。

Explainer Video选择用Three.js、WebGL和Canvas构建动画，再通过浏览器逐帧捕获，用FFmpeg输出视频。编程Agent可以帮助选择风格、整理脚本和修改场景，但渲染本身走代码路径。

仓库：https://github.com/doorlessai/explainer-video

在线画廊：https://doorlessai.github.io/explainer-video/

本次检查固定在提交`54a75ec737d3f184998b5efeff1e823d6253c048`，包版本为4.0.0。仓库采用MIT许可。

## 它提供的是风格模板和渲染引擎

本地CLI列出了132个模板，分为8类。项目将其中100个定位为受YouTube讲解频道视觉语言启发的风格，另外32个面向产品发布、开发者演示和短视频等场景。

这类工具适合程序化图表、设备展示、地图、数学解释和排版动画。文字和数字由代码控制，修改一条命令可以保留其余场景，不必重新抽取整段生成结果。

但“可确定地绘制”并不等于“内容一定正确”。数据有没有来源、镜头是否讲清楚因果、旁白会不会夸大产品，仍然要由创作者检查。风格目录也只是创作起点，不代表与参考频道存在合作或背书。

![小M把脚本和数据放进代码场景，再通过浏览器和编码器输出视频](../../assets/images/explainer-video-code-motion-render-review-fig-01.png)

## 132种风格，不等于132种仓库一键改编

CLI有两种不同工作方式。

一种是选择模板或自定义HTML，修改内容后渲染。另一种是传入GitHub仓库或本地项目，生成产品发布片。

在这份源码中，即时仓库输入路径只允许三类发布模板：`macbook-3d-showcase`、`github-3d-skyline`和`cli-terminal-launch`。它不能据此被理解成“任意仓库自动适配全部132种风格”。

想用其他风格，需要阅读对应`STYLE.md`，调整场景、文案和时序。这个额外步骤很重要：把仓库描述塞进模板，不能自动替代选题、分镜和事实核对。

CLI源码：https://github.com/doorlessai/explainer-video/blob/54a75ec737d3f184998b5efeff1e823d6253c048/core/cli.mjs

## 本次实际跑通了什么？

我们在临时目录安装项目依赖，没有把它注册成全局Skill，也没有更改现有Agent配置。环境使用Node 26.10.0、本机Chrome和FFmpeg。

选择的模板是`cli-terminal-launch`。先运行双比例可读性检查：

```bash
node core/render/readcheck.mjs cli-terminal-launch --aspect both
```

第一次检查因Python缺少NumPy而失败。随后在独立Python 3.12环境安装NumPy和Pillow，通过`EXPLAINER_PYTHON`指定解释器；未修改项目源码，两个比例均通过，报告无问题。

再导出一个明确缩小范围的样片：

```bash
node core/cli.mjs render cli-terminal-launch \
  --aspect both --duration 4 --fps 12 --silent \
  --out /tmp/cli-sample.mp4
```

实际输出与ffprobe检查结果：

| 项目 | 横版 | 竖版 |
|---|---|---|
| 分辨率 | 1920×1080 | 1080×1920 |
| 编码 | H.264 | H.264 |
| 时长与帧数 | 4秒、48帧 | 4秒、48帧 |
| 帧率 | 12fps | 12fps |
| 音轨 | 无 | 无 |

我们查看了两段样片2秒处的画面：标题、立体控制台和底部文字均可见，横竖版布局不同。仓库已有的12项缩略图测试也通过。

这证明一个模板的本地检查和导出链路可用，不代表完整影片已经验收。样片只取模板开头4秒，帧率低于通常成片配置；没有测试全部132个模板，也未验证旁白、字幕对齐、音频混音或响度。

![小M分别检查横版与竖版样片，并把静音短片与完整配音成片分开验收](../../assets/images/explainer-video-code-motion-render-review-fig-02.png)

## 自动质检能帮忙，但不能替代观看

Readcheck会检查文字边界和重叠，并通过抽样画面分析空白、对比度和运动变化。它能捕捉一部分容易漏掉的排版问题，尤其适合同时输出16:9与9:16时使用。

不过，抽样通过不代表每一帧都正确，更不能证明文案准确、节奏自然或画面足够接近参考风格。我的建议是将自动检查作为导出前的一道门，再查看关键帧、完整播放并听声音。

本次保留了初次依赖错误、最终检查报告、渲染命令、视频元数据和文件校验值。复跑时先对齐源码版本和依赖，比只看一句“生成成功”更容易定位问题。

## “零成本”和“本地”要分开理解

项目不需要为这些代码动画调用Sora、Runway等视频生成API。这是其成本优势，但不等于整个制作过程没有成本。

编程Agent可能使用付费模型，机器要花时间渲染，脚本和素材需要整理；配音也有单独的服务与环境要求。

仓库音频工具优先使用Edge TTS，并提供macOS `say`等回退路径。因此，本地渲染不自动意味着旁白也完全离线。完整声音、字幕和混音流程，应按实际使用的路径分别验证。

音频实现：https://github.com/doorlessai/explainer-video/blob/54a75ec737d3f184998b5efeff1e823d6253c048/core/audio/tts_align.py

![小M把视频API费用、本地渲染、编程模型和配音列成不同的制作环节](../../assets/images/explainer-video-code-motion-render-review-fig-03.png)

## 怎样开始，比较容易得到可用成片？

先选一个边界清楚的内容，例如解释项目解决的一个问题或展示一条真实工作流。准备经过核对的名称、命令、数字和素材，再选模板。

第一轮先输出短静音样片，确认文字和构图；接着补旁白和字幕，核对声音时长与镜头节奏；最后再做完整横竖版检查和播放验收。这是建议的制作顺序，本次只完成了其中的短片与布局检查。

MIT源码许可方便修改和复用；引用的第三方图片、品牌素材与声音仍应分别确认来源。本文封面采用项目官方设备预览图，已记录来源并通过尺寸、体积和内容检查。

## 常见问题

### Explainer Video是一个AI视频模型吗？

它是给编程Agent使用的模板和本地代码渲染工具，不是新的扩散视频模型。Agent负责辅助编写，浏览器与FFmpeg负责生成画面和视频。

### “零AI视频成本”代表所有步骤都免费吗？

它省去了付费视频生成API这一项。编程模型、配音、算力、素材和人工编辑仍可能产生费用。

### 本次样片能证明所有模板和配音可用吗？

本次仅验证一个模板的双比例检查、两段4秒静音H.264导出与12项缩略图测试。完整声音和其余模板未做全量验证。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Explainer Video turns explainer animations into editable, time-addressable code. We exported one template as landscape and portrait silent clips; narration, complete films and the rest of the catalog need separate acceptance.

Repository: https://github.com/doorlessai/explainer-video

Gallery: https://doorlessai.github.io/explainer-video/

We inspected revision `54a75ec737d3f184998b5efeff1e823d6253c048`, package version 4.0.0, under MIT.

## Templates plus an engine

The local catalog lists 132 templates in eight groups: 100 channel-inspired styles and 32 additional developer, product and short-form options.

Three.js/WebGL/Canvas scenes are sampled by a browser and encoded with FFmpeg. A coding Agent helps choose and edit the scene; rendering follows code rather than a paid video-generation API.

This is useful when commands, version numbers and product labels change. It does not make the underlying claims true. Creators still need sources, a coherent explanation and editorial review. Style inspiration also does not establish channel affiliation.

![Little M moves a script and data through a code scene, browser and encoder](../../assets/images/explainer-video-code-motion-render-review-fig-01.png)

## Distinguish catalog rendering from instant repo launches

You can edit a template/custom HTML and render it. The separate repo-input CLI builds launch videos from GitHub or local project metadata.

At this revision, that instant path accepts three launch styles: `macbook-3d-showcase`, `github-3d-skyline` and `cli-terminal-launch`. It does not automatically adapt arbitrary repositories to all 132 templates. Other styles require their own scene, content and timing work.

CLI source: https://github.com/doorlessai/explainer-video/blob/54a75ec737d3f184998b5efeff1e823d6253c048/core/cli.mjs

## What ran locally

We installed dependencies in a temporary checkout and used Node 26.10.0, local Chrome and FFmpeg. No global Skill or existing Agent configuration was changed.

The selected template was `cli-terminal-launch`. Its dual-aspect Readcheck initially failed because the available Python lacked NumPy. An isolated Python 3.12 environment with NumPy/Pillow, selected through `EXPLAINER_PYTHON`, resolved that dependency without source changes. Both aspects then passed with no reported issues.

We exported a limited sample:

```bash
node core/cli.mjs render cli-terminal-launch \
  --aspect both --duration 4 --fps 12 --silent \
  --out /tmp/cli-sample.mp4
```

ffprobe confirmed two H.264 videos: 1920×1080 and 1080×1920, each four seconds, 48 frames at 12fps, with no audio stream. We inspected the two-second frame in each: title, console and lower caption were visible in the respective layouts. The existing 12 thumbnail tests also passed.

This checks one template's rendering path, not a finished production film. We used only its first four seconds at a reduced frame rate. We did not test all 132 styles, narration, subtitle alignment, audio mastering or loudness.

![Little M separately checks landscape and portrait samples and leaves complete voiced-film acceptance pending](../../assets/images/explainer-video-code-motion-render-review-fig-02.png)

## Automated visual QA has a specific job

Readcheck examines bounds/overlaps and samples images for blankness, contrast and motion. It can catch layout mistakes when reframing between landscape and portrait.

Sampled checks do not certify every frame, factual accuracy, pacing or fidelity to a reference. Follow them with key-frame inspection, complete playback and listening. Our evidence retains the first dependency error, final report, commands, output metadata and hashes.

## Zero video-API cost is a narrower claim

Code animation avoids charges for a generative-video service. Coding-model usage, compute, voice services, assets and editing remain separate costs.

The audio implementation prefers Edge TTS and has fallback paths including macOS `say`. Local visual rendering therefore does not establish entirely offline narration. Test the exact audio path you intend to use.

Audio source: https://github.com/doorlessai/explainer-video/blob/54a75ec737d3f184998b5efeff1e823d6253c048/core/audio/tts_align.py

![Little M accounts separately for video APIs, local rendering, coding models and narration](../../assets/images/explainer-video-code-motion-render-review-fig-03.png)

## Start with a bounded explanation

Choose one verified workflow or product problem. Prepare accurate names, commands, figures and assets before selecting a template.

A useful sequence is a short silent layout sample, then narration/subtitle timing, then full landscape/portrait playback. This is our suggested workflow; only the limited rendering/layout stage was tested here.

MIT permits source modification and reuse; third-party assets retain their own provenance and terms. The cover uses an official project device preview with its source recorded and banner checks passed.

## FAQ

### Is this an AI video model?

It is a coding-Agent template and local rendering toolkit. The Agent assists authoring; the browser and FFmpeg produce the visuals and video.

### Does zero video-API cost make every step free?

It removes that particular charge. Coding models, narration, compute, assets and editing can still cost money.

### Did these samples validate every style and the audio workflow?

No. We checked one template in two aspects, two four-second silent H.264 exports and 12 thumbnail tests. Full audio and catalog-wide rendering were not tested.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
