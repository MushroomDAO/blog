---
title: "Astra 3D Studio：从场景简报到三通道验收"
titleEn: "Astra 3D Studio: Code Scenes You Can Inspect"
description: "0xCodez/astra-3d-studio把场景简报、代码建模与Final、Clay、Wireframe验收连成工作坊。本次完成44项测试、四个浏览器示例与三通道导出，说明brief模板、Three.js交互、Blender/Unreal适配和项目许可的实际边界。"
descriptionEn: "Astra 3D Studio connects scene briefs, code and three-pass review. We ran 44 tests, browser interactions and capture, and checked the template and license limits."
wechatTitle: "Astra 3D Studio：三通道验收场景"
wechatDigest: "把场景简报、代码建模与三通道截图连起来，先做出能够检查的3D作品。"
pubDate: "2026-12-20"
updatedDate: "2026-12-20"
category: "Tech-News"
tags: ["Three.js", "3D", "AI Agent", "WebGL", "创作工具", "开发工具"]
heroImage: "../../assets/images/astra-3d-studio-code-scenes-browser-review-banner.jpg"
lastPublishedAt: "2026-12-20T05:32:21Z"
---

> **一句话结论**：Astra 3D Studio把简报、代码场景和三通道检查组织成可复核的3D工作坊；本地CLI提供起始结构，真正的成品仍需建模、调试和看图验收。

Astra 3D Studio是给创作者和编码Agent使用的场景工作坊，可以在浏览器里研究光照、材质、运动与物体结构。正确仓库是 `0xCodez/astra-3d-studio`，账号开头为数字0；素材中的字母O地址会返回404。

仓库：https://github.com/0xCodez/astra-3d-studio
演示：https://0xcodez.github.io/astra-3d-studio/

我们固定源码后跑了本地测试、浏览器交互和一次新场景导出。最有用的发现是：它把“做出来”和“怎么检查”放在同一条路径上，而不是只交付一张漂亮渲染图。

## 五个研究案例，四个浏览器入口

| 案例 | 主要研究什么 | 路径 |
|---|---|---|
| Meridian No. 7镜头 | 光学外观与材质 | Blender资产转GLB，浏览器检查 |
| Vesper灯 | 光照、表面与粗糙度 | Three.js |
| Valley Station钟 | 运动、碰撞和声音接口 | Three.js与Web Audio |
| Meridian旗帜 | 布面形态和时间变化 | Three.js |
| Brass gallery | 场景组装 | Unreal资产转GLB，浏览器检查 |

五个案例不等于五套独立Web应用：镜头与展厅共用 `inspection` 查看器，所以源码有四个交互示例目录。README所列的50个工具也不是启动前必须全部安装的依赖包，其中包含可选扩展与研究参考。

封面采用原项目Vesper案例渲染图，署名归原作者。它呈现的是该示例，不是我们用AI重新生成的项目成果。

## 一句话brief，实际生成了什么？

我们实际给CLI提交了铜制潮汐仪的需求。命令创建了一个带简报、几何、材质、灯光、运动和QA模块的工作目录，但画面中的物体仍是模板校准陀螺仪。

这与文档一致：`brief`不调用语言模型，不会把文字直接变成最终物体。下一步是把生成的 `BRIEF.md` 交给编码Agent，或者自己修改场景。

读者可以用自己的需求建立一个新目录，例如：

```bash
npm ci
npm run doctor
npm run brief -- "A small brass observatory dial" --slug observatory-dial
npm run dev
```

然后打开本地 `/work/observatory-dial/`。先检查校准物、相机和控件能否工作，再开始替换几何；否则后续看到黑屏，很难判断是建模错误、镜头问题还是启动环境问题。

https://github.com/0xCodez/astra-3d-studio/blob/main/docs/brief.md

![小M先接收简报并建立校准物，再把实际建模工作交给创作者或Agent](../../assets/images/astra-3d-studio-code-scenes-browser-review-fig-01.png)

## 为什么同时检查Final、Clay和Wireframe？

Final展示完整材质和光照，Clay帮助观察形体，Wireframe暴露几何结构。三个通道的作用是让问题更容易定位，而不是让同一个物体多输出几张截图。

例如，漂亮金属反射可能掩盖轮廓不对；去掉复杂表面后，比例和接触位置更容易判断。线框则可以帮助检查网格分布。最后仍要回到真实画面，看曝光、构图、遮挡和材质是否符合目标。

场景提供固定时间参数 `?t=<seconds>`，并用 `window.__frameReady` 通知捕获工具可以读帧。本次实际导出了1280×720、t=0时的三个通道及 `measurements.json`；它们记录了相机、后端、画面和场景检查结果。

校准场景的自动QA报告为通过，几何尺寸记录为226×287×147mm，三角面数58,080。这些是程序里的场景数据，不是对真实物体的测量，也不代表镜头、布料或钟声已经通过物理精度验证。

https://github.com/0xCodez/astra-3d-studio/blob/main/docs/capture.md

![小M把同一物体放到完整外观、灰模和线框三面观察镜前检查](../../assets/images/astra-3d-studio-code-scenes-browser-review-fig-02.png)

## 多Agent协作，先约定文件和接口

文档给出的分工可概括为：负责人集成场景，建模者负责几何，材质者提供命名槽位，灯光者配置相机和照明，运动者定义时间到姿态的映射，审查者维护QA与证据。

我认为关键不在角色数量，而在交接条件。尺寸单位、材质名字、轴心和相机目标应先约定；否则即使每个人的代码都能运行，组合后也可能出现比例不一致、材质没接上或物体漂浮。

这些角色是协作建议，不是仓库自动替你启动的一组模型。源码模板把文件边界准备好，人员或Agent的选择、调用和最终批准仍由使用者组织。

![小M把几何、材质、灯光和运动的独立文件拼接，审查者将画面问题送回修改](../../assets/images/astra-3d-studio-code-scenes-browser-review-fig-03.png)

## 本次真正跑通了哪些内容？

源码固定在 `5bcce5b57e8434bf8b8678474783c2036f58b2b3`，包版本1.0.0。依赖固定为Three.js 0.187.0、Vite 8.4.3与Playwright 1.66.0；项目要求Node.js 22（22.12起）或24及以上，本机使用26.10.0。

| 检查 | 本次结果 |
|---|---|
| 上游Node测试 | 44通过，0失败 |
| 项目资源与链接检查 | 125文件、239本地链接、31图库图片、2个GLB通过 |
| 静态构建 | 通过 |
| 浏览器测试 | 四个示例的交互、截图变化、触摸模拟与旋转通过 |
| 模型查看器 | 两个GLB及22个导出材质完成测试检查 |
| 新场景CLI与捕获 | 创建起始工作目录，导出Final/Clay/Wire及测量JSON |

浏览器检查使用Apple M4的Metal后端与Chrome for Testing 158.0.8127.108，桌面视口768×432，手机模拟360×640并测试横屏。手机模拟不等于在真实手机上跑过，也不是FPS测试。

我们没有调用AI生成成品，没有运行Blender或Unreal编辑器，也没有重新生成案例中的Blender/Unreal资产。浏览器能加载已有GLB，不能证明这些上游渲染和导出流程已在本机跑通。

## 上手前，读清依赖与许可

Three.js示例、Blender适配脚本和Unreal桥接是不同路径。先跑浏览器工作坊不要求安装整个50工具清单；要用其他引擎，仍需各自环境。网页检查成功也不等于可直接交付一个完整游戏或生产级资产。

截至上述固定提交，仓库没有根目录LICENSE，`package.json`没有项目许可字段，GitHub接口的license值也为空。因此本文称其为公开源码工作坊，不把Three.js的MIT许可推导成整个项目的许可。50工具列表中各上游项目的许可也分别列出，需要按实际使用项核对。

封面与项目案例素材归原作者；本文文字的授权不改变原项目及素材许可。

我的判断是，它最适合学习如何把场景要求写成文件接口，再把渲染结果变成检查证据。真正值得带走的，是“简报—实现—固定时间截图—发现问题—继续修改”的闭环。

## 常见问题

### brief会直接调用AI，生成要求的成品吗？

不会。它复制场景模板并保存需求，初始物体是校准陀螺仪。成品建模需要后续的人工或Agent工作。

### 五个案例都必须安装Blender和Unreal吗？

浏览器可检查已提供的Three.js场景和GLB资产；重新执行Blender或Unreal构建、渲染及导出则需要对应引擎。本次未验证这两条原生流程。

### 三通道和QA通过，是否证明作品已经完成？

它们能发现一部分结构、画面和接口问题，不能代替艺术审查、真实设备检查、物理验证或资产许可核对。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Astra 3D Studio connects scene briefs, code and three-pass review. Its CLI supplies a starting workspace; finished objects still require modeling, iteration and inspection.

Astra 3D Studio is a workshop for creators and coding agents to study materials, light, motion and geometry in the browser. The correct owner is `0xCodez`, starting with zero, rather than the letter O.

Repository: https://github.com/0xCodez/astra-3d-studio
Demo: https://0xcodez.github.io/astra-3d-studio/

We pinned the source and ran local tests, browser interactions and a new-scene capture. Its useful idea is keeping the build and the review procedure together, rather than treating a polished image as sufficient evidence.

## Five studies, four browser entry points

The studies cover a field lens, an opal lamp, a bell, silk flags and a brass gallery. The lens and gallery share the inspection viewer, explaining the four interactive example directories. The lamp/flags run in Three.js; the bell adds Web Audio, while the inspection path loads supplied GLB assets originating from Blender or Unreal workflows.

The README's 50-tool list includes optional extensions and research references. It is not a requirement to install 50 packages before viewing the examples. The cover is the original project's Vesper lamp rendering, credited to its creator.

## What does a one-sentence brief create?

We actually submitted a brass tide-dial request. The command created the brief, scene modules and review checklist, but the visible object remained the calibration gyroscope.

This matches the documented boundary: `brief` calls no language model. Give the generated BRIEF.md to a coding agent, or implement the requested subject yourself. A reader can start with a different scene:

```bash
npm ci
npm run doctor
npm run brief -- "A small brass observatory dial" --slug observatory-dial
npm run dev
```

Open `/work/observatory-dial/` locally. Establish a working camera and calibration object before replacing geometry; that makes later failures easier to locate.

https://github.com/0xCodez/astra-3d-studio/blob/main/docs/brief.md

![Little M turns a brief into a calibration workspace before handing modeling to a creator or agent](../../assets/images/astra-3d-studio-code-scenes-browser-review-fig-01.png)

## Inspect the same scene in three passes

Final includes materials and lighting, Clay exposes form, and Wireframe exposes mesh structure. Their purpose is to isolate problems: a convincing reflection can conceal the wrong silhouette, while simpler surfaces make proportions easier to judge.

The scene accepts a fixed `?t=<seconds>` and signals `window.__frameReady` for capture. Our CLI run exported all three passes at 1280×720 and t=0, plus measurements.json containing camera, backend and scene checks.

The calibration object's automated QA passed, reporting dimensions of 226×287×147 mm and 58,080 triangles. These are program-level scene measurements, not observations of a real object or validation of optics, cloth mechanics or acoustics. Composition and exposure still need visual review.

https://github.com/0xCodez/astra-3d-studio/blob/main/docs/capture.md

![Little M examines one object through final, clay and wireframe views](../../assets/images/astra-3d-studio-code-scenes-browser-review-fig-02.png)

## Define file boundaries before adding agents

The documented roles separate integration, geometry, materials, lighting, motion and review. Their value is the handoff contract: agree on dimensions, material slots, pivots and camera targets before integrating the pieces.

Otherwise, separately working modules can still produce a badly scaled or floating object. The role chart is guidance, not an automatic collection of running models. Users choose the agents and approve the result.

![Little M integrates geometry, materials, light and motion while review sends frame issues back](../../assets/images/astra-3d-studio-code-scenes-browser-review-fig-03.png)

## What we ran

Source revision: `5bcce5b57e8434bf8b8678474783c2036f58b2b3`, package 1.0.0. Dependencies pin Three.js 0.187.0, Vite 8.4.3 and Playwright 1.66.0. The declared Node range is ^22.12.0 or >=24; our host used 26.10.0.

| Check | Result |
|---|---|
| Upstream Node tests | 44 passed, none failed |
| Assets and links | 125 files, 239 local links, 31 gallery images and 2 GLBs passed |
| Static build | Passed |
| Browser smoke | Four examples: controls, frame changes, touch emulation and rotation passed |
| Viewer assets | Two GLBs and 22 exported materials checked |
| New-scene CLI capture | Workspace created; final/clay/wire PNGs and measurement JSON exported |

Browser checks used Apple M4 Metal and Chrome for Testing 158.0.8127.108: a 768×432 desktop viewport and 360×640 phone emulation with rotation. This is not physical-phone qualification or an FPS benchmark.

No agent-generated finished scene, Blender execution or Unreal Editor execution was tested. Loading an existing GLB does not establish that its original authoring/render/export pipeline has run on this machine.

## Dependencies and licensing have separate scopes

Three.js interaction, Blender scripts and the Unreal bridge are distinct paths. The browser workshop does not need every linked tool; rebuilding assets in another engine does require that engine's environment.

At the pinned revision, there is no root LICENSE or package-level license declaration, and GitHub's license field is null. We therefore describe it as a publicly available source workshop rather than infer a project-wide MIT license from Three.js. The linked upstream tools have their own terms.

The cover and source-project assets belong to their creator; this article's text license does not change their terms.

My assessment: the strongest lesson is turning scene requirements into module interfaces and rendering into review evidence. The repeatable loop is brief, implement, capture a known time, find problems and revise.

## FAQ

### Does brief call AI and produce the requested finished object?

No. It copies a scene template and stores the request. The starting gyroscope must be replaced by subsequent modeling work.

### Must I install Blender and Unreal for every example?

The browser can inspect supplied Three.js scenes and GLBs. Rebuilding Blender/Unreal assets requires the corresponding native environment, which we did not test.

### Do three-pass checks prove the work is finished?

They catch some structural and rendering issues. They do not replace artistic review, real-device testing, physical validation or asset-license checks.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
