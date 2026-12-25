---
title: "Web Pixel Diorama：让 Agent 搭建三维像素微缩场景"
titleEn: "Web Pixel Diorama: A 3D Scene Skill for Coding Agents"
description: "Web Pixel Diorama 把低分像素 PBR、Cycles 烘焙点云与实时 3DGS 整理成 Agent Skill。本文核对 MIT 许可、模板与完整场景的区别，并用九项本地检查说明其可复用范围。"
descriptionEn: "Review Web Pixel Diorama's PBR, Cycles surfel and 3DGS routes, MIT license, reference-kit boundaries and nine focused local checks for coding-agent workflows."
wechatTitle: "Web Pixel Diorama：三维像素场景Skill"
wechatDigest: "三条渲染路线与参考模板，帮助Agent搭建像素微缩场景，但不是完整七幕应用。"
pubDate: "2026-12-25"
updatedDate: "2026-12-25"
category: "Tech-News"
tags: ["Agent Skills", "AI编程", "Three.js", "WebGL", "开源工具"]
heroImage: "../../assets/images/web-pixel-diorama-3d-agent-skill-review-banner.jpg"
lastPublishedAt: "2026-12-25T14:53:14Z"
---

> **一句话结论**：Web Pixel Diorama 是把三种浏览器微缩场景渲染路线、材质经验与验收方法整理给 Coding Agent 的 Skill 和参考模板，适合有前端基础的创作者继续搭建，不能当成下载即运行的完整展厅。

你可以让 AI 帮你写一个三维小世界，真正难的是让墙面、机甲、植物和光照看起来属于同一件作品。这个项目尝试解决的就是后一部分：把创作判断和工程约束写进 Agent 能读取的说明中，而不只提供一段“做得漂亮些”的提示词。

项目地址：https://github.com/wodelt-tishellor/web-pixel-diorama-3d 。我们核对的是 `db013cfe118cf484b5925ffd0f6ed168dafccdf2` 提交，检查日期为 2026 年 12 月 25 日。仓库采用 MIT 许可，本次查看未发现 GitHub Release；它的交付形态是 Skill、文档、局部模板与展示图。

## 三条路线分别适合什么画面？

仓库把选择拆成三类。下表中的体量和点数来自作者文档，不是我们测得的性能结果。

| 路线 | 画面如何产生 | 适合的创作目标 | 必须承担的成本 |
| --- | --- | --- | --- |
| A：低分像素 PBR | Three.js 网格与程序材质，先画进默认高 324 像素的 HDR 目标，再最近邻放大 | 掉漆金属、工业建筑、可控关节动画 | 仍需建场景、接灯光和动画，并验证低分画面的可读性 |
| B：Cycles Surfel | Blender 离线路径追踪烘焙，再把光照采样成约 370 万至 400 万个表面点 | 有多次反弹光、花窗和通透水面的微缩空间 | 作者案例单幕约 60 MB 二进制数据；需要离线生产资产 |
| C：实时 EWA 3DGS | 程序生成约 13 万至 31.5 万个各向异性高斯，并在 WebGL2 中投影排序 | 点彩氛围、程序化构图与实时角色活动 | 需要处理排序、覆盖、尺度与动画，不能只把点放大 |

这里的“像素感”不等于全部使用方块建模。路线 A 的关键是控制最终采样和放大方式，让原有三维光照保留，同时得到清晰的像素边缘。点云路线则利用密度、法线和点径塑造颗粒感；换一条路线，资产生产和调试方法也会跟着变。

![小M在三个不同材质的小世界之间选择渲染路线](../../assets/images/web-pixel-diorama-3d-agent-skill-review-fig-01.png)

## 仓库实际交付了哪些代码？

最值得先看的不是展示图，而是 `templates/pixel-pbr/`。这里有 `PixelRenderer.ts`、`ProceduralTextures.ts` 和 `CrtScreenCanvas.ts`，分别提供后处理、程序材质和可随时间更新的 CRT 屏幕参考。`PixelRenderer.ts` 确实定义了四种预设，包括 324 像素高的默认风格与原生分辨率预设。

但这四种 PBR 后处理预设，不能直接等同于文档里针对数百万 Surfel 的 Voronoi 抽稀、法线自适应与体素吸附着色器。相似的风格名称不代表所有技术路线的实现都已装进同一个模板。

在本次固定提交里，没有 `package.json`、七个子场景的完整入口、烘焙后的 `.bin` 文件、完整 Blender 生成工程或完整实时 3DGS 场景生成器。`templates/gallery-hub/` 也只有静态服务脚本，没有可直接打开的展厅首页。因此，安装 Skill 是让 Agent 获得参考资料，后续仍要创建工程、补依赖、建场景和连接代码。

这是它适合被复用的尺度：可以从具体模块和约束开始，而不是承诺一句提示词就获得 README 里的整套作品。

## 为什么固定时间比“看起来在动”更重要？

项目建议场景提供 `window.__REC__`，把 `renderAt(t)`、风格切换和视角控制暴露出来。这样，同一个时间点可以反复截取，避免修改前后的截图刚好处在不同动画阶段，无法判断变化来自代码还是时间。

它还提出多时间点并排、300% 最近邻放大、亮度与饱和度统计等 LookDev 方法。我们的判断是：数值适合帮助定位变化，不能代替视觉判断。例如，两个画面平均亮度相同，人物比例和光线方向仍可能完全不同；风格切换的像素差超过阈值，也不代表新风格更好。

![小M用同一时刻的两张放大画面检查材质与轮廓差别](../../assets/images/web-pixel-diorama-3d-agent-skill-review-fig-02.png)

现有 `verify_vs_ref.py` 和录制脚本依赖作者机器上的 Windows Chrome 路径、场景目录及参考图目录。它们可以作为改造起点，但不能把文档中的两条 Python 命令理解成跨机器开箱即用。录制功能与参考图重现，本次都未执行。

## 九项本地检查说明了什么？

Mycelium Protocol 用未改动的 `server.mjs`、临时目录和合成文件做了七项行为检查：展厅 HTML、场景目录首页、保留查询参数的 302 跳转、二进制文件字节与缓存头、JavaScript MIME、未知场景 404，以及缺失资源 404，全部通过。两个 Python 脚本也通过 AST 语法解析，合计九项。

测试只运行本机静态服务，没有加载真实作品，没有启动 Chrome、编译或运行 WebGL 着色器，没有执行 Blender 烘焙、音频或视频录制，也没有测帧率、显存或完整视觉效果。测试通过证明了这些基础文件服务行为，不能扩展成“七幕作品实测成功”。

“零显存泄漏”尤其需要谨慎理解。文档描述了切幕前把 iframe 导航到 `about:blank`、等待 55 毫秒再加载下一幕的策略；仓库给出的服务模板并没有实现完整的前端切幕逻辑。即使补齐前端，资源释放时间仍需要在目标浏览器和硬件上测量。它是值得尝试的生命周期管理方案，而不是本次已证明的资源保证。

![小M先收起一个场景盒，再打开下一个，旁边保留待测量的仪表](../../assets/images/web-pixel-diorama-3d-agent-skill-review-fig-03.png)

## 怎样开始更容易得到可用结果？

建议先选路线 A，做一个物件、一盏主光和固定相机的小场景。让 Agent 把材质、低分辨率目标、最近邻放大和固定时间接口逐一接通，先保存可重复的静态截图，再增加角色和镜头。需要 Cycles 光照时，再评估离线资产和传输成本。

作者提供的安装方式是：

```bash
npx skills add wodelt-tishellor/web-pixel-diorama-3d
```

本文没有执行安装命令。MIT 允许复用仓库软件，但仍需保留相应版权与许可声明；外部参考图、另行导入的模型和音乐等资产需要分别核对来源，不能仅凭代码许可推断。

相关对照：我们的 lemo-animi 介绍讨论了另一种把生成图片与代码合成结合起来的动画 Skill，两者的素材形式和许可不同：https://blog.mushroom.cv/blog/lemo-animi-stop-motion-skill-review/ 。

## 常见问题

### 安装 Skill 就能直接运行七幕展厅吗？

不能。这个提交提供文档、三个 PBR 模块与静态服务等参考代码，没有完整七幕工程、展厅首页或烘焙数据。需要让 Agent 结合目标项目继续实现。

### 普通电脑一定可以达到 60 FPS 吗？

不能据此保证。60 FPS 是作者文档里的性能描述，本次未验证；实际结果取决于场景复杂度、分辨率、浏览器、硬件与资产组织。

### 需要 Blender 才能使用吗？

不一定。路线 A 和纯程序化 3DGS 路线不以 Blender 烘焙为必需步骤；路线 B 才需要离线 Cycles 生产资产。仓库没有提供全部路线的完整应用。

来源：项目 README、LICENSE、SKILL.md、三个 references 文档与固定提交源码：https://github.com/wodelt-tishellor/web-pixel-diorama-3d/tree/db013cfe118cf484b5925ffd0f6ed168dafccdf2 。封面采用官方场景展示合成图中的教堂与沙漠区域，经裁切缩放；这是作者展示图，不是我们的本地渲染结果。源码快照及上游图片保留各自适用许可。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。上游源码及展示图片不纳入本文文字的授权范围。

<!--EN-->

> **TL;DR**: Web Pixel Diorama packages three browser-based miniature-scene rendering routes, visual-development advice and reusable code for coding agents. It is a skill and reference kit, not a complete seven-scene application.

A coding agent can produce a small 3D scene quickly. Making its materials, scale, lighting and animation feel coherent requires more explicit decisions. This project documents those decisions and provides selected implementation modules rather than a universal prompt that guarantees the finished examples.

Repository: https://github.com/wodelt-tishellor/web-pixel-diorama-3d . We reviewed commit `db013cfe118cf484b5925ffd0f6ed168dafccdf2` on December 25, 2026. The repository carries an MIT license; no GitHub Release was listed when checked.

## Which rendering route fits the scene?

The repository separates three approaches. Point counts and asset sizes below are author-documented examples, not our measured results.

| Route | Main mechanism | Useful visual goal | Main cost |
| --- | --- | --- | --- |
| Pixel-snapped PBR | Three.js meshes, procedural materials, a default 324-pixel-high HDR target and nearest-neighbor scaling | Chipped metal, industrial surfaces and controlled mechanical animation | Building the scene and validating its low-resolution readability |
| Cycles surfels | Offline path-traced lighting sampled into roughly 3.7–4 million surface points | Miniatures with rich indirect illumination | Offline asset production; approximately 60 MB per scene in the author's examples |
| Real-time EWA 3DGS | Procedural anisotropic Gaussians, covariance projection and sorting in WebGL2 | Painterly point-based worlds and animated actors | Managing overlap, scale, sorting and animation |

Pixel styling does not necessarily require voxel geometry. The PBR route controls sampling and enlargement while retaining 3D lighting. Surfel and Gaussian approaches instead depend on point density, orientation and projected size. Changing routes changes the production pipeline as well as the look.

![LittleM chooses between three miniature worlds representing rendering routes](../../assets/images/web-pixel-diorama-3d-agent-skill-review-fig-01.png)

## What does the repository actually include?

The PBR directory contains `PixelRenderer.ts`, `ProceduralTextures.ts` and `CrtScreenCanvas.ts`: references for post-processing, material generation and a time-driven CRT screen. The renderer defines four presets, including a 324-pixel default height and a native-resolution option.

These PBR post-processing presets should not be confused with the separately described surfel thinning and voxel-snapping implementations. Shared style names do not establish that every route's complete shaders are shipped in one template.

The pinned tree contains no `package.json`, complete seven-scene entry points, baked `.bin` assets, complete Blender generation project or complete procedural 3DGS scene generator. The gallery template contains a Node static server but no gallery homepage. Adding the skill gives an agent instructions and reference material; it does not install a finished gallery application.

## Why use deterministic timestamps for visual review?

The proposed `window.__REC__` interface exposes operations such as `renderAt(t)`, style selection and camera views. A fixed timestamp makes before-and-after screenshots comparable instead of accidentally comparing different animation phases.

The documentation also recommends multiple timestamps, nearest-neighbor macro enlargements and luminance or saturation measurements. These can locate differences, but they do not establish artistic quality. Matching average brightness does not prove that object proportions or lighting direction match.

![LittleM compares magnified views captured at the same timestamp](../../assets/images/web-pixel-diorama-3d-agent-skill-review-fig-02.png)

The supplied verification and recording scripts contain author-specific Windows Chrome, project and reference-image paths. They require adaptation before use on another machine. We did not run the recording or reference-reproduction workflows.

## What did nine focused checks establish?

Mycelium Protocol ran the unmodified Node server against temporary synthetic HTML, JavaScript and binary files. Seven behavior checks passed: hub HTML, scene index resolution, query-preserving redirect, binary bytes and caching, JavaScript MIME, unknown-scene 404 and missing-file 404. Both Python scripts additionally passed AST parsing, for nine checks overall.

This was a local static-serving test, not a browser graphics test. We did not load the actual scenes, launch Chrome, run shaders, bake Cycles assets, record video or audio, or measure FPS, VRAM consumption or visual quality.

The “zero VRAM leak” description needs the same distinction. The documentation proposes navigating an iframe to `about:blank` for 55 milliseconds before loading another scene. The server template does not implement that frontend lifecycle. Even after implementing it, resource-release behavior needs measurement on the target browser and hardware.

![LittleM closes one scene box before opening another, with measurement still pending](../../assets/images/web-pixel-diorama-3d-agent-skill-review-fig-03.png)

## Where should a creator begin?

Start with one object, one principal light and a fixed camera on the PBR route. Connect the material modules, low-resolution target, scaling and deterministic time interface before adding actors or camera movement. Consider offline Cycles assets only when their lighting benefits justify production and delivery costs.

The author's installation command is:

```bash
npx skills add wodelt-tishellor/web-pixel-diorama-3d
```

We did not execute it. Preserve the MIT notice when reusing the software and check separately imported reference images, models and other assets under their own terms.

For a different image-plus-code animation workflow, see our lemo-animi review; its inputs and licensing differ: https://blog.mushroom.cv/blog/lemo-animi-stop-motion-skill-review/ .

## FAQ

### Does adding the skill install a runnable seven-scene gallery?

No. The pinned repository provides instructions, selected PBR modules and a static server. Complete scenes, the gallery homepage and baked datasets are not included.

### Is 60 FPS guaranteed on an ordinary computer?

No. It is an author-documented performance statement, not a result from our tests. Hardware, resolution, scene complexity, browser behavior and asset organization affect performance.

### Is Blender required?

Not for every route. Pixel PBR and procedural 3DGS do not inherently require a Cycles bake. The Cycles surfel route does, and the repository does not ship complete applications for every route.

Sources: README, LICENSE, SKILL.md, reference documents and pinned templates: https://github.com/wodelt-tishellor/web-pixel-diorama-3d/tree/db013cfe118cf484b5925ffd0f6ed168dafccdf2 . The cover crops the church and desert areas of the author's official showcase composite; it is not our locally rendered output. Upstream source snapshots and images retain their applicable licenses.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted. Upstream code and images are excluded from this article-text license.
