---
title: "微软 NVX：给 Agent 一个微虚拟机，隔离边界在哪里？"
titleEn: "Microsoft NVX: MicroVM Isolation for Agent Workloads"
description: "NVX 是微软基于 OpenVMM 的微虚拟机沙箱，在 Linux 和 Windows 上运行精简 Linux 客体。本文核对宿主支持、快照与网络授权边界，并报告 Mac 上的纯函数测试，不把构建或单元测试当作虚拟机隔离实测。"
descriptionEn: "A source review of Microsoft's NVX microVM sandbox: Linux and Windows hosts, snapshot limits, explicit resource policies, and tests that do not boot a VM."
wechatTitle: "微软NVX：Agent微虚拟机的隔离边界"
wechatDigest: "核对NVX的宿主支持、快照与授权边界，区分纯函数测试和真实虚拟机验证。"
pubDate: "2026-12-14"
updatedDate: "2026-12-14"
category: "Tech-News"
tags: ["AI", "coding agent", "Rust", "微虚拟机", "OpenVMM"]
heroImage: "../../assets/images/nvx-openvmm-microvm-agent-sandbox-platform-review-banner.jpg"
lastPublishedAt: "2026-12-14T14:12:32Z"
---

> **一句话结论**：NVX 把 Agent 执行代码所需的 Linux 环境放进硬件虚拟化边界，支持 Linux 和 Windows 宿主；它提供运行与恢复机制，宿主授权、业务审批和 Agent 编排仍要由调用方负责。

## NVX 是什么，解决哪一层问题？

NVX 为不可信工作负载提供微虚拟机沙箱，适合被编程 Agent 的执行服务调用。微软研究院 Systems Research Group 与 Azure Research - Systems 共同开发它，基础是 OpenVMM，并借鉴 Nanvix 的研究成果。仓库采用 MIT 协议。

本次阅读锁定默认 `dev` 分支提交 `2b8fbf7bee4c724a2fdf2d6bdd82727b3571b546`，检查日期为 2026 年 12 月 14 日。Rust crate 标记为 `0.2.0-alpha.1`，库文档明确称其为 preview，API 可能随发布变化，集成时应固定精确版本。

源码与 README：https://github.com/microsoft/nvx

架构与职责：https://github.com/microsoft/nvx/blob/2b8fbf7bee4c724a2fdf2d6bdd82727b3571b546/doc/design/1-architecture-overview.md

Agent 通常要运行生成的代码、安装依赖、读取工程目录并收集结果。NVX 位于这些操作与宿主之间：由宿主启动 OpenVMM，客体运行 Linux 内核和工作负载。模型推理、任务规划与业务结果评价，都在这层机制之外。

## “跨平台”具体覆盖哪些机器？

| 宿主与后端 | 文档列出的运行路径 | 本次是否实际启动 |
|---|---|---|
| Linux / KVM | 需要可读写的 `/dev/kvm` | 否 |
| Linux / MSHV | 需要可读写的 `/dev/mshv` | 否 |
| Windows / WHP | 需要启用 Windows Hypervisor Platform | 否 |
| macOS / Apple Silicon | 本次源码文档未列出微虚拟机运行后端 | 否，仅运行可移植代码测试 |

客体是 x86 Linux；“跨平台”不表示任意 CPU、任意桌面系统都能原生启动。库中某些宿主辅助代码和假 OpenVMM 可以在其他 Unix 系统构建，这也不等于提供了 macOS 虚拟化后端。

发行包包含 Alpine、Ubuntu 和 Azure Linux 用户空间。它们使用 NVX 的专用内核，Ubuntu 路径不是原版 Ubuntu 内核加 systemd 的完整通用虚拟机。文档给出的 Ubuntu 和 Azure Linux 默认内存为 512 MiB；默认容量属于配置，不是我们的内存实测。

首次运行可以自动下载预构建包：优先选择当前提交的发行包，没有时寻找最近已发布的第一父提交。复现时要同时记录源码提交和实际包的身份；“拉了最新源码”并不保证下载到的运行组件恰好来自同一个提交。

## 小机器配置与快照怎样配合？

NVX 把客体看到的 CPU、内存、设备和生命周期约定放进统一的 machine profile。KVM、MSHV 和 WHP 提供执行后端，设备拓扑遵循固定集合；每个微虚拟机承载一个工作负载，根文件系统可以由只读镜像、私有可写层和可选宿主共享组成。

![小M将一个工作负载放入独立微虚拟机舱，宿主只通过选定接口连接](../../assets/images/nvx-openvmm-microvm-agent-sandbox-platform-review-fig-01.png)

不可变快照可以省去一部分重复初始化。恢复时在新进程里重建运行状态，再连接镜像、可写层和本次授权的资源。多个恢复实例对快照内存的写入通过写时复制保持私有；这不代表底层物理页永远不共享，也不替代租户授权。

这里有三个不能省略的限制：文档不支持跨虚拟化后端或 CPU 代际恢复；它不序列化现存网络连接、原生宿主句柄和实时共享目录内容；快照中的内存可能含有已加载的数据，调用方必须管理访问与留存。

库负责运行机制，调用方持有镜像、状态记录、锁、恢复协议与期限。快照恢复成功以后，Agent 仍要重新建立业务会话，核对文件版本和凭证有效期，不能假定自己回到了一个始终在线的外部世界。

## 有硬件隔离以后，还要配置什么？

**宿主允许接入的资源，仍然是工作负载能影响的范围。** NVX 信任宿主控制面；文档把机密计算、VMM 内部租户授权以及多容器编排列在非目标范围。它没有声称保护客体免受恶意宿主读取内存。

文件共享需要明确路径和访问模式。共享宿主工作目录会为结果回传带来便利，也将真实文件交给了工作负载。工程上可以先准备一个脱敏、权限有限的任务目录，执行结束后由外层检查结果，再决定是否写回业务仓库。

![小M在微虚拟机接口处分别检查目录、网络和凭证三张授权卡](../../assets/images/nvx-openvmm-microvm-agent-sandbox-platform-review-fig-02.png)

网络尤其容易被标题掩盖。当前 `sandbox` 文档写明：没有 `--net` 时不挂载网卡；启用网络后，省略的选项采用默认出站允许、入站拒绝，以及工作负载经网关访问宿主 loopback 的设置。因此“用了 microVM”不能直接推导出“默认所有外联都被禁止”。

为任务选择网络目标、共享目录、凭证和资源上限，是部署方的工作。Mycelium Protocol 的判断是：NVX 的价值在于给执行服务一个明确的机器边界；业务权限应由调用方按任务单独授予，并在任务完成后回收。

边界原文：https://github.com/microsoft/nvx/blob/2b8fbf7bee4c724a2fdf2d6bdd82727b3571b546/doc/design/1.4-trust-boundaries.md

运行文档：https://github.com/microsoft/nvx/blob/2b8fbf7bee4c724a2fdf2d6bdd82727b3571b546/doc/run.md

## 本次实际验证了什么？

在 Apple Silicon Mac 上，我们只执行无需虚拟化后端的检查，未初始化 OpenVMM 子模块、下载客体发行包或启动微虚拟机。

| 本地检查 | 结果 | 能说明什么 |
|---|---|---|
| Rust 网络地址与 CIDR 模块测试 | 13 通过，192 项被过滤 | 地址解析、网关、IPv4/IPv6 网段运算等纯函数行为 |
| Python CLI 文档与客体选择检查 | 3 通过 | Python 开发工具的参数参考、Azure Linux 选项与默认内存说明一致 |
| 启动、快照、文件隔离、网络设备执行 | 未运行 | 不作隔离有效性或性能结论 |

Rust 使用已安装的 `1.98.0`，而非仓库固定的 `1.97.1`；关闭默认 features，仅筛选 `net::` 库测试。Python 使用 3.12。系统 Python 3.9 首次导入因不支持 `dataclass(slots=True)` 失败，切换到符合项目最低 3.10 要求的解释器后，选定三项测试通过。

可复核的 Rust 命令如下，作用范围限于纯函数测试：

```bash
cargo +1.98.0 test --locked --no-default-features --lib net:: \
  --manifest-path nvx/Cargo.toml --target-dir /tmp/nvx-review-target
```

这些结果不验证真实防逃逸能力，也不验证 Linux 或 Windows 上的启动、快照恢复和资源隔离。测试日志与提交记录已随本文归档。我们没有运行仓库的对抗测试，也没有运行任何真实 Agent 或模型。

## 怎样读它的性能数据？

官方基准文档把冷启动、快照生成与恢复、内存、工作负载和设备操作率分开。当前 CI 在一个 vCPU 下记录 34 个 p50 指标，在 2、4、8 vCPU 下各记录一项 512 MiB shell 快照恢复指标；六组宿主系列合计 222 项值。

这是一套官方测量设计，不是本文跑出的成绩。裸机和虚拟宿主、Intel 和 AMD、机器 ABI 与 vCPU 数量都有各自历史，不能混成一个排名。文档还说明，当前性能套件没有包含 Python 应用快照和 Python Agent console 工作负载。

![小M分别用三把尺子测量启动、恢复和完整Agent任务，避免把结果混为一谈](../../assets/images/nvx-openvmm-microvm-agent-sandbox-platform-review-fig-03.png)

因此，某一条 shell 恢复延迟不能替代完整 Agent 任务耗时。要判断是否值得接入，应在受支持宿主上拿自有的无敏感数据任务，分别测初始化、依赖准备、执行、结果回传与清理，并检查失败后的资源是否按期释放。

基准方法：https://github.com/microsoft/nvx/blob/2b8fbf7bee4c724a2fdf2d6bdd82727b3571b546/doc/benchmarks.md

相关阅读：Gogo 讨论的是语言与 actor 虚拟机，NVX 讨论的是硬件虚拟化边界，二者的“VM”含义不同。
https://blog.mushroom.cv/blog/gogo-actor-vm-go-subset-programming-book-guide/

## 常见问题

### NVX 可以直接在 M 系列 Mac 上启动吗？

截至本次固定提交，官方设置文档只列 Linux/KVM、Linux/MSHV 和 Windows/WHP。Mac 可以运行部分可移植代码测试；本次没有验证或发现官方 macOS 微虚拟机后端。

### NVX 能替代 Agent 的授权和审批系统吗？

不能。NVX 提供机器运行、快照与受控连接等机制。租户授权、宿主资源接入和业务审批仍由调用方负责，已共享的宿主资源不会因为进入虚拟机而失去业务风险。

### 这篇文章证明了它启动快或者隔离安全吗？

没有。本文核对源码文档，并通过13项Rust纯函数测试与3项Python工具检查。未启动虚拟机，未做安全评估，也未测量实际启动、恢复或Agent任务速度。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: NVX places Linux execution environments behind a hardware virtualization boundary on Linux and Windows hosts. It supplies launch and restore mechanisms; callers retain responsibility for resource authorization, business approvals and agent orchestration.

## What is Microsoft NVX?

NVX is a microVM sandbox for untrusted workloads, including code executed by agents. The Microsoft Research Systems Research Group and Azure Research - Systems developed it on OpenVMM, drawing on Nanvix research. Its repository uses the MIT license.

This review pins default branch `dev` at commit `2b8fbf7bee4c724a2fdf2d6bdd82727b3571b546`, checked on December 14, 2026. The Rust crate is `0.2.0-alpha.1`; its library guide calls the API a preview that can change between releases. Integrators should pin an exact version.

Repository: https://github.com/microsoft/nvx

Architecture: https://github.com/microsoft/nvx/blob/2b8fbf7bee4c724a2fdf2d6bdd82727b3571b546/doc/design/1-architecture-overview.md

An agent execution service needs somewhere to run generated code, prepare dependencies and collect outputs. NVX supplies the machine environment for that service. Model inference, planning and business evaluation remain outside its scope.

## Which hosts does it support?

| Host | Documented backend | Booted in this review? |
|---|---|---|
| Linux | KVM with access to `/dev/kvm` | No |
| Linux | MSHV with access to `/dev/mshv` | No |
| Windows | Windows Hypervisor Platform | No |
| Apple Silicon macOS | No microVM backend listed in the reviewed setup guide | No; portable code tests only |

The architecture uses x86 Linux guests. Cross-platform does not mean every host OS or CPU architecture. Some host helpers and the fake OpenVMM used in tests build on other Unix hosts, including macOS; that does not establish a native macOS virtualization backend.

Alpine, Ubuntu and Azure Linux userlands share the NVX kernel. Ubuntu is not a stock Ubuntu kernel and systemd VM. The documented Ubuntu and Azure Linux defaults are 512 MiB: configuration values, not memory measurements from our machine.

A first run can download prebuilt artifacts for the checkout revision, falling back to its nearest released first-parent ancestor when needed. Record both the source commit and the actual package identity; a fresh source checkout does not guarantee artifacts built from that exact commit.

## How do the machine profile and snapshots fit together?

A common machine profile defines the guest-visible CPU, memory, device and lifecycle contracts across KVM, MSHV and WHP. Each microVM runs one workload. Its filesystem can combine immutable image layers, a private writable upper and optional live host shares.

![Little M places one workload inside a microVM compartment connected through selected host interfaces](../../assets/images/nvx-openvmm-microvm-agent-sandbox-platform-review-fig-01.png)

Immutable snapshots let a new process restore initialized state and attach the resources authorized for that run. Copy-on-write keeps a clone's changes private, but clean physical pages may remain shared through the host page cache. Copy-on-write alone supplies neither tenant authorization nor physical-page separation.

The documented limits matter: no restore across hypervisor backends or CPU generations; no serialization of live network flows, native host handles or live host-share contents. Captured memory can contain data, so artifact access and retention require deployment policy.

The library supplies mechanisms. Its caller owns images, records, locks, deadlines and recovery. A restored agent must re-establish business sessions and validate external file versions and credentials rather than assume the external world was frozen with it.

## What must the caller still authorize?

**Resources attached by the host remain resources the workload can affect.** NVX trusts the host control plane. Confidential computing, tenant authorization inside the VMM and multi-container orchestration are explicitly outside the architecture's goals.

Host shares need deliberate paths and access modes. A limited task directory and a reviewed result-import step can keep ordinary code execution separate from writing into a business repository.

![Little M checks separate authorization cards for host directories, network access and credentials](../../assets/images/nvx-openvmm-microvm-agent-sandbox-platform-review-fig-02.png)

The current sandbox documentation says that omitting `--net` attaches no NIC. Once networking is enabled, omitted settings use defaults that allow egress, deny ingress and permit workload access to host loopback through its gateway. A microVM label alone therefore does not imply denied outbound access.

Mycelium Protocol's assessment is that NVX gives an execution service an explicit machine boundary. The caller must grant the task's network, files and credentials, then reclaim them when work ends. Business approvals remain a separate responsibility.

Trust boundaries: https://github.com/microsoft/nvx/blob/2b8fbf7bee4c724a2fdf2d6bdd82727b3571b546/doc/design/1.4-trust-boundaries.md

Run guide: https://github.com/microsoft/nvx/blob/2b8fbf7bee4c724a2fdf2d6bdd82727b3571b546/doc/run.md

## What did we actually test?

We ran checks on an Apple Silicon Mac without initializing the OpenVMM submodule, downloading guest release packages or booting a VM.

| Check | Observed result | Scope |
|---|---|---|
| Rust network and CIDR library tests | 13 passed; 192 filtered out | Pure address, gateway and network-set calculations |
| Python developer CLI documentation checks | 3 passed | CLI reference, Azure Linux selection and documented guest memory defaults |
| Boot, snapshots, filesystem and network-device enforcement | Not run | No operational isolation or performance conclusion |

Rust used installed toolchain `1.98.0`, rather than the repository's pinned `1.97.1`, with default features disabled and only `net::` library tests selected. Python used 3.12. An initial import under system Python 3.9 failed because `dataclass(slots=True)` requires a newer interpreter; the selected three tests passed after switching to a supported version. The project requires Python 3.10 or newer.

```bash
cargo +1.98.0 test --locked --no-default-features --lib net:: \
  --manifest-path nvx/Cargo.toml --target-dir /tmp/nvx-review-target
```

These checks do not establish escape resistance, actual policy enforcement, boot correctness or snapshot behavior on Linux or Windows. Logs and source identity are archived with this review. We ran no adversarial campaign, live agent or model.

## How should its performance figures be read?

The official benchmark methodology separates cold start, snapshot generation and restore, memory, workloads and device operation rates. Current CI records 34 p50 metrics at one vCPU and one 512 MiB shell-restore metric at each of two, four and eight vCPUs: 222 values across six host series.

These are the project's measurement design, not our results. Bare-metal and nested virtual hosts, Intel and AMD, machine ABI and vCPU count have separate histories. The documented performance suite excludes Python application snapshots and the Python-agent console workload.

![Little M measures boot, restore and the complete agent task with separate rulers](../../assets/images/nvx-openvmm-microvm-agent-sandbox-platform-review-fig-03.png)

A shell-restore latency cannot stand in for end-to-end agent task duration. An integration trial on a supported host should use an owned, nonsensitive task and measure initialization, dependency preparation, execution, result transfer and cleanup separately, including resource release after failure.

Benchmark methodology: https://github.com/microsoft/nvx/blob/2b8fbf7bee4c724a2fdf2d6bdd82727b3571b546/doc/benchmarks.md

Related reading: Gogo's language and actor VM uses “VM” in a different sense from NVX's hardware virtualization boundary.
https://blog.mushroom.cv/blog/gogo-actor-vm-go-subset-programming-book-guide/

## FAQ

### Can NVX boot directly on an Apple Silicon Mac?

The pinned setup guide lists Linux/KVM, Linux/MSHV and Windows/WHP. Portable tests can run on a Mac; this review neither found an officially documented macOS microVM backend nor booted a VM there.

### Does NVX replace authorization and business approvals?

No. It supplies machine launch, snapshots and controlled connections. Tenant authorization, host-resource attachments and business approvals remain the caller's responsibilities.

### Did this review prove fast boot or secure isolation?

No. We reviewed source documentation and passed 13 Rust pure-function tests plus three Python tool checks. We did not boot a VM, conduct a security assessment or measure boot, restore or agent performance.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
