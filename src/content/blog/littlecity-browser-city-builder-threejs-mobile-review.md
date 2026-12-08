---
title: "Little City：在浏览器里搭一座会生活的手绘小城"
titleEn: "Little City: A Hand-Drawn Browser Town, Tested"
description: "Little City是Derek Yao制作的浏览器城市建造沙盒，用TypeScript与three.js把方块变成手绘小镇，并加入居民、船只、季节与事件。核对MIT源码，运行类型、单元及浏览器检查，分析规则生成、触屏交互和本地存档，区分桌面模拟与真实手机验证，说明导出备份、部署及依赖审计的范围。"
descriptionEn: "Little City builds hand-drawn towns in your browser. We inspect its MIT code, test desktop and touch flows, and explain procedural rules, saves and limits."
wechatTitle: "Little City：搭一座会生活的手绘小城"
wechatDigest: "免费浏览器沙盒，核对程序化建城、触屏操作与存档；附本地测试及实机验证边界。"
pubDate: "2026-12-08"
updatedDate: "2026-12-08"
category: "Tech-News"
tags: ["Little City", "three.js", "TypeScript", "浏览器游戏", "开源"]
heroImage: "../../assets/images/littlecity-browser-city-builder-threejs-mobile-review-banner.jpg"
lastPublishedAt: "2026-12-08T15:14:33Z"
---

> **一句话结论**：Little City把“放几块积木”变成一座有居民、船只和日常活动的手绘小镇；免费浏览器入口和MIT源码都已核实，本地桌面与触屏模拟检查通过，但不代表所有真实手机或大型城镇都已验证。

## Little City是什么，在哪里玩？

打开 https://littlecity.io 即可进入这款城市建造沙盒。作者Derek Yao在README中把它描述为一座可以慢慢观察的小城：放下方块，房屋随结构成形，居民住进来，磨坊与面包店开始出现日常活动，船只出海，傍晚灯光亮起。

源码：https://github.com/yaoderek/littlecity.io

本次固定提交 `f4afa4f7bd1c30c2cef674324d23e448356ffb56`，核对日期为2026年12月8日。根LICENSE确认为MIT，版权声明属于Derek Yao及贡献者；README同时鸣谢Nano-AI。本文封面复用项目README的小城画面，四张原始配图已保存，版权仍按原项目许可处理。

它更适合“搭一会儿，再走近看看”：你可以手动放房屋、塔、灯和自然物，也可以让“Grow a town”自动长出一座城，然后继续修改。作者称有80多种特殊建筑与事件可发现；这是项目说明，本次没有逐一解锁核验。

建筑与事件指南：https://littlecity.io/guide/

## 几块方块，为什么能变成这么多建筑？

有趣之处在于，玩家的输入很少，画面的反馈很丰富。摆放位置、高度、邻接关系和地形，能影响结构最终呈现。比如靠海的高塔与岛内的一组房屋，会有不同的建筑语境。

从源码组织看，世界首先是一份结构化数据；规则与解析模块根据它判断建筑角色、连接关系和形态，再由three.js渲染。居民与环境模拟在这个世界中继续推进。画面的手绘质感和建筑细节由程序组织，不能把“没有为城镇逐张制作美术文件”理解成整个仓库没有截图、字体或其他资源。

这也说明，搭建时的即时变化不需要为每一栋房子请求一次文生图模型。输入、规则和渲染之间的反馈，是值得前端开发者研究的部分：先定义少量清楚的积木，再让组合关系带来变化。

![小M摆下几块简单积木，相邻关系让它们折出屋顶、门廊与不同小镇结构](../../assets/images/littlecity-browser-city-builder-threejs-mobile-review-fig-01.png)

我的判断是，这种设计的吸引力来自“容易开始，但总有细节可以继续发现”。一开始不需要先画总平面图，随手搭也能获得完整的小景；熟悉规则后，才有动力追求某种塔楼、海港或广场。它的价值主要是创作和观察，不应把居民活动当成现实城市的经济或交通预测。

## 自动建城、撤销和飞行，让观察变成玩法

“Grow a town”把起步门槛进一步降低。自动生成一个完整聚落后，玩家马上能看到建筑之间的关系，而不必先手动堆几百次方块。

选定浏览器测试检查了自动生长期间仍能转动视角、点击跳到生成结束，以及把整次生长作为一个撤销步骤处理。这样的设计很有用：用户敢试，是因为试错之后有清楚的退路。它也能为程序化生成器提供一个可操作的编辑入口。

飞行模式则把小镇从桌面上的模型，变成可以靠近观察的空间。相关测试覆盖桌面飞行、返回原视角，以及触屏下的移动和观察操作；不是只检查“按钮存在”。

还有Mischief破坏工具和后续修复。本文只验证了选定的效果切换与状态清理路径，没有把所有事件组合或长时间恢复过程全部跑完。

![小M从一张折叠地图展开整座小城，再用一个撤销把它收回起点，保留大胆尝试的余地](../../assets/images/littlecity-browser-city-builder-threejs-mobile-review-fig-02.png)

本地一次观察中，种子3的自动城镇生成了437个方块与398个地板单元。这只是该样本的状态记录，不是容量上限、性能指标或不同种子之间的比较。

## 手机能玩，实际验证到了哪一层？

官网明确列出电脑、iPhone、iPad与Android。源码也有独立的触屏交互、首屏布局和飞行控制。浏览器测试覆盖多种小屏和横屏尺寸，包括320×568、360×640、390×844、402×569与844×390，检查首访组件能否放在屏幕内，以及触控路径是否工作。

本次另外查看了1280×800桌面和390×844触屏模拟截图。实际运行环境是Chromium 159.0.8154.6，WebGL 2通过ANGLE Metal使用Apple M4，未发现这次观察中的未捕获页面错误。

这些证据支持“项目认真实现了触屏界面”，但不能替代真实iPhone Safari、Android设备、发热与电量测试。本次实测的是本地固定源码版本，也不假定线上`gh-pages`部署与它的每个细节完全相同。

复杂的小城、屏幕像素比和设备图形能力都会改变体验。本文没有跑完整性能基准或给出帧率承诺；一项20秒飞行帧节奏观察在原测试配置中被跳过，也没有补写成通过。

## 小城存在哪里？换浏览器前先导出

当前小城通过浏览器本地存储自动保存，源码默认在最后一次编辑后500毫秒安排保存。“My towns”则优先使用IndexedDB保存城镇库，失败时尝试localStorage，再不行才退到内存。

这套机制帮助玩家继续上次的作品，但不等同账号云同步。清理站点数据、浏览器限制存储、私密模式或设备更换，都可能影响作品的持久保留。项目对保存失败有提示；重要作品仍适合主动导出城镇文件，再验证文件能重新打开。

选定浏览器测试覆盖了两个岛屿都被保留、重新载入后仍在、改名删除，以及当前版本暂不能读取的旧存档被保留。本次没有验证跨浏览器、跨设备的完整迁移流程。

![小M把小城分别放入本地抽屉与可带走的备份盒，提醒本地保存和跨设备备份是不同步骤](../../assets/images/littlecity-browser-city-builder-threejs-mobile-review-fig-03.png)

分享链接、文件导入导出和可选的社区功能，也应分开理解。单机小城可以保存在浏览器里；公开展示到Global Village涉及另外的社区服务。本文没有替用户发布作品、评论或点赞。

## 本地检查的结果与边界

本次使用Node.js 26.10.0，锁定依赖中的TypeScript为6.0.3，three.js为0.187.0，Vite为8.3.8，Playwright为1.65.1。依赖安装在临时克隆，原项目代码未修改。

| 检查 | 实际结果 |
|---|---|
| 类型检查、lint | 均通过 |
| 原单元测试 | 210个文件通过，2,772项通过、6项跳过 |
| 选定浏览器测试 | 5个文件，32项通过、1项跳过，无重试 |
| 生产构建 | 通过，保留构建块体积提示 |
| 本地画面观察 | 桌面与触屏模拟可显示，自动城镇生成完成 |

浏览器选测范围为`phone-start`、`grow-town`、`my-towns`、`fly`和`mischief`。没有运行所有E2E或`LC_FULL=1`重型测试，也没有验证实际移动设备、公开社区发布、长期存档迁移或大型城市压力表现。测试数量应与覆盖范围一起看，不能由几千条单元检查推导出所有设备都流畅。

安装时的依赖审计另报告三项告警：低、高、严重各一。严重项位于开发依赖cross-spawn的Windows相关路径，高危项涉及运行时依赖链中的DOMPurify；本文未做漏洞利用验证，也未修改锁定依赖。测试通过与依赖审计是不同维度，不能互相替代。

本次开发测试与构建显式关闭PostHog key和社区地址，避免把合成操作当成真实玩家行为。生产构建可以启用统计和可选网络功能，因此也不把“浏览器本地建城”写成整个站点完全不联网。

## 想自己运行或改造，从哪里开始？

README要求Node.js 22.12及以上。一般本地开发入口为：

```bash
git clone https://github.com/yaoderek/littlecity.io.git
cd littlecity.io
npm install
npm run dev
```

本次复核使用锁文件安装`npm ci --ignore-scripts`，分别执行类型、lint、单元测试和选定浏览器测试，再构建。完整的`npm run check`还会运行更广的浏览器检查，不能与本文的选测结果混称。

开发者可以先研究三个位置：世界数据与编辑历史怎样保持一致，建筑规则怎样从简单输入导出形态，以及存档怎样在生成、切岛和撤销之间保留。先理解这些关系，再增加建筑或事件，比只往渲染层添加外观更容易保住原有玩法。

MIT允许按许可条件使用和修改，分发时应保留原版权与许可声明。README希望自托管副本保留统计和原站链接；这是作者的说明，应与MIT文本本身的条件分开阅读。涉及统计、社区或其他外部组件时，也要核对各自配置与条款。

我的建议是先在官网搭一座很小的镇，再试一次自动生成、一次撤销和一次存档导出。对普通玩家，这是几分钟就能理解的创作玩具；对开发者，则是一份把规则、画面和交互连接起来的可读源码案例。

## 常见问题

### Little City免费吗，源码是什么许可？

官网和README提供免费浏览器游玩入口，仓库根许可证为MIT。自行部署的基础设施与外部服务费用仍需单独考虑。

### 已经证明所有手机都能流畅玩吗？

没有。本次做了Chromium触屏模拟和选定浏览器测试，没有实际iOS/Android设备或统一帧率测试。

### 清理浏览器后，小城会自动从云端恢复吗？

不能这样假设。当前城镇和城镇库主要保存在本浏览器；重要作品应导出并验证备份，而不是把本地存档当作账号云同步。

---

> © 2026 作者：Mycelium Protocol。本文原创分析采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 许可，允许署名分享与改编。转载须保留作者与原文链接，不得移除署名后冒充原创。Little City源码与原始配图保留MIT等原项目许可，其他第三方材料保留各自权利。

<!--EN-->

> **TL;DR**: Little City turns a few placed blocks into a hand-drawn town with inhabitants, boats and daily activity. Its free browser entry and MIT source are verified; our desktop and touch-emulation checks do not establish performance on every physical phone.

## What is Little City?

Play at https://littlecity.io

Source: https://github.com/yaoderek/littlecity.io

Derek Yao's sandbox favors building and observing a small town. Place structures, watch boats and inhabitants, or use “Grow a town” for a starting settlement. The author describes more than eighty special buildings and events; we did not individually unlock all of them.

This review pins commit `f4afa4f7bd1c30c2cef674324d23e448356ffb56`, checked on December 8, 2026. The MIT license credits Derek Yao and contributors; the README also credits Nano-AI. Our cover adopts the project's README town image, with its original provenance and license retained.

## How do simple blocks produce varied buildings?

The source separates saved world data, rule/shape resolution, procedural geometry and rendering, with local simulation continuing inside the resulting town. Location, height, neighbors and terrain can affect what appears.

This provides rich feedback from a small input vocabulary. Town detail is assembled in code rather than requiring a separate image-generation request for each building. The claim concerns town artwork, not the absence of screenshots, fonts or other resources in the repository.

![Little M places simple blocks whose relationships fold into roofs, entrances and town structures](../../assets/images/littlecity-browser-city-builder-threejs-mobile-review-fig-01.png)

The design invites experimentation before planning a complete settlement. More specific discoveries then give players a reason to learn its combinations. Its inhabitants are part of a creative sandbox, not evidence of a real-world urban economic or traffic forecasting system.

## Generation, undo and flight support experimentation

Automatic growth makes a complete town available for inspection quickly. Selected browser tests exercise orbiting during growth, skipping to completion and undoing an entire generated town as one action. A clear way back makes experimenting easier.

Flight brings the camera closer to the structures. Tests cover desktop movement and return, as well as touch movement/look controls. Mischief tests inspect selected destruction-effect transitions and cleanup, not every event combination or long recovery simulation.

![Little M unfolds a complete town and uses one undo to return to the starting point](../../assets/images/littlecity-browser-city-builder-threejs-mobile-review-fig-02.png)

One local seed-3 observation produced 437 blocks and 398 floor units. Those are sample state counts, not a capacity limit, performance result or seed comparison.

## What did we verify about phones?

The official site names computers, iPhone, iPad and Android. The source has touch-specific layouts and controls. Selected tests include 320×568, 360×640, 390×844, 402×569 and 844×390 first-visit viewports.

We also inspected desktop 1280×800 and touch-emulated 390×844 screenshots. Chromium 159.0.8154.6 used WebGL 2 through ANGLE Metal on Apple M4, with no uncaught page errors in that observation.

This supports the existence of implemented touch paths. It does not validate physical iPhone Safari, Android hardware, heat or battery behavior. Testing used the pinned local source; we do not assume every detail matches the currently deployed gh-pages build. No general frame-rate promise is made. A twenty-second flight pacing observation was skipped by the original test configuration and is not reported as passing.

## Where are towns stored?

The current town is saved locally, with an autosave scheduled 500 milliseconds after the last edit by default. My towns prefers IndexedDB, falls back to localStorage and finally memory.

That is not account-based cloud synchronization. Clearing site data, storage restrictions, private browsing or changing devices can affect persistence. Important work should be exported and the backup checked by reopening it.

Selected tests cover retaining two islands, reloading, renaming/deleting and preserving a saved town the current version cannot read. We did not validate complete cross-browser or cross-device migration.

![Little M separates a local town drawer from an exportable backup box](../../assets/images/littlecity-browser-city-builder-threejs-mobile-review-fig-03.png)

Share links, file transfer and the optional Global Village community are distinct paths. We did not publish, comment or like anything on the user's behalf.

## What passed locally?

The environment used Node.js 26.10.0 with locked TypeScript 6.0.3, three.js 0.187.0, Vite 8.3.8 and Playwright 1.65.1. Upstream source remained unchanged in a temporary clone.

| Check | Observed result |
|---|---|
| Type checking and lint | Passed |
| Original unit tests | 210 files; 2,772 passed, six skipped |
| Selected browser tests | Five files; 32 passed, one skipped; no retries |
| Production build | Passed, with a chunk-size warning retained |
| Local visual observation | Desktop/touch-emulated display and town generation completed |

The browser files were `phone-start`, `grow-town`, `my-towns`, `fly` and `mischief`. We did not run all E2E, the `LC_FULL=1` tier, physical-device tests, public community posting, long-term migration or large-town stress tests. A large unit-test count does not establish smooth behavior on every device.

Installation auditing separately reported three advisories: one low, one high and one critical. The critical cross-spawn entry concerns development dependencies and Windows paths; the high DOMPurify entry belongs to the runtime dependency chain. No exploit verification or dependency changes were performed. Passing functional checks is not a dependency-security verdict.

Local tests/build disabled the PostHog key and community URL. Production can enable analytics and optional network features, so local town construction should not be described as a completely network-free site.

## How can developers run or adapt it?

The README requires Node.js 22.12 or later:

```bash
git clone https://github.com/yaoderek/littlecity.io.git
cd littlecity.io
npm install
npm run dev
```

Our review used `npm ci --ignore-scripts`, then separate type, lint, unit and selected browser checks before building. The broader `npm run check` includes more browser coverage and was not the command completed here.

Study world/edit-history consistency, building rules and save retention around growth, island changes and undo before adding new content. MIT permits use and modification under its terms, with copyright/license notices retained on distribution. The README's requests around analytics and linking back should be distinguished from the MIT text itself; external components have their own configuration and terms.

For a first visit, build a small town, try growth and undo, then export a save. For developers, the source offers a concrete example of rules, visual feedback and interaction working together.

## FAQ

### Is Little City free and MIT-licensed?

The official browser entry is presented as free and the root source license is MIT. Hosting and optional external services have separate resource costs.

### Did these checks prove all phones run it smoothly?

No. We checked Chromium touch emulation and selected browser behavior, not physical iOS/Android devices or universal frame rates.

### Will a cleared browser automatically restore towns from the cloud?

Do not assume so. Current towns and the library are primarily browser-local; export and verify important backups instead of treating local persistence as account sync.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted. Little City source and original imagery retain their project licenses; other third-party materials retain their own rights.
