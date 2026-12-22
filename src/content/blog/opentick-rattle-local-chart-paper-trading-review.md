---
title: "OpenTick：130KB行情界面，先分清实盘与模拟"
titleEn: "OpenTick: A Tiny Chart Terminal, With Clear Limits"
description: "OpenTick把图表、指标、画线和纸上交易放进单文件界面，再嵌入原生程序。本文核对130KB与8MB的统计范围、网页和原生版行情差异、Rattle证明边界及Linux构建要求，并运行16项浏览器引擎测试，说明哪些能力已验证、哪些仍只是作者报告。"
descriptionEn: "Review OpenTick's embedded chart UI, simulated native data, browser market feed and Rattle proof scope, with sixteen browser-engine tests and artifact checks."
wechatTitle: "OpenTick：130KB行情界面能做什么"
wechatDigest: "图表和纸上交易足够轻巧，但网页行情、原生模拟数据与证明范围需要分开看。"
pubDate: "2026-12-22"
updatedDate: "2026-12-22"
category: "Tech-News"
tags: ["开源", "开发工具", "本地部署", "Rattle", "金融科技"]
heroImage: "../../assets/images/opentick-rattle-local-chart-paper-trading-review-banner.jpg"
lastPublishedAt: "2026-12-22T01:12:22Z"
---

> **一句话结论**：OpenTick提供轻量图表与纸上交易，但130KB是界面体积、约8MB是行情数据预算；网页演示接入真实公开行情，原生版默认生成模拟行情，不能把它们混成完整实盘终端。

OpenTick把K线、技术指标、画线、提醒、回放和模拟账户放在一个可以自行部署的工具中。项目由RitOnchain维护，采用MIT许可；它的工程取舍比“免费替代收费软件”更值得研究。

仓库：https://github.com/RitOnchain/opentick

演示：https://ritonchain.github.io/opentick/

本次固定源码`5ca2a77fc4cc3e97cfd19509753653a6c237b265`。以下区分源码检查、作者声明和本地测试，不把网页演示当成原生二进制实测。

## 130KB究竟装了什么？

界面使用普通HTML、CSS和Canvas。构建脚本将JavaScript引擎直接插入HTML，生成演示页以及供原生服务端嵌入的资源。

我们在内存中按脚本逻辑重新拼装，确认两份已提交页面与源码完全一致，均为132,639字节，约129.5KiB。因此，“约130KB界面”有可复核的工件支持；这不是原生可执行文件大小，也不是每次访问的全部网络流量。

它提供8种周期、8类指标和11种画线工具，还有价格提醒、盘口与K线回放。绘图和设置保留在浏览器中，不需要注册OpenTick账号。

![小M把图表和工具装进一个HTML文件，再嵌入原生程序](../../assets/images/opentick-rattle-local-chart-paper-trading-review-fig-01.png)

## 两条运行路径，不是同一套行情

| 路径 | 执行方式 | 默认行情来源 |
|---|---|---|
| 网页演示 | 浏览器中的JavaScript移植版 | Binance公开行情；连接失败时可切换模拟数据 |
| 原生程序 | Rattle服务端与嵌入界面 | 内置、可复现的模拟行情生成器 |

演示页显示BTC、ETH、SOL和XRP对USDT的行情，状态标签区分真实数据、模拟数据与连接恢复。浏览器直接请求Binance，所以“没有项目后端”不代表完全离线，也不代表没有向外部服务发起请求。

原生版若要接真实交易所，需要实现`MarketDataProvider`。更关键的是，两条路径的交易都只是纸上交易，没有接入券商或交易所执行真实订单。

回放还有一个容易误解的设计：它移动图表，但订单、仓位和提醒仍基于当前价格推进。不能默认它是一套按历史时间重演成交的策略回测系统。

![小M区分网页公开行情与原生模拟行情，两条路径都进入纸上交易账户](../../assets/images/opentick-rattle-local-chart-paper-trading-review-fig-02.png)

## 8MB和零依赖，分别要加什么限定？

README的约8MB指四个品种的行情数据，具体包含30天的一分钟K线及两年的日线。它没有宣称整个浏览器、图形渲染、线程和进程的总内存都只有8MB。本次也未测量原生进程RSS。

“零依赖”针对运行时：不需要npm、外部CDN、前端框架或数据库。源码构建则需要x86-64 Linux、AVX2、gcc、Bazelisk和rustup。作者给出的Rattle编译器首次引导预算为4至6小时、32GiB内存，之后构建需要16GiB。

所以，小分发物和轻松从源码编译是两个问题。Mac用户可以研究浏览器版，但本文没有在Mac上构建出Linux原生程序。

GitHub接口在本次查询时显示1265星、`size`字段683KB、创建日期为2026年12月19日。星数会变，仓库大小字段也不能替代安装包或运行内存测量；素材中的1047星应视作较早快照。

## Rattle证明了什么，又没有证明什么？

项目说明，`types`模块使用普通Rattle，其中全函数及`ensures`后置条件由AnTT检查，例如时间周期的秒数始终大于零。其他模块使用Rattle的Rust方言，证明关注内存安全；整数溢出或数组越界会终止程序，而非任意损坏内存。

这不是“全部交易规则都已经形式化证明”。费用、保证金、订单撮合、行情质量和业务需求是否合理，仍是不同层面的正确性问题。浏览器版又是JavaScript移植，不能自动继承原生证明链。

账户价格、数量与余额用微单位整数表示，乘法使用`i128`，这是减少浮点累计误差的工程选择；它也不能单独证明账户逻辑完整正确。

![小M把原生内存安全证明、业务规则测试和JavaScript移植版分开核对](../../assets/images/opentick-rattle-local-chart-paper-trading-review-fig-03.png)

## 本次验证到哪一步？

我们运行仓库现有的`node web/engine.test.mjs`，16项测试全部通过。覆盖指标数值、模拟账户开平仓、费用、订单类型、止损止盈、回放、提醒等行为；行情后端测试使用假Binance接口。

此外，核对了单文件页面拼装结果、嵌入方式和许可，未改动上游源码。这些结果支持“浏览器引擎有可运行的功能测试、页面能由源码一致生成”，没有证明原生版的内存、速度或证明链。

本次没有引导Rattle编译器、编译原生服务端、复测作者所说的相对Rust速度，也没有连接真实行情账户或执行实际交易。

我对这个项目的判断是：它适合学习小型终端怎样压缩部署面，以及怎样把业务状态与界面拆开。如果目标是练习看图和纸上交易，可以从演示和状态标签入手；若目标是券商接入、可靠交易记录或历史回测，应先核对这些需求是否已实现，而不是从界面相似推断功能等价。

## 常见问题

### 原生版开箱就有真实市场行情吗？

没有。当前默认使用可复现模拟数据；网页演示才使用Binance公开行情，并有模拟回退。真实订单执行也不在当前纸上交易范围内。

### 整个终端只占8MB内存吗？

README的数字针对特定历史长度下的四品种行情数据。本次没有验证整个进程或浏览器的总内存。

### 16项测试通过是否意味着Rattle证明已经复现？

不是。运行的是JavaScript浏览器引擎测试，另做页面一致性检查；没有构建原生二进制或运行其证明工具链。

源码与说明：https://github.com/RitOnchain/opentick/tree/5ca2a77fc4cc3e97cfd19509753653a6c237b265

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: OpenTick is a small charting and paper-trading tool. Its roughly 130KB figure describes the UI, and 8MB describes a market-data budget. Browser live feeds, native simulated data and native proof claims need separate evaluation.

Repository: https://github.com/RitOnchain/opentick

Demo: https://ritonchain.github.io/opentick/

We inspected revision `5ca2a77fc4cc3e97cfd19509753653a6c237b265`. RitOnchain publishes the project under MIT. This review separates source checks, author statements and tests actually run.

## What fits in one HTML file?

The interface uses HTML, CSS and Canvas. A build script inserts the JavaScript engine into the page, producing the demo and the resource embedded by the native server.

Reassembling it in memory yielded exactly the two checked-in pages: 132,639 bytes, approximately 129.5KiB. This verifies the UI artifact, not executable size or total network traffic.

The project includes eight timeframes, eight indicator families and eleven drawing tools, plus alerts, depth of market and bar replay. Drawings and settings stay in browser storage without an OpenTick signup.

![Little M packs chart tools into one HTML file embedded in a native program](../../assets/images/opentick-rattle-local-chart-paper-trading-review-fig-01.png)

## Browser and native paths have different data

The browser demo runs a JavaScript port. It connects directly to Binance public market data for BTC, ETH, SOL and XRP against USDT, with simulated fallback and visible status labels. No project backend does not mean no external requests or fully offline operation.

The native server defaults to reproducible generated prices. Real exchange data requires a MarketDataProvider implementation. All trading remains simulated, with no brokerage execution.

Replay changes the displayed chart while orders, positions and alerts continue at current prices. It should not be mistaken for historical execution backtesting.

![Little M separates browser public feeds and native generated data; both use paper accounts](../../assets/images/opentick-rattle-local-chart-paper-trading-review-fig-02.png)

## Small runtime, substantial build prerequisites

The README's approximately 8MB covers four markets with thirty days of minute candles and two years of daily candles. It is not a total browser or native-process memory result; we measured neither.

Zero dependencies describes runtime packages: no npm, CDN, framework or database. Building requires x86-64 Linux with AVX2, gcc, Bazelisk and rustup. The author budgets four to six hours and 32GiB for compiler bootstrap, followed by 16GiB builds.

A GitHub API snapshot returned 1,265 stars, a 683KB repository-size field and creation on December 19, 2026. These are changing repository metadata, not installed size or memory measurements.

## Proof scope is narrower than business correctness

The project documents total Rattle functions and AnTT-checked postconditions in its types crate, such as positive timeframe intervals. Other crates use Rattle's Rust dialect with memory-safety proofs; overflow and bounds failures can stop execution.

That does not establish formal correctness of every trading rule, market feed or requirement. The JavaScript port does not automatically inherit native proofs. Fixed-point micro-units and i128 products reduce floating-point drift, but are not themselves a complete business proof.

![Little M checks native memory-safety proofs, business tests and the JavaScript port separately](../../assets/images/opentick-rattle-local-chart-paper-trading-review-fig-03.png)

## Our validation and interpretation

All sixteen existing browser-engine tests passed via `node web/engine.test.mjs`. They exercise indicators, paper-account behavior, fees, order types, exits, alerts and replay; live-backend cases use fake Binance responses.

We also checked deterministic page assembly, embedding and the license, without changing upstream source. We did not bootstrap Rattle, build the native executable, reproduce its proof chain, measure native memory or speed, or test live market access and real trading.

The useful engineering lesson is the small deployment surface and separation of interface from state. For chart practice and paper trading, inspect the demo's data labels. For brokerage execution, durable records or historical backtesting, verify those requirements independently rather than infer parity from a familiar-looking screen.

## FAQ

### Does the native version provide real prices immediately?

Its default provider generates simulated prices. The browser demo uses public Binance data with fallback. Both paths remain paper trading.

### Is total terminal memory only 8MB?

The documented figure covers a specific market-history dataset. We did not measure total native or browser memory.

### Did sixteen tests reproduce Rattle's proof chain?

No. They ran the JavaScript engine. Page equality was checked separately; native compilation and proof checking were not run.

Pinned source: https://github.com/RitOnchain/opentick/tree/5ca2a77fc4cc3e97cfd19509753653a6c237b265

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
