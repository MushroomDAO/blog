---
title: "Omni for Mac：本地跨模态搜索与MCP边界"
titleEn: "Omni for Mac: Local Search and MCP Data Boundaries"
description: "Omni在Apple Silicon Mac上按含义检索文件及片段，并把同一索引提供给CLI、MCP和HTTP接口。本文静态核对格式支持、扫描件检索与可选OCR、模型下载大小和许可，区分应用本地处理与Agent后续数据去向，说明来源定位、索引新鲜度和工具权限的接入边界。"
descriptionEn: "A static review of Omni for Mac: cross-modal file search, passage locations, optional OCR, shared CLI/MCP access, model downloads, licensing and agent data boundaries."
wechatTitle: "Omni：本地搜索怎样接给Agent"
wechatDigest: "同一份本地索引连接桌面与智能体，先分清搜索、OCR、结果定位和数据去向。"
pubDate: "2026-12-30"
updatedDate: "2026-12-30"
category: "Tech-News"
tags: ["Omni for Mac", "macOS", "语义搜索", "MCP", "本地AI", "开源工具"]
heroImage: "../../assets/images/adapta-self-hosted-local-knowledge-base-guide-banner.jpg"
lastPublishedAt: "2026-12-30T07:17:40Z"
---

> **一句话结论**：Omni是按含义查找Mac本地文件与片段的应用，也把同一索引交给CLI和MCP；它的工程价值在于统一检索与来源定位，而本地索引、OCR转写和Agent后续处理仍有不同边界。

项目由hanxiao维护，仓库是 `hanxiao/omni-macos`。本次资料固定在提交 `ee192fa5c249fe8b4b48eb4394b7be7afda17a53`，读取日期为2026年12月30日，覆盖README、根许可证、CLI文档及OCR文档对功能范围的说明。

官方仓库：https://github.com/hanxiao/omni-macos

本文仅作静态资料核对：未安装或启动Omni，未下载模型或推理运行时，未索引个人文件、执行搜索、调用MCP工具、运行OCR或进行性能测试。下文的功能与资源数字来自作者说明，不是本机实测。

## Omni怎样补充Spotlight？

Spotlight擅长名称和词语匹配；Omni的定位是按内容含义寻找资料。记得“那段讲预算变化的讨论”，却不记得文件名时，语义检索提供了另一种入口。它并不要求用户彻底放弃关键词。

README列出的过滤条件包括文件类型、扩展名、目录、文件名和日期等。更实际的用法，是先用含义表达要找什么，再用已知范围缩小候选。语义相关与明确筛选条件可以一起使用。

作者列出的来源包括文件夹和Apple Photos图库或相册，格式覆盖文档、代码、图片、音频与视频。这里是支持范围清单，不意味着本次验证了每一种格式，也不意味着所有复杂文件都能得到相同程度的解析。

结果的价值不只在文件名。文档描述了PDF页码、代码行号、录音片段等位置，以及结果下方匹配的内容。幻灯片按页处理文本和渲染图，工作簿则按保留表头的行范围处理，结果可指向幻灯片或单元格区域。

![检索把含义相关的文件与片段列出，来源位置帮助回到原文，但不等于自动证明答案正确](../../assets/images/omni-macos-local-search-mcp-boundaries-guide-fig-01.jpg)

这些位置有助于复核：Agent得到“第几页、哪几行、哪个片段”，比只拿到一个文件路径更容易说明依据。不过，相关分数是检索信号，不是事实正确性的概率；命中一段文字，也不代表它足以回答整个问题。

## 扫描件检索和OCR为什么要分开看？

扫描PDF通常没有现成的文本层。README说明，索引中的扫描件可以按页面图像进行嵌入和检索，因此“搜到描述某个画面的页面”与“把页面逐字转写”是两种能力。

可选的OCR工作区使用 `jina-ocr-v1` 转成Markdown，并展示页面、Markdown源码和渲染结果。OCR文档明确说明，这个附加功能不在索引或搜索路径上，也不会在未请求时下载。

因此，不应把可选OCR的大模型下载量算成每位用户进行基础搜索都必须承担的前提。反过来，能按含义搜到扫描页，也不能推导出系统已经完整识别了每个数字、公式和表格单元格。

录音和视频也有类似区别。按内容意义找到片段，不等于获得完整逐字稿；对引文、数字或精确措辞的判断，仍要回到原始资料。本文没有测试转写、检索召回或引用准确率。

## 首次使用有哪些资源前提？

README要求Apple Silicon和macOS 14或以上，并说明首次启动需要下载模型，之后索引和搜索可在断网时工作。这不等于从安装开始就完全不需要网络。

| 组件 | README列出的下载量 | 是否属于基础搜索的统一前提 |
|---|---:|---|
| Nano嵌入模型 | 约0.4GB | 嵌入模型选项之一 |
| Small嵌入模型 | 约1.3GB | 另一个嵌入模型选项 |
| 声音组件 | 约0.8GB | 目录含录音或视频时按需下载 |
| OCR模型 | 约4.5GB | 可选转写功能 |
| Decision模型 | 约16.1GB | 另一项可选功能；文档面向32GB及以上内存的Mac |

这些是下载量，不是运行内存、索引大小或空闲磁盘的完整需求。尤其不能把Decision的32GB建议写成整个Omni应用的最低内存要求，也不能用Nano的0.4GB推断整套应用只占这么多资源。

项目还描述了GPU和可选Neural Engine路径。本文不采用任何速度或能耗数字作为独立结论：不同芯片、模型、文件类型和资料规模都可能影响体验，本次没有运行应用或相关基准。

许可也要分开读。根目录代码使用Apache 2.0；README说明模型权重使用上游Jina的CC-BY-NC-4.0许可，模型商业使用需向Jina确认。应用代码开源，不等于模型权重具有同样的商用授权。

## CLI、MCP和HTTP怎样共用同一索引？

CLI文档给出的设计是：工具接口由运行中的Omni应用提供，CLI调用应用，而不在命令行进程中再加载一份模型。必要时CLI还可能启动应用。所以它不是一套与桌面端无关的独立无模型搜索器。

MCP也有不同接法。命令启动的stdio入口把请求转给应用，并不要求打开TCP的HTTP服务；另一条接法则使用Serving设置中的HTTP与MCP端点。私有socket、stdio和HTTP是不同传输方式，不应混成“接MCP就必须开放网络端口”。

![桌面、命令行、stdio MCP与可选HTTP访问同一个应用拥有的索引；这是文档级概念图](../../assets/images/omni-macos-local-search-mcp-boundaries-guide-fig-02.jpg)

README列出了搜索、按文件读取、索引状态、OCR、图像标签和来源管理等工具。这意味着“有MCP接口”不等于“所有工具都只读”：添加、暂停和移除来源会改变索引管理状态。

对只需要查资料的助手，工程上应区分检索、读取和管理能力。另一个有用的接口是 `file_status`：它让调用方能够询问资料是否已经索引、是否为当前版本。但接口存在本身不是索引永远即时一致的证明。

本文建议把一次资料引用保存为“来源位置、所读文件版本或修改时间、索引状态、被采用的片段”。这是通用接入记录方式，不是声称项目已经实现了同名统一审计格式。

## 本地搜索是否意味着资料永远不出Mac？

作者声明，嵌入、OCR、索引与搜索在Mac上运行；网络用于模型下载、更新检查、关联Mac等功能，以及用户开启时的基准结果分享。本文没有做网络抓包、代码安全审计或离线行为验证。

这些本地处理描述，与外部Agent怎样使用搜索结果是两个问题。如果编程助手把读出的段落交给云端模型，资料仍可能离开Mac。共享一个本地索引，不能自动约束下游助手的服务和权限。

![源文件、Omni索引与外部Agent上下文分别有数据边界，本地处理不自动覆盖下游模型](../../assets/images/omni-macos-local-search-mcp-boundaries-guide-fig-03.jpg)

本地存储也值得纳入资料范围。README说明，搜索历史包含Agent发起的搜索，默认保留一个月；屏幕记录和剪贴板历史是自选功能，默认保留30天。它们不应被误解为安装后必然开启，但开启后会形成额外的本地资料。

因此，选型时需要同时回答：哪些目录或相册进入索引，哪些工具可以读取或管理它们，哪些结果允许进入助手上下文。这个边界应从实际资料权限和用途出发，而不是只依据“本地AI”四个字。

## 从Omni可以借鉴什么工程方法？

第一是把索引作为共享能力，而不是让每个客户端各建一份内容状态。这样桌面搜索、脚本与助手可以围绕同一组来源工作。它也意味着应用状态、来源更新和错误需要清楚地表达给各入口。

第二是把结果位置作为交付的一部分。文件级命中、页或行级片段、索引是否新鲜，分别回答不同问题。保留这些信息，比只给Agent一组相似度分数更方便追溯。

第三是把“找到相关资料”与“形成可信回答”分开。前者是Omni的检索职责，后者还需要读原文、处理上下文和判断依据是否足够。本文只确认公开文档中的产品设计，不把它写成已验证的隐私、正确率或性能保证。

相关本地知识库讨论：https://blog.mushroom.cv/blog/adapta-self-hosted-local-knowledge-base-guide/

## 常见问题

### Omni是否完全取代Spotlight和关键词？

不是这种定位。README将其描述为Spotlight的补充：按含义寻找资料，同时仍支持文件名、目录、类型和日期等条件。语义检索与精确范围筛选可以共同使用。

### 搜扫描PDF之前，是否一定要下载OCR模型？

按文档说明，不需要把两者绑定。扫描PDF页面可作为图像参与索引与搜索；可选OCR则负责转成Markdown，不在索引或搜索路径上。本次没有执行任何一种处理。

### 接入Claude、Cursor或Codex后，是否能保证全程离线？

不能仅据此保证。Omni本地处理索引与搜索，是作者的产品说明；下游助手可能使用云端模型。结果读取范围与后续发送位置需要在实际接入中分别确认，本文没有验证真实数据流。

固定版本README：https://github.com/hanxiao/omni-macos/blob/ee192fa5c249fe8b4b48eb4394b7be7afda17a53/README.md

CLI与传输说明：https://github.com/hanxiao/omni-macos/blob/ee192fa5c249fe8b4b48eb4394b7be7afda17a53/docs/CLI.md

OCR范围说明：https://github.com/hanxiao/omni-macos/blob/ee192fa5c249fe8b4b48eb4394b7be7afda17a53/docs/OCR.md

应用根许可证：https://github.com/hanxiao/omni-macos/blob/ee192fa5c249fe8b4b48eb4394b7be7afda17a53/LICENSE

封面复用已有合格的本地资料与电脑主题图片，不是Omni界面或本次运行环境；三张正文图为本文原创静态示意，未生成或运行模型，也未使用演示影音。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Omni searches Mac files and passages by meaning and shares one app-owned index with CLI and MCP clients. Its engineering value is unified retrieval with source locations; indexing, OCR and downstream agent processing still have separate boundaries.

hanxiao maintains `hanxiao/omni-macos`. This static review is pinned to commit `ee192fa5c249fe8b4b48eb4394b7be7afda17a53`, read on December 30, 2026. Sources are the README, root license, CLI documentation and the OCR document's scope statements.

Repository: https://github.com/hanxiao/omni-macos

We did not install or launch Omni, download models or inference runtimes, index personal files, execute searches, call MCP tools, run OCR or conduct performance tests. Features and resource figures below are author descriptions, not measurements from this review.

## How does Omni complement Spotlight?

Spotlight finds names and words; Omni's stated role is retrieval by content meaning. Remembering a discussion about budget changes without remembering its filename is a reason to try semantic retrieval. It does not require abandoning keywords.

The README lists filters for kind, extension, directory, filename and dates. Meaning can express the subject while known metadata narrows the candidates. Semantic relevance and explicit scope can work together.

Documented sources include folders and Apple Photos libraries or albums. Formats span documents, code, images, audio and video. This is a support list, not a validation of every format or a promise that all complex files are parsed equally well.

Results include locations such as PDF pages, source lines and recording segments, with a matching passage. Slides use text and rendered images; workbook processing retains headers with row ranges. Locations can identify a slide or cell region.

![Meaning-based retrieval returns files and passages with source locations, not automatic proof of an answer](../../assets/images/omni-macos-local-search-mcp-boundaries-guide-fig-01.jpg)

Locations help review. An agent receiving a page, line range or segment has more usable provenance than a path alone. A relevance score, however, is a retrieval signal rather than a probability of factual correctness. A matching passage may still be insufficient for the question.

## Why separate scanned-page search from OCR?

Scanned PDFs often lack an existing text layer. The README says their pages can be embedded and searched as images. Retrieving a page by its visual meaning is therefore different from transcribing it word for word.

The optional OCR workspace uses `jina-ocr-v1` to produce Markdown and displays the source page, Markdown and rendered output. Its documentation explicitly places this optional component outside the indexing and search path, with no download until requested.

The OCR download should not be presented as mandatory for every basic search user. Conversely, retrieving a scanned page does not establish complete recognition of every number, formula or table cell.

Audio and video need the same care: finding a relevant segment does not establish a complete verbatim transcript. Exact wording and numbers still require consulting the original material. We did not test transcription, recall or citation accuracy.

## What resources does the documentation require?

The README specifies Apple silicon and macOS 14 or later. Models are downloaded initially; indexing and search can then work without a network connection. That does not mean initial installation requires no network.

| Component | Documented download | Role |
|---|---:|---|
| Nano embedding model | About 0.4GB | One embedding option |
| Small embedding model | About 1.3GB | Another embedding option |
| Sound component | About 0.8GB | Downloaded when a folder contains a recording or video |
| OCR model | About 4.5GB | Optional transcription |
| Decision model | About 16.1GB | Separate optional feature, documented for Macs with at least 32GB memory |

Download sizes are not runtime memory, index size or complete free-disk requirements. The Decision guidance is not an overall minimum-memory requirement for Omni. Likewise, the Nano download does not establish the total application footprint.

The project describes GPU execution and an optional Neural Engine path. We adopt no independent speed or energy conclusion: chip, model, file type and collection size matter, and no app or benchmark was run here.

Licensing is separate as well. The application root license is Apache 2.0; the README says upstream Jina weights use CC-BY-NC-4.0 and directs commercial model users to Jina. An open-source application license does not provide identical commercial permission for its models.

## How do CLI, MCP and HTTP share the index?

The CLI document says the running app owns the tools. The command-line process calls the app rather than loading another model itself, and may start the app when needed. It is not a separate model-free headless indexer.

There are different MCP transports. The command-launched stdio entry forwards requests to the app without requiring the TCP HTTP service. Another path uses the Serving configuration's HTTP and MCP endpoints. A private socket, stdio and HTTP should not be conflated into a requirement to open a network port for all MCP use.

![Desktop, CLI, stdio MCP and optional HTTP use one app-owned index; a documentation-level concept diagram](../../assets/images/omni-macos-local-search-mcp-boundaries-guide-fig-02.jpg)

The README lists search, file reading, index status, OCR, image tagging and source management. An MCP interface is therefore not automatically read-only: adding, pausing and removing sources changes index-management state.

An assistant needing retrieval should distinguish search, reading and management capabilities. The documented `file_status` tool also lets callers ask whether material is indexed and current. Its existence does not prove instantaneous index consistency.

We propose retaining source location, file revision or modification time, index status and the adopted passage with a citation. This is a general integration record, not a claim that Omni implements one unified audit schema with these names.

## Does local search mean data never leaves the Mac?

The authors say embedding, OCR, indexing and search run locally. Documented network uses include model downloads, update checks, Linked Macs and opted-in benchmark sharing. We did not capture traffic, audit security or validate offline behavior.

That local-processing description is separate from what an external agent does with a result. An assistant can pass a retrieved passage to a cloud model. Sharing a local index does not automatically constrain downstream services and permissions.

![Source files, the Omni index and external agent context have separate data boundaries](../../assets/images/omni-macos-local-search-mcp-boundaries-guide-fig-03.jpg)

Local retention also matters. The README says search history includes agent searches and defaults to one month. Screen recording and clipboard history are opt-in features with 30-day default retention. They are not necessarily enabled by installation, but create additional local material when used.

Selection therefore needs three answers: which folders or albums are indexed, which tools may read or manage them, and which results may enter an assistant's context. Those decisions should follow the actual purpose and data permissions rather than the label “local AI.”

## What engineering methods are transferable?

Treat the index as a shared capability rather than letting each client maintain a separate content view. Desktop search, scripts and assistants can then work from common sources, while application state, updates and errors need clear expression across interfaces.

Make location part of delivery. File matches, page or line passages and index freshness answer different questions. Retaining them makes results more traceable than a list of similarity scores alone.

Finally, separate relevant retrieval from a trustworthy answer. Omni handles retrieval; reading originals, interpreting context and deciding whether evidence is sufficient remain additional work. This review confirms documented product design, not independent privacy, accuracy or performance guarantees.

Related local-knowledge discussion: https://blog.mushroom.cv/blog/adapta-self-hosted-local-knowledge-base-guide/

## FAQ

### Does Omni replace Spotlight and keywords entirely?

The README presents it as a complement. Semantic retrieval works alongside filename, directory, kind and date filters. Meaning and precise metadata constraints can be combined.

### Is the OCR model required before searching scanned PDFs?

The documentation separates them. Scanned pages can participate as images in the index and search; optional OCR produces Markdown outside that path. Neither operation was executed in this review.

### Does connecting Claude, Cursor or Codex guarantee an offline workflow?

No. Local indexing and search are the author's product description; downstream assistants may use cloud models. Reading scope and subsequent destinations need separate consideration. We did not validate live data flows.

Pinned README: https://github.com/hanxiao/omni-macos/blob/ee192fa5c249fe8b4b48eb4394b7be7afda17a53/README.md

CLI and transports: https://github.com/hanxiao/omni-macos/blob/ee192fa5c249fe8b4b48eb4394b7be7afda17a53/docs/CLI.md

OCR scope: https://github.com/hanxiao/omni-macos/blob/ee192fa5c249fe8b4b48eb4394b7be7afda17a53/docs/OCR.md

Application root license: https://github.com/hanxiao/omni-macos/blob/ee192fa5c249fe8b4b48eb4394b7be7afda17a53/LICENSE

The cover reuses qualified local-document-and-computer artwork, not Omni's interface or our runtime environment. Three original static diagrams explain the article; no model generation, model execution or demo audiovisual material was used.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
