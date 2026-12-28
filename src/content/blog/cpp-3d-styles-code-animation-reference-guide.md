---
title: "cpp-3d-styles：630种风格，光线与动作都有参照"
titleEn: "C++ 3D Styles: 630 Recipes for Editable Animation"
description: "cpp-3d-styles 把程序化动画的画面、视觉配方与C++源码对应起来。本文找到官方仓库，核对630个编号条目及503号湿夜街景、630号液滴配方，借无声金属灯示例解释局部坐标与运动连续性，并区分六秒片长、实际渲染耗时、源码包和完整媒体库，全程仅做静态资料与视觉代码核对。"
descriptionEn: "Explore 630 C++ animation recipes, source mappings and a silent material example, with clear limits on runtime, media packages, adaptation and licensing."
wechatTitle: "630种动画风格，配方怎样变成自己的画面"
wechatDigest: "找到官方仓库，核对风格配方与代码入口，讲清改编约束、媒体包和渲染成本的边界。"
pubDate: "2026-12-28"
updatedDate: "2026-12-28"
category: "Tech-News"
tags: ["cpp-3d-styles", "C++", "3D动画", "coding agent", "程序化渲染"]
heroImage: "../../assets/images/cpp-3d-styles-code-animation-reference-guide-banner.jpg"
lastPublishedAt: "2026-12-28T09:27:41Z"
---

> **一句话结论**：cpp-3d-styles 把 630 个动画风格条目与视觉配方、C++ 代码对应起来，能帮助创作者明确画面和动作要求；六秒指示例片长，不是生成耗时，“改几行”也需要保留场景里的运动与光照关系。

它让动画参考不止停留在“想要这种感觉”：配方会说明形体、表面、镜头、时序和检查点，再指向实现这些效果的代码。官方仓库是 petergpt/cpp-3d-styles，当前采用 MIT 许可。

仓库：https://github.com/petergpt/cpp-3d-styles
风格浏览器：https://cpp-3d-styles.petergostev.chatgpt.site/

本文按 2026-12-28 可见的提交 21d98c1 做静态资料核对，读取目录元数据、三份配方及一个明确无声的视觉示例。未安装或运行项目，未调用模型验证，未编译、渲染或做性能测试，也未下载、播放示例音视频或获取音轨代码。

## 630 种风格，实际对应什么？

固定版本的 library/recipes 目录有 630 个 JSON 文件，编号完整覆盖 1–630。README 说明，每个条目有六秒短片、简短视觉配方及生成画面的 C++。本次确认的是目录与元数据结构，没有逐一观看或重渲染全部素材。

| 可核对的对象 | 本次结果 | 不能据此推出什么 |
| --- | --- | --- |
| 配方目录 | 630 个编号 JSON，未缺号 | 630 个互不相同的渲染引擎 |
| 编号与稳定 ID | 如 503 → 126c，630 → 158b | 编号就是源码文件夹名称 |
| 配方内容 | 有视觉机制、时序、检查点与源码入口 | 改了物体后所有约束仍自动成立 |
| 工程组织 | 维护文档说前 500 个条目按四个版本共享工程 | 每个条目都有一套完全独立代码 |

这一点影响“把某种风格拿出来改”的方法。应先通过条目的稳定 ID 和代码映射找到正确工程，而不是看到第 503 号就假设存在一个独立的 503 渲染器。

它也不是 630 个可下载的视频生成模型。程序化场景用代码表达形体、材质、灯光和动作；编程 Agent 可以辅助修改代码，但风格检索、代码执行与模型推理是不同环节。

## 配方比一张参考图多了哪些信息？

我们抽查的 JSON 包含 form、surface、optics、timing、check、source 等字段，另有要保留和可以修改的关系。它们把“风格”拆成可讨论的实现条件，而不是只堆艺术家名字或视觉形容词。

以 503 号 Wet streets at night 为例，配方描述的是夜间电车驶过积水路口，车灯与倒影共同移动。它不仅要求“下雨、霓虹、写实”，还说明路面细节应固定在世界坐标，车辆与轨道路径要一致，灯源在两个视图中的运动要对应。

时序也有具体要求：接近、转向、通过路口与信号变化分成不同阶段。检查点则关注车灯经过斑马线时，反光怎样被路面打断，以及车轮是否仍贴着轨道。这里最值得借鉴的是因果关系，而不是照抄一个场景。

630 号 Liquid motion graphics 描述两个橙色液滴连接、拉伸与断开。配方要求共享体积约束、两端错开断裂，并检查小液滴的体积从哪里来。这是作者给出的视觉机制；本次没有据此验证其流体精度、物理真实性或运动质量。

![编号配方连接视觉意图、需要保留的约束和可修改的源码](../../assets/images/cpp-3d-styles-code-animation-reference-guide-fig-01.jpg)

## 一个无声示例：为什么划痕不能跟着光跑？

独立的 Wet enamel and brass 示例展示蓝色搪瓷、黄铜与开合灯片。README 明确说它在 CPU 上绘制 PPM 图像，并可合成为六秒无声影片。本文采用它的官方静态预览作为封面，没有运行渲染器。

源码里一个很有用的设计是：磨损和水珠按运动部件自己的局部坐标取样，并使用稳定的部件编号。表面取样函数不接收镜头或时间参数；光照阶段再把表面坡度转回相应的光照坐标系。

这样，灯片转动时，划痕和水珠应跟着金属走，而高光可以随观察与照明变化。若直接用错误的坐标取样，材质可能像投影一样从物体表面滑过去。这里解释的是文档和代码的设计意图，不是我们已经观察到的实测结果。

这说明“改几行”的难点往往不在语法。换颜色可能很局部；换成另一种开合结构，就可能牵动部件坐标、接触位置、法线和动作范围。先找到必须保持的关系，再决定哪些参数可改，通常比不断叠加“更有电影感”更有效。

封面将原仓库 preview.webp 的两栏静态图裁切重排；素材 © 2026 petergpt and contributors，按 MIT 许可使用，许可通知保留在图片元数据及研究归档中。这不是本地生成结果，本文也未通过播放影片截帧。

![磨损取样依附部件局部坐标，物体运动与光照响应分别处理](../../assets/images/cpp-3d-styles-code-animation-reference-guide-fig-02.jpg)

## 六秒短片，为什么不等于六秒就能生成？

维护文档把原始风格影片标为 1024×576、24 帧每秒。按六秒片长计算，是 144 帧画面；无声灯具示例的文档也采用 0–143 的帧编号。

片长是播放时间，渲染耗时则取决于画面复杂度、采样、分辨率、实现与机器。仅凭一段六秒成片，无法判断它是否实时，也不能推断换成 4K 后的成本。本次没有测量任何帧的耗时。

查配方和提取源码的文档要求是 Python 3.9 及以上，不需要模型或 API key；视觉示例的编译使用 C++20，影片封装使用 FFmpeg。无声灯具示例明确走 CPU，这不构成对整个库所有工程、平台或性能的统一验收。

同样，“没有云端视频生成调用”不等于整个创作流程零成本。若另用编程 Agent 写代码或模型分析结果，相关订阅和推理费用是另一回事；本地编译、渲染、存储与人工修改也仍有成本。

## GitHub 源码、技能包和完整媒体库有何区别？

README 给出的技能包约为 33 MB，完整离线库约为 1.1 GB。这是作者的包体介绍，本次没有下载归档或校验包内全部内容。

| 入口 | 文档描述的用途 | 需要区分的边界 |
| --- | --- | --- |
| GitHub 源码 | 配方、静态图、可编辑工程及少量样片 | 不等于全部影片已在本地 |
| Code to Video 技能包 | 给支持技能的 Agent 使用的指引与材料 | 不是模型权重，也不会消除模型费用 |
| 完整离线库 | 本地浏览全部风格影片和相关材料 | 与轻量源码检索不是同一种下载规模 |

维护文档说明，源码 checkout 带有 113 和 503 两部样片，其余较大媒体放在 release 中。需要的只是理解配方和工程入口时，没有必要把“先取得全部媒体”当作前提。

下列仅是文档中的只读查询形式，本文没有执行；它们说明从编号到代码位置的关系：

```sh
python3 styles.py show 503
python3 styles.py code 503
```

项目还包含较长影片，但它们有独立的镜头、剪辑与制作材料，不应和 630 条六秒风格样本混为同一套统计。本文只讨论视觉配方与无声示例，不展开音轨或第三方参照片的制作。

## 怎样把参考变成自己的画面规格？

Mycelium Protocol 建议先定义一个小动作和它的视觉证据。例如，不笼统要求“一盏有质感的灯”，而是明确灯片何时开始打开、光从哪里透出、划痕在整个动作中应固定在哪里。

接着，把选中的配方整理成三列：希望保留的效果、支撑效果的关系、准备改变的对象。对于反光街景，保留的可能是灯源与倒影同步；对于搪瓷灯，保留的可能是材质依附部件。不要把换主体理解成全工程文本替换。

最后，为未来的视觉制作保留交付条件：目标分辨率、帧率、片长、关键动作状态、源码版本和许可通知。检查计划应同时考虑关键静帧与连续动作；一张漂亮封面无法证明运动中没有穿插、漂移或时序断裂。

这是一套基于静态资料提出的改编方法，本次没有执行制作或验证。该项目的价值，在于把“画面应该怎样发生”写成可定位的视觉条件；它提供起点，而不是保证每个新故事都只需几行修改。

![目录条目、未来视觉检查和最终交付条件是不同层次的证据](../../assets/images/cpp-3d-styles-code-animation-reference-guide-fig-03.jpg)

## MIT 许可是否覆盖所有参照内容？

当前 LICENSE 为 MIT，版权主体是 petergpt 及贡献者。README 将项目代码、配方、文档和原创作品纳入许可，并要求再分发副本或实质部分时保留版权及许可通知。

它同时明确排除第三方材料，包括 OpenAI 原始片段以及 Apple 的片段与音频。项目中出现参照对象，不意味着那些原作的权利随仓库开放。旧的 MIT-0 授权也只对曾按该条款发布的材料继续有效，不能自动套到所有后续内容。

本次使用的静态灯具预览来自当前项目自己的示例，并保留 MIT 通知；文章和原创流程图的许可不改变第三方素材的原有条款。

## 常见问题

### 630 种风格是不是 630 个独立模型或渲染器？

不是。我们确认了 630 个编号配方文件。维护文档说明前 500 个条目按四个版本共享工程，后续条目另有完整构建；条目数量不等于独立引擎或模型数量。

### 六秒是否意味着六秒内就能生成？

不是。六秒是示例片长；24 帧每秒下对应 144 帧。实际制作耗时需要结合工程与机器测量，本文没有编译、渲染或做模型与性能实验。

### 只想理解一个风格，需要下载完整媒体库吗？

维护文档说配方查询与源码提取不需要模型或媒体下载；完整离线库主要用于取得全部影片与配套材料。源码、技能包和完整媒体库的用途与体量应分开看。

## 一手资料与相关阅读

固定版本：https://github.com/petergpt/cpp-3d-styles/tree/21d98c164488e72c8a36d21b4824247d39ea9118
维护与目录说明：https://github.com/petergpt/cpp-3d-styles/blob/21d98c164488e72c8a36d21b4824247d39ea9118/docs/maintainers.md
503 号配方：https://github.com/petergpt/cpp-3d-styles/blob/21d98c164488e72c8a36d21b4824247d39ea9118/skills/code-to-video-cpp/library/recipes/503.json
无声视觉示例：https://github.com/petergpt/cpp-3d-styles/tree/21d98c164488e72c8a36d21b4824247d39ea9118/examples/wet-enamel
许可：https://github.com/petergpt/cpp-3d-styles/blob/21d98c164488e72c8a36d21b4824247d39ea9118/LICENSE
程序化视频工程的另一条路线：https://blog.mushroom.cv/blog/nano-code2video-skill-slurm-harness-review/

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。封面中的第三方素材保留其 MIT 许可。

<!--EN-->

> **TL;DR**: cpp-3d-styles connects 630 numbered animation references to visual recipes and editable C++. Six seconds describes sample duration, not rendering time. Adaptation still depends on preserving the relationships behind motion, materials and lighting.

Its useful contribution is making a visual intention inspectable: a recipe describes form, surface, camera, timing and review points, then identifies relevant source. The official repository is petergpt/cpp-3d-styles, currently under MIT.

Repository: https://github.com/petergpt/cpp-3d-styles
Style browser: https://cpp-3d-styles.petergostev.chatgpt.site/

This static review uses commit 21d98c1 as available on December 28, 2026. We examined directory metadata, three recipes and an explicitly silent visual example. We did not install or run the project, call models, compile, render, benchmark, retrieve or play sample audio/video, or obtain soundtrack code.

## What does the number 630 establish?

The pinned recipes directory contains 630 JSON files, covering numbers 1–630 without gaps. The README describes a six-second film, a visual recipe and corresponding C++ for each entry. We verified metadata structure rather than watching or re-rendering the entire collection.

| Evidence | Static result | Limit |
| --- | --- | --- |
| Recipe directory | 630 numbered JSON files | Not 630 independent rendering engines |
| Number-to-ID mapping | 503 maps to 126c; 630 maps to 158b | Public numbers are not necessarily project directory names |
| Recipe content | Mechanisms, timing, checks and source locations | Changed subjects do not automatically preserve those constraints |
| Project organization | First 500 entries share four-take projects, according to maintainers | Not one completely separate engine per entry |

Use the stable ID and source mapping to identify the correct project instead of assuming a standalone renderer exists for every public number.

These are not 630 video-generation models. Procedural code describes geometry, materials, lighting and motion. An agent can help edit that code, but catalogue lookup, rendering and model inference are distinct operations.

## What does a recipe add beyond an image?

The sampled JSON files include form, surface, optics, timing, check and source fields, alongside relationships to retain or change. They translate a style label into implementation conditions rather than a list of evocative adjectives.

Recipe 503, Wet streets at night, describes a tram crossing a flooded street with moving headlight reflections. It specifies world-attached road detail, consistent vehicle and track paths, and corresponding light motion across views. The useful lesson is the relationship between elements, not a requirement to copy the scene.

Its timing separates approach, turn, crossing and signal change. Review points concern reflections breaking across road markings and wheels remaining aligned with tracks. These are concrete visual questions, although we did not render the sequence to judge them.

Recipe 630, Liquid motion graphics, describes connected orange drops stretching and separating. Its documented mechanism uses a shared volume constraint and staggered release, with a check on the small detached drop's volume. This is the author's recipe, not our validation of fluid accuracy or motion quality.

![Numbered recipes connect visual intent, important constraints and editable source](../../assets/images/cpp-3d-styles-code-animation-reference-guide-fig-01.jpg)

## A silent example: why should a scratch stay on metal?

Wet enamel and brass is a standalone visual example featuring blue enamel, brass and moving shutter blades. Its README describes CPU rendering to PPM images and a six-second silent-film output. Our cover uses its official static preview; we did not run its renderer.

The material code samples wear and droplets in each moving part's local coordinates using a stable part identifier. The sampling function takes neither camera nor time as an input. The lighting stage then transforms the surface slope into the appropriate lighting frame.

The intended result is that scratches move with the metal while highlights respond to illumination and observation. Sampling in the wrong coordinate frame can make a surface feature appear to slide over the object. This is a reading of the documented design, not a locally observed motion test.

That explains why a few changed lines may or may not be enough. A colour change can be local. Replacing a mechanism can affect coordinate transforms, contact, normals and movement limits. Identify invariants before changing parameters rather than repeatedly requesting more cinematic output.

The cover crops and rearranges the two panels of the repository's static preview.webp. Source imagery is © 2026 petergpt and contributors, used under MIT; the notice is retained in image metadata and the research archive. It is not a local render; no film was downloaded or played to capture the image.

![Surface detail is sampled in object coordinates, while object motion and lighting are handled separately](../../assets/images/cpp-3d-styles-code-animation-reference-guide-fig-02.jpg)

## Does a six-second film render in six seconds?

No such performance result follows from its duration. The maintainer guide describes original style films at 1024×576 and 24 fps. Six seconds at that rate corresponds to 144 frames; the silent lamp example also documents frame numbers 0–143.

Rendering time depends on scene complexity, sampling, resolution, implementation and hardware. A finished clip does not establish real-time rendering or the cost of a 4K version. No frame timing was measured here.

Documented catalogue lookup and extraction need Python 3.9+ without a model or API key. The visual example uses C++20 and FFmpeg for film assembly. Its CPU renderer does not constitute a collection-wide platform or performance certification.

Avoid equating no cloud video-generation call with zero production cost. A separate coding agent or model-based review has its own inference or subscription charges. Compilation, rendering, storage and human iteration also consume resources.

## How do the repository and downloads differ?

The README describes an approximately 33 MB skill archive and a 1.1 GB complete offline library. These are author-stated package sizes; we did not download or inspect those archives.

| Entry | Documented purpose | Boundary |
| --- | --- | --- |
| Source checkout | Recipes, stills, editable projects and limited sample films | Not the complete media collection |
| Code to Video skill | Instructions and materials for compatible agents | Not model weights or free inference |
| Complete offline library | All style films and associated materials | Different scope from lightweight metadata lookup |

The maintainer guide says the checkout includes sample films 113 and 503, while larger media reside in releases. Understanding one recipe and locating its source does not require treating a complete media download as the first step.

These unexecuted documentation examples illustrate number-to-source lookup:

```sh
python3 styles.py show 503
python3 styles.py code 503
```

Longer film projects have separate shot, edit and production materials; they should not be counted as the same six-second style catalogue. This article covers visual recipes and a silent example rather than soundtrack or third-party reference-film production.

## How can references become your own shot specification?

Mycelium Protocol suggests starting with one action and its visible evidence. For a lamp, specify when the shutter opens, where light appears and which surface features must remain attached throughout the movement.

Organize the recipe into an intended effect, the relationships supporting it and the subject to change. A wet-street look may depend on synchronized light and reflection; an enamel mechanism depends on material attachment. Replacing a subject is not a global text substitution.

Keep delivery requirements explicit: resolution, frame rate, duration, critical action states, source revision and licence notices. A future review should consider both critical stills and continuous movement. A good cover does not demonstrate freedom from intersections, drift or timing discontinuities.

This proposed adaptation method was not executed. The project's useful starting point is a set of identifiable visual conditions, not a guarantee that every new story requires only a few edits.

![Catalogue metadata, future visual review and delivery requirements are different evidence levels](../../assets/images/cpp-3d-styles-code-animation-reference-guide-fig-03.jpg)

## Does MIT cover every referenced work?

The current licence is MIT, credited to petergpt and contributors. The README includes project code, recipes, documentation and original works, with copyright and permission notices retained for copies or substantial portions.

It explicitly excludes third-party material, including OpenAI's original footage and Apple's footage and audio. Referencing a work does not transfer its rights. The earlier MIT-0 grant remains available for material previously released under that grant, rather than automatically covering every later addition.

Our adopted lamp still retains its MIT terms. The article and original diagrams do not replace the source image's licence.

## FAQ

### Are there 630 independent models or renderers?

No. We confirmed 630 numbered recipe files. The maintainer guide says the first 500 entries share four-take projects, while later entries provide complete builds. Catalogue size is not a count of independent models or engines.

### Does six seconds describe generation time?

No. It describes sample duration. At 24 fps it corresponds to 144 frames. Actual production time requires measurement on the chosen project and machine; we performed no compilation, rendering, model experiments or benchmarks.

### Is the complete media download required to understand a style?

The documentation says lookup and source extraction require no model or media download. The full offline library serves a broader purpose: obtaining all films and related material. Distinguish that package from the source checkout and skill archive.

## Primary sources and related reading

Pinned repository: https://github.com/petergpt/cpp-3d-styles/tree/21d98c164488e72c8a36d21b4824247d39ea9118
Maintainer guide: https://github.com/petergpt/cpp-3d-styles/blob/21d98c164488e72c8a36d21b4824247d39ea9118/docs/maintainers.md
Recipe 503: https://github.com/petergpt/cpp-3d-styles/blob/21d98c164488e72c8a36d21b4824247d39ea9118/skills/code-to-video-cpp/library/recipes/503.json
Silent visual example: https://github.com/petergpt/cpp-3d-styles/tree/21d98c164488e72c8a36d21b4824247d39ea9118/examples/wet-enamel
Licence: https://github.com/petergpt/cpp-3d-styles/blob/21d98c164488e72c8a36d21b4824247d39ea9118/LICENSE
Another procedural-video engineering approach: https://blog.mushroom.cv/blog/nano-code2video-skill-slurm-harness-review/

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted. Third-party cover imagery retains its MIT licence.
