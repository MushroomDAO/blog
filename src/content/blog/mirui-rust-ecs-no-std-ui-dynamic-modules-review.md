---
title: "Mirui：Rust小屏UI、ECS与动态模块的边界"
titleEn: "Mirui: Rust ECS UI, no_std and Hot-Swappable Modules"
description: "Mirui以Rust和ECS组织保留式组件树，把定点布局、局部重绘与多种渲染后端连接起来，并支持mircc/mirvm动态模块。本文核对官网和0.61.0源码，记录RISC-V核心库交叉检查、测试失败及浏览器验证，区分no_std、alloc与稳态零分配，分析嵌入式界面的复用和上线边界。"
descriptionEn: "Review Mirui's Rust ECS UI, fixed-point layout and dynamic modules, with RISC-V checks, browser observations and clear no_std, allocation and testing limits."
wechatTitle: "Mirui：一棵UI树能跨多少块屏幕"
wechatDigest: "从定点布局、局部重绘到动态模块，核对Rust小屏UI框架的跨端边界，并记录检查结果与失败。"
pubDate: "2026-12-11"
updatedDate: "2026-12-11"
category: "Tech-News"
tags: ["Rust", "嵌入式", "UI框架", "WebAssembly", "ECS"]
heroImage: "../../assets/images/mirui-rust-ecs-no-std-ui-dynamic-modules-review-banner.jpg"
lastPublishedAt: "2026-12-11T01:23:18Z"
---

> **一句话结论**：Mirui把组件树、定点布局和多后端渲染连接起来，适合研究小屏到浏览器的UI复用；真正值得评估的是内存、输入、驱动与模块更新契约，而不是把`no_std`或“一套代码”理解成自动适配所有设备。

## Mirui是什么，为什么从小屏开始看？

Mirui是Rust编写的轻量UI框架。它用ECS组织保留式组件树，提供声明式`ui!`、状态模型与系统调度，把同一套UI描述接到不同平台后端。

官网：https://mirui.rs

仓库：https://github.com/W-Mai/mirui

本文于2026年12月11日核对，固定提交`7c8a92f46dabf39db7ef1d0f1b734584ad7d9cbd`，根包版本为0.61.0，根许可证为MIT，版权属于Benign X。官网与README正文已通过Jina Reader归档，源码另行下载核对。

官网Iris演示展示了128×160小屏、圆形表盘、手机和桌面浏览器的不同组合。封面采用作者提供的Iris示意图，它不是我们拍摄的板卡照片。这样的演示有助于理解跨端方向，但不能替代每种设备的驱动、内存和输入测试。

对嵌入式界面来说，一段业务状态通常需要出现在几个差异很大的地方：开发时的桌面窗口、浏览器里的预览，以及最终设备的小屏。能复用组件和状态逻辑，比把一个大屏界面等比缩小更有意义。

## 一棵组件树，哪些部分可以复用？

保留式意味着界面节点和状态会持续存在，系统围绕它们处理布局、输入、绘制和更新；不是每次把最终画面当成一个无结构的像素集合。

Mirui使用Q24.8定点几何，布局和命中测试共享整数坐标体系。Q24.8以8位表示小数部分，分辨率为1/256个逻辑单位；这不是“字体只有8位精度”，也不代表所有绘制和平台操作都不涉及浮点或GPU。

脏区域机制尝试只重绘发生变化的部分。它能减少某些界面变化时的工作量，但实际收益仍取决于变化面积、显示总线、帧缓冲、透明效果和后端实现，本文不据此给出帧率或功耗承诺。

| 层次 | 可以优先复用 | 仍需平台处理 |
| --- | --- | --- |
| 状态与组件描述 | 模型、绑定、组件组合 | 生命周期、业务与设备能力 |
| 布局与输入语义 | 定点布局、命中测试、事件 | 分辨率、缩放、触摸／键盘来源 |
| 绘制意图 | 通用绘制命令、资源引用 | 软件光栅、GPU、Canvas与驱动 |
| 产品交付 | 功能结构与部分测试 | 字体、存储、总线、启动和错误恢复 |

Iris的适配也不是只拉伸同一张图。官网公开的布局分支会根据尺寸选择Micro、Dial、Portrait或Landscape组合。我的判断是，值得复用的是“同一份状态如何组成不同界面”，而不是承诺每个像素在所有平台上完全相同。

![小M用同一套组件拼成小屏、表盘和桌面布局，状态共享而摆放方式不同](../../assets/images/mirui-rust-ecs-no-std-ui-dynamic-modules-review-fig-01.png)

## no_std，为什么仍要关心堆内存？

Mirui核心的定位是`no_std + alloc`。`no_std`表示不依赖Rust标准库，不表示不需要堆；`alloc`中的集合、字符串和资源仍需要分配器以及足够内存。

另一个容易漏看的细节是默认特性：当前根包默认启用`quad-aa`与`log-stderr`，而后者会引入`std`。要面向裸机核心，应显式使用`default-features = false`，不能只看到README中的`no_std`标签就沿用默认配置。

```toml
[dependencies]
mirui = { version = "=0.61.0", default-features = false }
```

这只确定依赖和特性选择。真正的板卡还需要分配器、显示输出、输入来源、时钟和适配的绘制后端。跨平台接口不会自动替应用决定这些资源预算。

对资源紧张的产品，我会先用最坏情况下的节点数、文字长度、字体与纹理体积建立预算，再观察一次交互和一次界面切换的峰值。把“初始化分配”“稳态更新分配”和“装载新模块分配”分开计量，比只问是否零分配更容易做出工程决策。

## .mirx动态界面，不是完整Rust运行时

除了把UI静态编进程序，Mirui还提供动态模块路线：`mircc`把支持的Rust语法子集编译成模块，`mirx`容器打包字节码和资源，`mirvm`在宿主中执行。宿主需要提供相应原生API与资源插件。

动态模块文档：https://github.com/W-Mai/mirui/blob/7c8a92f46dabf39db7ef1d0f1b734584ad7d9cbd/docs/dynamic-modules.md

这不能被理解成在小屏上随意执行任何Rust crate。模块依赖的schema和原生API带有指纹，宿主缺少API或接口不兼容时应拒绝装载。指令预算、栈深度、字符串和堆上限等约束，也是框架设计的一部分。

文档描述的热替换流程是先解析、校验，再切换；失败时保留旧模块和界面。状态迁移依赖字段名及兼容类型，并非所有改版都能无条件保留状态。这套机制的价值是降低“更新到一半”的风险，不能省掉应用自己的版本管理和回退验收。

“稳态零分配”是文档对VM特定更新路径的描述，不等于整个应用从启动、资源装载到热替换都不分配。CRC32检查也不能替代发布包的签名和来源认证；设备端允许宿主API做什么，仍应由产品明确限制。

![小M先检查新模块能否放入接口槽，再保留旧模块作为失败时的回退路径](../../assets/images/mirui-rust-ecs-no-std-ui-dynamic-modules-review-fig-02.png)

## 本次实际检查到了哪一层？

在Apple M4／macOS上按仓库固定的Rust 1.97.0工具链检查。`cargo check -p mirui --no-default-features --target riscv32imc-unknown-none-elf`通过，说明这份核心库在该配置下可以交叉编译；它没有链接完整固件，也没有连接开发板。

默认特性的`cargo test -p mirui --lib`得到2910项通过、0项失败、2项忽略。这是宿主库测试，不能扩写成所有渲染后端和目标硬件都已通过。

失败也保留：首次使用`--locked`时，仓库未跟踪Cargo.lock，命令拒绝生成锁文件；之后解析依赖并归档锁文件。关闭默认特性后运行库单测则在编译测试代码时失败，错误包括测试路径引用不可用的`std`。我们没有修改上游源码去绕过这些错误，也没有把单测编译失败误判成已通过的裸机库检查失败。

官网浏览器检查使用无头Chromium：在1280×900页面切换MCU、Watch、Phone、Browser四个预设，检查选中状态与非空Canvas；再以390×844尺寸观察页面，文档宽度为390，没有横向溢出，未捕获页面脚本异常。最初自动化把预设当作button角色定位而超时，检查DOM后改为其实际的radio角色；这个脚本问题不是官网功能失败。该检查没有精确核对每个预设最终像素、完整热替换流程或全部演示。


测试与本地证据：https://github.com/MushroomDAO/blog/tree/main/source/20261211-mirui

本文没有在ESP32、STM32、NuttX设备或真实手机上跑界面，也没有测硬件帧率、显存、功耗、显示总线吞吐或OTA升级可靠性。浏览器演示、交叉编译和实体设备验收是三个不同层次。

## 怎样开始，才能避免跨端配置混在一起？

第一步先选一个后端，跑通一个小界面。桌面SDL路线需要本机SDL依赖；浏览器路线需要WebAssembly工具链；MCU路线则需要板卡显示与输入适配。不要一开始就把所有feature同时打开。

快速开始：https://github.com/W-Mai/mirui/blob/7c8a92f46dabf39db7ef1d0f1b734584ad7d9cbd/docs/quickstart.md

```bash
git clone https://github.com/W-Mai/mirui.git
cd mirui
git checkout 7c8a92f46dabf39db7ef1d0f1b734584ad7d9cbd
# 只检查库能否为无标准库目标构建，不是烧录或实机运行
cargo check -p mirui --no-default-features \
  --target riscv32imc-unknown-none-elf
```

第二步把业务模型和组件组合留在共享crate，把后端和设备能力放到各平台入口。先用无窗口帧缓冲测试状态、命中和输出，再上实际显示设备检查触控坐标、字体、刷新和资源释放。

第三步才引入动态模块。为应用列出允许的宿主API、状态迁移条件、资源上限和失败后的行为，尝试不兼容模块与预算耗尽等反例。这样的评估比只看到热更新成功一次更接近上线所需的证据。

![小M把核心界面放在共享盒中，分别接向不同后端，并逐个检查输入与资源预算](../../assets/images/mirui-rust-ecs-no-std-ui-dynamic-modules-review-fig-03.png)

## 常见问题

### Mirui能在没有标准库的设备上使用吗？

核心提供`no_std + alloc`路线，需关闭默认特性并提供合适的平台适配与分配器；不等于任意MCU开箱即用。

### 动态模块可以运行任意Rust代码吗？

不能。`mircc`支持特定语法和API契约，模块需要匹配宿主schema、原生API与资源限制。

### 同一份UI是否意味着所有平台都已验证？

不是。共享组件和布局可以减少重复工作，平台后端、驱动、触摸、字体和设备资源仍需分别验收。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Mirui connects a retained ECS component tree, fixed-point layout and multiple rendering backends. Evaluate its memory, input, driver and module-update contracts; neither `no_std` nor shared UI code proves that every target is ready to ship.

## What Mirui shares across screens

Mirui is a Rust UI framework with a declarative `ui!` syntax, models, bindings and ordered systems. We reviewed version 0.61.0 at revision `7c8a92f46dabf39db7ef1d0f1b734584ad7d9cbd` on December 11, 2026. The root license is MIT, copyright Benign X.

Website: https://mirui.rs

Repository: https://github.com/W-Mai/mirui

The cover adopts the project's Iris illustration, not a photograph of hardware we tested. It shows how the same state and component vocabulary can serve a small panel, dial, phone and desktop browser. Layout adaptation can choose different compositions rather than merely scale a picture.

Retained nodes give systems a structured tree for layout, input and painting. Mirui uses Q24.8 geometry for layout and hit testing: eight fractional bits represent 1/256 of a logical unit. This does not mean all rendering or platform work is integer-only.

Dirty-region redraw can reduce work when only part of a screen changes, but its benefit depends on changed area, framebuffers, effects, display transport and backend implementation. We report no hardware frame-rate or power claim.

![Little M composes the same parts into a small panel, dial and desktop layout](../../assets/images/mirui-rust-ecs-no-std-ui-dynamic-modules-review-fig-01.png)

## no_std still needs an allocation plan

The core targets `no_std + alloc`. Omitting the standard library does not eliminate heap allocation for collections, strings or resources. The current default features include `quad-aa` and `log-stderr`; the latter enables `std`. Bare-metal consumers must deliberately select `default-features = false` and provide the platform pieces they need.

Pinning the dependency and disabling defaults does not supply an allocator, display driver, input source or clock. Keep business state and compositions in shared code, while target entry points own backend and device capabilities.

For constrained devices, budget worst-case node count, text length, fonts and textures. Measure initialization, steady-state updates and module-loading allocations separately instead of reducing every memory question to a zero-allocation label.

## Dynamic modules have a host contract

`mircc` compiles a supported Rust subset; `.mirx` containers bundle bytecode and assets; `mirvm` executes them through declared host APIs. This is not an arbitrary Rust-crate interpreter.

Module and native API fingerprints must match the host. Execution limits include fuel, call depth and memory-related budgets. The documented hot-swap path validates before switching and preserves the old module on failure; model migration depends on field names and compatible types. It cannot preserve every state across every incompatible redesign.

Documentation: https://github.com/W-Mai/mirui/blob/7c8a92f46dabf39db7ef1d0f1b734584ad7d9cbd/docs/dynamic-modules.md

The VM's stated zero-steady-state-allocation behavior is narrower than saying that the entire application never allocates. CRC32 integrity checks also do not authenticate an update publisher. Keep host capabilities, package provenance, migration rules and rollback tests explicit in a product design.

![Little M checks a replacement module against the host slot and keeps the old module available](../../assets/images/mirui-rust-ecs-no-std-ui-dynamic-modules-review-fig-02.png)

## Our checks and their limits

We used an Apple M4/macOS host and the repository's pinned Rust 1.97.0 toolchain. A core-library check for `riscv32imc-unknown-none-elf` with default features disabled passed. It did not link complete firmware or run on a board.

The default-feature library suite reported 2,910 passed, zero failed and two ignored. These are host library tests, not certification of every graphics backend and device. The no-default-feature library test build failed, including unavailable `std` references in test paths. An initial `--locked` attempt also refused to create the untracked Cargo.lock; we subsequently resolved dependencies and archived the lock. We changed no upstream source to suppress failures.

In headless Chromium at 1280×900, we switched the four live-site presets, checked their selected state and nonempty Canvas dimensions, then observed a 390×844 viewport with document width 390 and no captured page script errors. An initial automation timeout came from selecting the controls as buttons; their actual accessible role is radio. We corrected the selector, not the website. This did not verify every preset's final pixels, the complete hot-swap path or every demo.


Evidence: https://github.com/MushroomDAO/blog/tree/main/source/20261211-mirui

We did not run ESP32, STM32 or NuttX hardware, a physical phone, device frame-rate or power benchmarks, display-bus measurements or OTA reliability tests. Browser behavior, a cross-compilation check and hardware acceptance are separate evidence layers.

## A practical evaluation sequence

Start with one backend and a small screen. Desktop SDL requires local SDL dependencies; browsers require a WebAssembly toolchain; MCU targets need their own display and input integration. Enabling every feature is a poor substitute for choosing a target.

Quickstart: https://github.com/W-Mai/mirui/blob/7c8a92f46dabf39db7ef1d0f1b734584ad7d9cbd/docs/quickstart.md

The Chinese section shows the pinned-source command used to check the core library for `riscv32imc-unknown-none-elf`. It checks compilation, not linking a complete firmware image or running on a board.

Next, use headless framebuffers to test state, input and output before inspecting fonts, touch coordinates, refresh and resource release on hardware. Add dynamic modules only after defining host APIs, migration conditions, resource budgets and failure behavior. Incompatible packages and exhausted budgets are useful negative cases; we do not claim to have run those device-level cases here.

![Little M connects a shared UI core to separate backends and checks their input and resource budgets](../../assets/images/mirui-rust-ecs-no-std-ui-dynamic-modules-review-fig-03.png)

## FAQ

### Does no_std mean every MCU works out of the box?

No. The core uses `alloc`, default features must be selected deliberately, and allocator, display, input and other platform integration still matter.

### Can dynamic modules execute arbitrary Rust code?

No. The compiler supports a defined subset, and modules must meet the host's schema, native API and resource contracts.

### Does a shared component tree prove all platforms are tested?

No. Shared components reduce repeated work, while backend, driver, input, typography and resource behavior need target-specific checks.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
