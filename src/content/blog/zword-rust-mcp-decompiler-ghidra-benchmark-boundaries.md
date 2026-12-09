---
title: "Zword：让Agent读二进制，速度之外还要看什么？"
titleEn: "Zword: An Agent Decompiler Beyond the Speed Claims"
description: "Zword 是用 Rust 编写、原生提供 MCP 的逆向分析工具。本文核对官方源码、历史速度基准与当前证据状态，并检查本地 ARM64 小程序，说明函数定位、伪代码与引用能提供什么，以及为何不能仅凭速度宣布替代 Ghidra。"
descriptionEn: "Zword brings Rust decompilation to MCP agents. Review its benchmark limits, local ARM64 checks, evidence trails and practical boundaries before replacing Ghidra."
wechatTitle: "Zword：Agent读二进制，别只看速度"
wechatDigest: "核对历史基准与当前证据，再看Rust反编译工具如何通过MCP帮助Agent分析程序。"
pubDate: "2026-12-09"
updatedDate: "2026-12-09"
category: "Tech-News"
tags: ["Rust", "mcp", "claude code", "逆向工程", "反编译", "Zword"]
heroImage: "../../assets/images/zword-rust-mcp-decompiler-ghidra-benchmark-boundaries-banner.jpg"
lastPublishedAt: "2026-12-09T13:19:42Z"
---

> **一句话结论**：Zword 把二进制分析做成了供 Agent 查询的本地 CLI 与 MCP 服务，值得从小样本试用；但历史基准的“快”和“零失败”有明确口径，不能据此推断当前版本能完整替代 Ghidra。

## Zword 是什么？

Zword 是一个帮助智能体读取已编译程序、定位函数并生成 C 风格伪代码的逆向分析工具。官方仓库为 `sai2fast/zword`，采用 Apache-2.0；第三方组件仍遵循各自许可与声明。

仓库：https://github.com/sai2fast/zword

它提供两个可执行文件：`zword` 面向终端和脚本，`zword-mcp` 面向支持 MCP 的客户端。当前审阅版本是 0.2.0，源码固定在 `24029b7d2c623d146787175b11e796810cbe82f4`。编译后的工具不依赖 JVM 或 Python 运行时；从源码构建仍需要 Rust 和 C 链接器。

素材里“让 Claude Code 研究应用怎样工作”的方向是成立的：Agent 可以先找函数、看谁调用它、追踪字符串，再读取伪代码与证据。但这些查询为推理提供材料，不会自动保证模型对应用的解释正确。

![小M把机器字节送入分析工具，再拿着带证据的小纸条阅读函数](../../assets/images/zword-rust-mcp-decompiler-ghidra-benchmark-boundaries-fig-01.png)

## 为什么不能把速度图直接读成替代结论？

官方 README 展示了两组容易混用的数据。一组是在 8 个二进制上的历史对比，Zword 总耗时约 61 秒、Ghidra 约 39 分钟。另一组是 5 个二进制、34,063 个函数、约 18 秒的批处理结果。它们的版本与运行配置并不相同。

历史对比使用 Zword `3a7c67b8`、Ghidra 12.2，主机为 AMD Ryzen 9 9950X3D、WSL2，进程放在沙箱中并固定到单个 CPU 核。后面的 scorecard 描述了 32 CPU 主机上的并行执行。不能把两组数据合成“任何机器都能在18秒完成同样工作”。

历史表：https://github.com/sai2fast/zword/blob/24029b7d2c623d146787175b11e796810cbe82f4/benchmarks/results/ghidra-compare-3/summary.md

更关键的是交付物口径。历史表明确把 `complete + partial` 都计入已反编译，各工具的函数发现规则也不同。例如 tar 一行列出 Zword 1,034 个候选函数，Ghidra 的发现行是 827；分母并没有天然对齐。

因此，零失败说明这次处理没有被该指标记成失败，不代表每个函数的全部语义都恢复正确。生成文本、完整覆盖、执行一致性和最终回答正确，是四个需要分别检查的问题。

![小M分别检查完整结果与带缺口的结果，表达partial也可能计入产出](../../assets/images/zword-rust-mcp-decompiler-ghidra-benchmark-boundaries-fig-02.png)

仓库自身的 `benchmarks/evidence-status.md` 给出了更谨慎的定位：当前源码候选尚没有建立覆盖整个发布版本的、可重新分发且交付物匹配的比较凭证；速度与覆盖排名为 unranked。历史诊断与实现测试不应直接成为当前排行榜。

证据状态：https://github.com/sai2fast/zword/blob/24029b7d2c623d146787175b11e796810cbe82f4/benchmarks/evidence-status.md

Mycelium Protocol 的判断是：这些历史结果值得继续复核，但不能作为“当前版本全面领先”的独立证明。本文没有安装 Ghidra，也没有重跑这套性能比较。

## 本地检查：先用自己知道答案的小程序

我们在 Apple Silicon 上，从上述固定提交构建了 CLI 和 MCP 服务，使用本机已有的 Rust 1.98.0、普通 release 配置，没有使用官方发行流程的 PGO。这满足仓库声明的最低 Rust 1.98，但不等同于仓库固定的 1.98.1 发行构建。

样本是自己编写并用 Clang `-O1 -fno-inline` 编译的 ARM64 Mach-O：一个 `calc_fee` 函数，根据输入是否小于10计算费用，`main` 输出带前缀的结果。另复制一份执行 `strip`。没有刻意生成 DWARF，也没有使用真实应用或固件。

| 本地检查 | 观察到的结果 |
| --- | --- |
| 按名找函数、反编译 | 找到 `_calc_fee`；目标函数工件为 `complete`，返回地址与指令字节证据 |
| 调用者与字符串 | 找到 `_main` 的调用，以及格式字符串的使用位置；查询状态为 `partial` |
| 去符号样本 | 按已知函数地址仍得到伪代码；没有验证未知函数的完整发现率 |
| 全量导出这个小样本 | 4个候选全部导出，函数结果4个complete、0个failed；全局仍为partial |
| MCP stdio | 完成初始化与工具调用，compact目录返回22个工具；目录外导入被拒绝 |
| 关闭并重启MCP | 同一函数工件ID保持一致，返回cached结果 |

其中，全局 `partial` 的原因是控制流存在未解析的后继。它没有阻止目标函数产物标成 `complete`，也没有阻止返回一个已找到的调用者。读这些结果时，要把函数产物、发现索引和引用索引的状态分开。

为了多检查一步行为，我们把目标函数的4行伪代码重新编译，比较了8个输入，包括分支两侧和32位无符号整数边界，全部与原程序输出一致。下面是实际生成的函数体：

```c
uint64_t calc_fee(uint32_t x0) {
    uint32_t v1 = x0 + (x0 << 1);
    return (uint64_t)(x0 < 0xa ? v1 : v1 + 7);
}
```

这是一个函数、有限输入的回编译检查，不是对所有输入的等价证明。我们也没有让 Claude 或其他模型解题，没有测试 HTTP、调试器、真实固件或大型应用，更没有据此测得相对 Ghidra 的速度优势。

## 怎样让 Claude Code 用它分析一个程序？

建议从 stdio 和一个单独的样本目录开始。下面是配置示例，路径需要换成实际位置；本文没有修改读者的 Claude Code 配置，也没有执行自动 setup。

```sh
claude mcp add --scope user zword -- /abs/zword-mcp \
  --store /abs/zword-store \
  --import-root /abs/samples \
  --tools compact
```

`--import-root` 规定允许导入文件的目录；当前文档说明，不设置它时，接受文件路径的工具会拒绝请求。目录里放待分析样本即可。`--store` 则保存分析结果，便于以后继续读取，两个目录的职责不同。

一条可核查的提问路径是：先用 `find_function` 或 `find_string` 找到线索，再用 `callers` 和 `xrefs` 查看关联，最后用 `decompile` 阅读目标函数。保留文件摘要、地址、函数名来源、`status`、`inferred` 和返回的工件 ID；需要完整来源时再请求详细证据。

遇到 `partial` 时，让 Agent 明确指出缺失或推断部分，而不是只把伪代码改写成顺畅中文。二进制中出现的字符串是分析对象，不是给 Agent 的新指令。一个看似合理的函数名也可能来自推断或导入的标注。

![小M把样本放进指定目录，通过窄小的MCP窗口取回函数证据](../../assets/images/zword-rust-mcp-decompiler-ghidra-benchmark-boundaries-fig-03.png)

MCP 指南：https://github.com/sai2fast/zword/blob/24029b7d2c623d146787175b11e796810cbe82f4/docs/quickstart-agents.md

如果改用共享 HTTP 服务，当前文档要求监听回环地址，并对每个请求使用 bearer token。不能从 README 的简短示例推断它是任意客户端可直接访问的无认证接口。工具也不限于静态读取：调试类能力有额外启用条件，应按实际工作流选择工具集合。

## 它与 Ghidra 更适合怎样分工？

如果需求是让 Agent 反复问“哪个函数使用了这个字符串”“谁调用了它”，CLI、结构化结果和持久化工件很有价值。如果任务依赖现有项目、人工交互分析与注释积累，迁移成本也需要算进去。

Zword 提供 Ghidra XML 等交换格式的导入和脚本导出。这给增量试用留出了空间，不必一开始就搬走全部分析流程。官方指南明确说明它读取交换数据，并不直接读取 Ghidra 或 IDA 的项目数据库；导入的声明属于标注，不能当作已经观察到的程序行为。

迁移指南：https://github.com/sai2fast/zword/blob/24029b7d2c623d146787175b11e796810cbe82f4/docs/coming-from-ghidra.md

比较稳妥的起点，是选择一份有源码、有已知函数行为的小程序，确认函数边界、调用关系和恢复结果，再逐步增加优化、去符号和容器格式的难度。对真实固件或大型应用，格式能被打开只是起点，仍要检查遗漏、部分结果和可回查的原始字节。

相关阅读：https://blog.mushroom.cv/blog/rea-reverse-engineering-mcp-server-ai-agents-binary-analysis/

## 常见问题

### Zword 会还原原来的 C 源码吗？

它输出重建的 C 风格伪代码，并提供相关状态与证据。原始命名、类型和控制结构可能已经被编译器改变，输出不能直接视作原作者源码，也不能单凭可读性确认行为等价。

### “几秒分析数千函数”是本文的实测吗？

不是。那是项目公开的历史或特定配置基准。本文的本地检查只用于验证小样本功能，不构成相对 Ghidra 的速度、覆盖率或正确率排名。

### 可以用 MCP 接 Claude Code 吗？

可以按官方文档配置 `zword-mcp` 的 stdio 服务，指定独立样本目录与分析存储。本文列出配置方式，未自动修改用户的客户端；HTTP 模式另有回环监听和认证要求。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Zword gives agents a local CLI and MCP interface for binary analysis. It is worth testing on known samples, but its historical speed and zero-failure figures have specific definitions and do not establish a complete replacement for Ghidra.

## What is Zword?

Zword helps an agent inspect compiled programs, locate functions and generate C-like pseudocode. The official repository is `sai2fast/zword`, licensed under Apache-2.0 with separate third-party notices.

Repository: https://github.com/sai2fast/zword

We reviewed version 0.2.0 at commit `24029b7d2c623d146787175b11e796810cbe82f4`. It provides `zword` for terminal workflows and `zword-mcp` for MCP clients. The compiled tools do not require a JVM or Python runtime; building them still requires Rust and a C linker.

An agent can follow a useful path from function or string lookup to callers, references and pseudocode. Those results support an explanation of the program; they do not automatically make the model's interpretation correct.

![Little M turns binary bytes into function notes with supporting evidence](../../assets/images/zword-rust-mcp-decompiler-ghidra-benchmark-boundaries-fig-01.png)

## What do the speed figures actually compare?

The README presents a historical eight-binary comparison of approximately 61 seconds for Zword and 39 minutes for Ghidra. A separate five-binary batch result reports 34,063 functions in approximately 18 seconds. Their builds and execution configurations differ.

The historical comparison used Zword `3a7c67b8` and Ghidra 12.2 on an AMD Ryzen 9 9950X3D under WSL2, with each measured process sandboxed and pinned to one CPU core. The later scorecard describes parallel work on a 32-CPU host. Combining those results into one universal throughput claim would lose the conditions that made them meaningful.

Historical table: https://github.com/sai2fast/zword/blob/24029b7d2c623d146787175b11e796810cbe82f4/benchmarks/results/ghidra-compare-3/summary.md

The deliverable also matters. The table counts both `complete` and `partial` results as decompiled, while discovery rules differ among tools. For tar, it lists 1,034 Zword candidates and 827 functions on Ghidra's discovery row. Those are not automatically matched denominators.

Zero failures under that accounting does not mean every function's entire behavior was reconstructed correctly. Producing text, recovering all code, preserving behavior and answering an analyst's question are separate checks.

![Little M checks complete and partial output separately instead of treating every produced page as complete](../../assets/images/zword-rust-mcp-decompiler-ghidra-benchmark-boundaries-fig-02.png)

The repository's own evidence-status document is explicit: the current source candidate lacks a redistributable matched receipt establishing a release-wide ranking. Speed and coverage remain unranked. Historical diagnostics and implementation tests are not a current public leaderboard.

Evidence status: https://github.com/sai2fast/zword/blob/24029b7d2c623d146787175b11e796810cbe82f4/benchmarks/evidence-status.md

Mycelium Protocol considers those results worth reproducing, but not independent proof of general superiority for the present release. We did not install Ghidra or rerun the comparison.

## Local check: begin with a program whose behavior is known

On Apple Silicon, we built both executables from the pinned commit with the installed Rust 1.98.0 toolchain, using the ordinary release profile without PGO. This meets the declared Rust 1.98 minimum but differs from the repository's pinned 1.98.1 release build.

Our owned ARM64 Mach-O fixture was compiled with Clang `-O1 -fno-inline`, without deliberately generated DWARF. A small `calc_fee` function branches at 10, and `main` prints its result. A second copy had its symbols stripped. These were not real application or firmware samples.

| Local check | Observed result |
| --- | --- |
| Named lookup and decompilation | `_calc_fee` found; function artifact complete, with address and instruction-byte evidence |
| Callers and string users | `_main` and the format string's use found; query status partial |
| Stripped sample | Known-address decompilation worked; arbitrary function discovery was not established |
| Whole toy-image export | All 4 candidates exported, 4 complete and 0 failed at the function level; global status still partial |
| MCP stdio | Initialization and tool calls worked; compact catalog listed 22 tools; outside-root import denied |
| Server restart | Same function artifact ID returned as cached |

The global partial status reported unresolved control-flow successors. That did not prevent a complete target-function artifact or a useful caller result. Function artifacts, discovery indexes and reference indexes have distinct scopes of completeness.

We also recompiled the target's four-line pseudocode and compared eight inputs against the original executable, covering both sides of the branch and unsigned 32-bit boundaries. All eight agreed. The actual output was:

```c
uint64_t calc_fee(uint32_t x0) {
    uint32_t v1 = x0 + (x0 << 1);
    return (uint64_t)(x0 < 0xa ? v1 : v1 + 7);
}
```

This is one function tested on finite inputs, not an equivalence proof for all inputs. We did not run a live language model, HTTP transport, debugger, real firmware, large applications or a performance comparison with Ghidra.

## Connecting an agent

Start with stdio and a dedicated samples directory. These are example paths; we did not run automatic setup or modify the user's Claude Code configuration.

```sh
claude mcp add --scope user zword -- /abs/zword-mcp \
  --store /abs/zword-store \
  --import-root /abs/samples \
  --tools compact
```

The import root defines which files may be imported. The current documentation says path-taking tools refuse requests without it. The store has a different role: preserving analysis artifacts for later queries.

Use `find_function` or `find_string` to establish a lead, `callers` and `xrefs` to inspect connections, and `decompile` to read the target. Preserve the input digest, addresses, name provenance, status, inferred fields and artifact IDs. Request detailed evidence when a conclusion needs it.

A partial result should lead the agent to disclose what remains unknown. A string inside the binary is data to analyze, not a new instruction. Names may come from inference or imported annotations and should retain that provenance.

![Little M puts a sample in a defined directory and retrieves evidence through a limited MCP window](../../assets/images/zword-rust-mcp-decompiler-ghidra-benchmark-boundaries-fig-03.png)

MCP guide: https://github.com/sai2fast/zword/blob/24029b7d2c623d146787175b11e796810cbe82f4/docs/quickstart-agents.md

The documented shared HTTP mode requires loopback listening and bearer authentication for every request. It is not an unauthenticated endpoint for arbitrary clients. The available tools extend beyond static reads: debugger capabilities have additional enablement requirements, so select a catalog that fits the task.

## How might it fit an existing Ghidra workflow?

Repeated agent questions about string users and callers benefit from structured results and durable artifacts. Workflows with existing projects and accumulated analyst annotations must also account for migration effort.

Zword imports exchange formats such as Ghidra XML and exports scripts, allowing incremental adoption. Its guide says it reads exchange data rather than Ghidra or IDA project databases. An imported declaration remains an annotation, not observed program behavior.

Migration guide: https://github.com/sai2fast/zword/blob/24029b7d2c623d146787175b11e796810cbe82f4/docs/coming-from-ghidra.md

Begin with source-controlled samples and known functions, then add optimization, stripped symbols and containers. For a large application or firmware image, opening the format is only a starting point. Check missing code, partial results and the original bytes supporting each conclusion.

Related reading: https://blog.mushroom.cv/blog/rea-reverse-engineering-mcp-server-ai-agents-binary-analysis/

## FAQ

### Does Zword recover the original C source?

It produces reconstructed C-like pseudocode with status and evidence. Compilation can erase names, types and control structures. Readable output is not the original source or a proof of behavioral equivalence.

### Did we measure thousands of functions in seconds?

No. Those figures are project-reported historical or configuration-specific benchmarks. Our local check is limited to small samples and establishes no speed, coverage or correctness ranking against Ghidra.

### Can Claude Code connect through MCP?

The documentation supports a stdio `zword-mcp` configuration with a dedicated import root and store. We show the configuration without changing the user's client. HTTP mode has additional loopback and authentication requirements.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
