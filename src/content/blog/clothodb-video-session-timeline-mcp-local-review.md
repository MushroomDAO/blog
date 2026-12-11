---
title: "ClothoDB：让视频搜索沿时间线回到原片"
titleEn: "ClothoDB: Search a Video Timeline and Replay the Source"
description: "ClothoDB 把文件与直播片段追加到 Session 时间线，用 SQLite 检索标注，再回到原始视频。本文实测五秒素材、幂等上传、冲突处理与 MCP 回源，拆清保存进度、索引进度和视觉问答的边界。"
descriptionEn: "Test ClothoDB's local video timeline, idempotent uploads, note search and MCP source links, with clear limits for sampled-frame AI answers and live capture."
wechatTitle: "ClothoDB：视频搜索怎样回到原片"
wechatDigest: "实测五秒素材的追加、标注检索与原片回放，拆清视频数据库和视觉模型的分工。"
pubDate: "2026-12-11"
updatedDate: "2026-12-11"
category: "Tech-News"
tags: ["AI", "Open Source", "MCP", "Video", "Database"]
heroImage: "../../assets/images/clothodb-video-session-timeline-mcp-local-review-banner.jpg"
lastPublishedAt: "2026-12-11T05:13:48Z"
---

> **一句话结论**：ClothoDB 把持续追加的视频、人工标注与模型描述放在同一条时间线上，价值在于让检索结果回到原片；当前版本适合本机单用户原型，不能把候选时间段当作逐帧验证的答案。

ClothoDB 帮你把分散的视频整理成可以继续增长、可以搜索、可以回放来源的录制会话。它由 StreamingTelligence Lab 开源，仓库为 StreamingTelligence/ClothoDB，代码采用 Apache-2.0；本次核对的 Python 包 clothosdb 为 0.3.0，固定提交 95dad7e5183522b7ad6af0effc2e71074ede27d0。

它值得关注的地方，是“搜到一句描述”之后还能找到对应的素材。模型负责看懂画面，数据库负责保存原片、时间关系和处理状态，两者的分工比一个演示里的问答效果更影响后续剪辑与复核。

## Session 时间线怎样连接多个文件？

文件夹通常回答“视频放在哪里”。ClothoDB 的 Session 还回答“这段素材位于本次录制的哪一段时间”。先追加两秒视频，再追加三秒视频，两个 chunk 对应 `[0,2000)` 和 `[2000,5000)` 毫秒区间。区间左闭右开，第二段从第一段结束处开始。

这里的时间是相对于 Session 起点的素材时间，不是摄像机拍摄的 UTC 时间。当前格式不表示断流间隙、重叠轨道或多机位同步。因此，把两台摄像机的文件依次追加，只会形成顺序拼接，不会自动按真实拍摄时间对齐。

同样要区分 Session 时间与文件内时间。搜索命中 Session 的第 2 秒时，第二个文件应从自身第 0 秒开始播放。直接把全局时间写进局部播放器，会把跳转位置算错。

![小M把两段素材接到同一时间线上，再从全局时间找到局部原片](../../assets/images/clothodb-video-session-timeline-mcp-local-review-fig-01.png)

## “已保存”和“已可搜索”为何是两回事？

视频保存与模型分析是两条不同速度的路径。ClothoDB 用两个字段把这个差异暴露出来：

| 字段 | 表示什么 | 不能据此推出什么 |
| --- | --- | --- |
| media_committed_until_ms | 原始媒体已经提交到哪里 | 模型已经理解了全部内容 |
| searchable_until_ms | 从起点开始连续完成分析的范围 | 后面的人工标注也都无法检索 |

后台默认按每秒一帧采样，视频片段内分析窗口最长默认三十秒。分析结果进入 SQLite，保留模型及版本信息；文字检索使用 FTS5，并有子串回退。当前不是向量或混合检索，也不是持久保存整场录制的模型记忆。

人工标注不必等模型。我们未配置密钥时，媒体已经保存到 5000 ms，连续分析水位仍为 0，两个任务处于 blocked；但包含 SMPTE 的人工标注可以立即搜到。若把水位理解成“整个数据库能不能查”的单一开关，界面和上层 Agent 都容易误报。

![小M分别读取素材保存位置与模型索引位置，人工标注走独立检索路径](../../assets/images/clothodb-video-session-timeline-mcp-local-review-fig-02.png)

## 我们实际跑通了哪些步骤？

在独立 Python 3.12 环境、本机 FFmpeg 与 FFprobe 下，我们启动了只监听 127.0.0.1 的真实 API，清除了两个模型服务的密钥环境变量，生成两秒测试图与三秒彩条视频。

| 检查 | 实际观察 |
| --- | --- |
| 连续追加 | 两段形成 0–2000、2000–5000 ms，Session 总长五秒 |
| 同键同内容重试 | 返回同一个 chunk ID，没有多出第三段 |
| 同键换内容 | HTTP 409 |
| 使用过期起点追加 | HTTP 409 |
| 人工标注检索 | SMPTE 命中第二段 2000–5000 ms |
| 原片回源 | 下载文件 SHA-256 与上传的 bars.mp4 一致 |
| 无密钥视觉问答 | HTTP 503，未生成虚构答案 |
| MCP 桥接 | 时间范围查询与标注搜索返回同一原片的 download_url |

桌面 Chromium 中，点击 SMPTE 标注后播放器选择了 bars.mp4，文件内时间为 0，Session 时钟显示 00:02 / 00:05，未出现页面脚本错误。这只验证了该跳转场景，不是移动端或整套界面验收。

MCP 检查使用官方 Python SDK 的进程内客户端连接项目 MCP 服务，后端调用真实本地 HTTP API；没有把 HTTP 替换成假返回，也没有连接 Claude Code 等外部编辑器做全链路验证。

仓库的 17 项测试也全部通过。不过其中模型适配与部分 MCP 测试使用替身，不应据此宣称 Kairos、Qwen 或真实摄像头都已实测。本次未调用付费或远程视觉模型，没有测长时间直播、吞吐量或跨机器访问。

## 如何先复现一个不依赖模型的工作流？

先建立独立环境，固定研究版本，并指定单独的数据目录：

```bash
git clone https://github.com/StreamingTelligence/ClothoDB.git
cd ClothoDB
git checkout 95dad7e5183522b7ad6af0effc2e71074ede27d0
python3 -m venv .venv
.venv/bin/python -m pip install -e .
export CLOTHOSDB_DATA_DIR="$PWD/.local-data"
.venv/bin/uvicorn clothosdb.api:app --host 127.0.0.1 --port 8765
```

另开终端，在仓库目录执行官方示例：

```bash
.venv/bin/python examples/first_session.py
```

示例会通过 FFmpeg 生成两段素材，追加到同一 Session，再写入并检索人工标注。运行前需确保 ffmpeg 和 ffprobe 已在 PATH 中。本次自定义检查使用 18765 端口，检查脚本同步修改了 API 地址；上面保留的是官方示例默认端口。

上层集成应保留两个约束：`expected_start_ms` 用于检查写入起点是否仍然有效，`Idempotency-Key` 配合文件哈希处理重试。同一 Session 内，同键同字节返回原记录，同键不同字节产生冲突；省略键会被视为新的追加。不能用“网络失败就再传一次”的逻辑代替幂等设计。

接入 MCP 时先启动 API，再让编辑器启动 `clothosdb.mcp_server`。`get_timeline` 返回时间范围内的 chunk 与原片下载链接，`search_media` 搜描述和标注，`query_session` 才调用视觉问答。工具存在不代表模型已配置；判断连接状态应看 `/healthz` 的 model_configured，而不是只看模型显示名称。

![小M从搜索结果卡片取回原片，对照画面后再决定剪辑](../../assets/images/clothodb-video-session-timeline-mcp-local-review-fig-03.png)

## 视觉问答和直播现在有哪些边界？

配置 Kairos v2 或支持图像的 Qwen 模型后，问答会读取采样帧。证据字段区分检索选中的候选区间 indexed_candidate，以及未命中检索时提供采样帧的片段 sampled_context。默认问题最多使用 120 帧，达到采样上限会进一步降采样。

这类证据适合缩小复核范围，不等于模型对区间内每一帧都作了验证。短暂动作可能落在采样间隔之间，命中的场景描述也可能与问题只部分相关。剪辑决策应回到原片确认，不能把候选窗口当成精确剪辑点。

直播输入支持 RTSP、RTMP、HLS 和 HTTP 路径，由 FFmpeg 形成约十秒一段的媒体再追加。这描述的是分段提交机制，不是已经测得十秒端到端延迟。当前直播状态保存在进程内，服务重启后需要重新连接，也没有自动断流重连。需要长期无人值守采集时，恢复、背压和重试策略仍需单独评估。

## 适合把它放在什么位置？

我的判断是：先把 ClothoDB 放在素材接入与编辑器之间。它统一片段身份、时间范围和来源，能让 Agent 少猜一次“这个描述到底指哪个文件”。先用人工标注跑通来源链，再逐步加入模型描述，是更容易定位问题的接法。

这个版本是没有账号认证的本机单用户服务，Workspace 是项目分组，不是权限隔离。先按文档使用本地监听方式。备份时也不能只复制 SQLite：可回放的备份需要数据库和原始媒体文件，缩略图、采样帧则可以重新生成。当前磁盘格式版本为 v3，尚无正式可移植导入导出格式，不能把运行目录当成已经稳定的交换协议。

Apache-2.0 覆盖仓库代码，托管模型调用及商标使用另有要求。把本地存储与外部模型服务的成本、数据流向分开核算，才能判断它是否适合自己的素材。

## 常见问题

### 不配置模型密钥，也能使用 ClothoDB 吗？

可以保存素材、浏览时间线、添加人工标注并检索标注。本次无密钥链路已验证；自动画面描述和视觉问答需要配置模型，不能把笔记检索演示当成模型理解能力。

### 它是视频向量数据库或完整剪辑软件吗？

当前实现是 Session 视频存储、SQLite 文本检索与采样帧问答的组合。语义或混合检索、逐帧精确导出尚未实现，不能据 MCP 接口推断已有完整自动剪辑能力。

### 搜索结果给出的时间就是精确剪辑点吗？

不是。它可能是描述命中的候选窗口或供模型采样的片段。应使用原片链接回放确认，并区分 Session 全局时间与文件内偏移。

来源：

https://github.com/StreamingTelligence/ClothoDB

https://github.com/StreamingTelligence/ClothoDB/tree/95dad7e5183522b7ad6af0effc2e71074ede27d0

https://streamingtelligence.com/products/clothodb

https://github.com/StreamingTelligence/ClothoDB/blob/95dad7e5183522b7ad6af0effc2e71074ede27d0/docs/architecture.md

https://github.com/StreamingTelligence/ClothoDB/blob/95dad7e5183522b7ad6af0effc2e71074ede27d0/docs/storage-format.md

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: ClothoDB organizes appended video, annotations and model descriptions on one Session timeline, so search can lead back to original footage. Version 0.3.0 is a local single-user prototype; candidate evidence is not frame-by-frame verification.

ClothoDB turns separate clips into a recording Session that can grow, be searched and retain its source files. StreamingTelligence Lab publishes its code under Apache-2.0. We examined commit 95dad7e5183522b7ad6af0effc2e71074ede27d0 of StreamingTelligence/ClothoDB, whose Python package is named clothosdb, version 0.3.0.

Its useful architectural choice is to separate media custody from interpretation. Models describe sampled footage; the storage layer preserves source identity, ordering, intervals and processing state.

## How does a Session connect files?

Append a two-second clip followed by a three-second clip. Their half-open intervals are `[0,2000)` and `[2000,5000)` milliseconds. These are offsets from the Session start, not UTC capture timestamps.

The current format does not represent stream gaps, overlapping tracks or synchronized cameras. Appending clips from two cameras therefore concatenates them; it does not align their capture times.

Session time and file-local time also differ. A match at Session second two should open the second file at its own second zero. Applying the global offset directly to the local player would select the wrong moment.

![Little M joins two clips on a timeline and maps a global offset back to its source](../../assets/images/clothodb-video-session-timeline-mcp-local-review-fig-01.png)

## Why separate saved media from searchable scenes?

`media_committed_until_ms` marks committed media, while `searchable_until_ms` marks the uninterrupted range of completed analysis from the beginning. They can advance at different rates.

Background analysis defaults to one sampled frame per second and windows of up to thirty seconds within a video chunk. SQLite stores descriptions with model provenance. Search uses FTS5 and substring fallback; it is not currently vector or hybrid retrieval, nor durable whole-Session model memory.

Human annotations do not have to wait. In our no-key run, media reached 5000 ms, analysis remained at zero and both jobs were blocked, yet a note containing SMPTE was searchable immediately. The analysis watermark is not a universal switch for all retrieval.

![Little M compares the media and analysis positions while notes remain separately searchable](../../assets/images/clothodb-video-session-timeline-mcp-local-review-fig-02.png)

## What did we actually verify?

We used an isolated Python 3.12 environment, FFmpeg and FFprobe, and a real loopback HTTP server with both model-provider keys removed from its environment. We generated two seconds of test footage and three seconds of color bars.

| Check | Observed result |
| --- | --- |
| Sequential append | Intervals 0–2000 and 2000–5000 ms |
| Same key and bytes | Same chunk ID; no third chunk |
| Same key, different bytes | HTTP 409 |
| Stale expected start | HTTP 409 |
| Human-note search | SMPTE matched the second interval |
| Source retrieval | Download SHA-256 matched the uploaded bars.mp4 |
| Visual question without a key | HTTP 503, without a fabricated answer |
| MCP bridge | Timeline and search returned the same source download_url |

In desktop Chromium, selecting the SMPTE note opened bars.mp4 at file-local time zero while the Session clock showed 00:02 / 00:05, with no page-script errors. This verifies that navigation case, not mobile behavior or a full UI audit.

The MCP check used the official SDK's in-process client against the project's MCP server and its real local HTTP backend. We did not mock that HTTP connection. We also did not connect an external editor such as Claude Code.

All 17 upstream tests passed. Some model and MCP tests use substitutes, so that result does not establish real Kairos or Qwen performance. We made no remote visual-model calls and did not benchmark long-running capture, throughput or cross-machine access.

## How should you start without a model?

Create an isolated environment and pin the version. FFmpeg and FFprobe must be available on PATH.

```bash
git clone https://github.com/StreamingTelligence/ClothoDB.git
cd ClothoDB
git checkout 95dad7e5183522b7ad6af0effc2e71074ede27d0
python3 -m venv .venv
.venv/bin/python -m pip install -e .
export CLOTHOSDB_DATA_DIR="$PWD/.local-data"
.venv/bin/uvicorn clothosdb.api:app --host 127.0.0.1 --port 8765
```

Run `.venv/bin/python examples/first_session.py` in a second terminal. The official example generates the two clips, appends them and searches a human note. Our extended checks used port 18765 and updated the client address accordingly; the example defaults to 8765.

Preserve both write contracts in integrations. `expected_start_ms` detects a stale append position. Within a Session, `Idempotency-Key` plus the content hash makes retries return the existing chunk; different bytes under the same key conflict. Omitting a key makes each request a new append.

Start the API before the MCP process. `get_timeline` returns chunks and source links, `search_media` searches indexed text and notes, and `query_session` calls the visual model. Tool availability is not evidence that a model is configured: inspect `model_configured` in `/healthz`, rather than relying on a display name.

![Little M retrieves a source clip from a result card before deciding what to edit](../../assets/images/clothodb-video-session-timeline-mcp-local-review-fig-03.png)

## What are the current visual and live-capture limits?

Visual questions require Kairos v2 or an image-capable Qwen model. Evidence distinguishes indexed candidate windows from the source chunks that supplied sampled frames when search finds no match. Questions use up to 120 frames by default, with further downsampling when capped.

A candidate window narrows review; it does not prove every frame was checked. Brief actions may fall between samples. Review the original footage before treating a window boundary as an edit point.

RTSP, RTMP, HLS and HTTP live sources are captured through FFmpeg in roughly ten-second segments. That is a commit strategy, not a measured ten-second end-to-end latency. Capture state is in memory, requires reconnection after restart and has no automatic source reconnect. Recovery, backpressure and retry behavior need separate evaluation for unattended recording.

## Where does it fit in an editing workflow?

Place ClothoDB between capture and the editor. Its source identities and intervals reduce ambiguity about which clip a description refers to. Establish the source-retrieval path with human notes first, then add model descriptions incrementally.

This release has no account authentication. Workspaces group projects rather than isolate access, so follow its local-only deployment model. A playable backup needs both SQLite and original media; samples and thumbnails can be regenerated. Disk format v3 is an internal implementation, with no portable export/import format yet.

The repository's Apache-2.0 license covers code; hosted model access and trademarks have separate conditions. Evaluate local storage and external inference as distinct dependencies and costs.

## FAQ

### Can I use ClothoDB without a model key?

Yes: storage, timeline browsing, human annotations and note search work without one. We verified that path. Automatic scene descriptions and visual answers require a configured model.

### Is this a video vector database or a complete editor?

The current implementation combines Session media storage, SQLite text retrieval and sampled-frame questions. Semantic or hybrid retrieval and frame-accurate export remain future work. MCP tools do not imply a complete automatic editing system.

### Are returned timestamps precise edit points?

No. They identify candidate windows or chunks used for sampling. Follow the source link, confirm the event and distinguish Session offsets from file-local playback time.

Sources:

https://github.com/StreamingTelligence/ClothoDB

https://github.com/StreamingTelligence/ClothoDB/tree/95dad7e5183522b7ad6af0effc2e71074ede27d0

https://streamingtelligence.com/products/clothodb

https://github.com/StreamingTelligence/ClothoDB/blob/95dad7e5183522b7ad6af0effc2e71074ede27d0/docs/architecture.md

https://github.com/StreamingTelligence/ClothoDB/blob/95dad7e5183522b7ad6af0effc2e71074ede27d0/docs/storage-format.md

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
