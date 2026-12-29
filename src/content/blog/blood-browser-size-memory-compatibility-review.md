---
title: "Blood Browser：26MB之外，看懂内存与兼容性"
titleEn: "Blood Browser: Size, Memory and Compatibility Limits"
description: "Blood Browser是Context.dev用Blood编写的无头浏览器，提供内容提取与自动化接口。本文静态核对26MB体积、933页内存数据、真实页面回放及兼容性报告，区分基准版本与当前发布，说明npx下载、Windows功能限制和接入前的数据检查，避免把协议兼容误当成完整Chrome替代。"
descriptionEn: "Read Blood Browser's size, memory and compatibility claims in context, including benchmark workloads, platform limits, npm packaging and integration boundaries."
wechatTitle: "Blood Browser：26MB之外看什么？"
wechatDigest: "拆开文件体积、串行抓取内存和协议兼容，再判断这个轻量浏览器适合什么工作。"
pubDate: "2026-12-29"
updatedDate: "2026-12-29"
category: "Tech-News"
tags: ["AI Agent", "浏览器自动化", "Blood Browser", "开源工具", "性能分析"]
heroImage: "../../assets/images/obscura-rust-headless-browser-ai-agent-web-scraping-mcp-banner.jpg"
lastPublishedAt: "2026-12-29T00:59:27Z"
---

> **一句话结论**：Blood Browser提供了轻量网页处理引擎的另一种选择，但“26MB”“29MB内存”和“兼容旧脚本”分别有版本、负载与接口范围，不能合并成一个通用的Chrome替代承诺。

它面向抓取与自动化，把页面处理、内容提取和浏览器控制接口放进一个原生程序。Context.dev将其发布在 `context-dot-dev/blood-browser`，自有代码采用MIT，文档称引擎用Blood编写、不包含Chromium。

仓库：https://github.com/context-dot-dev/blood-browser

官网：https://bloodbrowser.context.dev/

本篇截至2026年12月29日，固定阅读提交 `b19ecb0`，另查发布和npm元数据。**这是静态资料核对，未下载或运行浏览器程序，未重跑基准、模型、Agent或MCP实验，也没有独立验证作者的性能结果。**

GitHub元数据显示建仓时间为12月25日22:36 UTC；本次查询时为4,266星。这是热度快照，不能代替稳定性或兼容性的证据。

## 先把三个数字拆开

26MB是程序文件体积，29MB是特定抓取负载下的内存描述，933是这次负载处理的页面数量。三者不属于同一种计量，也不能推导出“打开任何网站都只占29MB”。

| 数据 | 官方资料里的具体口径 |
| --- | --- |
| 约26MB程序 | 基准说明记载测量程序为26.4MB，对应旧版发布程序为26.9MB |
| 29MB对1,011MB | README的十进制取整表述；详细报告对应约27.9MiB对964MiB的PSS |
| 933页 | 本地离线站点、逐页处理，不是同时打开933个互联网页面 |
| 当前下载 | 本次最新发布为v0.1.12，各平台资产体积不同，不能统一称26MB |

例如，v0.1.12的Windows可执行文件元数据为39,072,768字节，约39.1MB；Linux和macOS提供的gzip下载约12.9–13.6MB。压缩下载大小也不能当成解压后的程序大小。本次没有下载这些二进制，因而没有核验它们实际展开后的体积或组成。

发布入口：https://github.com/context-dot-dev/blood-browser/releases

![把压缩下载、程序文件与运行内存区分开的原创示意图](../../assets/images/blood-browser-size-memory-compatibility-review-fig-01.jpg)

## 933页测试，测的是什么？

基准文档标注版本0.1.1，时间为2026年12月25日，对照是 `chrome-headless-shell` 151。公开演示报告记录的是8核AMD EPYC、仅本地回环、串行处理、每轮新浏览器，以及三轮结果的中位数。

其中抓取内存约27.9MiB对964MiB，构成了传播中约34倍差距的来源。它描述的是这项任务、这套内存口径下的结果，不是浏览器运行内存的固定上限，也不表示本机一定能得到相同比例。

更值得注意的是另一组负载：240个真实网页的离线录制回放。HTML表中，八路并发下的峰值内存约为2.1GB对2.7GB，差距明显小于轻页面演示。作者还说明，这批网页录制素材没有放进仓库，因此这部分无法只靠公开仓库完整复现。

阅读这类数字时，我会先对齐页面来源、并发方式、输出任务、内存指标和版本。不同表格可能使用不同机器，不能把其中最快的一行、最低的一列和最小的文件拼成同一个“典型场景”。

详细说明：https://github.com/context-dot-dev/blood-browser/blob/b19ecb0e0e1c3501ef0f910569a9e6e826faf8fb/docs/BENCHMARKS.md

原始演示汇总：https://github.com/context-dot-dev/blood-browser/blob/b19ecb0e0e1c3501ef0f910569a9e6e826faf8fb/bench/results/final/demo/results.md

这些都是作者已有报告的阅读结果。本篇没有进行新的测速，也没有把0.1.1的结果当作当前v0.1.12的实测成绩。

![串行本地演示、真实页面回放与自己的业务负载应分别判断的示意图](../../assets/images/blood-browser-size-memory-compatibility-review-fig-02.jpg)

## 接上CDP，是否就能保留全部Chrome行为？

文档给出的接口关系很清楚：CDP面向Playwright和Puppeteer，WebDriver面向Selenium，MCP则供智能体客户端调用。它降低了接入现有工具的成本，但协议入口和完整行为兼容是两件事。

项目的兼容性报告也明确区分测试集合。2026年12月26日、提交 `29e1a69b` 的历史报告中，test262变体通过率为99.39%，WPT的testharness文件通过率为71.01%。一个主要检查语言行为，一个检查选定的网页平台测试文件，不能合成为“浏览器总体兼容率”。这也不是对当前提交或当前发布包的重新验证。

对实际脚本而言，需要检查它依赖的具体效果：页面是否真的填充了数据，下载是否真的生成了文件，截图或PDF是否满足布局要求。官方限制说明提醒，某些协议命令会确认请求却不落实操作；命令成功还可能只拿到同意页面或HTTP错误文档。

兼容性报告：https://github.com/context-dot-dev/blood-browser/blob/b19ecb0e0e1c3501ef0f910569a9e6e826faf8fb/docs/CONFORMANCE.md

已知限制：https://bloodbrowser.context.dev/docs/about/limitations

所以，迁移的单位应当是“我的脚本依赖哪些行为”，而不是只看客户端能否连上。这里讨论的是选择与设计方法，没有运行任何旧脚本或开展兼容性测试。

## npx“免安装”实际上省去了什么？

它省去了手工准备Chrome和浏览器驱动的步骤，不代表首次运行无需下载或不占本地空间。npm发布元数据列出Node最低版本为20，并通过可选依赖提供对应平台程序；启动器源码会定位平台包，再启动原生可执行文件。

下面是固定版本的文档用法示意，本次没有执行：

```sh
npx -y @context-dot-dev/blood-browser@0.1.12 html example.com
```

| 环境 | 当前资料说明的范围 |
| --- | --- |
| Linux | x64要求AVX2；Arm64要求Armv8.2点积指令；glibc至少2.28 |
| Apple Silicon Mac | 有原生程序 |
| Intel Mac | README建议走Docker路线 |
| Windows x64 | 原生CLI为实验性，要求AVX2；服务、MCP、CDP、WebDriver等仍需WSL或Docker |

对应的Unix服务入口包括 `blood-browser serve --cdp`、`blood-browser serve --webdriver` 和 `blood-browser mcp`。这些是文档中的接口映射，不是本篇验证过的部署结果；尤其不能把Windows原生CLI的可用范围扩展成所有服务功能。

Windows说明：https://github.com/context-dot-dev/blood-browser/blob/b19ecb0e0e1c3501ef0f910569a9e6e826faf8fb/docs/WINDOWS.md

## 工程上，怎样判断它是否适合自己的流程？

我建议先写一份很小的接入约定，而不是立刻替换整个浏览器层。以自有或明确获准的公开文档处理为例，可以先回答四个问题：

1. 需要哪种输出：HTML、Markdown、结构化字段，还是准确的视觉排版？这些目标对页面处理能力的要求不同。
2. 什么时候算内容准备好：加载事件、某个字段出现，还是业务明确给出的完成信号？等待结束本身不能证明内容齐全。
3. 怎样区分空值、错误页面和正常结果：记录原始URL、处理时间、目标字段与状态，保留人工核对的依据。
4. 不满足要求时怎么办：暂停、留待人工检查，或继续使用现有浏览器路径；不要把空结果静默当成成功数据入库。

这样得到的是可审查的接口设计，不是本次已经实现的抓取系统。轻量化的价值，应当在它确实能产出所需结果的范围内讨论。

还有一个不能跳过的项目声明：它仍处早期阶段，尚未经过安全审计，TLS实现也未审计；官方不建议在带有秘密信息的机器上处理不可信页面。音视频不播放，反自动化站点也不会因为换了引擎就自动放行。这里没有提供绕过限制的方法，也没有尝试登录、支付或接入生产凭据。

功能边界：https://github.com/context-dot-dev/blood-browser/blob/b19ecb0e0e1c3501ef0f910569a9e6e826faf8fb/docs/SUPPORT.md

![从所需输出、准备条件到结果复核的原创接入设计图](../../assets/images/blood-browser-size-memory-compatibility-review-fig-03.jpg)

## 常见问题

### Blood Browser必须调用模型才能处理网页吗？

不必。普通命令行网页处理和脚本接口可以独立于模型使用。MCP或额外Agent模式属于另外的接入层。本篇没有连接客户端、加载模型或试调模型API。

### 26MB意味着所有平台下载都是26MB吗？

不意味着。需要区分平台、版本、压缩包与解压程序。当前发布的Windows可执行文件元数据约39.1MB，而基准资料中的26MB描述来自另一套版本与文件口径。

### 29MB内存可以当成并发容量规划依据吗？

不能直接使用。它来自离线串行演示的PSS结果；真实页面回放中的内存规模不同。并发容量需要自己的负载证据，本篇没有进行容量或性能测试。

## 来源、许可与核对范围

自有代码采用MIT，字体和其他第三方材料保留各自条款；Context.dev品牌图片也不自动落入代码许可。本文没有采用官方品牌画面，封面复用已有合格浏览器主题图片，正文三图为原创静态示意。

固定阅读版本：`b19ecb0e0e1c3501ef0f910569a9e6e826faf8fb`。资料包括README、架构、性能、兼容性、平台支持与许可文档，npm启动器、发布元数据及部分作者结果文件。性能报告、历史兼容性提交、当前main和v0.1.12发布是不同的版本对象。

没有下载或执行发布二进制，没有构建浏览器、重跑基准、运行自动化、访问受限站点、开展安全审计，也没有安装或试跑模型、Agent。未下载或播放音视频。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Blood Browser offers a lightweight engine for page processing, but program size, crawl memory and protocol compatibility describe different things. Read their versions, workloads and limits before treating it as a Chrome replacement.

Context.dev publishes the project as `context-dot-dev/blood-browser`, with original code under MIT. Its documentation describes an engine written in Blood without Chromium inside. We reviewed commit `b19ecb0` and separate release/npm metadata on December 29, 2026.

https://github.com/context-dot-dev/blood-browser

https://bloodbrowser.context.dev/

This is a static review. No browser executable was downloaded or run, and no browser benchmark, model, agent or MCP experiment was performed. The performance results below are author reports, not independent measurements.

## Separate download size, program size and working memory

The benchmark document describes a 26.4 MB measured program and a 26.9 MB published program for that older build. A compressed download is another measurement. Our current release-metadata check found v0.1.12: its Windows executable is 39,072,768 bytes, about 39.1 MB, while Unix gzip assets are around 12.9–13.6 MB. We did not unpack or inspect these executables.

The README's 29 MB versus 1,011 MB crawl headline rounds a detailed PSS comparison of approximately 27.9 MiB versus 964 MiB. Neither number establishes a universal memory ceiling.

https://github.com/context-dot-dev/blood-browser/releases

![Compressed download, executable file and runtime memory are different measurements](../../assets/images/blood-browser-size-memory-compatibility-review-fig-01.jpg)

## What did the 933-page benchmark measure?

The reported 0.1.1 workload used a local offline fixture, serial processing, eight AMD EPYC cores and the median of three rounds, with a new browser each round. It was not 933 simultaneous Internet pages. The approximately 34-fold memory gap belongs to that workload and metric.

The separate 240-page offline replay used eight concurrent loads. Its HTML table reports peak memory around 2.1 GB versus 2.7 GB. The recordings are not included in the repository, so that workload cannot be fully reproduced from the repository alone.

Before interpreting a ratio, align workload, concurrency, output, metric and version. Do not combine favourable cells from tables that used different machines or tasks. We did not rerun any of them or attribute historical 0.1.1 figures to v0.1.12.

https://github.com/context-dot-dev/blood-browser/blob/b19ecb0e0e1c3501ef0f910569a9e6e826faf8fb/docs/BENCHMARKS.md

https://github.com/context-dot-dev/blood-browser/blob/b19ecb0e0e1c3501ef0f910569a9e6e826faf8fb/bench/results/final/demo/results.md

![Serial demo, real-page replay and an unverified application workload need separate interpretation](../../assets/images/blood-browser-size-memory-compatibility-review-fig-02.jpg)

## A protocol connection is not complete behavioural compatibility

CDP connects existing Playwright or Puppeteer clients; WebDriver serves Selenium; MCP provides another client interface. These integrations do not establish every Chromium behaviour.

The historical conformance report, measured on December 26 at `29e1a69b`, lists 99.39% for test262 variants and 71.01% for selected WPT testharness files. Their test units differ. They cannot form one overall compatibility score or a fresh validation of the current release.

The official limitations page also warns that some protocol requests can be acknowledged without their effect being applied, and a successful command can return a consent or error document. Migration therefore depends on required outcomes, not merely connecting a client. No client or compatibility suite was run for this article.

https://github.com/context-dot-dev/blood-browser/blob/b19ecb0e0e1c3501ef0f910569a9e6e826faf8fb/docs/CONFORMANCE.md

https://bloodbrowser.context.dev/docs/about/limitations

## What does the npm launcher provide?

The published 0.1.12 npm metadata requires Node 20 or newer and lists optional platform packages. The launcher locates and starts the matching native program. Using npx avoids manual Chrome/driver setup, but still involves package acquisition and local storage.

The following is an unexecuted documentation example:

```sh
npx -y @context-dot-dev/blood-browser@0.1.12 html example.com
```

Linux requires supported CPU instructions and glibc; Apple-silicon Macs have a native build. The Windows x64 CLI is experimental and requires AVX2. Its servers, CDP, WebDriver and MCP need WSL or Docker. The README suggests Docker for Intel Macs.

The Unix interface mappings include `blood-browser serve --cdp`, `blood-browser serve --webdriver` and `blood-browser mcp`. They are documented entry points, not deployments verified here.

https://github.com/context-dot-dev/blood-browser/blob/b19ecb0e0e1c3501ef0f910569a9e6e826faf8fb/docs/WINDOWS.md

## Begin with an output contract

Our proposed integration approach is to define a small contract for owned or explicitly authorized public documents before replacing a browser layer:

1. Specify the required output: text extraction, structured fields or visual fidelity.
2. Define what signals that the relevant content is ready.
3. Distinguish missing values, error documents and valid records, keeping their original URL and processing context.
4. Decide how unresolved results reach a person or remain on the existing browser path, rather than silently becoming successful data.

This is a design proposal, not an implemented crawler or measured reliability result. Reduced resource use matters within the range where the required output is actually delivered.

The project identifies itself as early and unaudited, including unaudited TLS, and advises against processing untrusted pages on machines with secrets. It does not play media or bypass bot blocking. No logins, payments, restricted sites, production credentials or bypass methods were used here.

https://github.com/context-dot-dev/blood-browser/blob/b19ecb0e0e1c3501ef0f910569a9e6e826faf8fb/docs/SUPPORT.md

![A proposed output contract connects required content, readiness conditions and review](../../assets/images/blood-browser-size-memory-compatibility-review-fig-03.jpg)

## FAQ

### Does ordinary page processing require a model?

No. Basic commands and script interfaces can work separately from a model. MCP and optional agent capabilities are additional integration layers. No model or agent client was connected in this review.

### Is every platform download 26 MB?

No. Version, platform, compression and unpacked size differ. Current Windows executable metadata is about 39.1 MB; the older benchmark's 26 MB description is a separate artifact measurement.

### Is 29 MB a concurrency-planning figure?

No. It describes a particular offline serial PSS workload. Other page workloads reported different memory use. No capacity or performance test was performed here.

## Sources and review limits

Original code is MIT; third-party material and brand imagery retain separate terms. The artwork here uses an existing qualified browser-themed image and three original static diagrams.

Sources include pinned README, architecture, benchmark/conformance/support/platform/license documents, npm-launcher text, release metadata and selected author-result files. Current main, the release, and historical benchmark/conformance revisions are distinct objects.

No binary download, installation, build, automation run, benchmark, model trial, agent execution, security assessment was performed. No audio/video was fetched or played.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
