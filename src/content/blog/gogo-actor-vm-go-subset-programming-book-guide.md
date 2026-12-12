---
title: "Gogo：Go子集、微控制器Actor VM与一本可验证的书"
titleEn: "Gogo: A Tiny Actor VM and an Executable Programming Book"
description: "Gogo用Go子集编译器和C99 Actor VM为微控制器提供消息、内存限额与监督重启。本文抓取官网及25章Programming Gogo，实际运行主机和MCU配置测试、示例编译、书中输出校验，说明消息复制、Go兼容范围及主机模拟与实机验证的区别。"
descriptionEn: "Explore Gogo's Go-subset compiler, actor VM and 25-chapter book with host tests, copied-message checks and clear boundaries around simulation and hardware."
wechatTitle: "Gogo：Go子集与可执行编程书"
wechatDigest: "官网与25章教材已核对，主机示例跑通；它是Go子集，模拟通过不等于实机验证。"
pubDate: "2026-12-12"
updatedDate: "2026-12-12"
category: "Tech-News"
tags: ["Go", "Actor", "嵌入式", "开发者工具", "编程语言"]
heroImage: "../../assets/images/gogo-actor-vm-go-subset-programming-book-guide-banner.jpg"
lastPublishedAt: "2026-12-12T11:35:38Z"
---
> **一句话结论**：Gogo 把 Go 子集、微控制器 Actor VM 和可执行教材接在一起；本机示例验证通过，但不能据此宣称完整 Go 兼容或实机能力已验证。

它让程序以相互隔离的 Actor 组织起来，再把 Go 风格源码编译成小型字节码，交给设备上的虚拟机执行。官方仓库是 c4pt0r/gogo，采用 BSD 3-Clause 许可；编译器用 Go，VM 核心用 C99。

你给出的链接把叙述文字“然后”粘进了路径，实际示例目录是：
https://github.com/c4pt0r/gogo/tree/main/examples

官网：https://gogovm.dev
在线书《Programming Gogo》：https://gogovm.dev/book/index.html

本次固定提交 `1631ad0ed5888735ae137a7a28454ad67f76f83f`，抓取官网、书的目录与相关章节，并在本机编译和运行示例。官网与书确实存在。关于素材中提到的 AI 创作过程，本次没有做完整归属核验，下面以可见内容和可运行示例为依据。

## Gogo 怎样组织设备程序？

一个普通设备往往同时要读按钮、更新显示、处理网络、记录数据。Gogo 的做法是把这些活动拆成 Actor。每个 Actor 有自己的堆和内存限额，通过消息通信；链接、监控和 supervisor 负责通知失败与重新启动。

外设通过 port 暴露，程序给它发命令，再接收带类型的事件。这样，按钮、文件、音频或网络不用各自成为一套完全不同的并发接口，业务代码可以围绕消息处理来组织。

一般消息会被深复制，接收者得到自己的数据；冻结的不可变 `bytes.Bytes` 是可安全共享的例外。这个设计减少共享可变状态，但不会自动消除消息队列、限额和故障恢复策略的设计工作。

源码 `.gg` 由主机上的编译器变成 `.ggb` 字节码，再交给对应目标的 VM。VM 核心可以复用，目标配置仍需匹配；不能认为任意主机镜像都能原样刷到任意板子。

![小M把程序活动拆成独立小房间，通过复制的消息往来，并由监督者照看](../../assets/images/gogo-actor-vm-go-subset-programming-book-guide-fig-01.png)

## 看起来像 Go，哪些地方不同？

Gogo 使用 Go 的一部分语法和类型检查，但并不是完整 Go 运行时。书的前言明确排除了 goroutine、channel、泛型、recover、unsafe 和反射，包级变量也受到只读限制。大多数普通 Go 库不能直接搬进来。

我们实际编译了一个使用 `make(chan int)` 的小程序，编译器拒绝了它。因此，学习时应从 Gogo 自己的 actor、port 和标准库出发，而不是把 Go 项目改个扩展名就期待兼容。

另一方面，VM 核心的“纯 C99、无第三方库”不能扩大成整套工具与固件都没有依赖。TLS、主机服务、设备驱动等是另外的组成部分；当前主机服务构建还涉及 OpenSSL。官网中的小体积数字描述 VM 核心，不是完整固件、全部外设和工具链的总体积。

## 示例目录应怎样选？

| 你想理解什么 | 可以先读哪些例子 | 验证时要分清什么 |
|---|---|---|
| Actor 通信、监督恢复 | 书中 first-actor、supervisor | 可以先在主机运行 |
| 存储、模块热加载 | fsdemo、hotload | 文件根目录、目标和模块配置要匹配 |
| 屏幕、按钮、传感器 | snake、clock、imudemo、kbddemo | 模拟输入不等于真实外设表现 |
| 跨节点通信 | nodehello、mailbox、peer_echo | 需要区分板端、主机与 server 模式 |
| LLM 编排 | agents | 示例调用兼容 API，不代表微控制器本地运行大模型 |
| 嵌入与扩展 | embed-c、embed-go、dice-driver | VM 接口与宿主 C/Go 驱动属于不同边界 |

项目当前主要覆盖 M5StickS3、Cardputer ADV 这两种 ESP32-S3 设备；Raspberry Pi 与 Whisplay 的路径仍标明进行中，RP2040 是计划项。本文没有连接这些设备。

还有一个容易误操作的地方：示例目录中的 `gogo.toml` 可能指定板子，`gogo run` 就会走板端构建、写入和监控流程。本地学习时显式选择 `--target host`，或者按示例说明使用 `gogo-sim`；不要把省略目标的命令一律理解为主机执行。

## 《Programming Gogo》怎样读才有用？

书有 25 个编号章节，并附带完整示例和预期输出。入门者可以先读前六章：语言限制、Actor、失败恢复与内存模型；接着按需求读外设、存储、网络、热加载和音频。后半部分再进入嵌入、文本 UI、分布式 Actor、C 扩展、蓝牙、服务器与 Raspberry Pi。

我认为值得关注的，是教材与代码之间的维护机制。示例旁有 `expected.out`、必要的 `expected.err` 和输入脚本；测试把真实输出与它们比较。部分用例还要求程序必须编译失败，以防“不支持的语法”悄悄变成文档与实现不一致。

这让书不仅是阅读材料，也是一组随版本检查的可执行约定。它不能替代对解释质量和所有平台的审查，但读者至少能核对当前版本的样例是否仍然成立。

![小M把教材中的程序放到测试台上，将运行结果与预期输出逐一比对](../../assets/images/gogo-actor-vm-go-subset-programming-book-guide-fig-02.png)

## 本机测试具体覆盖到哪里？

我们在固定源码上执行了：

```sh
make -j4 test-c test-c-mcu test-examples test-book
```

| 检查 | 实际结果 | 范围 |
|---|---:|---|
| C VM 主机配置 | 344 项通过 | VM 单元测试 |
| C VM 的 MCU 类配置 | 344 项通过 | 主机进程中的小平台配置，非板上运行 |
| 官方示例集 | 41 次构建、16 次运行校验，无失败 | 只有具备运行预期的部分实际执行 |
| 书中校验 | 94 项通过 | 包含主机、模拟器及预期编译失败检查 |
| 蓝牙用例 | 2 项跳过 | 本次未执行所需手机侧交互测试 |

这些数字不能相加成“全部硬件功能通过”。也没有执行完整 `make test`、实机固件测试或性能基准。书中服务器例子使用的是本机进程与回环连接，不是多台物理设备的部署验收。

我们还单独运行了消息复制与监督重启案例。自建程序给 worker 发送含切片的消息，随后把发送方切片的值从 7 改成 99；接收方仍得到 7，输出为：

```text
7 99
```

书中的 supervisor 示例则依次处理合法数字与错误输入。worker 因错误输入退出后被重新启动，后续合法请求仍返回预期结果。这验证了具体案例中的恢复行为，不是对任意故障都能无损恢复的承诺。

## 在电脑上怎样开始？

源码使用 Go 1.27，构建还需要 C99 编译器、make，以及主机 server 所需的依赖。以下路径先在电脑上构建，不调用安装脚本，也不连接板子：

```sh
git clone https://github.com/c4pt0r/gogo
cd gogo
git checkout 1631ad0ed5888735ae137a7a28454ad67f76f83f
make vm server gogo-cmd
build/gogo run --target host docs/book/examples/02-first-actor
```

本次该例输出为：

```text
hello, world
```

然后再运行书的检查入口：

```sh
make test-book
```

不要把“监督者会重启”当作恢复设计已经完成。若程序需要保留计数、日志或外设状态，需要明确哪些状态可重建、哪些要持久化，以及重试会不会重复产生动作。书中的存储和最佳实践章节值得与失败恢复一起读。

同样，Actor 调度不等于硬实时保证。书中明确把重度数值计算和硬实时工作列为不适合的方向；设备上的存储阻塞、驱动时延和资源上限，仍要在目标硬件上测量。

![小M先在主机测试台核对程序，再拿着单独的清单走向真实设备](../../assets/images/gogo-actor-vm-go-subset-programming-book-guide-fig-03.png)

## 常见问题

### 普通 Go 程序可以直接放进去吗？

通常不行。Gogo 实现的是 Go 子集，使用自己的 Actor 与 port 模型，没有标准 Go 的 goroutine、channel 等完整能力；需要按其语言和库约束调整程序。

### 书中示例通过，是否证明板子已经可用？

不能。主机 VM、模拟器和 MCU 类配置测试验证不同层次。本次未刷写硬件，蓝牙交互也有跳过项；实际按钮、音频、Wi-Fi、存储和功耗仍需实机验收。

### “小 VM”是否意味着整个固件只有几十KB？

不是。核心代码体积与完整固件不是同一个口径，网络、TLS、字体、驱动及平台层另有开销。本文没有测量生产固件大小或板上内存。

## 来源与抓取说明

原链接中的“然后”已按中文叙述边界移除，使用正确的 examples 路径。当前环境未找到 agent-reach skill 或命令，无法运行 doctor；本次使用可用的 Jina Reader 抓取官网和示例页，并用固定版本源码及在线书交叉核对。

Mycelium Protocol 保存了原始测试输出、消息复制程序、编译拒绝案例与重跑脚本。没有调用 LLM API、刷写设备、验证多机实物网络或测量吞吐、实时性和板上内存，也未核实官网和书的 AI 创作归属。

官网：https://gogovm.dev
书：https://gogovm.dev/book/index.html
固定示例源码：https://github.com/c4pt0r/gogo/tree/1631ad0ed5888735ae137a7a28454ad67f76f83f/examples

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->
> **TL;DR**: Gogo combines a Go subset, a microcontroller actor VM and executable teaching examples. Our host checks passed, with separate limits around Go compatibility and physical hardware.

Gogo compiles Go-like programs into bytecode for a small actor VM. The BSD 3-Clause project uses Go for its compiler and C99 for the VM core. We reviewed commit 1631ad0ed5888735ae137a7a28454ad67f76f83f on December 12, 2026 and built it locally.

The supplied examples URL accidentally includes the Chinese narrative word “然后”. The corrected directory is:
https://github.com/c4pt0r/gogo/tree/main/examples

Website: https://gogovm.dev
Programming Gogo: https://gogovm.dev/book/index.html

The website and book exist. The supplied note credits AI involvement; we did not independently audit the creation process. This review focuses on observable content and behavior.

## How does the runtime organize a device program?

Separate actors handle activities such as buttons, display updates, networking and logging. Each has its own heap and memory limit. Messages normally receive a deep copy; frozen immutable bytes.Bytes are an explicit sharing exception. Links, monitors and supervisors support failure notification and restarting.

Peripherals are ports: programs send commands and receive typed events. This provides a common message-oriented shape for device interaction while leaving queue limits, recovery and persistent state as application design concerns.

The host compiler turns .gg source into a .ggb image. A shared VM core does not remove target configuration: host and board images must match their runtime profiles.

![Little M separates activities into actor rooms connected through copied messages and watched by a supervisor](../../assets/images/gogo-actor-vm-go-subset-programming-book-guide-fig-01.png)

## How much Go does it support?

This is a subset with its own runtime model. The book excludes goroutines, channels, generics, recover, unsafe and reflection, and restricts package-level variables. Most existing Go libraries will require adaptation rather than a filename change.

Our small program using make(chan int) was rejected by the compiler. Learn the project's actor, port and library interfaces before attempting to move ordinary Go code into it.

The C99 core's dependency statement also does not describe every surrounding component. TLS, platform drivers and the host server have their own dependencies. Small core-size figures should not be interpreted as the complete firmware size.

## Where should you start in the examples?

| Goal | Examples or book material | Boundary to check |
|---|---|---|
| Messages and recovery | first-actor, supervisor | Start on the host |
| Storage and hot loading | fsdemo, hotload | Match roots, targets and modules |
| Screen, buttons and sensors | snake, clock, imudemo, kbddemo | Simulated input is not hardware behavior |
| Distributed actors | nodehello, mailbox, peer_echo | Distinguish board, host and server modes |
| LLM orchestration | agents | API calls do not imply a local LLM on the microcontroller |
| Embedding and extension | embed-c, embed-go, dice-driver | Keep VM and native host interfaces distinct |

The main board paths cover M5StickS3 and Cardputer ADV, both ESP32-S3. Raspberry Pi with Whisplay remains in progress; RP2040 is planned. We did not attach these devices.

An example's gogo.toml can select a board. In that case gogo run may build, flash and monitor it. Use an explicit --target host for suitable host programs or the documented gogo-sim path, rather than assuming an unspecified target always means local execution.

## What makes Programming Gogo useful to maintain?

The book has 25 numbered chapters. Chapters 1–6 introduce language limits, actors, failure and memory. Later chapters cover ports, storage, networking, hot loading, audio, embedding, text UI, distribution, C extensions, Bluetooth, servers and Raspberry Pi.

Complete examples sit beside expected.out, optional expected.err and input scripts. Checks compare actual output with the expected files. Some cases are intentionally required to fail compilation, testing whether documented language limits still match the implementation.

This makes part of the teaching material an executable maintenance contract. It does not prove every explanation or platform correct, but it lets readers test whether examples still agree with the reviewed version.

![Little M runs a book example and compares its actual output with the recorded expectation](../../assets/images/gogo-actor-vm-go-subset-programming-book-guide-fig-02.png)

## What did our tests cover?

We ran:

```sh
make -j4 test-c test-c-mcu test-examples test-book
```

| Check | Result | Scope |
|---|---:|---|
| Host C VM configuration | 344 passes | VM unit tests |
| MCU-like C VM configuration | 344 passes | A host process with small-platform settings |
| Example collection | 41 builds, 16 run checks, zero failures | Only selected examples actually executed |
| Book checks | 94 passes | Host, simulator and expected compilation-rejection cases |
| Bluetooth examples |Two skipped | Required phone-side interaction not exercised |

These are not a complete make test run or proof of board support. Server examples use local processes and loopback connections, not physical multi-device deployment.

We separately checked copied-message behavior. Our program sends a slice-containing message and changes its own value from 7 to 99 afterward. The receiver still sees 7:

```text
7 99
```

The book's supervisor example also produces its expected output: after a worker exits on bad input, a restarted worker handles later valid requests. This verifies the specific recovery example, rather than arbitrary lossless recovery.

## How can you try it on a computer?

The source requires Go 1.27, a C99 compiler, make and host-server dependencies, including OpenSSL. The following path builds locally without running the installer or contacting a board:

```sh
git clone https://github.com/c4pt0r/gogo
cd gogo
git checkout 1631ad0ed5888735ae137a7a28454ad67f76f83f
make vm server gogo-cmd
build/gogo run --target host docs/book/examples/02-first-actor
```

Our output was:

```text
hello, world
```

Then use make test-book to check the book examples.

Recovery still requires decisions about state. Determine which counters, logs or peripheral states can be rebuilt, which must persist, and whether retries repeat external actions. Read the storage and best-practices chapters alongside supervision.

Actor scheduling is not a hard-real-time guarantee. The book excludes heavy numerical workloads and hard-real-time work from its intended uses. Device-specific blocking, driver latency and resource limits still need hardware measurements.

![Little M completes host checks before approaching the real device with a separate acceptance list](../../assets/images/gogo-actor-vm-go-subset-programming-book-guide-fig-03.png)

## FAQ

### Can ordinary Go applications run unchanged?

Usually not. Gogo supports a Go subset and its own actor and port model rather than the complete standard runtime and library ecosystem.

### Do passing book examples prove the boards work?

No. Host, simulator and MCU-like configurations check different layers. We did not flash hardware, and two Bluetooth cases were skipped. Physical I/O and power behavior remain unverified.

### Does a tiny VM mean a complete firmware of only tens of kilobytes?

No. Core size and complete firmware size are different measurements. TLS, fonts, drivers and platform components add work and storage; we did not measure a production firmware image.

## Sources and retrieval scope

The accidental narrative suffix was removed from the examples URL. The agent-reach skill and executable were unavailable, so doctor could not run. Jina Reader successfully fetched the website and corrected examples page; pinned source files and the online book supplied cross-checks.

Mycelium Protocol retained test output, a copied-message fixture, a compilation-rejection case and a replay script. We did not call an LLM API, flash devices, test physical multi-host networking or measure throughput, timing guarantees or board memory. AI authorship was not verified.

Website: https://gogovm.dev
Book: https://gogovm.dev/book/index.html
Pinned examples: https://github.com/c4pt0r/gogo/tree/1631ad0ed5888735ae137a7a28454ad67f76f83f/examples

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
