---
title: "Knowledge Compiler：记忆可查，编译需Agent"
titleEn: "Knowledge Compiler: Local OKF Memory, Tested"
description: "Knowledge Compiler 将资料与会话整理为可查看的本地 Markdown 知识库，提供 OKF 校验、BM25 检索和 WebGL 图谱。验证72项测试与离线导出，区分文件抽取和智能体知识编译，说明格式通过仍不等于事实正确、存储不等于模型离线，以及谷歌组织仓库与官方支持产品之间的边界。"
descriptionEn: "Knowledge Compiler stores inspectable OKF memory in Markdown. We test local search and offline graph export, separating agent synthesis from file extraction."
wechatTitle: "Knowledge Compiler：本地记忆边界"
wechatDigest: "72项测试与离线图谱验证：抽取、知识编译、格式校验和模型调用是不同环节。"
pubDate: "2026-12-05"
updatedDate: "2026-12-05"
category: "Tech-News"
tags: ["agent memory", "knowledge graph", "agent skills", "OKF", "本地优先"]
heroImage: "../../assets/images/knowledge-compiler-okf-local-memory-offline-boundaries-banner.jpg"
lastPublishedAt: "2026-12-05T09:02:22Z"
---

> **一句话结论**：Knowledge Compiler 把原始资料、整理后的知识、来源和校验信息落到本地 Markdown，适合给 AI 助手保留可检查的项目记忆；文件抽取和图谱浏览可以离线，跨资料理解与知识编译仍由宿主智能体完成。

## 它是谁开源的，解决什么问题？

它是 GoogleCloudPlatform 组织下的 Apache-2.0 开源项目，提供 Python CLI、Agent Skills 和图谱工作台。本次固定版本 `1.3.2`、提交 `8d6e9e017b32199af958a52e3604a53d220b49c2`。README 同时明确：这并非 Google 官方支持的产品，不能把组织归属理解为托管服务或商业支持承诺。

仓库：https://github.com/GoogleCloudPlatform/knowledge-compiler
固定版本：https://github.com/GoogleCloudPlatform/knowledge-compiler/tree/8d6e9e017b32199af958a52e3604a53d220b49c2

它针对的场景很具体：项目材料散在幻灯片、文档、网页和长会话里，下一次换会话又得重新交代。与把全部原文反复塞进上下文不同，它希望保留一个小入口和按链接展开的知识库，让人和助手都能查看来源、修订与当前结论。

## “编译”包含哪几步？

最需要分清的是，`vault-extract` 不是一个能独立理解所有材料的知识模型。抽取脚本负责读文本、表格、备注及部分嵌入资源，并用 SHA-256 缓存跳过未变材料。之后的两遍分析与编译，由加载技能的智能体阅读材料、判断实体、概念、冲突和链接，再写入知识笔记。

| 环节 | 典型输入输出 | 本次核对的边界 |
|---|---|---|
| 抽取 | 文件或 URL → `raw/` 文本与资源 | PDF 另需可用解析器或宿主文件读取能力 |
| 分析与编译 | 原文、已有索引 → 来源摘要、实体与概念笔记 | 依赖智能体理解和实际工具权限 |
| 校验 | Markdown 与元数据 → 格式、链接和图谱问题 | 不能据此证明事实正确 |
| 查询与浏览 | 已有笔记 → 排名结果、关系图、阅读器 | 本地工具不等于模型端离线 |

`/distill-session` 用于回顾当前会话；跨会话记忆要成立，还需要把结论确实写入库，并让之后的助手知道入口在哪里。安装一套技能，不等于所有未来会话都会自动读全库。仓库的生命周期 hooks 默认关闭，启用与 Git 同步也应作为单独配置步骤。

![小M把抽取后的资料交给分析工位，再将有来源的笔记放入知识库](../../assets/images/knowledge-compiler-okf-local-memory-offline-boundaries-fig-01.png)

## OKF v0.3 让记忆多了什么？

Open Knowledge Format 规定了 Markdown、YAML 元数据、来源、状态与验证记录等约定。Google Cloud 在 2026 年 11 月 18 日介绍的 v0.3，强调相对路径互操作、知识包描述、扩展字段和与最新内容相匹配的信任等级；规范已迁至独立组织维护。

官方介绍：https://cloud.google.com/blog/products/data-analytics/introducing-okf-v0-3
规范仓库：https://github.com/open-knowledge-format/open-knowledge-format

一个值得保留的规则是：某人审核过旧版笔记，不代表智能体改写后的新版仍有人审背书。v0.3 只把不早于本次内容生成时间的验证记录计入当前信任等级；旧审核保留为历史。`deprecated` 与 `superseded_by` 则能指向替代结论，避免旧链接一下失效。

但元数据仍是需要维护的记录。格式检查通过，既不等于每条结论经过事实核验，也不等于“human-reviewed”由外部认证系统签发。本次原有测试覆盖了相关时间与信任计算逻辑，并没有替作者审核示例中的业务事实。

还有一个实际发现：主程序、示例库与根规则已使用 v0.3，但固定版本的部分 ingest 技能正文和协议仍写 v0.2，并出现旧 wikilink 写法。这不否定兼容能力，却说明接入时应明确目标版本并运行严格校验，不宜把任意一段模板当成最新规范。

对应技能原文：https://github.com/GoogleCloudPlatform/knowledge-compiler/blob/8d6e9e017b32199af958a52e3604a53d220b49c2/skills/ingest/SKILL.md

![小M把旧审核卡留在历史夹中，将改写后的笔记送回重新核验](../../assets/images/knowledge-compiler-okf-local-memory-offline-boundaries-fig-02.png)

## 本机验证了什么？

Mycelium Protocol 在 macOS 的 Python 3.12.14 环境运行了仓库原有的 4 个测试模块，加上官方提供的 socket 阻断离线测试，共 72 项通过。范围包括 BM25、OKF 一致性、知识修正和抽取边界；这是聚焦测试，没有宣称全仓测试全部通过或完成完整安全审计。

我们也直接运行了作者的公开示例库，保留命令输出与浏览器截图。没有拿私人知识库做测试，没有安装全局插件，也没有调用付费模型。

| 验证动作 | 实际结果 | 不能外推的结论 |
|---|---|---|
| `vault-lint --strict --json` | 32 个 Markdown 文件、21 个知识笔记，校验成功，未报坏链和孤点 | 不是上游独立验证器的复测，也不是事实核查 |
| BM25 查询 `BigQuery partition pruning` | 返回 10 条结果，首项是分区裁剪相关笔记 | 不代表模型回答正确率或多语言召回率 |
| 图谱 JSON 与 HTML 导出 | JSON 含 32 个节点、295 条边，成功生成独立 HTML | 节点含目录和原文，不能当成 32 条概念 |
| 断网浏览器打开导出文件 | 软件渲染的 Chrome 显示图谱和阅读面板，无外部请求、无页面错误 | 不是硬件帧率、万节点规模或移动端测试 |

复核使用的核心命令如下。这里直接调用仓库脚本，示例路径应替换为自己的克隆位置：

```bash
python3 scripts/vault_lint.py examples/starter-vault --strict --json
python3 scripts/vault_query.py "BigQuery partition pruning"   --vault examples/starter-vault --json
python3 scripts/vault_graph.py examples/starter-vault   --export /tmp/starter-graph.html
```

以上验证使用预编译好的示例库，不是一次真实 PDF/PPT 到知识库的端到端编译。我们没有测试 OCR、复杂排版恢复、长会话总结质量或跨会话任务成功率，不能用本地命令跑通来替代这些评测。

## “本地优先”和“60 帧”该怎样理解？

本地优先的价值在于文件可查看、可备份、可版本管理，图谱不需要另起云后端。CLI 的 BM25 查询也不依赖向量数据库服务。但宿主助手若调用云模型理解原文，相关内容是否出本机仍取决于那套助手的配置，而不是 Markdown 保存在哪里。

URL 抓取、上游规范检查和主动启用的远程 Git 同步也有网络边界。能在断网环境查询已经准备好的库，不等于所有输入、所有智能体和所有共享路径都离线。知识库还应当作项目资料审查，而不是把任何导入的文本自动提升为可执行指令。

README 把工作台描述为 60 FPS WebGL 图谱。本文只验证了独立 HTML 在软件渲染浏览器中的可用性，没有做受控帧率测试。不同设备、图规模、标签密度和布局状态都会影响表现，因此不把 60 FPS 写成保证值。

![小M把本地文件柜和图谱放在桌内，单独标出宿主模型与主动联网的出口](../../assets/images/knowledge-compiler-okf-local-memory-offline-boundaries-fig-03.png)

## 适合怎样开始用？

如果你已经有项目笔记、反复解释的约定和可公开测试的材料，它提供了一种可迁移的文件结构与工具组合。先用示例库理解来源、修订、查询和导出，再用一小份可核对材料完成抽取与编译，比一开始导入全部资料更容易判断增益。

我的判断是，它更接近“知识工程工具箱加智能体工作规程”：真正有用的部分是把材料、当前知识和审核历史拆开，并让新的助手找到入口。它不会因为多了一个漂亮图谱，就自动解决事实过时、漏读上下文或模型推理错误。

相关工具边界阅读：https://blog.mushroom.cv/blog/freehand-model-managed-context-bash-agent-harness/

## 常见问题

### 不用云模型也能运行吗？

已有库的校验、BM25 查询和图谱导出可以本地运行，本次也验证了断网导出浏览。新材料的语义分析与笔记编译需要宿主智能体完成；若要求完全离线，还需单独验证该智能体及模型配置。

### 支持 PDF 是否等于能准确识别全部图表？

不等于。PDF 抽取需要可用的解析器或宿主读取工具；图表理解还依赖视觉检查与编译过程。本次没有做真实 PDF、扫描件 OCR 或复杂图表的准确率评测。

### 谷歌仓库是否意味着官方支持产品？

不是。仓库位于 GoogleCloudPlatform 组织，采用 Apache-2.0 许可，但 README 明确声明它并非 Google 官方支持的产品。使用许可、项目归属与商业支持承诺应分别理解。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。归档的第三方代码与文档保留原 Apache-2.0 许可；概念封面和小M插图为独立创作。

<!--EN-->

> **TL;DR**: Knowledge Compiler keeps sources, curated knowledge and verification records in inspectable local Markdown. Its local search and graph tools can run offline, while semantic compilation still depends on the host agent and its model configuration.

## What is Knowledge Compiler?

This Apache-2.0 project lives under GoogleCloudPlatform and provides Python commands, portable agent skills and a graph workbench. We pinned version `1.3.2` at commit `8d6e9e017b32199af958a52e3604a53d220b49c2`. The README explicitly says it is not an officially supported Google product.

Repository: https://github.com/GoogleCloudPlatform/knowledge-compiler
Pinned source: https://github.com/GoogleCloudPlatform/knowledge-compiler/tree/8d6e9e017b32199af958a52e3604a53d220b49c2

Its intended use is preserving project knowledge that would otherwise disappear across long conversations and session changes. A compact entry point links to source summaries, concepts and entities, so an assistant can retrieve relevant knowledge without repeatedly uploading an entire document collection.

## What does compilation actually do?

The deterministic extractor reads supported files into raw text and assets, using SHA-256 caching for unchanged sources. It is not a standalone semantic model. The ingestion skill then asks the host agent to analyze sources and existing notes, identify claims or contradictions, and compile linked summaries and concepts.

| Layer | Typical responsibility | Boundary |
|---|---|---|
| Extraction | Files or URLs into raw text and resources | PDFs require an available parser or host reading tool |
| Agent compilation | Interpret sources and update knowledge notes | Depends on the agent, model and tool permissions |
| Validation | Check formatting, links and graph health | Does not establish factual truth |
| Retrieval and viewing | Rank stored notes and browse relationships | Local files do not prove local model inference |

The session-distillation skill can capture lessons from the active conversation. Future-session usefulness still requires saving those lessons and routing the next assistant to the vault. The lifecycle hooks are disabled by default; automatic Git synchronization is a separate opt-in configuration.

![Little M separates raw extraction, agent analysis and source-linked knowledge notes](../../assets/images/knowledge-compiler-okf-local-memory-offline-boundaries-fig-01.png)

## What does OKF v0.3 add?

The Open Knowledge Format specifies Markdown and metadata conventions for sources, state, verification and portability. Google Cloud's November 18, 2026 announcement describes v0.3 changes to paths, bundle descriptions, extensions and verification freshness. The specification now lives in an independent organization.

Official explanation: https://cloud.google.com/blog/products/data-analytics/introducing-okf-v0-3
Specification repository: https://github.com/open-knowledge-format/open-knowledge-format

A particularly useful rule distinguishes old human review from review of the current content. A verification contributes to the current trust tier only when it is no earlier than the latest meaningful generation timestamp. Earlier reviews remain history. Deprecated notes can point to replacements through `superseded_by`.

These fields are records that need maintenance, not an external certification of truth. Passing structural validation does not prove that a business claim was checked. Our focused tests exercise freshness and trust logic, rather than verifying the example vault's domain statements.

We also found documentation drift: the current program, starter vault and root rules support v0.3, while parts of the ingestion skill and protocol still describe v0.2 and older wikilink conventions. Explicitly choose the intended format and validate the output instead of treating every copied template as current.

Ingestion instructions: https://github.com/GoogleCloudPlatform/knowledge-compiler/blob/8d6e9e017b32199af958a52e3604a53d220b49c2/skills/ingest/SKILL.md

![Little M keeps an old review in history and sends rewritten knowledge back for verification](../../assets/images/knowledge-compiler-okf-local-memory-offline-boundaries-fig-02.png)

## What did we run locally?

On macOS with Python 3.12.14, Mycelium Protocol ran four original test modules plus the project's socket-blocking offline release gate: 72 tests passed. The selected coverage addresses BM25, OKF conformance, corrections and extraction hardening. It is neither the full repository suite nor a complete security audit.

We then used the public, precompiled starter vault directly. No private knowledge base, paid model or global plugin installation was involved.

| Check | Observed result | Limit |
|---|---|---|
| Strict CLI lint | 32 Markdown files and 21 knowledge notes; successful, without broken links or orphans | Not a rerun of the independent upstream validator or factual review |
| BM25 query | Ten results; the first matched BigQuery partition pruning | Not answer accuracy or multilingual recall |
| JSON and standalone HTML export | JSON contained 32 nodes and 295 edges | Nodes include catalogs and raw materials, rather than 32 concepts |
| Offline browser smoke | Graph and reader displayed in software-rendered Chrome, with no external requests or page errors | Not a hardware FPS, large-graph or mobile benchmark |

Reproducible commands from the cloned repository:

```bash
python3 scripts/vault_lint.py examples/starter-vault --strict --json
python3 scripts/vault_query.py "BigQuery partition pruning"   --vault examples/starter-vault --json
python3 scripts/vault_graph.py examples/starter-vault   --export /tmp/starter-graph.html
```

The sample is already compiled. We did not perform a complete real-document ingestion, OCR evaluation, complex-chart extraction study, long-session summarization evaluation or cross-session agent success experiment. Successful local commands do not substitute for those checks.

## Does local-first mean everything stays offline?

Inspectable files, backups and version control are useful properties. The bundled BM25 command also avoids requiring a vector-database service. However, a host assistant using a cloud model may transmit source text during analysis. That boundary depends on the host configuration, not the destination of the resulting Markdown.

Explicit URL extraction, upstream-spec checks and enabled remote Git synchronization are separate network paths. An offline query against an existing vault does not prove every input and sharing workflow is offline. Imported material should also remain project data for review, rather than automatically becoming trusted executable instructions.

The README advertises a 60 FPS WebGL workbench. Our browser smoke establishes basic offline usability in a software-rendered environment, not a controlled frame-rate result. Device, graph size, label density and layout state all matter; 60 FPS should not be treated as a universal guarantee.

![Little M separates the local vault and graph from the host model and explicit network paths](../../assets/images/knowledge-compiler-okf-local-memory-offline-boundaries-fig-03.png)

## Where is it useful?

For projects with recurring decisions, documents and handoff friction, this provides a portable storage convention plus local inspection tools. Start with the sample, then a small source whose facts can be checked. Evaluate whether extraction, synthesis and later retrieval preserve what your next session actually needs.

Our assessment is that this is a knowledge-engineering toolkit with agent operating instructions. Its strongest idea is separating source material, current knowledge and review history. A graph alone cannot guarantee that facts stay current, assistants read the right context or models reason correctly.

Related boundary review: https://blog.mushroom.cv/blog/freehand-model-managed-context-bash-agent-harness/

## FAQ

### Can it run without a cloud model?

Existing-vault linting, BM25 retrieval and graph export can run locally; our standalone export also opened in an offline browser. Semantic compilation of new material still requires a host agent. A fully offline setup needs separate validation of that agent and model.

### Does PDF support guarantee accurate chart understanding?

No. Parsing requires an available PDF backend or host reading tool, and visual understanding belongs to the subsequent inspection and compilation process. We did not evaluate real PDFs, scanned OCR or chart extraction accuracy.

### Is this an officially supported Google product?

No. It is an Apache-2.0 repository under GoogleCloudPlatform, but its README explicitly disclaims official Google product support. Licensing, repository ownership and a commercial support commitment are different properties.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted. Archived third-party code and documentation retain Apache-2.0 licensing. The conceptual cover and Little M illustrations are independent creations.
