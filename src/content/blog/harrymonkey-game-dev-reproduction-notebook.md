---
title: "Harrymonkey：独立游戏开发的复现笔记与素材边界"
titleEn: "Harrymonkey: A Game Dev Reproduction Notebook"
description: "Harrymonkey Resource把独立游戏开发中的技术线索整理成双语笔记，区分收藏与带工程的复现。本文检查固定版本的七条记录、Godot高草工程和Blender附带工具，实际重算九项弹簧与踩踏指标，解释原作者MIT许可、第三方代码归属与环境依赖，帮助开发者判断哪些能直接试、哪些仍要去上游验证。"
descriptionEn: "Explore Harrymonkey’s game-dev notebook: seven entries, one Godot reproduction, local reference-math checks and the limits of inherited code and asset licenses."
wechatTitle: "Harrymonkey：游戏技术收藏与复现"
wechatDigest: "七条笔记分清收藏和复现，重算高草交互的九项指标，并核对工程、工具与素材许可。"
pubDate: "2026-11-30"
updatedDate: "2026-11-30"
lastPublishedAt: "2026-11-30T02:14:52.043274+00:00"
category: "Tech-News"
tags: ["Harrymonkey", "独立游戏", "Godot", "Blender", "技术复现", "开源"]
heroImage: "../../assets/images/harrymonkey-game-dev-reproduction-notebook-banner.jpg"
---

Harrymonkey Resource 是一份独立游戏开发实践笔记：把看到的技术线索、来源、理解和复现材料放在一起。适合找小型实验切口；它没有提供一个安装后就能自动做游戏的统一平台。

仓库来自ZHLOVEYY，作者署名harrymonkey。当前固定版本有7条记录，分布在Godot、Blender、AI视频图像与VFX四个有内容的分类，另设尚无条目的Sound分类。作者自己的代码与素材采用MIT；引用的第三方文件保留原作者条款，不能把整个链接集合都当成MIT素材包。

> 核对日期：2026年11月30日；提交：`cffb31524592f9175651e2b71329191d1972905f`。本次检查目录、双语文档与许可，运行原始高草交互Python参考模型，九项比较在脚本规定容差内通过。没有启动Godot或Blender，没有重跑外部模型或图形性能基准。

仓库：https://github.com/ZHLOVEYY/harrymonkey_resource
固定版本：https://github.com/ZHLOVEYY/harrymonkey_resource/tree/cffb31524592f9175651e2b71329191d1972905f

## 七条记录，哪些是收藏，哪些有工程？

完整列表明确标了两种状态：1条复现、6条收藏。每个条目都有中英文README，但“有介绍”“附了工具”和“带完整复现工程”不是同一件事。

| 条目 | 列表状态 | 本仓库实际提供的东西 |
|---|---|---|
| 俯视像素高草交互 | 复现 | Godot工程、程序化素材脚本、数学参考模型、演示与对比图 |
| sprite-stacking | 收藏 | 原始技能与项目线索、方法说明 |
| AnyMachine | 收藏 | 上游实验分析，另附Blender穿模扫描脚本 |
| MotionBricks | 收藏 | 动作补间项目、模型与论文的阅读入口 |
| HairMesh | 收藏 | Blender曲线建发的项目线索与解释 |
| H3 Image EasyFix | 收藏 | 图像采样修复节点的来源和观察 |
| vork | 收藏 | 代码驱动渲染的来源、机制与限制讨论 |

这张表比一个资源数量更有用：准备直接动手时，优先找工程、输入素材和验收方法；只做方向探索时，收藏条目能帮你跳到上游。首页“最近7天”是静态文档标题，本版本最新列出的日期为11月21日，不代表抓取当天仍有七日更新。

![小M把收藏卡片与包含工程和验证记录的复现包分开整理](../../assets/images/harrymonkey-game-dev-reproduction-notebook-fig-01.png)

## 为什么先看高草交互这个例子？

高草场景把同一角色放进三种做法：草画在地板上、草按y轴排序、再加上逐列裁切与动态交互。第三种会计算角色每一列从哪里开始被遮住，草的弯曲又会改变裁切线，解决单纯y排序时身体从草缝漏出的情况。

仓库还提供弹簧让开、踩踏压扁与恢复、叶片飞散等效果，并用可视化帮助比较。作者说明原文代码来自SpriteCook，自己增加程序化美术、场景对照和局部缓存优化。引用文件头标了来源，因此应该按文件查看版权，而不是看见根目录MIT就省略出处。

README写明Godot 4.7复现环境，并提到4.7.2。想自己试，先用匹配版本打开project目录，再看素材生成脚本需要的Pillow；不要把Python数学模型能运行，理解为Godot场景在你的机器也已经验收。

这个实现也有明确适用范围：正上方俯视，不应直接套到等距视角。CPU重建草与角色裁切图像有成本，作者提出大规模草场应转向shader。仓库里的每帧性能数字是作者报告，我们这次没有测量或把它换算成任何设备的帧率保证。

工程入口：https://github.com/ZHLOVEYY/harrymonkey_resource/tree/cffb31524592f9175651e2b71329191d1972905f/godot/2026-11-19-tall-grass

## 九项重算，证明了什么？

我们直接执行仓库的tools/ref_model.py，再检查输出确有9个OK和ALL MATCH。它重算弹簧峰值、到达与稳定帧，以及草被压扁和恢复的时间，不依赖Godot运行时。

| 检查点 | 本次输出 |
|---|---|
| 弹簧峰值 | 第11帧，6.938像素 |
| 压扁完成 | 第8帧，高度6像素 |
| 恢复完整像素高度 | 第37帧 |
| 踩踏press归零 | 第42帧 |

这里“通过”不是所有数字逐字相等。原脚本对像素允许0.06像素误差，对帧允许前后1帧；例如释放后的稳定帧引用值为36，本次为35，在其容差内。应保留这个口径，而不是写成完全一致。

这证明该Python参考模型在当前固定参数下复现了文档的数值区间。它没有验证GDScript逐帧行为、遮挡画面、Godot兼容性、真实CPU开销，或参考公式是否适用于另一组玩法参数。

原始脚本：https://github.com/ZHLOVEYY/harrymonkey_resource/blob/cffb31524592f9175651e2b71329191d1972905f/godot/2026-11-19-tall-grass/tools/ref_model.py

![小M用尺子与帧序列复核参考模型，将数学结果和未运行的引擎画面分开](../../assets/images/harrymonkey-game-dev-reproduction-notebook-fig-02.png)

## 收藏条目里附了脚本，就等于完整工具吗？

AnyMachine条目是一个好例子。文章介绍上游如何把生成网格拆成可动硬件，并附了一个overlap_check.py，供Blender扫描动画零件的交叠。但它不是AnyMachine通用自动绑骨服务，也没有把上游六个实验工程都打包进来。

从附带扫描器的说明看，它按独立网格对象检测接触变化，静止时已接触的部件默认另列；strict才把这些变化也算失败，共用铰链一起动的部分还会跳过。单一蒙皮网格内部的自交不在它的检查范围内。我们没有启动Blender执行它，不能仅凭脚本存在就声称扫描可靠或所有关节组合无穿模。

更普遍的经验是：脚本回答的是一组具体问题。几何检测、动作模型、渲染器、图像节点各有独立运行条件；收藏笔记把入口放在一起，并不会自动统一许可证、模型权重、GPU需求或收费方式。

## 这种笔记集值得学的是什么？

我更看重它把来源、作者自己的理解与已做的改动分开。不是每条都要当场复现，但应能让下一位读者判断“这是看过的演示，还是跑过的工程”。作者提出的“AI执行，我验收”，也只有落到输出材料和可复核数字上，才有实用价值。

Mycelium Protocol建议先选一个小问题：固定提交和引擎版本，保留修改前后对比，写出验收条件，再记录没有验证的部分。一个有输入、工程、结果和限制的小实验，通常比堆更多项目名更容易进入自己的开发流程。

本次新增的是整个笔记仓库的导览，不重写已介绍过的sprite-stacking上游项目。相关原理可继续阅读：https://blog.mushroom.cv/blog/agent-sprite-stacking-four-view-voxel-guide/
许可原文：https://github.com/ZHLOVEYY/harrymonkey_resource/blob/cffb31524592f9175651e2b71329191d1972905f/LICENSE

![小M按来源、环境、工程、结果与限制逐格归档，给复现留下可接手的记录](../../assets/images/harrymonkey-game-dev-reproduction-notebook-fig-03.png)

## 常见问题

### 仓库的七个项目都能直接运行吗？

不能这样概括。完整列表标为一条复现、六条收藏；AnyMachine收藏额外附工具。外部项目仍需去上游取得代码、模型和对应环境。

### 根目录MIT是否覆盖所有引用素材？

不是。许可明确限定作者自己的代码和素材，带其他作者署名的文件保留对方条款；外链项目与图片也不能被这个仓库重新授权。

### 九项重算通过，是否代表游戏演示已实测？

不代表。本次执行的是纯Python参考模型，并按原脚本容差检查输出，没有执行Godot渲染、Blender扫描或引擎性能测试。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

Harrymonkey Resource is an independent game developer’s practice notebook: technical leads, sources, explanations and reproduction material collected together. It helps you choose a small experiment. It is not a unified platform that automatically makes games after installation.

The repository is maintained by ZHLOVEYY, signing as harrymonkey. At the pinned revision it has seven entries across Godot, Blender, AI video/image and VFX, plus an empty Sound category. MIT covers the author’s own code and assets; attributed third-party files retain their original terms.

We checked commit `cffb31524592f9175651e2b71329191d1972905f` on November 30, 2026, inspected the files and ran the original tall-grass Python reference model. Nine comparisons passed within its specified tolerances. We did not run Godot, Blender, external models or graphics performance benchmarks.

Repository: https://github.com/ZHLOVEYY/harrymonkey_resource
Pinned revision: https://github.com/ZHLOVEYY/harrymonkey_resource/tree/cffb31524592f9175651e2b71329191d1972905f

## Which entries contain a reproduction?

The complete index labels one entry as a reproduction and six as bookmarks. All seven have Chinese and English READMEs. An explanation, an attached utility and a complete reproduction project are different deliverables.

| Entry | Index status | What is included here |
|---|---|---|
| Top-down interactive tall grass | Reproduction | Godot project, generated art script, reference maths and comparison media |
| sprite-stacking | Bookmark | Source skill and method discussion |
| AnyMachine | Bookmark | Upstream experiment notes plus a Blender overlap scanner |
| MotionBricks | Bookmark | Links and explanation of a motion-inbetweening project |
| HairMesh | Bookmark | Blender curve-to-hair project notes |
| H3 Image EasyFix | Bookmark | Sampling-node sources and observations |
| vork | Bookmark | Code-driven rendering mechanisms and limits |

For hands-on work, look for the project, input material and acceptance checks. For exploration, use a bookmark to reach the upstream project. The homepage’s “last seven days” heading is static: the latest listed entry at this revision is November 21, not evidence of continuing updates during the week of our visit.

![Little M separates bookmark cards from reproduction packages containing projects and evidence](../../assets/images/harrymonkey-game-dev-reproduction-notebook-fig-01.png)

## Why start with the tall-grass example?

The demonstration compares grass painted onto the floor, independent sprites using y-sorting, and a fuller method with per-column character clipping. The clipping boundary follows the grass as it bends, addressing gaps through which the character can remain visible under simple sorting.

It also includes spring response, trampling, recovery, flying blades and diagnostic visualization. The author attributes source code to SpriteCook and describes additions such as generated art, comparison scenes and local caching. Read attribution in individual files rather than assuming the root MIT notice replaces it.

The README targets Godot 4.7 and reports reproduction on 4.7.2. Open the project directory with a matching engine and check Pillow if regenerating the art. Running the Python reference maths does not establish that the engine project works on your machine.

The approach assumes a straight top-down view, not isometric projection. Rebuilding moving grass and clipped character images on the CPU has a cost; the author suggests shaders for larger fields. We did not measure the reported per-frame CPU figure or translate it into a device-independent frame-rate promise.

Project: https://github.com/ZHLOVEYY/harrymonkey_resource/tree/cffb31524592f9175651e2b71329191d1972905f/godot/2026-11-19-tall-grass

## What did nine local comparisons establish?

We ran the repository’s tools/ref_model.py unchanged, then checked that its output contained nine OK comparisons and ALL MATCH. It computes spring peaks and settling, grass compression and recovery without a Godot runtime.

| Quantity | Local output |
|---|---|
| Spring peak | 6.938 pixels at tick 11 |
| Fully pressed | Tick 8, height 6 pixels |
| Full drawn height restored | Tick 37 |
| Trample press reaches zero | Tick 42 |

Passing does not mean exact equality. The original script permits 0.06 pixels for position values and one tick for timing. Its release-settling reference is 36 while our output is 35, which meets that tolerance. We retain this distinction rather than calling every number identical.

This checks the reference model against the documented ranges at fixed parameters. It does not test GDScript frame behavior, rendering, engine compatibility, CPU cost or validity for another set of gameplay parameters.

Original script: https://github.com/ZHLOVEYY/harrymonkey_resource/blob/cffb31524592f9175651e2b71329191d1972905f/godot/2026-11-19-tall-grass/tools/ref_model.py

![Little M checks a ruler and frame sequence while separating reference maths from untested engine output](../../assets/images/harrymonkey-game-dev-reproduction-notebook-fig-02.png)

## Does an attached script make a complete tool?

The AnyMachine bookmark is a useful counterexample. It discusses upstream articulated-prop experiments and includes overlap_check.py for Blender, but does not bundle a universal auto-rigging service or all upstream experiment projects.

The scanner’s documentation describes checks between separate mesh objects. Contact already present at rest is reported separately by default; strict mode also treats its changes as failures. Some parts sharing a hinge are skipped. Self-intersection inside a single skinned mesh is outside its scope. We did not execute the Blender scanner and do not claim that every joint combination is collision-free.

Each utility answers a specific question. Geometry checks, motion models, renderers and image nodes have different environments. Collecting links does not unify licenses, model weights, GPU requirements or pricing.

## What is worth adopting from the notebook?

Its useful organizing principle is the separation of sources, interpretation and local changes. Not every lead needs an immediate reproduction, but readers should be able to distinguish an observed demonstration from a project someone actually ran.

Mycelium Protocol recommends one small problem: pin the commit and engine, preserve before-and-after output, define acceptance criteria and record what was not checked. A small experiment with inputs, a project, results and limits is easier to reuse than an expanding list of names.

This article introduces the notebook rather than rewriting our existing upstream sprite-stacking coverage: https://blog.mushroom.cv/blog/agent-sprite-stacking-four-view-voxel-guide/
License: https://github.com/ZHLOVEYY/harrymonkey_resource/blob/cffb31524592f9175651e2b71329191d1972905f/LICENSE

![Little M archives source, environment, project, result and limitations so another developer can continue](../../assets/images/harrymonkey-game-dev-reproduction-notebook-fig-03.png)

## FAQ

### Can all seven entries run directly from this repository?

No. The index marks one reproduction and six bookmarks. The AnyMachine bookmark additionally includes a utility. External projects still require their upstream code, models and environments.

### Does MIT cover all linked material?

No. The license covers the repository author’s own work and preserves other authors’ terms on attributed files. It cannot relicense linked projects or images.

### Do the nine comparisons verify the game demonstration?

No. We executed the pure-Python reference model and checked its existing tolerances, not Godot rendering, Blender scanning or engine performance.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
