---
title: "Deskflow DDC v0.5.0：一屏双机切换与跨系统文件共享"
titleEn: "Deskflow DDC v0.5.0: Monitor Switching and File Sharing"
description: "Deskflow DDC v0.5.0 集中处理显示器切换、局域网键鼠共享与跨系统文件复制。本文核对对端代理 DDC、Signal Switch、短码配对和平台限制，说明 Intel Mac 实验性支持、Ubuntu Beta，以及兼容性文档尚缺具体实测型号的情况。"
descriptionEn: "Review Deskflow DDC v0.5.0 monitor switching, peer DDC proxy and file sharing, with platform limits, licensing and clearly stated hardware verification gaps."
wechatTitle: "Deskflow DDC：一屏双机与文件共享"
wechatDigest: "v0.5.0新增对端代理与短码配对，跨系统文件复制仍需核对接线和平台条件。"
pubDate: "2026-10-29"
updatedDate: "2026-12-25"
category: "Tech-News"
tags: ["Deskflow", "DDC/CI", "macOS", "Windows", "开源工具", "桌面效率"]
heroImage: "../../assets/images/deskflow-ddc-monitor-keyboard-sharing-banner.jpg"
lastPublishedAt: "2026-10-29T04:35:51Z"
---

> **一句话结论**：Deskflow DDC v0.5.0 把显示器输入切换、键鼠共享和跨系统文件传输集中到一个局域网工具里；能否替你省下显示器按键，仍取决于接线、显示器固件与切屏模式。

Deskflow DDC 解决的是 Mac 与 Windows 共用一块显示器、一套键鼠的桌面问题。它是 Fantasy1316 维护的独立开源项目，与 Deskflow 官方无隶属关系；原创应用代码采用 MIT，内置引擎和其他组件另有许可证。

本文沿用原文章链接，更新至 2026-12-22 发布的 v0.5.0，核对日期为 2026-12-25。固定提交：`e3ad56cf627e233c611405bba9f4f24dd15d24f0`。以下功能来自该版本的发布说明与文档，并非我们的双机实测。

源码：https://github.com/Fantasy1316/deskflow-ddc

版本说明：https://github.com/Fantasy1316/deskflow-ddc/releases/tag/v0.5.0

官方文档：https://fantasy1316.github.io/deskflow-ddc/

## 一次快捷键怎样同时切画面与键鼠？

两台电脑仍要分别用视频线接到显示器的不同输入接口。画面直接走各自的视频连接；内置 Deskflow 1.27.0 通过局域网共享键鼠，应用再协调显示器输入源。它不传输另一台电脑的桌面视频，也不负责转发 USB 摄像头等外设。

默认 Windows 快捷键是 `Ctrl + Alt + F10`，Mac 对应 `Ctrl + Option + F10`，功能键设置可能还需要 `Fn`。界面按钮和托盘菜单也能触发切换。提供端是连接实体键鼠的电脑，与它运行哪个系统无关。

![小M分别连接两条视频线与局域网键鼠通道，强调画面和输入需要协调切换](../../assets/images/deskflow-ddc-monitor-keyboard-sharing-fig-01.png)

v0.5.0 的控制中心改用 React 19、Tailwind v4 与 Radix UI，提供双机拓扑、快捷控制、诊断日志和中英文界面，支持浅色、深色及跟随系统主题。它改变了配置和观察状态的方式，但漂亮界面本身不能证明显示器切换一定成功。

## Mac 这端不能 DDC，也能使用吗？

新版提供三种可组合的路径，但每条都有条件：

| 方式 | 实际作用 | 要先确认什么 |
|---|---|---|
| DDC/CI | 经视频连接向显示器发送输入源指令 | 显示器、驱动、线材与扩展坞允许 DDC 通信 |
| Peer DDC Proxy | 委托支持 DDC 的另一台电脑统一切换 | 显示器也能从非活动输入口接收 DDC；不能只验证当前亮屏一侧 |
| Signal Switch | 暂时断开本机视频输出，让显示器自动选源 | 显示器开启自动选源，并满足各平台输出布局限制 |

Signal Switch 在 Mac 上要求保留内置屏或另一块活动屏幕，不支持镜像输出；Windows 仅支持单块活动外接显示输出，多屏、镜像或内置屏场景不支持；Ubuntu 暂不支持这种方式。它不是所有接线问题的通用解法。

两端可以分别选不同方式。例如 Mac 的扩展坞不透传 DDC，而 Windows 可以，就先评估对端代理；只有显示器和屏幕布局符合条件时，再考虑混合 Signal Switch。DDC 模式与 Signal 模式对显示器“自动选源”的要求不同，应按所选路径配置。

## v0.5.0 的文件复制有什么边界？

旧稿针对 v0.2.3 写过“没有文件传输”，这一点已经过时。当前文档支持在 Finder 或资源管理器复制文件、文件夹，切换到另一端后粘贴；前提是共享连接就绪且开启剪贴板共享。

单次复制超过 **100 MB** 时，项目提示改用手动文件发送面板。该面板文档标注支持超过 4 GiB 的文件、单批最多 100,000 项、最多 4 个并发任务。这些是项目的功能边界说明，不是本次测得的吞吐或稳定性结果。

它仍不支持拖着文件跨屏幕边缘后直接松手放下，也不支持符号链接、目录联接等特殊文件系统对象。不要把“复制粘贴文件”和完整的跨设备拖放体验混为一谈。

作者介绍文件传输使用独立加密流和后台网络优先级，以减少大文件传输对键鼠的影响。我们没有测量不同 Wi-Fi、文件大小下的鼠标延迟，不能把“照样丝滑”写成保证。实际部署还要为应用的临时文件传输端口放行局域网通信。

## 平台、配对与升级要核对什么？

| 平台 | v0.5.0 文档支持范围 | 状态与前提 |
|---|---|---|
| macOS | macOS 14+，Apple Silicon / Intel | Intel 仍是实验性支持，待实机验证；下载对应架构 |
| Windows | Windows 10/11 x64 | Microsoft Edge WebView2 Runtime |
| Ubuntu | Ubuntu 24.04，x86_64 / ARM64，X11 | Beta；不能推断 Wayland / XWayland 完整共享可用 |

这修正了旧版文章中“不支持 Intel Mac”的判断，但也不能把实验性支持写成与 Apple Silicon 同等成熟。

首次配对改用 6 位数字短码，3 分钟有效；已有配置与配对信息按升级说明保留。完整共享的两端应同时升级到 v0.5.0。使用 Windows 安全桌面后台服务的用户，还需同步更新该服务；此功能用于在正常认证界面传递输入，不替代系统登录认证。

![小M先检查两端视频连接和输入源，再进行设备配对](../../assets/images/deskflow-ddc-monitor-keyboard-sharing-fig-02.png)

我们建议先用实体按键确认两台电脑都能显示，再检测固件声明的输入源、实际测试双向切换，最后配对共享。不要根据“HDMI 1”字样猜所有显示器都采用同一个数值，也不要只测一个方向就收起备用输入设备。

## “社区兼容清单”能直接作为购买依据吗？

我们打开了固定提交的 `docs/COMPATIBILITY.md`。它包含品牌建议、线材提醒和输入源编码参考，但 **Verified Monitors 具体型号表仍显示等待社区提交**。因此，现有文档不能证明某个具体型号已经由社区完成双向验证。

兼容性文件：https://github.com/Fantasy1316/deskflow-ddc/blob/e3ad56cf627e233c611405bba9f4f24dd15d24f0/docs/COMPATIBILITY.md

例如文件说明 Apple Studio Display 与 Pro Display XDR 只有一个视频输入，无法实现这里的多输入切换。更一般地，是否能从非活动端口接收 DDC、深度休眠如何处理，都可能决定代理模式能否成立。选型应核对“型号 + 固件 + 接口 + 线材 + 双向行为”，而不是只看品牌。

![小M保留显示器实体按键，并区分隐藏应用窗口与停止共享](../../assets/images/deskflow-ddc-monitor-keyboard-sharing-fig-03.png)

## 本次核验了什么？

Mycelium Protocol 本次核对了 v0.5.0 发布记录、固定提交 README、许可证与兼容性文件，并逐项纠正旧稿的框架、平台和文件传输信息。我们没有安装新版原生应用、改变输入权限，或测量真实显示器切换、文件吞吐、锁屏输入与休眠恢复。

原稿在 2026-10-29 对 v0.2.3 执行的 17 项前端测试与网页构建，只是历史证据，不能作为 v0.5.0 回归通过的结论。新版发布说明提到修复 Mac 共享内存耗尽与 Windows 会话跟随问题，本次也没有独立复现验证。

项目称共享通过局域网点对点加密连接完成，无云端中转；这不等于所有软件更新、下载或网络活动均离线。本文未进行独立安全审计。原创应用 MIT 与内置 Deskflow 的 GPL-2.0-only WITH OpenSSL Exception 等许可应分别阅读，不能把完整安装包的所有组件一概标成 MIT。

第三方声明：https://github.com/Fantasy1316/deskflow-ddc/blob/e3ad56cf627e233c611405bba9f4f24dd15d24f0/THIRD_PARTY_NOTICES.md

对一屏双机用户，新版最值得评估的是对端代理能否覆盖原来不通的 DDC 链路，以及文件剪贴板能否减少来回传文件的步骤。先在自己的完整接线环境中验证这两件事，再决定是否把它作为日常桌面的主要切换入口。

## 常见问题

### 它可以替代视频线或硬件 KVM 吗？

两台电脑仍需各自连接显示器视频输入。它协调画面与键鼠，不能因此推断支持 USB 外设透传或远程视频串流。

### Intel Mac 和 Ubuntu 都已稳定支持吗？

文档列出 Intel Mac 实验性支持和 Ubuntu 24.04 X11 Beta。两者都不应表述为已完成所有硬件、休眠和输入场景验证。

### 单端 DDC 不通就一定能靠对端代理吗？

不一定。对端必须能控制显示器，且显示器要允许从非活动输入口接收 DDC。还需在自己的接线与固件环境验证双向切换。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Deskflow DDC v0.5.0 coordinates monitor input switching, shared keyboard/mouse input and cross-system file transfer over a LAN. Whether it replaces your monitor buttons depends on the complete display connection and switching mode.

Deskflow DDC addresses a two-computer, one-monitor desk. It is an independent Fantasy1316 project, unaffiliated with the Deskflow maintainers. Original application code is MIT; bundled components retain their own licenses.

This update retains the original article URL. It covers v0.5.0, released on December 22, 2026, at commit `e3ad56cf627e233c611405bba9f4f24dd15d24f0`, checked December 25. Capabilities below are documented features, not fresh dual-computer measurements.

Repository: https://github.com/Fantasy1316/deskflow-ddc

Release: https://github.com/Fantasy1316/deskflow-ddc/releases/tag/v0.5.0

Documentation: https://fantasy1316.github.io/deskflow-ddc/

## What does one shortcut actually switch?

Each computer still connects directly to a different monitor video input. Video stays on those physical connections; bundled Deskflow 1.27.0 shares keyboard/mouse input over the LAN, while the application coordinates monitor selection. It neither streams desktop video nor forwards arbitrary USB peripherals.

The defaults are `Ctrl + Alt + F10` on Windows and `Ctrl + Option + F10` on Mac, possibly with `Fn` depending on function-key settings. The provider is whichever computer has the physical keyboard and mouse, regardless of OS.

![XiaoM separates physical video connections from LAN input sharing](../../assets/images/deskflow-ddc-monitor-keyboard-sharing-fig-01.png)

The redesigned Control Center uses React 19, Tailwind v4 and Radix UI, with device topology, quick actions, diagnostics, Chinese/English localization and light/dark/system themes. UI readiness should not be mistaken for independent confirmation that a physical display switched.

## Can a computer without working DDC still participate?

Three paths are documented. Native DDC/CI sends monitor input commands through the video connection. Peer DDC Proxy delegates both directions to a DDC-capable peer, but the monitor must accept DDC from an inactive input. Signal Switch temporarily disconnects local video output so the monitor selects another signal automatically.

Signal Switch has platform-specific limits. Mac requires an internal or another active screen and excludes mirrored outputs. Windows supports only one active external output, excluding multiple screens, mirroring and internal-screen layouts. Ubuntu does not support Signal Switch. Monitor auto-selection settings must match the chosen method.

The peers can choose different methods. A dock that blocks Mac DDC may make peer proxy worth evaluating, but neither proxy nor mixed signal switching guarantees compatibility with every monitor firmware.

## What changed for file sharing?

The old v0.2.3 article said file transfer was absent. That statement no longer applies. Current documentation describes copying files/folders in Finder or Explorer and pasting on the other computer when sharing and clipboard synchronization are enabled.

Copies above 100 MB prompt use of the manual transfer panel. Its documented limits include files larger than 4 GiB, up to 100,000 items per batch and four concurrent tasks. These are documented capabilities, not our throughput or reliability measurements. Cross-screen drag-and-drop and special filesystem objects such as symlinks or directory junctions are not supported.

The author describes a separate encrypted streaming channel and background network priority to reduce input contention. We did not measure mouse latency during transfers or validate performance across Wi-Fi conditions. Application firewall rules must also accommodate dynamically assigned file-transfer TCP ports.

## Which platforms and upgrade conditions apply?

| Platform | Documented target | Qualification |
|---|---|---|
| macOS | 14+, Apple Silicon and Intel | Intel remains experimental and awaits hardware validation |
| Windows | 10/11 x64 | Requires Microsoft Edge WebView2 Runtime |
| Ubuntu | 24.04, x86_64 / ARM64, X11 | Beta; no inference of full Wayland/XWayland support |

Intel support supersedes the old article's unsupported status without establishing full parity. Initial pairing now uses a six-digit code valid for three minutes. Upgrade guidance says existing configuration and pairing credentials are retained. Upgrade both peers to v0.5.0 and update the Windows secure-desktop background service when used. That service forwards input to normal authentication screens; it does not replace OS authentication.

![XiaoM checks video connections and actual input values before pairing](../../assets/images/deskflow-ddc-monitor-keyboard-sharing-fig-02.png)

First confirm both pictures with physical monitor controls, then detect input values and test both switching directions. Do not assume connector labels imply universal numeric codes, or remove your recovery input path after testing only one direction.

## Does the compatibility page contain verified model reports?

At this pinned revision, `docs/COMPATIBILITY.md` includes brand guidance and reference codes, but its Verified Monitors table still says it is waiting for community reports. It cannot substantiate a claim that a particular monitor model has already passed community verification.

Compatibility: https://github.com/Fantasy1316/deskflow-ddc/blob/e3ad56cf627e233c611405bba9f4f24dd15d24f0/docs/COMPATIBILITY.md

The document notes that Apple Studio Display and Pro Display XDR have a single video input, so they cannot perform this multi-input switching. For other displays, evaluate model, firmware, interface, cable and both switching directions together, especially inactive-port DDC behavior.

![XiaoM retains physical monitor controls and distinguishes hiding the window from stopping sharing](../../assets/images/deskflow-ddc-monitor-keyboard-sharing-fig-03.png)

## What did this review independently verify?

Mycelium Protocol checked the v0.5.0 release, pinned README, license and compatibility document. We did not install the native application, change input permissions, or measure monitor switching, file throughput, lock-screen input or sleep recovery.

The 17 frontend tests and web build reported in the October 29 review applied to v0.2.3 only. They are historical evidence, not a successful v0.5.0 regression run. Release claims about shared-memory and Windows session fixes were not independently reproduced here.

The project describes encrypted peer-to-peer LAN sharing without a cloud relay. This does not imply that downloads, updates or every network activity are offline. No independent security audit was performed. Original MIT application code does not replace the bundled Deskflow GPL-2.0-only WITH OpenSSL Exception and dependency notices.

Notices: https://github.com/Fantasy1316/deskflow-ddc/blob/e3ad56cf627e233c611405bba9f4f24dd15d24f0/THIRD_PARTY_NOTICES.md

The useful adoption questions are whether peer proxy covers your previously broken DDC path and whether file clipboard sharing removes repetitive transfers. Validate those in the actual desk setup before relying on the application as the primary switching path.

## FAQ

### Does it replace video cables or every hardware KVM feature?

No. Each computer still needs a physical monitor video connection. Arbitrary USB forwarding and remote video streaming are not implied.

### Are Intel Mac and Ubuntu fully validated?

No. The documentation labels Intel Mac experimental and Ubuntu 24.04 X11 Beta. Complete hardware, sleep and input validation should not be assumed.

### Does peer proxy always fix a blocked DDC connection?

No. The peer must control the display, and the display must accept commands from an inactive input. Test both directions with the actual firmware and cables.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
