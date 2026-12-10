---
title: "Google Anneal：Rust形式化验证与收据边界"
titleEn: "Google Anneal: Rust Proofs, Lean 4 and Verification Receipts"
description: "Google开源的Anneal用Lean 4核对Rust程序、规格与证明，并输出带范围和假设的验证收据。本文解析MIR捕获、可信计算基与alpha支持边界，在Mac上编译CLI并检查脚手架和拒绝路径，给出Linux尝试流程，说明为何工具通过不等于任意unsafe代码已获生产安全保证。"
descriptionEn: "Explore Google Anneal's Rust and Lean 4 workflow, verification receipts and alpha limits, with five Mac CLI checks and a scoped Linux proof setup guide."
wechatTitle: "Google Anneal：Rust证明能保证什么"
wechatDigest: "核对程序、规格与证明，解读验证收据；Mac五项CLI检查通过，完整证明与生产保证仍需区分。"
pubDate: "2026-12-10"
updatedDate: "2026-12-10"
category: "Tech-News"
tags: ["Rust", "Lean", "形式化验证", "开源", "AI编程"]
heroImage: "../../assets/images/anneal-rust-lean4-formal-verification-alpha-guide-banner.jpg"
lastPublishedAt: "2026-12-10T07:15:44Z"
---

> **一句话结论**：Google Anneal把Rust程序、行为规格和Lean 4证明连成可检查的证据链；它值得工程团队试验，但当前alpha的范围、假设和可信计算基必须随收据一起审阅，不能把一次通过扩写成整个项目安全。

## Anneal验证的究竟是什么？

在Google官方组织下，Anneal把Rust形式化验证做成了`cargo anneal`工作流。它要求提供三样东西：程序、对预期行为的规格，以及程序符合规格的证明。输出不是一个脱离上下文的绿勾，而是记录验证范围、编译配置和假设的收据。

官方仓库：https://github.com/google/anneal

本文核对日期为2026年12月10日，固定源码提交`7acf5be056d4de20515abd4a33f3eaa4a890d057`。项目采用`BSD-2-Clause OR Apache-2.0 OR MIT`三选一许可；内置第三方组件保留各自许可，不能把整个目录都笼统称作单一Apache许可。

Rust的类型和借用检查处理了一大类内存安全问题，但编译成功不等于业务逻辑符合要求。比如“返回金额不超过余额”涉及功能契约；`unsafe`接口还要求调用者满足类型签名表达不了的条件。这些是形式化规格试图补充的部分。

测试运行一些输入，证明则试图覆盖定理所描述范围内的全部合法输入。区别在于量词，不在于“证明比测试更高级”这种口号。若规格忘了重要约束，工具可以证明一个与需求不相干的结论；若前提不可满足，漂亮的结论也可能没有实际意义。

![小M把程序零件、规格量规和证明线索放到一起检查，三个输入必须对应同一个对象](../../assets/images/anneal-rust-lean4-formal-verification-alpha-guide-fig-01.png)

## 为什么用了Lean，仍然需要审计？

Anneal在编译器中间表示MIR上建立验证。捕获层连接固定版本的`rustc`，把程序和相关编译信息带入Lean数据；规格与证明模块进入审查和检查流程，最终产生收据。

Lean内核负责检查证明项是否证明了所陈述的定理。它并不自动保证定理描述了实际编译的程序，也不替人判断规格是否符合产品需求。因此，Anneal的可信计算基可以分成四块来看：

| 环节 | 需要信任或核对什么 |
| --- | --- |
| 编译器到MIR的捕获 | 程序、目标布局和编译选项被如实记录 |
| 规格与边界审计 | 不受信任证明代码不能偷换待证命题或绕过检查 |
| 调度与收据完整性 | 范围、输入摘要、工具与放宽条件被一致绑定 |
| Rust MIR语义模型 | 模型中的执行含义与真实Rust行为足够一致 |

官方把寻找证明与检查证明分开，也针对`sorry`占位证明、自定义公理、编译覆盖等绕过方式设置边界检查。但“有这些防线”不等于它们已经完成独立审计。

可信性说明：https://github.com/google/anneal/blob/7acf5be056d4de20515abd4a33f3eaa4a890d057/docs/how-anneal-earns-trust.md

我认为最有价值的设计，是把自动化证明过程从必须全盘信任的范围中拿开，同时把仍需人看的规格和审计日志摆到桌面上。AI可以协助写证明，却不该同时悄悄决定“什么算正确”。

## 当前alpha能做什么，不能许诺什么？

官方alpha指南自述为Stage 0、`0.2.0-alpha`阶段；此次源码中`cargo-anneal`包版本仍标为`0.0.0-dev`，不是稳定版安装承诺。指南明确写出可信计算基尚未完成独立审计。

默认Profile v1面向`x86_64-unknown-linux-gnu`上的小型、无指针标量子集，支持选定函数／单态化单元，以及符合依赖等限制的单个crate。不能据此推导任意依赖树、异步服务或真实系统中的所有`unsafe`都已覆盖。

实验性Profile v2扩展到借用切片、数组和原始指针等方向，但其支持与拒绝条件复杂，指针别名模型及语义对应证明的保障也不能与默认标量profile画等号。选型时应按固定提交的支持表逐项核对，而非只看README里的长期目标。

Linux上，Lean elaboration等阶段默认使用系统沙箱。Rust编译过程仍在这个Lean沙箱之外执行；`build.rs`和过程宏的运行环境也不能忽略。关闭隔离或接受其他放宽选项，会改变收据的保证条件，不应成为自动化遇到失败后的默认“修复”。

Alpha指南：https://github.com/google/anneal/blob/7acf5be056d4de20515abd4a33f3eaa4a890d057/docs/alpha.md

## 本地检查：Mac能构建CLI，不等于跑完证明

这次在Apple M4／macOS上，用Rust与Cargo 1.98.1编译固定提交的CLI：

```bash
cargo build --locked -p cargo-anneal --no-default-features
```

五项行为检查按预期完成：技能列表能打印；`init --standalone`生成`lib.rs`、`Spec.lean`、`Proof.lean`和`request.json`；第二次初始化同一目录被拒绝且原文件摘要不变；缺字段的假收据被`inspect`拒绝；未配置固定工具的验证请求被拒绝。

最后一项明确返回缺少`--capture`、`--sysroot`和`--lean`。这是关闭`setup`功能后必须提供的工具参数，不是证明失败，更不是我们已经检验了Linux沙箱。本文没有安装完整固定工具链、执行Lean证明或运行性能基准。

脚本和原始输出：https://github.com/MushroomDAO/blog/tree/main/source/20261210-anneal

这组检查只证明本机CLI的构建、脚手架和若干拒绝路径可运行。它不会让一个Mac上的CLI成功启动，变成“任意Mac项目已经形式化验证”。

## 在Linux上，从最小正反例开始

若要进一步试验，先使用符合官方要求的x86-64 Linux环境，并固定源码提交。以下为官方流程改写的运行步骤，本文未执行完整证明：

```bash
git clone https://github.com/google/anneal.git
cd anneal
git checkout 7acf5be056d4de20515abd4a33f3eaa4a890d057
mkdir -p target
nix build .#omnibus-archive --max-jobs 1 --cores 2 \
  --out-link target/omnibus-link
export XDG_CACHE_HOME="$(mktemp -d)"
cargo run --locked -p cargo-anneal -- setup \
  --local-archive target/omnibus-link
cargo run --locked -p cargo-anneal -- verify \
  --request trusted/cargo-anneal/assets/scalar/request.json \
  --receipt-out /tmp/anneal-scalar-receipt.json
```

保留同一个安装缓存供setup与verify使用。示例只验证`zero()`返回零，范围是选定单元；不应把生成的`[SCOPED]`当成整个crate的`[OK]`。

接着复制示例目录，在保留规格和证明的情况下，把函数改成返回一，再运行验证。官方预期这时失败。正反例成对验收，才能确认流程确实约束着目标行为；这项反例验证也是接入自己项目之前值得做的检查，本文没有把文档预期写成本地实测。

对真实函数，先独立写下输入前提、输出关系、允许的panic／错误路径、溢出行为与验证范围，再让代理协助翻译规格或构造证明。需求评审与证明生成分开，能减少“实现和测试一起犯同一个错”的风险。

![小M把验证收据展开，对照一个小零件与整套机器的边界，局部通过不能替整机背书](../../assets/images/anneal-rust-lean4-formal-verification-alpha-guide-fig-02.png)

## 收据应如何进入代码审查？

收据不仅要存起来，还要随改动比较。至少核对目标函数或crate范围、编译配置、输入摘要、规格模块、假设与放宽选项，以及是否带有taint或规格警告。CI不能只根据进程退出码，把所有输出都归成同一种成功。

`cargo anneal inspect`可离线检查Receipt Schema v3的一致性，并支持收据比较和保留工件的摘要检查。它不会对来自陌生人的收据做密码学身份认证，所以“能解析”也不等于“可信来源已经确认”。当前alpha还涉及需显式接受的不稳定语义特性；不要为了让门禁全绿而无条件接受全部放宽项。

我的建议是从一个边界清楚、与业务损失直接相关的小函数开始：先明确什么没有证明，再记录证明了什么。把收据和输入版本一起保留，将范围缩水、假设增加和隔离放宽列为人工评审事项。暂时不应让Anneal的alpha结果独自承担生产发布门禁；常规测试、模糊测试与代码审查仍有各自的作用。

![小M让实现和规格走两条独立检查路径，再用反例对照，防止自己出题自己判满分](../../assets/images/anneal-rust-lean4-formal-verification-alpha-guide-fig-03.png)

## 常见问题

### Anneal能自动证明任意Rust项目安全吗？

不能。它需要规格和证明，当前alpha只支持受限范围，并依赖工具链、语义模型、审计边界和明确假设。

### 在Mac上编译成功，是否代表完整验证可用？

不代表。本文仅完成CLI和拒绝路径检查，官方默认验证流程以x86-64 Linux及固定工具链为基准。

### Lean接受证明后，还需要人审什么？

仍需审查规格是否表达真实需求、验证范围与编译配置，以及可信计算基日志和收据中的假设、警告及放宽条件。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Google Anneal connects Rust programs, specifications and Lean 4 proofs through inspectable verification receipts. Its alpha scope, assumptions and trusted components matter as much as a successful result; a scoped proof is not a whole-project safety guarantee.

## What Anneal adds to Rust

Anneal lives in Google's official GitHub organization. Its workflow takes a program, a specification of intended behavior and a proof that the program satisfies that specification. The receipt records what was checked and under which conditions.

Repository: https://github.com/google/anneal

We reviewed revision `7acf5be056d4de20515abd4a33f3eaa4a890d057` on December 10, 2026. The project offers a choice of BSD-2-Clause, Apache-2.0 or MIT; bundled third-party components retain their own licenses.

Rust's type and borrow checks address many memory-safety problems, but successful compilation does not establish a business contract such as a correct balance calculation. Unsafe interfaces can impose requirements not expressed by their types. Formal specifications make such requirements explicit.

Tests exercise particular inputs. A proof aims to cover all valid inputs in its stated domain. That domain is crucial: a weak or unsatisfiable specification can make a result irrelevant to the actual requirement.

![Little M fits program parts, a specification gauge and proof evidence to the same object](../../assets/images/anneal-rust-lean4-formal-verification-alpha-guide-fig-01.png)

## Lean checks a theorem, not product intent

Anneal captures MIR from a pinned Rust compiler, records compilation context, and checks specifications and proofs through Lean. A kernel-accepted proof establishes the stated theorem; it does not by itself establish that the theorem describes the shipped program or the user's actual requirement.

Its trust chain includes compiler-to-MIR capture, boundary/specification auditing, orchestration and receipt integrity, and the mechanized MIR semantics. Controls against proof placeholders, custom axioms and other escape routes help protect this boundary; they are not equivalent to a completed independent audit.

Trust design: https://github.com/google/anneal/blob/7acf5be056d4de20515abd4a33f3eaa4a890d057/docs/how-anneal-earns-trust.md

The useful architectural move is separating proof search from proof checking. An AI can help find a proof without being allowed to silently redefine the theorem. Human review of the specification and audit surface remains necessary.

## Alpha boundaries

The guide describes Stage 0 and `0.2.0-alpha`; the checked source package identifies itself as `0.0.0-dev`. Treat it as rapidly changing source, not a stable-release promise. The trusted computing base has not completed an independent audit.

Default Profile v1 covers a restricted pointer-free scalar subset on `x86_64-unknown-linux-gnu`, with selected-unit or constrained single-crate scope. Experimental Profile v2 expands toward slices, arrays and pointers, but its aliasing and semantic-correspondence assurances are not interchangeable with the default scalar profile. Check the pinned support/refusal table for each target construct.

Linux containment protects Lean elaboration and related phases. Rust compilation, including relevant build-script or procedural-macro execution, remains outside that Lean sandbox. Relaxing containment changes the assurance conditions and should not be an agent's routine workaround for failure.

Guide: https://github.com/google/anneal/blob/7acf5be056d4de20515abd4a33f3eaa4a890d057/docs/alpha.md

## Five Mac CLI checks, no completed proof

On Apple M4/macOS with Rust and Cargo 1.98.1, we built the CLI using `cargo build --locked -p cargo-anneal --no-default-features`. Five behavior checks met their expected outcomes: list bundled skills, initialize a standalone starter, refuse reinitialization without changing its files, reject an incomplete receipt, and refuse verification without the required tool paths.

The starter contained `lib.rs`, `Spec.lean`, `Proof.lean` and `request.json`. The last check reported missing `--capture`, `--sysroot` and `--lean`, as required by a build without setup support. It was not a failed theorem or a test of Linux sandboxing. We did not install the complete pinned toolchain, execute a Lean proof or benchmark verification speed.

Evidence: https://github.com/MushroomDAO/blog/tree/main/source/20261210-anneal

## Start with a tiny positive and negative case

The Chinese section provides pinned Linux/Nix setup commands adapted from the official guide. These are instructions for further work, not a claim that we ran the complete proof. Keep the same installation cache between setup and verification.

The starter checks that `zero()` returns zero. Selected-unit success is displayed as `[SCOPED]`, not a whole-crate `[OK]`. Copy the fixture, change the function to return one while keeping the original specification and proof, then rerun it. The guide expects rejection; we have not presented that documented expectation as our own proof execution.

For your own function, independently review input preconditions, output relations, allowed errors or panics, overflow behavior and scope before asking an agent to author proof code. Otherwise implementation and specification can share the same misconception.

![Little M compares the receipt's small verified part against the boundary of a whole machine](../../assets/images/anneal-rust-lean4-formal-verification-alpha-guide-fig-02.png)

## Make receipts reviewable

Review scope, compilation settings, input digests, specification modules, assumptions, taint and warnings alongside the proof. Exit status alone does not communicate every assurance distinction.

`cargo anneal inspect` validates Receipt Schema v3 consistency offline and can compare receipts or retained artifact hashes. It does not cryptographically authenticate a stranger's receipt. Current alpha semantics also require explicit acceptance of relevant unstable features; accepting every relaxation just to get a green gate defeats the review.

Start with a small function whose failure matters, preserve input revisions and receipts, and flag narrower scope, added assumptions or reduced isolation for human review. Alpha results should not be the sole production release gate. Tests, fuzzing and code review still address complementary questions.

![Little M checks implementation and specification on separate paths and challenges both with a counterexample](../../assets/images/anneal-rust-lean4-formal-verification-alpha-guide-fig-03.png)

## FAQ

### Can Anneal automatically prove any Rust project safe?

No. It needs specifications and proofs, supports restricted alpha scopes, and depends on the toolchain, semantics, trusted boundaries and stated assumptions.

### Does a successful Mac CLI build establish full verification support?

No. Our checks covered CLI behavior; the documented default proof workflow targets x86-64 Linux with pinned tools.

### What still needs human review after Lean accepts a proof?

The specification's meaning, verified scope, compilation configuration, trusted-component audit surface, assumptions, warnings and relaxation flags.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
