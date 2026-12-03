---
title: "Forma：Agent三维建模，先验几何再交付"
titleEn: "Forma: Agent 3D Modeling, WASM and Faceted CAD Limits"
description: "Forma 为 AI Agent 提供短脚本三维建模、几何诊断、回滚和多格式导出，采用 GPL 许可。我们核对版本，运行 WASM、CLI、MCP 检查，保存五孔法兰与四视图，区分多面体 STEP 和解析曲面 CAD，说明文件权限、Blender 桥接与调试测试失败，避免把作者速度宣传当成本地实测。"
descriptionEn: "Forma gives agents scripted 3D modeling, geometry checks and export. We test WASM and MCP, preserve a flange, and separate faceted STEP from analytic CAD."
wechatTitle: "Forma：Agent建模先验几何"
wechatDigest: "实测WASM建模与回滚，分清多面体STEP和完整CAD能力。"
pubDate: "2026-12-03"
updatedDate: "2026-12-03"
category: "Tech-News"
tags: ["mcp", "ai编程", "Forma", "3D建模", "WASM"]
heroImage: "../../assets/images/forma-agent-3d-modeling-wasm-mcp-cad-boundaries-banner.jpg"
lastPublishedAt: "2026-12-03T08:29:02Z"
---

> **一句话结论**：Forma 把 Agent 的三维建模压成短脚本、几何检查、预览和导出的循环，适合程序化零件与可复查的网格任务；它使用多面体内核，STEP 导出是平面片面模型，不能直接等同完整 Blender 或解析曲面 CAD。

## Forma 解决的是什么问题？

Forma 是让编程智能体通过文字脚本创建、检查和导出三维模型的工具。它把常用的建模操作做成短语言 Forma-Pipe，并同时提供命令行、WASM 包及 MCP 接口。Agent 可以拿到几何诊断，再决定下一步修改，而不必只依靠截图猜结果。

wrong-nebula/forma 的固定核对版本为提交 2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c，仓库版本号 0.4.2，许可证为 GPL-3.0-or-later。这里讨论的是这份代码的能力，不是同名产品。

源码：https://github.com/wrong-nebula/forma
固定版本：https://github.com/wrong-nebula/forma/tree/2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c

首页简介仍出现“1.2 MB”，README 正文已写原生约 1.7–1.8 MB、WASM 约 0.8 MB。这些口径不能混成同一份产物。我们读取到随库 forma.wasm 为 786,102 字节；这是文件大小，不是运行内存，也没有替作者复现原生二进制体积。

## Agent 怎样把模型做出来？

典型流程是先创建盒体或圆柱，再串接切孔、倒角、壳化等操作。语义选择器例如 vertical、top_rim 能减少对脆弱顶点编号的依赖。返回结果包含包围盒、体积、水密性及非流形边等信息，让调用者有机会发现“图看起来像，结构却不对”的问题。

MCP 提供四个工具：eval 执行脚本，inspect 查看场景，tx 管理检查点与回滚，export 输出模型或预览。默认严格模式会检查建模结果；但几何严格检查与进程文件权限不是一回事，导出路径仍由运行它的账户权限决定。

![小M写短建模脚本，经几何检查再查看四视图，形成可复查的修改循环](../../assets/images/forma-agent-3d-modeling-wasm-mcp-cad-boundaries-fig-01.png)

四视图 PNG 由内置软件渲染器生成，提供正面、右侧、顶面和等轴视图。这适合供人或视觉模型检查轮廓，不等于完整的影视渲染管线；四个工具也不意味着 Agent 会自动理解工程设计意图。

## 本地实际跑通了哪些环节？

本次在 macOS arm64、Node 26.10.0 上运行仓库原有 npm_smoke.mjs，四组均通过：JS/WASM API、CLI、SKILL 中四个示例配方，以及 stdio MCP。原测试覆盖 GLB、STEP、3MF、STL、OBJ、PNG、SVG 输出和状态检查点。

我们又保留了一份独立的五孔法兰样本：4×2×0.4 的板体，中间一个孔、四角各一个孔。严格求值得到一个连通分量、水密、非流形边为零、边界边为零，尺寸为 4×2×0.4；截面查询返回六个闭合环，符合一个外边界加五个孔的预期。

| 本地检查 | 实际结果 | 解释范围 |
|---|---|---|
| 五孔法兰 | WT=ok、NM=0、B=0、g=5 | 该样本的多面体几何诊断 |
| 导出 | 七种格式写出非空文件，四视图已查看 | 不等于全部下游软件兼容验证 |
| 状态回滚 | 增加第二零件后可恢复为一个 | WASM 会话检查点 |
| 非法脚本 | 被拒绝，原有场景仍保留 | 该语法错误样本的事务行为 |
| 作者基准 | 未复现模型对战及 Blender 性能对比 | 不作为本站实测结论 |

生成的 GLB 为 73,940 字节，PNG 为 20,299 字节，STEP 为 478,260 字节。它们是这个例子的输出大小，不能推广成任意模型的压缩率。保存的 PNG 已人工检查，孔位与四视图能看清；没有做制造公差、打印强度或 CAD 软件导入认证。

我们另对 forma-core、forma-lang、forma-cli、forma-mcp 四个 crate 运行原生 Rust 测试：默认调试构建的一项软件渲染耗时阈值断言失败，不能称为“全部通过”。随后同四个 crate 的发布优化构建测试通过，共 24 项；两种构建都不能代替与 Blender 同机、同任务、同质量要求的速度对照。

![小M检查五孔板的外轮廓和孔洞，并把多面体STEP与解析曲面CAD分开](../../assets/images/forma-agent-3d-modeling-wasm-mcp-cad-boundaries-fig-02.png)

## STEP、水密和替代 Blender，分别意味着什么？

Forma 的 STEP 是 faceted STEP：用平面面片表达封闭实体。圆柱轮廓由面片近似，不是保留解析圆柱或 NURBS 的参数化 CAD 特征树。下游能接收 STEP 文件，不等于它能把模型还原为可调直径、圆角半径的原生设计历史。

水密、零非流形边是重要的网格条件，也不是“可直接生产”的证明。壁厚、装配间隙、材料强度和公差需要另外判断。Forma 提供 clearance、section 等查询入口，有助于把一部分要求写成检查，但检查目标仍要由设计者给出。

与 Blender 的关系也应按任务理解。它覆盖一部分无界面网格建模、布尔和预览工作流，不覆盖 Blender 整套动画、雕刻、节点生态及渲染功能。需要 .blend 时还依赖可选 Blender bridge，不能一边使用该桥接，一边声称整个流程完全不需要 Blender。

## 适合怎样接进自己的 Agent？

先从一个明确尺寸的小零件开始，用 CLI 或 WASM 验证，再考虑让 MCP 保存会话。原生构建需要 Rust；npm 的 forma-3d 路径打包 WASM，支持 Node 18 或更新版本，当前 JS 包装层使用 Node 文件 API，不能据此承诺这份入口可直接塞进浏览器页面。

建议保存脚本、版本、输出诊断和预览；在复杂布尔操作前设置检查点，出错时回滚，再修改局部表达式。不要把一次成功求值当成交付终点，至少还要检查尺寸、孔洞及输出目标能否正确打开。

![小M给建模场景留存检查点，失败后退回，再将模型与验证单一起交付](../../assets/images/forma-agent-3d-modeling-wasm-mcp-cad-boundaries-fig-03.png)

GPL-3.0-or-later 是仓库软件的许可。再分发软件或修改版本时，应阅读并履行对应条款；它不同于把生成的每个模型一概宣称为 GPL。本文不为具体商业集成作许可判定，采用封面为独立生成的实物意象，实际软件输出另存为测试证据。

相关网格与交付讨论：https://blog.mushroom.cv/blog/treejs-procedural-forest-webgpu-baked-export-guide/

## 常见问题

### Forma 能完全代替 Blender 吗？

不能这样概括。它面向无界面多面体建模、检查和导出，完整 Blender 的动画、雕刻及渲染生态不在同一能力范围，.blend 桥接还需要 Blender。

### STEP 导出是否包含解析曲面和参数化历史？

本版本是平面面片组成的 faceted STEP，不提供解析圆柱或 NURBS 特征树。文件格式相同，不意味着编辑语义相同。

### 本文复现了作者的速度和 Agent 成功率吗？

没有。本文运行了原有烟雾测试和五孔法兰检查，保留了原生测试的构建模式与失败记录，没有开展 Blender 对战或多模型生成评测。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。归档的第三方源码仍适用其原许可证。

<!--EN-->

> **TL;DR**: Forma gives agents a compact loop for scripted 3D modeling, geometric checks, previews and export. It is a polyhedral engine: faceted STEP output is not analytic CAD, and its scope should not be confused with the complete Blender application.

## What does Forma do?

Forma lets a coding agent create and inspect 3D models through the short Forma-Pipe language. Native CLI, WASM and MCP entry points expose geometry diagnostics so the agent can revise a model using more than a screenshot.

This review pins wrong-nebula/forma commit 2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c, repository version 0.4.2, under GPL-3.0-or-later.

Source: https://github.com/wrong-nebula/forma
Pinned revision: https://github.com/wrong-nebula/forma/tree/2d6fa78ad0f27eba6f03ef04ba0444c97ddd0a7c

The repository summary still mentions 1.2 MB, while the README now describes roughly 1.7–1.8 MB native and 0.8 MB WASM artifacts. Our checkout’s bundled forma.wasm is 786,102 bytes. That is a file size, not peak memory; we did not reproduce the native release size or the author’s speed comparisons.

## How does the agent loop work?

A script chains primitives with operations such as cutting, beveling and shelling. Semantic selectors such as vertical and top_rim reduce dependence on vertex indices. Diagnostics include volume, bounding boxes, watertightness and non-manifold edges.

Four MCP tools cover eval, inspect, tx and export. Strict evaluation checks geometry; it is not a filesystem permission sandbox. Export writes still run with the host account’s privileges.

![Little M writes a compact model script, checks geometry and inspects a four-view preview](../../assets/images/forma-agent-3d-modeling-wasm-mcp-cad-boundaries-fig-01.png)

The built-in software renderer produces front, right, top and isometric PNG views. They help humans and vision models inspect shape. They do not provide a complete cinematic renderer or automatically validate engineering intent.

## What did the local checks establish?

On macOS arm64 with Node 26.10.0, the original npm_smoke.mjs passed all four groups: JS/WASM API, CLI, four SKILL recipes and stdio MCP. The suite covers GLB, STEP, 3MF, STL, OBJ, PNG and SVG output plus session checkpoints.

We preserved an additional five-hole flange: a 4×2×0.4 plate with one center bore and four smaller holes. Strict evaluation reported one component, watertight geometry, zero non-manifold edges and zero boundary edges, with the expected dimensions. Its midplane section returned six loops: one outer boundary and five holes.

| Check | Observed outcome | Limit |
|---|---|---|
| Flange geometry | WT=ok, NM=0, B=0, g=5 | This polyhedral sample |
| Exports | Seven nonempty files; preview manually viewed | No complete downstream compatibility certification |
| Checkpoint rollback | Two parts restored to one | WASM session behavior |
| Invalid script | Rejected without losing the scene | One syntax-error case |
| Author benchmarks | Not reproduced | No Blender or multi-model comparison |

The sample GLB was 73,940 bytes, PNG 20,299 bytes and STEP 478,260 bytes. Those are example output sizes, not general compression ratios. We inspected the four-view image but did not certify manufacturing tolerances, strength, printability or CAD import behavior.

The separate native Rust test run covered forma-core, forma-lang, forma-cli and forma-mcp. Its debug build failed one software-rendering time-limit assertion, so it was not an all-pass run. The release-optimized run of the same four crates then passed 24 tests. Neither build substitutes for a controlled, same-machine Blender benchmark with matching tasks and quality criteria.

![Little M checks holes and outlines while separating faceted STEP from analytic CAD surfaces](../../assets/images/forma-agent-3d-modeling-wasm-mcp-cad-boundaries-fig-02.png)

## What do STEP, watertightness and Blender replacement mean here?

This version exports faceted STEP: a closed object built from planar faces. Cylindrical outlines are polygonal approximations, not analytic cylinders, NURBS or a native parametric feature history. Sharing a file extension does not preserve those editing semantics.

Watertightness and zero non-manifold edges are useful mesh conditions, not production approval. Wall thickness, fit, strength and tolerances require additional requirements and checks. Queries such as clearance and section help encode some of them, but designers must still specify what counts as acceptable.

Forma covers a subset of headless mesh modeling, boolean operations and preview workflows. It does not replace Blender’s animation, sculpting, node ecosystem or full rendering capabilities. Exporting .blend additionally uses an optional Blender bridge.

## How should it be integrated?

Start with one dimensioned part through the CLI or WASM entry point, then add stateful MCP sessions when useful. Native builds require Rust. The npm forma-3d path bundles WASM and requires Node 18 or newer; its current JS wrapper uses Node filesystem APIs, so that entry point is not proof of a drop-in browser library.

Preserve the script, revision, diagnostics and preview. Checkpoint before risky boolean operations, roll back on failure, and inspect both geometry and the actual downstream import before delivery.

![Little M keeps a checkpoint, rolls back a failed operation and delivers a model with its verification record](../../assets/images/forma-agent-3d-modeling-wasm-mcp-cad-boundaries-fig-03.png)

The software is GPL-3.0-or-later. Read the corresponding obligations before redistributing it or modified versions; do not assume that this automatically assigns GPL to every generated model. This review does not decide a specific commercial integration’s licensing. The cover is an independently generated physical-object illustration; actual software outputs are preserved separately as evidence.

Related review: https://blog.mushroom.cv/blog/treejs-procedural-forest-webgpu-baked-export-guide/

## FAQ

### Can Forma completely replace Blender?

That is too broad. Its scope is headless polyhedral modeling, checks and export, not the full animation, sculpting and rendering application. Its .blend bridge still requires Blender.

### Does STEP output preserve analytic surfaces and feature history?

No. This version writes faceted STEP with planar faces, not analytic cylinders, NURBS or a parametric feature tree.

### Did this review reproduce the author’s speed and agent success rates?

No. We ran existing smoke checks and a preserved flange example, with build modes and native test failures recorded. We did not perform Blender comparisons or multi-model evaluations.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted. Archived third-party code retains its original license.
