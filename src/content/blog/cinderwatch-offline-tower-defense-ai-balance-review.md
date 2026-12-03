---
title: "Cinderwatch：离线塔防能自玩，AI调参如何验？"
titleEn: "Cinderwatch: Offline Tower Defense and AI Balance Claims"
description: "Cinderwatch 是 Kevin Ngo 开源的单文件三维塔防，支持离线游玩、规则指挥官自动建塔和玩家随时接管。我们核对 MIT 源码、五种地域及固定种子重放，检查本地构建、离线启动和键盘交互，区分 AI 辅助创作与游戏运行逻辑，说明为什么参数改动是否更平衡，需要同条件的多种子对照和真人试玩。"
descriptionEn: "Cinderwatch runs offline with a rules-based commander. We check its build and controls, and explain why AI tuning needs seeded comparisons and human playtests."
wechatTitle: "Cinderwatch：自动塔防与AI调参"
wechatDigest: "离线塔防能自动游玩和随时接管，但平衡性需要对照实验。"
pubDate: "2026-12-03"
updatedDate: "2026-12-03"
category: "Tech-News"
tags: ["ai编程", "开源游戏", "Cinderwatch", "three.js", "程序化生成"]
heroImage: "../../assets/images/cinderwatch-offline-tower-defense-ai-balance-review-banner.jpg"
lastPublishedAt: "2026-12-03T03:41:21Z"
---

> **一句话结论**：Cinderwatch 是能离线打开、由规则指挥官自动游玩的 3D 塔防，适合观察程序化美术和接管式交互；它也提供种子重放入口，但“AI 改得更平衡”仍需要修改前后的同条件对照。

## Cinderwatch 是什么，打开后怎么玩？

Cinderwatch 把一座燃着火光的城堡、沿路进攻的怪物和自动防守的指挥官放进浏览器。页面打开就会自行推进，玩家可以先旁观，再随时接过指挥权。这种入口把“先读规则”变成了“先看一局”。

Kevin Ngo 的仓库 kevintngo/cinderwatch 采用 MIT 协议，构建产物是一个内联 three.js r170 的 HTML 文件。本次核对固定在提交 6640b81286df8b1fd2e5a745b48211c4a9323f83，不把滚动变化的仓库首页当作永久版本说明。

在线试玩：https://kevintngo.github.io/cinderwatch/
开源代码：https://github.com/kevintngo/cinderwatch

README 列出四类防御塔、每类三个等级，以及二十类普通怪物。五个地域轮换出现，包括山口、雪地、沼泽、熔岩地带和沙漠；每第五波安排首领，战后场景会崩解并重新搭建。它的吸引力既来自防守，也来自战场本身的变化。

| 项目 | 已核实内容 | 证据范围 |
|---|---|---|
| 防御塔 | 弓箭、炮击、风暴、守卫四类，各三个等级 | README 与源码 |
| 场景 | 五个地域；固定 seed 可重放 | README 与初始化逻辑 |
| 本地构建 | Python 拼接源码和随库 three.js | tools/build.py；本次实际执行 |
| 运行依赖 | 浏览器 WebGL2；可直接 file:// 打开 | README；本次离线启动检查 |
| AI 指挥官 | 本地启发式规则选塔、选位置及升级 | src/62-game.js |

## 游戏里的 AI，是在线大模型吗？

这里的 AI 指挥官是游戏逻辑。aiThink 会查看现有塔型、空位、金币和漏怪类别，对新建及升级选项评分；玩家接管后，自动决策让位给玩家。本次源码核对未发现这一指挥循环调用云端模型。

这与“制作游戏时使用 AI 编程工具”是两个环节。前者决定游玩时是否依赖 API，后者涉及作者的创作过程。把两者合并，会让读者误以为每场战斗都在实时调用 Claude。

素材提及 Claude Fable 5.2，以及作者的另一部作品《What the Water Keeps》。本次固定版本 README 没有给出这些创作归因，也没有对应的模型调用记录。我们保留这条素材线索，但不把它写成已核实的模型性能或制作履历。

![小M在同一座塔防棋盘旁交接指挥旗，表现自动游玩与手动接管](../../assets/images/cinderwatch-offline-tower-defense-ai-balance-review-fig-01.png)

## 我们实际检查了什么？

本次先运行仓库原有 tools/build.py，再通过本地 Chrome 打开生成的 index.html。原有 CDP 工具在固定 seed=4、预推进三十秒的条件下读到第二波、四座塔和二十点生命；键盘 C 能在玩家与指挥官之间切换，P 能暂停和恢复，Tab 能切到两倍速。

另一个独立检查把浏览器上下文设为离线，从 file:// 加载页面，以固定 1/60 秒步长推进三十秒。检查要求自动建塔、波次推进、控制权往返、暂停恢复和速度切换均成立，同时记录页面异常与 HTTP 请求。十项检查通过，没有记录到 HTTP 请求或页面异常，结果保存在随文归档的 offline-result.json。

这里使用的是无头 Chrome 的软件图形路径；推进模拟时间也不等于真实运行帧率。我们没有据此宣称手机流畅度、独立显卡性能或长局稳定性。手机部分仅检查 Chrome 触屏模拟下的竖屏和横屏布局，未在真实手机及手柄上验证。

画面中的模型、纹理和声音由代码生成。源码以多个模块维护，构建时拼成单文件；“单 HTML 分发”并不要求把日常维护也压成一个不可拆的文件。

## 为什么改几个参数，不能直接证明更平衡？

源码已经有可观察的难度反馈。endWave 会按当时记录的漏怪数调整压力系数：未记录漏怪时提高，漏怪较多或生命较低时降低；系数限制在 0.6 到 2.2 之间。怪物预算、生命倍率和指挥官选择都会影响最终局面。这意味着改一张伤害表，也可能通过反馈环节改变后续波次。

因此，“AI 调过参数”描述的是修改手段；“变得更平衡、更好玩”是需要另行检验的结果。单次演示能证明某个局面成立，不能排除只适配一个随机种子，或只迎合自动指挥官的策略。

![小M在同种子两块塔防实验盘之间比较修改前后，记录漏怪与塔型分布](../../assets/images/cinderwatch-offline-tower-defense-ai-balance-review-fig-02.png)

如果要继续做调参实验，我会先固定提交、种子列表、初始地域、步长和控制方式，再比较修改前后的漏怪数、到达波次、金币利用及塔型分布。自动指挥官可以做回归测试玩家，但玩家是否更愿意玩、是否出现单一必胜套路，还需要真人试玩。

仓库已有 record.js：它以固定 1/60 秒步长推进，支持扫描局面、保存画面和录制。这个工具比一段漂亮视频更值得复用，因为它把“感觉变好”变成了可以定位到具体种子与时刻的观察。本文没有开展修改前后、多种子的平衡实验。

## 适合怎样借鉴这份源码？

最容易复用的是三个设计：无需输入就能进入的自动演示、玩家随时接管的控制交接、以及用于复查的种子与固定步长。程序化几何、合成音效和统一后处理则让小型场景保持一致风格，减少外部素材管理。

下载完整仓库后，可直接打开 index.html；修改 src 下的脚本后，运行 python3 tools/build.py 重新生成。开发工具需要 Node 22 或更新版本及 Chrome，录制视频还需要 ffmpeg；这些是开发与录制依赖，不是普通玩家必须安装的运行环境。

![小M把源码片段装入单个HTML旅行箱，保留许可证标签并离线打开](../../assets/images/cinderwatch-offline-tower-defense-ai-balance-review-fig-03.png)

MIT 允许修改与分发，但仍需保留许可及版权声明。构建内包含 three.js，也应保留其随库许可证。封面采用作者仓库 media/screenshot.jpg 的游戏画面，版权归原作者，按项目 MIT 许可使用；本文文字与原创插图的 CC BY 4.0 声明不替换第三方许可。

相关拆解：程序化树木的实时效果与导出边界也值得一起看：https://blog.mushroom.cv/blog/treejs-procedural-forest-webgpu-baked-export-guide/

## 常见问题

### Cinderwatch 离线也能玩吗？

可以。仓库构建产物内联所需代码，本次从 file:// 在离线浏览器上下文中完成了启动与控制检查。浏览器需要启用 WebGL2。

### 自动指挥官需要 Claude API 密钥吗？

不需要。固定版本中的自动指挥官由本地规则计算选择，不是在线大模型接口。制作时是否使用某个模型，需要单独的作者说明。

### 本文证明 AI 调参让游戏更平衡了吗？

没有。本文验证了基本运行与交互，并分析参数和难度反馈入口；没有修改前后的基线、多种子对照或真人满意度实验。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Cinderwatch is an offline-capable 3D tower defense with a local rules-based commander and immediate player takeover. Its seeded replay tools are useful for testing changes, but improved balance still needs a controlled before-and-after comparison.

## What is Cinderwatch?

Cinderwatch opens on a firelit keep under attack and starts defending without input. You can watch the battle and then take command. That makes the opening itself a demonstration of how the game works.

Kevin Ngo’s kevintngo/cinderwatch repository is MIT licensed. This review pins commit 6640b81286df8b1fd2e5a745b48211c4a9323f83. The distributable is one HTML file with three.js r170 embedded; development sources remain separated into modules.

Play: https://kevintngo.github.io/cinderwatch/
Source: https://github.com/kevintngo/cinderwatch

The README describes four tower types with three levels each, twenty regular monster types and five biomes. A boss arrives every fifth wave, followed by a collapsing battlefield and a newly assembled one. Procedural geometry, textures, synthesized sound and a shared post-processing treatment give these small scenes a consistent appearance.

| Item | Verified detail | Evidence |
|---|---|---|
| Towers | Archer, bombard, storm spire and guard; three levels | README and source |
| Environments | Five biomes and seed-based replay | README and initialization |
| Build | Python joins modules and the bundled three.js | Original build script, executed locally |
| Runtime | WebGL2 browser; file:// is supported | README and offline smoke check |
| Commander | Local heuristic construction and upgrade choices | src/62-game.js |

## Does the commander call a language model?

No cloud model call was found in the inspected commander loop. aiThink scores available building and upgrade choices using tower mix, pads, gold and the categories of monsters that escaped. It steps aside when the player takes control.

This runtime AI is separate from using an AI coding tool during development. The supplied note attributes the work to Claude Fable 5.2 and mentions What the Water Keeps. The pinned README does not establish those creative attributions or provide model execution records. They remain unverified leads in this review, rather than evidence of a particular model’s performance.

![Little M hands over command of the same tower-defense board between automatic and manual control](../../assets/images/cinderwatch-offline-tower-defense-ai-balance-review-fig-01.png)

## What did we actually test?

We ran the original tools/build.py and opened the resulting index.html in local Chrome. With seed=4 and a thirty-second pre-advance, the original CDP tool reported wave two, four towers and twenty lives. Keyboard checks confirmed commander/player switching with C, pause/resume with P and two-times speed with Tab.

A separate smoke check set the browser context offline, loaded file:// and advanced thirty seconds at fixed 1/60-second steps. It checked autonomous building, wave progression, takeover and return, pause/resume and speed switching, while recording HTTP requests and page errors. All ten checks passed with no HTTP requests or page errors; offline-result.json preserves the result.

These headless checks use a software graphics path. Advancing simulation time is not a frame-rate measurement. Chrome touch emulation also exercised portrait and landscape layouts; neither real phones nor gamepads were tested. We make no claims about hardware GPU speed, mobile smoothness or long-session stability.

## Why does changing parameters not establish better balance?

The game already feeds outcomes back into difficulty. endWave adjusts the pressure coefficient using the leaks recorded at that point: zero recorded leaks raise it, while substantial leaks or low lives reduce it, within a 0.6–2.2 range. Enemy budgets, health scaling and commander choices interact with that feedback. A damage change can therefore affect more than the next fight.

“Changed with AI” identifies a development method. “More balanced and enjoyable” is an outcome that needs its own evidence. One attractive run cannot show whether a change works beyond one seed or simply favors the automated commander’s strategy.

![Little M compares two matched-seed battle boards and records leaks and tower diversity](../../assets/images/cinderwatch-offline-tower-defense-ai-balance-review-fig-02.png)

A useful follow-up would freeze the revision, seed set, starting biome, timestep and controller, then compare leaks, reached waves, gold use and tower distribution before and after each change. The commander can serve as a regression player. Human testing is still needed to assess enjoyment and whether one strategy dominates.

The repository’s record.js advances at fixed 1/60-second steps and supports scanning, stills and video capture. That makes observations attributable to a seed and moment. We did not run a multi-seed balance study or a before-and-after tuning experiment.

## What is worth reusing?

The strongest reusable ideas are automatic onboarding, immediate control handoff, and reproducible inspection tools. Keeping development modular while shipping one HTML file also makes distribution simple without sacrificing source organization.

Open index.html from a complete checkout to play. After changing src modules, run python3 tools/build.py. Development tools require Node 22 or newer and Chrome; video recording additionally requires ffmpeg. Ordinary players do not need those tools.

![Little M packs source modules into one HTML case with license notices retained for offline use](../../assets/images/cinderwatch-offline-tower-defense-ai-balance-review-fig-03.png)

Keep the project’s MIT copyright and license notices when modifying or distributing it, including the bundled three.js notice. The cover uses media/screenshot.jpg from the original repository under its MIT license; credit remains with the author. Our CC BY 4.0 statement covers this review and original illustrations, not a replacement license for third-party material.

Related review: https://blog.mushroom.cv/blog/treejs-procedural-forest-webgpu-baked-export-guide/

## FAQ

### Can Cinderwatch run offline?

Yes. The built HTML includes the required code. We checked local file loading and controls in an offline browser context. WebGL2 must be available.

### Does the commander need a Claude API key?

No. The inspected version uses local decision rules. Which model assisted development is a separate attribution question.

### Did this review prove AI tuning improved balance?

No. We checked basic operation and interaction, then inspected tuning and feedback mechanisms. We did not compare a prior baseline across seeds or measure human enjoyment.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
