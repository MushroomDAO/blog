---
title: "tree.js：种子生成一片森林，导出后还会动吗？"
titleEn: "tree.js: Procedural Forests and the Limits of glTF Export"
description: "tree.js用树木定义与种子生成three.js植被，支持生长、季节、风和实例化森林。核对MIT许可、WebGPURenderer与WebGL2回退，以及烘焙glTF导出静态边界；结合101项原有测试和浏览器软件渲染检查，说明接入、复现和跨引擎交付时应确认的内容，不把实例化或演示效果写成性能保证。"
descriptionEn: "Review tree.js procedural vegetation: seeded shapes, renderer requirements, forest instancing, static glTF export and local tests with software rendering."
wechatTitle: "tree.js：森林会动，导出的模型呢？"
wechatDigest: "从种子生成到静态GLB，分清渲染器、森林优化和跨引擎交付的边界。"
pubDate: "2026-12-03"
updatedDate: "2026-12-03"
category: "Tech-News"
tags: ["three.js", "WebGPU", "程序化生成", "3D", "开源工具"]
heroImage: "../../assets/images/treejs-procedural-forest-webgpu-baked-export-guide-banner.jpg"
lastPublishedAt: "2026-12-03T00:44:12Z"
---

> **一句话结论**：tree.js用树木定义和随机种子为three.js生成树木，再用材质参数驱动生长、季节和风。它适合需要可重复、可调节植被的网页场景；接入时先确认渲染器路径，导出glTF时则要接受烘焙结果是静态模型。

## 一颗种子怎样变成不同的树？

Casmo维护的tree.js采用MIT许可，npm包名是@casmo/tree.js。它以Tree Definition描述树的结构，以Seed产生同类树之间的差异，Style决定低多边形、风格化、写实或绘画等外观。项目还提供物种预设、编辑器及React Three Fiber绑定。

本篇固定核对2026年12月3日提交1064ed0e8ab5dcfec7d809f99d56dff262528b6d。仓库要求three至少r187；React绑定还有独立的React和Fiber版本要求，普通three.js场景不必为了用树而安装整套React依赖。

仓库：https://github.com/casmo/tree.js
固定源码：https://github.com/casmo/tree.js/tree/1064ed0e8ab5dcfec7d809f99d56dff262528b6d

对关卡、互动展页或小型经营游戏，价值在于把一棵树变成可保存的参数资产。Mycelium Protocol建议同时保存定义、种子和库版本：种子只能在对应规则里复现结果，不能单独充当跨版本不变的模型文件。

![小M用同一份树木定义和不同种子培育同类树形](../../assets/images/treejs-procedural-forest-webgpu-baked-export-guide-fig-01.png)

## 为什么用了WebGL2，仍要WebGPURenderer？

这里需要区分渲染器接口和实际后端。树木材质采用TSL节点，要求从three/webgpu导入WebGPURenderer，并在绘制前完成初始化。它可以选择WebGPU，也能回退到WebGL2；经典WebGLRenderer并不是同一个接口，直接沿用会报错。

| 接入路径 | 项目文档给出的行为 | 应先确认什么 |
|---|---|---|
| WebGPURenderer配WebGPU | 节点材质及对应WebGPU功能 | 浏览器、适配器和项目依赖 |
| WebGPURenderer配WebGL2回退 | 可绘制树木 | 目标设备实际效果和负载 |
| 经典WebGLRenderer | 明确拒绝绘制 | 先迁移渲染器，再接树木 |
| React Three Fiber | 需要为Canvas配置对应渲染器 | 不只安装React组件就结束 |

所以“支持WebGL2”与“可直接塞进所有旧WebGL项目”是两件事。已有场景还要检查阴影、后处理及其他材质的组合，而不是仅确认浏览器能创建canvas。

## 生长、季节和森林实例化分别省了什么？

Growth控制生长阶段，Season控制叶片颜色、覆盖和开花等状态。运行时更新这类参数走uniform路径，文档明确说明不为每一帧重建几何体。风也通过对应材质变形进入绘制流程，适合让已生成的树保持动态。

Forest则复用少量树形变体做实例化。它减少逐棵独立提交的开销，但树叶覆盖、阴影、屏幕分辨率和后处理仍会消耗预算，不能把实例化直接换算成某个设备上的帧率保证。

还有一个容易忽略的限制：森林Detail Levels依赖WebGPU的计算与间接绘制。WebGL2回退会用完整树形绘制并给出提示；WebGPU路径的首帧也先绘制完整树形，再准备细节级别与远景替身图集。远景优化有准备成本和显存成本，应按自己的镜头和树量验收。

![小M区分树木外观参数更新与森林细节级别所需的后端能力](../../assets/images/treejs-procedural-forest-webgpu-baked-export-guide-fig-02.png)

## 导出到glTF之后，哪些能力会留下？

Baked Tree把某一时刻的Growth和Season固化成静态资产，可导出GLB或glTF。它有利于把造型带进其他引擎，但不再携带原来那套生长、季节切换和风动画。

几何体、颜色、贴图和部分材质信息可以通过glTF表达，节点材质的完整视觉行为却不等于通用glTF材质。仓库文档单列了其他引擎的顶点色、材质扩展和自定义元数据处理方式；绘画风格、树冠法线或特殊发光效果在目标引擎中仍可能需要重建材质。

我们的选型建议是分两条路：网页内持续运行，就保存定义和种子并使用实时参数；交给其他引擎或离线制作，就选定季节与生长状态，导出后重新检查材质和比例。不要把“能打开GLB”当成“完整保留原来的交互表现”。

![小M把能随季节变化的树与固定时刻的导出模型分开交付](../../assets/images/treejs-procedural-forest-webgpu-baked-export-guide-fig-03.png)

## 本地实际验证了什么？

本次安装固定仓库的锁定依赖，执行create-tree、growth、season、forest和bake五个原有测试文件，101项通过。这是选定范围内的测试结果，不是全仓测试、全功能认证或性能评测。

另用本地Chrome和SwiftShader软件渲染运行原始示例：WebGPURenderer的WebGL2回退成功画出树；切到冬季后画面变成落叶状态，叶片几何体ID保持不变；烘焙GLB经GLTFLoader重新载入后成功显示；经典WebGLRenderer得到预期的明确错误。脚本、截图和结果已保存。

这证明这些示例路径能在本次环境中运行，并不覆盖真实WebGPU硬件、移动浏览器、React绑定、森林LOD或大场景帧率。实际项目还应在目标设备上用自己的镜头、树量和材质组合测试。

封面采用仓库森林示例图，Copyright (c) 2026 Mathieu，按MIT许可使用；第三方素材许可不因本文文末声明而改变。

## 常见问题

### 可以直接使用旧的WebGLRenderer吗？

不能。树木需要WebGPURenderer的节点材质路径；它自身可以回退WebGL2，不代表旧渲染器也能接入。

### 导出GLB以后，树还能自动生长和随风摆动吗？

Baked Tree是固定状态的静态模型。需要这些动态效果时，应保留实时库，或在目标引擎另做动画与材质。

### 实例化森林就能保证手机上流畅吗？

不能。实例化减少部分提交开销，移动端性能仍取决于几何体、叶片覆盖、阴影、分辨率和后处理。本次没有测试手机帧率。

在线示例：https://mathieuderuiter.nl/tree.js/

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: tree.js generates procedural trees for three.js from a Definition and Seed, then drives growth, seasons and wind through material parameters. Check the renderer path before integration: a baked glTF export is a static asset, not a portable copy of the live animation system.

## What does a Seed control?

Casmo’s MIT project is published as @casmo/tree.js. A Tree Definition describes structure, a Seed introduces variation, and a Style controls appearance. Species presets, an editor and React Three Fiber bindings are also available.

This review pins revision 1064ed0e8ab5dcfec7d809f99d56dff262528b6d, checked on December 3, 2026. The documented peer dependency is three r187 or newer. React and Fiber requirements apply to their bindings rather than to every vanilla three.js application.

Repository: https://github.com/casmo/tree.js
Pinned source: https://github.com/casmo/tree.js/tree/1064ed0e8ab5dcfec7d809f99d56dff262528b6d

For level design or interactive scenes, Mycelium Protocol would store the Definition, Seed and library version together. A Seed is reproducible within its rules; it is not an immutable model file across future versions.

![Little M grows related tree shapes from one definition and different seeds](../../assets/images/treejs-procedural-forest-webgpu-baked-export-guide-fig-01.png)

## Why is WebGPURenderer needed even with WebGL2?

The trees use TSL node materials. The required renderer interface is WebGPURenderer from three/webgpu, initialized before the first render. That renderer can use WebGPU or its WebGL2 fallback. The classic WebGLRenderer is a different interface and is explicitly rejected.

| Path | Documented behavior | Integration question |
|---|---|---|
| WebGPURenderer with WebGPU | Node materials and relevant WebGPU features | Is the browser/adapter available? |
| WebGPURenderer with WebGL2 fallback | Trees can render | What is the target device’s actual cost? |
| Classic WebGLRenderer | Unsupported | Can the existing renderer be migrated? |
| React Three Fiber | Configure the matching Canvas renderer | Are the renderer and binding versions aligned? |

WebGL2 support therefore does not mean drop-in compatibility with every old WebGL application. Existing shadows, effects and material combinations still need checks.

## What do animation and instancing save?

Growth and Season change runtime material uniforms instead of rebuilding geometry every frame; wind uses the corresponding material deformation path. Forest instancing reuses a limited collection of variants rather than submitting each tree independently.

Neither removes the cost of leaf coverage, shadows, resolution or post-processing. Draw-call reduction alone cannot establish a device’s frame rate.

Forest Detail Levels require WebGPU compute and indirect draws. On the WebGL2 fallback, the forest renders full-detail trees with a warning. The WebGPU path also starts with a full-detail first frame before the detail levels and distant impostor atlases become ready. Budget for preparation and atlas memory as well as steady-state rendering.

![Little M distinguishes live parameter updates from backend-dependent forest detail levels](../../assets/images/treejs-procedural-forest-webgpu-baked-export-guide-fig-02.png)

## What survives a glTF export?

A Baked Tree freezes Growth and Season into a static asset. GLB/glTF export can carry geometry, colours, textures and some material information, but it does not retain the original live growth, seasonal changes and wind.

The repository explains how other engines consume vertex colours, custom attributes and material metadata. These are transfer mechanisms, not a promise that every node-material effect becomes a standard glTF material. Painterly shading, crown normals and special glow may require target-engine material work.

Keep Definitions and Seeds for live web scenes. For another engine or an offline pipeline, choose the intended state, export, then inspect materials and scale in the destination. Successfully opening a GLB does not establish interactive equivalence.

![Little M delivers a live seasonal tree separately from its fixed-state exported model](../../assets/images/treejs-procedural-forest-webgpu-baked-export-guide-fig-03.png)

## What did we verify locally?

With the pinned lockfile dependencies, five original test files—create-tree, growth, season, forest and bake—passed 101 checks. This is a selected test scope, not the entire repository suite or a performance certification.

A local Chrome/SwiftShader software-rendered run of the original example verified rendering through the WebGL2 fallback, a winter update without changing the leaf geometry ID, baked GLB export and GLTFLoader reload, and the expected classic-renderer error. We saved the script, screenshots and results and inspected the rendered images.

We did not validate hardware WebGPU, mobile browsers, React bindings, forest LOD or large-scene frame rates. Test those on the intended devices with the actual camera, tree count, materials and effects.

The cover is the repository’s forest example, Copyright (c) 2026 Mathieu, used under MIT. Third-party asset terms are unchanged by the article’s own licence notice.

## FAQ

### Can I keep the classic WebGLRenderer?

Not for these tree materials. Use WebGPURenderer; its WebGL2 fallback is distinct from the classic renderer.

### Will an exported GLB still grow and sway?

The Baked Tree is static. Keep the live runtime or rebuild the desired animation/material behavior in the destination engine.

### Does an instanced forest guarantee smooth mobile rendering?

No. Geometry, overdraw, shadows, resolution and effects still matter. This review did not measure mobile frame rates.

Examples: https://mathieuderuiter.nl/tree.js/

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
