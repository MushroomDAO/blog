---
title: "Ontology Anything：知识图谱有出处，还要验关系"
titleEn: "Ontology Anything: Provenance Needs Semantic Checks"
description: "Ontology Anything把多种输入抽取成符合schema、保留出处的实体与关系。本文核对Rust CLI与HTTP/gRPC服务，实际运行离线中文CSV、三种输出格式与缓存，并用一个工程师表格案例说明：verified和置信度1.0不等于原文证明了关系。"
descriptionEn: "Test Ontology Anything's offline CSV extraction, provenance and HTTP cache, and inspect why schema-valid verified edges still need semantic review."
wechatTitle: "Ontology Anything：有出处还要验关系"
wechatDigest: "离线表格与出处定位已跑通，但verified关系仍可能超出原文表达。"
pubDate: "2026-12-12"
updatedDate: "2026-12-12"
category: "Tech-News"
tags: ["知识图谱", "RAG", "Rust", "Ontology", "数据治理", "AI Agent"]
heroImage: "../../assets/images/ontology-anything-schema-provenance-knowledge-graph-guide-banner.jpg"
lastPublishedAt: "2026-12-12T05:11:40Z"
---
> **一句话结论**：Ontology Anything 能把抽取、schema 校验和出处定位接成一条管线；我们的离线测试也表明，关系有出处仍需要检查语义。

它把文档和媒体中的信息整理成实体与关系，供后续知识图谱使用。Goyo Drive 的开源仓库是 `gogoymh/ontology-anything`，代码采用 Apache 2.0，提供 Rust CLI、HTTP 和 gRPC 接口。

2026 年 12 月 12 日，我们固定提交 `e4c69a7e466f44643c89ba9fac4d21e98277798a`，在本机编译并运行离线测试。下面会分开说明项目的功能、我们实际跑通的部分，以及一个值得注意的关系生成案例。

官方仓库：https://github.com/gogoymh/ontology-anything

## 它在知识图谱流程中负责哪一段？

输入端可以接收文本、常见办公文档、图片、音频和视频。引擎先转换、分段，再走结构化解析或模型抽取，最后做实体合并、schema 校验与序列化。输出可以选择属性图 JSON、JSON-LD 或适配 auto-ontology-mcp 的格式。

schema 决定允许哪些类型、属性、关系端点及约束。`strict` 强调遵循给定模型，`hybrid` 可以附带建议扩展，`auto` 则允许推导 schema。无法通过部分检查的信息可以进入 `held`，并携带原因，方便后续复核。

provenance 用来回答“这条信息来自哪里”：文本字符范围、文档页码、幻灯片、工作表或媒体时间位置。具体定位能力取决于输入路径，不能把一种文本测试推及所有媒体。

它没有替你提供持久图数据库和查询工作台。图的存储、跨文档更新、权限和查询仍属于下游系统。无状态服务也不是完全没有运行状态：LRU 缓存、异步任务、临时磁盘文件都存在，只是这些不能替代持久知识库。

![小M把不同素材整理成带出处的小卡片，再交给下游图谱保存](../../assets/images/ontology-anything-schema-provenance-knowledge-graph-guide-fig-01.png)

## 我们实际跑通了什么？

本次没有提供云端模型密钥，也没有调用付费模型。我们运行了四个现有测试目标：`cli`、`api_http_grpc`、`plugin_strategy` 和 `e2e_multimodal`，合计 36 项通过。这些测试中的多模态和模型相关环节使用模拟提供者，不能当作真实音视频理解成绩。

此外，我们直接运行编译出来的二进制，做了以下检查：

| 检查 | 本次观察 |
|---|---|
| 官方 team.csv，strict + offline | 输出 11 个实体、8 条关系，AI 调用为 0 |
| 自建两行中文 CSV | 合并为 4 个实体、3 条关系，字符位置可回指实体名称 |
| 三种输出格式 | 均成功输出，保留 provenance 或定位信息 |
| 普通段落使用 offline | 明确拒绝需要模型的步骤 |
| 本地 HTTP 健康、就绪、策略接口 | 均返回 200 |
| 同一表格连续抽取两次 | 首次未命中缓存，第二次命中；均为 0 次 AI 调用 |

服务只绑定本机回环地址，检查后已停止。这是功能 smoke test，没有做负载、吞吐、峰值内存或真实多模态准确率测试。HTTP 首次请求因我们把参数名误写成 `schema` 而返回 400；改为接口要求的 `ontology_schema` 后成功，原始失败与修正记录都已保存。

## 为什么 verified 的关系仍可能超出原文？

我们给程序一张很小的表：

```csv
person,role,project,language,organization
林舟,工程师,知识地图,Rust,菌丝团队
林舟,工程师,证据索引,Rust,菌丝团队
```

schema 定义了 Person、Project、Organization 三种实体，以及 Person→Project 的 `LEADS`、Person→Organization 的 `WORKS_AT`、Project→Organization 的 `OWNED_BY` 关系。

在默认 `grounded_v17`、strict、offline 条件下，输出包含：

```text
林舟 ──LEADS──▶ 知识地图
林舟 ──LEADS──▶ 证据索引
```

其中一条关系的 `confidence` 为 1.0，provenance 的 `verified` 为 true，证据字段为“林舟 | 知识地图”。但输入只提供工程师身份与项目关联，没有明确表达他领导这两个项目。

源码中的表格关系匹配会检查 schema 中连接两种实体类型的候选关系。这让程序可以零模型调用地把表格变成边，也把一个重要前提交给了使用者：你给出的列与关系映射，是否确实表达了业务含义？

**这个案例说明，结构合法、来源可定位，与关系被原文语义支持，是不同层次的检查。** 它不是所有策略的普遍失败率，也不意味着每条 verified 关系都有问题；它是当前版本、这张表和这个 schema 下可复现的具体行为。

![小M用放大镜找到原文位置，却发现关系标签还需要另一个语义检查](../../assets/images/ontology-anything-schema-provenance-knowledge-graph-guide-fig-02.png)

我的建议是，字段只表达“参与项目”时，就定义贴合这个事实的关系；需要表达“领导”时，应有明确的负责人字段或证据。不要因为 schema 只允许一条边，就把它当成原始数据已经说出的事实。

这对后续 Agent 很重要。图中的错误关系会变成检索条件、负责人名单或自动化路由。带出处能让问题被追查，但不能撤销已经基于错误关系执行的动作。

## 如何从可检查的小输入开始？

先用仓库提供的表格与 schema 建立基线。以下安装命令固定本文检查的版本；我们本次使用的是任务目录中的编译产物，没有全局安装，也没有安装 Agent 插件。

```sh
cargo install --git https://github.com/gogoymh/ontology-anything \
  --rev e4c69a7e466f44643c89ba9fac4d21e98277798a --locked
ontology-anything doctor
```

进入对应版本的源码目录后，可以运行我们实际检查过的表格路径：

```sh
ontology-anything extract examples/team.csv \
  --schema examples/team.schema.yaml -m strict --offline
```

`--offline` 需要 schema，因为没有模型替你推导它。它适合确定性解析可处理的结构化内容，不能让普通段落、图片和视频自动获得离线理解能力。

选择一种最终输出格式，并在下游保留出处：

```sh
ontology-anything extract examples/team.csv \
  --schema examples/team.schema.yaml --offline -f json_ld -o team.json
```

部署 HTTP 时，请求中的 schema 字段是 `ontology_schema`。不要把健康检查成功或 `readyz` 返回 200 当作云端模型和每种输入格式都已验证可用；它们与一次完整抽取验收不是同一个测试。

对于新业务，我会先建立十几条人工确认的样本：哪些实体应该合并，哪些关系必须出现，哪些不应该出现，冲突该进入什么复核队列。再检查 `held`、关系方向和出处。只有这些约定稳定后，才值得批量接入材料。

## 本地 Rust 服务是否意味着数据不出机器？

默认配置接入 OpenRouter，非结构化内容与媒体可能进入外部模型。视频预处理还需要 ffmpeg。虽然提供者接口可扩展，但“可以接本地推理后端”不等于仓库已经附带了经过验证的本地多模态模型。

应把数据流分成两步验收：先确认文件转换、表格解析和输出能否在本地完成，再决定哪些剩余内容允许发送到模型端点。我们的零调用表格测试，只能证明这条具体路径没有调用模型。

README 的公开评测也需要保留边界：基准调优路径与自定义 schema 路径的表现不同，held-out 结果弱于开发中可见的测试集。它主动披露了自定义 schema 的关系 F1 约 0.25～0.30，不能把特定数据集上的“零 unsupported facts”写成任意业务输入都零幻觉。

同样，仓库中的部分运行时微基准使用确定性模拟提供者。缓存命中快，说明重复计算被跳过，并不说明真实多模态模型推理有同等速度。本次没有复测这些性能数字。

![小M先在小批样本上检查关系与出处，再把批准的结果送进持久图谱](../../assets/images/ontology-anything-schema-provenance-knowledge-graph-guide-fig-03.png)

## 常见问题

### 它是一个开箱即用的图数据库吗？

不是。它负责抽取、校验和输出，持久存储与图查询需要下游系统。运行缓存和临时任务不等于一套可长期查询的知识库。

### 没有模型 API 密钥能用吗？

可以使用适合确定性解析的离线结构化路径，并提供 schema。本文跑通了 CSV；普通段落需要模型时，offline 模式会明确拒绝。

### verified 为 true 可以直接进入自动化决策吗？

不能只看这个字段。我们的工程师表格案例生成了原文未明确陈述的领导关系；关键关系还需要业务语义验收、来源复核与适当的人工审核。

## 来源与验证范围

Mycelium Protocol 固定源码版本，保存了自建 CSV、schema、原始输出、HTTP 记录和可重跑脚本。36 项现有离线/模拟测试通过，实际 CLI 与本地 HTTP 表格路径通过；没有执行真实云模型、多模态语义质量、持久图数据库集成或性能基准。

源码关系匹配：https://github.com/gogoymh/ontology-anything/blob/e4c69a7e466f44643c89ba9fac4d21e98277798a/src/pipeline/grounded_v2/structured.rs

相关背景：企业数据本体与下游应用的区别，可参阅我们此前对 Helix Foundry 的分析：
https://blog.mushroom.cv/blog/helix-foundry-company-ontology/

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->
> **TL;DR**: Ontology Anything connects extraction, schema checks and provenance. Our offline tests also show why a traceable, schema-valid edge still needs semantic review.

Goyo Drive's Ontology Anything organizes information into entities and relations for downstream graph systems. The Apache 2.0 Rust project offers a CLI, HTTP and gRPC. We pinned commit e4c69a7e466f44643c89ba9fac4d21e98277798a on December 12, 2026, compiled it locally and separated actual offline behavior from model-dependent claims.

Repository: https://github.com/gogoymh/ontology-anything

## Which part of the graph pipeline does it cover?

The engine accepts documents and media, preprocesses them, extracts through deterministic or model-assisted paths, resolves entities and serializes the result. A supplied schema controls types, properties, endpoints and constraints. Strict, hybrid and auto modes differ in how that schema is enforced or extended. Some rejected candidates become held items with reasons.

Provenance answers where an item came from. Locator types depend on the input path; a successful text locator test does not establish correct timestamps or OCR across every medium. Persistent graph storage, queries, permissions and cross-document updates belong downstream. The service still has temporary job files and an LRU cache; those are not durable graph storage.

![Little M turns source materials into traceable cards before handing them to downstream graph storage](../../assets/images/ontology-anything-schema-provenance-knowledge-graph-guide-fig-01.png)

## What did we actually run?

Four upstream test targets passed: cli, api_http_grpc, plugin_strategy and e2e_multimodal, totaling 36 tests. Model-related and multimodal stages use mock providers. This does not measure real audio or image understanding.

We also directly exercised the compiled binary without a cloud API key:

| Check | Observation |
|---|---|
| Official team.csv, strict and offline | 11 entities, eight relations, zero model calls |
| Our two-row Chinese CSV | Four entities, three relations; entity character locators checked |
| Three serializers | Valid output retaining provenance or locator information |
| Offline prose | Explicit refusal when a model was required |
| Loopback HTTP health, readiness and strategies | 200 responses |
| Repeated table extraction | Cold request then cache hit, both with zero model calls |

The service was stopped after testing. We did not measure throughput, memory or real multimodal accuracy. Our first HTTP request used the wrong field schema and received 400; using the required ontology_schema field succeeded. Both attempts are retained.

## Why can a verified edge exceed what the input says?

Our fixture lists a person, an engineer role, two projects and an organization:

```csv
person,role,project,language,organization
林舟,工程师,知识地图,Rust,菌丝团队
林舟,工程师,证据索引,Rust,菌丝团队
```

The supplied schema contains Person, Project and Organization, with LEADS, WORKS_AT and OWNED_BY relations. Under the default grounded_v17 strategy in strict offline mode, the output includes LEADS edges from the engineer to both projects. One edge has confidence 1.0 and verified provenance, with the evidence field joining the person's name and project name. The input does not explicitly state project leadership.

The source's structured matching checks candidate relations connecting entity types. That enables zero-call table extraction while leaving an important assumption with the caller: do the columns and supplied relationship actually encode the intended business meaning?

![Little M locates the source but still has to inspect the meaning of the relationship label](../../assets/images/ontology-anything-schema-provenance-knowledge-graph-guide-fig-02.png)

This is a specific, reproducible behavior of our fixture, schema and pinned version. It is not a measured failure rate for all strategies. Structural validity, source traceability and semantic support are separate checks.

If a table only establishes project participation, name the relation accordingly. Require explicit responsibility evidence before labeling an edge as leadership. A wrong edge can later become an agent's routing rule or owner list. Provenance helps investigate that mistake; it does not prevent consequences by itself.

## How should a team start?

The following installation command pins the reviewed version. We used a private task-local build rather than installing globally or modifying agent plugins:

```sh
cargo install --git https://github.com/gogoymh/ontology-anything \
  --rev e4c69a7e466f44643c89ba9fac4d21e98277798a --locked
ontology-anything doctor
```

From a source checkout containing the examples, the tested table path is:

```sh
ontology-anything extract examples/team.csv \
  --schema examples/team.schema.yaml -m strict --offline
ontology-anything extract examples/team.csv \
  --schema examples/team.schema.yaml --offline -f json_ld -o team.json
```

Offline mode needs a schema because no model is available to induce one. It does not turn general prose or media understanding into a fully local model. For HTTP requests, the schema option is ontology_schema. Successful health probes do not validate every provider or modality.

Before bulk ingestion, build a small manually reviewed set with expected merges, required edges, prohibited edges and conflict handling. Inspect held items, direction and provenance. Define acceptance around the business statement, rather than only whether the serializer produced valid JSON.

## Does a local Rust service keep all data local?

The default non-structured path uses OpenRouter. Local processing and external inference should be evaluated separately. Extensible provider interfaces do not constitute a bundled, validated local multimodal model. Video preprocessing also depends on ffmpeg.

The README distinguishes benchmark-tuned extraction from arbitrary schemas and discloses weaker held-out performance. Its custom-schema relation F1 range of approximately 0.25–0.30 is particularly relevant to deployments. A zero unsupported-fact count on selected evaluation data is not a universal zero-hallucination guarantee.

Some runtime microbenchmarks use a deterministic simulated provider. A fast cached response shows that work was avoided, rather than establishing equivalent model inference speed. We did not rerun those performance measurements.

![Little M checks a small reviewed batch before sending accepted results into persistent graph storage](../../assets/images/ontology-anything-schema-provenance-knowledge-graph-guide-fig-03.png)

## FAQ

### Is this a complete graph database?

No. It extracts, checks and serializes. Persistent storage and queries require a downstream system; temporary cache and jobs are not a durable knowledge base.

### Can it work without an API key?

Yes, for supported deterministic structured paths with a supplied schema. We tested CSV. Offline mode explicitly refuses prose stages requiring a model.

### Is a verified edge ready for automatic decisions?

That field alone is insufficient. Our fixture produces leadership edges without explicit leadership statements. Important relationships need domain-specific semantic acceptance and appropriate review.

## Sources and verification scope

Mycelium Protocol retained the fixture, schema, outputs, HTTP records and rerunnable script. The 36 offline/mock tests and direct local CLI/HTTP table checks passed. No paid model inference, real multimodal semantic evaluation, persistent graph integration or performance benchmark was performed.

Structured matching source: https://github.com/gogoymh/ontology-anything/blob/e4c69a7e466f44643c89ba9fac4d21e98277798a/src/pipeline/grounded_v2/structured.rs

Related company-ontology background:
https://blog.mushroom.cv/blog/helix-foundry-company-ontology/

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
