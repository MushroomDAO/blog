---
title: "Rattle：机器码证明覆盖到哪，可信基又在哪里"
titleEn: "Rattle: Where Machine-Code Proofs Begin and End"
description: "Anthropic 的 Rattle 研究预览把程序契约与编译后可执行行为连接起来。本文核对 Rattle、AnTT 和 x86 模型的分工，说明证明为何从 MIR 开始、前端与运行环境仍需信任，以及源码示例、编译器自举和生产使用之间的边界。"
descriptionEn: "Rattle connects program contracts to executable behavior. We examine MIR proofs, AnTT, x86 models, trusted assumptions and the limits of its research preview."
wechatTitle: "Rattle：机器码证明仍有可信基边界"
wechatDigest: "沿着官方文档拆解端到端验证：哪些环节有证明，哪些假设仍需由人审查。"
pubDate: "2026-12-19"
updatedDate: "2026-12-19"
category: "Tech-News"
tags: ["Rattle", "形式化验证", "编译器", "AnTT", "ai编程", "机器码"]
heroImage: "../../assets/images/rattle-verified-compiler-machine-code-trusted-base-review-banner.jpg"
lastPublishedAt: "2026-12-19T01:30:32Z"
---

> **一句话结论**：Rattle 要把程序契约连接到可执行字节的行为；当前证明以 MIR 为起点，仍依赖前端、证明检查器和机器环境等可信假设。

Rattle 希望让开发者不仅交付代码，还能交付关于代码行为的数学证明。Anthropic 将它公开为 Rust 风格、带依赖类型的语言研究预览，主体代码采用 Apache-2.0，另有第三方许可说明；本次阅读固定在提交 `3237c1496bb7566637d2bacf51c67d8c984d4e56`。

官方动机确实面向 LLM 编写大部分代码的未来：模型可以帮助构造更复杂的实现与证明。但评估它时，需要同时保留两个问题：证明究竟从哪里开始，结论又依赖什么条件。

## Rattle 为什么还需要 AnTT 和 x86 模型？

仓库由三组工件构成，分别承担不同职责。

| 工件 | 主要职责 |
|---|---|
| Rattle | 语言、编译器、程序逻辑、标准库和示例 |
| AnTT | 表达契约与证明，并检查证明项的证明助手 |
| x86-model | 描述处理器和 Linux 进程行为的形式模型，包含 Lean 与 AnTT 版本 |

函数通过 `requires` 表达调用前提，通过 `ensures` 表达返回后应成立的性质。编译器把契约转换为中间表示 MIR 上的证明义务，一部分常规义务可以由自动化处理，其余需要策略或手写证明。

这使 AI 的工作多了一份可检查的产物。模型可以提出实现和证明候选，检查器负责判断证明是否在相应规则与假设下成立。契约本身是否准确表达了需求，仍需要人审查。

![小M把实现、契约与证明交给检查器，再对照需求](../../assets/images/rattle-verified-compiler-machine-code-trusted-base-review-fig-01.png)

例如，证明一次访问在索引合法时返回指定元素，与证明一个业务流程满足真实需求，规格难度完全不同。形式化方法能检查给定陈述，不能替你决定用户真正想要哪一个陈述。

## “证明到机器码”具体连接了什么？

Rattle 的后端工件提供从 MIR 到可执行进程行为的对应定理。在其适用条件下，可执行程序的公平运行与 MIR 的公平运行相对应，并保留相关可观察行为。

这比只证明一个高层算法多连接了一段重要链路：编译、指令与可执行文件也需要进入论证。官方表达式编译器示例对此给出直观说明——源语言解释器定义表达式的值，编译器的契约要求生成的文件运行后打印与解释器一致的结果。

示例文档使用表达式 `1 2 add 7 mul neg`，对应打印 `-21`。这里报告的是作者提供的示例与规格，不是我们在本机重新编译、运行或检查过的结果。

![小M把MIR契约接到可执行字节与形式机器模型上](../../assets/images/rattle-verified-compiler-machine-code-trusted-base-review-fig-02.png)

但证明有明确起点：表层源码目前没有完整定义的形式语义，源码到 MIR 的前端正确性仍被信任。若前端错误地理解程序或契约，后面的证明可能针对的就是另一个程序或陈述。

因此，“证明到可执行字节”描述了一段有条件的论证链，不意味着从自然语言需求、源码解释到物理芯片都已获得同一种证明。

## 哪些环节仍属于可信基？

可信基是结论依赖、却没有被这条证明链完全消除的部分。它不只是一个证明内核，还涉及语义定义、工具实现、构建过程与运行环境。

| 边界 | 官方文档说明的条件 |
|---|---|
| 源码到 MIR | 前端需要正确理解源码与契约 |
| 检查器与工具链 | 仍信任 AnTT 的相关实现、驱动、自举过程及链接组件 |
| 编译器成品 | 后端源码的证明不直接等于最终编译器可执行文件已完全验证 |
| x86/Linux 模型 | 模型与真实系统的一致性通过测试支持，并非已经证明 |
| 外部代码 | C 等外部函数的声明契约会成为假设，后端可执行保证不覆盖这些程序 |

还有结论范围的限制。资源不足仍可能使程序中止；后端定理没有给出执行时间上界。系统调用序列的性质，也不能直接替代关于外部世界最终状态的规格。

这些条件解释了为什么“程序满足契约”和“现实部署中一切都正确”不是同一个命题。实际使用还要审查规格、前提和证明覆盖范围。

## 自举与自托管，证明了什么？

Rattle 编译器由 Rattle 编写，最初通过 AnTT 构建。官方流程先获得初始编译器，再进行多轮自编译，最后要求两次 O3 构建逐字节一致。

逐字节一致是一项构建检查，但不能单独推导出编译器满足全部正确性要求。官方文档明确说，最终 `rattle` 可执行文件仍链接 AnTT 与 musl，构建本身也没有完整检查其全部证明，因此成品不能直接称为完全验证的编译器。

项目另提供用 AnTT 单独重查后端证明的路径，用来减少依赖编译器自行检查自身的环节。我们没有执行这项重查，也不把文档中存在该流程当作本地验证记录。

## 图像示例为什么也要看最外层契约？

仓库的光线追踪示例把实数规格、浮点实现、SIMD 与线程连接起来。作者特别区分两个入口：`demo` 是没有顶层契约的驱动，`claim` 则围绕同一渲染器给整个程序的 `main` 添加契约。

这个细节很有启发：一个内部组件有证明，不会自动把任何外层驱动、配置和执行方式都变成同样的证明对象。阅读工件时，最好追到最后实际运行的入口。

本文封面采用该示例公开的 room 场景图，原图已下载留存；它是作者提供的展示图，不是我们重新渲染或复查证明的产物。

![小M分别核对组件、程序入口与外部环境的证明范围](../../assets/images/rattle-verified-compiler-machine-code-trusted-base-review-fig-03.png)

## 当前离日常工程使用还有多远？

官方将项目标为研究预览，注明不维护、不接受贡献，也未经过安全审计。文档还明确限制其部署和不可信代码验证用途。这些是项目自己的发布状态，而非可以忽略的页脚。

当前 Rattle 目标为 x86-64 Linux。完整自举按文档需要在 12 核、32 GiB 内存环境中运行约四到六小时；这是作者给出的资源估算，不是本次测量。语言、标准库、目标平台和包管理也仍有缺口。

构建时跳过证明同样会改变结论。官方提供 `--unproved` 迭代路径，并明确不对这种构建给出形式保证。代码看起来像 Rust，或一次程序运行正常，都不能替代相应证明。

## 本次核对范围

Mycelium Protocol 固定源码版本，交叉阅读根 README、编译器与 AnTT 说明、后端对应定理、表达式编译器示例和光线追踪示例，并核对可信基文档。我们没有构建 Rattle 或 AnTT，没有重查证明、运行生成的二进制、启动 x86 模拟器或复测性能。

本机是 Darwin arm64，也没有已有的 Rattle 编译器或 Bazel/Lean 工具链。我们没有为这篇资料解读搭建多小时 Linux 自举环境，因此本文的独立贡献是解释证明范围与文档之间的关系。

我的判断是，Rattle 展示了值得认真研究的工程方向：让 AI 提交可以被检查的证明工件。它最有价值的阅读方式，是把目标、规格、已提供的证明与尚需信任的前提放在一起看。

## 常见问题

### Rattle 能证明任意 AI 代码都正确吗？

不能这样概括。程序需要进入支持的语言与工具链，具有适当契约并完成相应证明。前端、可信基和环境假设也限定了结论，需求规格本身仍需审查。

### 编译器自编译结果一致，等于编译器完全正确吗？

不等于。字节一致检查构建结果是否重复，正确性证明则需要说明语义关系与前提。官方仍将最终编译器可执行文件及其相关实现列入可信范围。

### 这次是否实际跑通了机器码证明？

没有。本次为固定源码与官方文档核对，没有构建工具链、检查证明或执行生成程序。文章中的示例结果、构建耗时与能力说明都按作者材料标注。

## 来源与延伸阅读

官方仓库：https://github.com/anthropics/rattle

固定版本编译器说明：https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/README.md

后端定理与边界：https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/compiler/backend/refinement/README.md

可信基摘要：https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL.md

表达式编译器示例：https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/examples/exprc/README.md

光线追踪示例与封面来源：https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/examples/ray_tracer/README.md

另一种面向软件实验的证据约束，可参阅 InferRSI：https://blog.mushroom.cv/blog/inferrsi-inference-optimization-quality-gates-review/

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Rattle aims to connect program contracts to executable-byte behavior. Its current proofs begin at MIR and retain trusted assumptions about the frontend, checkers and machine environment.

Rattle is Anthropic's Rust-like, dependently typed language research preview. It aims to make mathematical evidence part of software delivery as LLMs write more code. The main code is Apache-2.0 licensed, with separately noted third-party material. This review fixes commit `3237c1496bb7566637d2bacf51c67d8c984d4e56`.

Two questions help evaluate the claim: where does the proof begin, and which conditions does its conclusion require?

## Why are AnTT and an x86 model involved?

| Artifact | Responsibility |
|---|---|
| Rattle | Language, compiler, program logic, library and examples |
| AnTT | Contracts, proof terms and their checking |
| x86-model | Formal processor and Linux-process semantics in Lean and AnTT |

Functions express preconditions with `requires` and postconditions with `ensures`. The compiler lifts them into proof obligations over MIR. Automation handles some routine obligations; others need tactics or handwritten proofs.

An AI can propose both an implementation and proof candidates. The checker evaluates those terms under the relevant rules and assumptions. People still need to judge whether the contract expresses the intended requirement.

![Little M submits implementation, contract and proof to a checker and compares them with requirements](../../assets/images/rattle-verified-compiler-machine-code-trusted-base-review-fig-01.png)

Proving that a valid index retrieves the specified element and specifying an entire business process involve very different modeling work. Formal checking cannot decide which requirement the user actually intended.

## What does a machine-code proof connect?

The backend artifacts state a correspondence between MIR and executable-process behavior. Under the theorem's conditions, fair executable runs correspond to fair MIR runs with the relevant observable behavior preserved.

That extends reasoning beyond a high-level algorithm into compilation, instructions and executable files. The small expression-compiler example defines source meaning through an interpreter; its contract requires emitted executable bytes to print the interpreter's result.

The documented expression `1 2 add 7 mul neg` prints `-21`. This is the author's example and specification, not a program or proof we rebuilt and checked locally.

![Little M connects MIR contracts to executable bytes and a formal machine model](../../assets/images/rattle-verified-compiler-machine-code-trusted-base-review-fig-02.png)

The proof has a starting boundary. Surface-source semantics are not currently fully defined, so the source-to-MIR frontend is trusted for correctness. Misinterpreting source or a contract can cause later verification to concern a different program or statement.

The result is therefore a conditional chain, rather than one uniform proof covering natural-language requirements, source interpretation and physical hardware.

## What remains in the trusted base?

| Boundary | Documented dependency |
|---|---|
| Source to MIR | Correct interpretation by the frontend |
| Checking and tooling | Relevant AnTT implementation, drivers, bootstrap and linked components |
| Compiler artifact | Verified backend source does not fully verify the delivered compiler executable |
| x86/Linux model | Agreement with physical systems is tested, not proved |
| Foreign code | Declared C contracts become assumptions; the executable theorem does not cover these programs |

Resource exhaustion can still abort a program. The backend theorem provides no elapsed-time bound. Properties of system-call sequences also need to be distinguished from specifications of the final external-world state.

These conditions delimit the conclusion. A contract-satisfying program and a successful real deployment require reasoning about their respective specifications and environments.

## What does self-hosting establish?

Rattle's compiler is written in Rattle and initially bootstrapped through AnTT. Subsequent self-compilation stages end with two O3 builds required to match byte for byte.

Repeatable bytes are a build check, not sufficient proof of every correctness property. The official documentation says the resulting executable still links AnTT and musl and is built without fully checking its own proofs. It is not a fully verified compiler artifact.

A separate AnTT-only backend recheck path reduces reliance on the compiler checking itself. We did not run that recheck and do not treat its documented existence as a local validation result.

## Why inspect the outermost application contract?

The ray-tracer example connects a real-number specification to floating-point, SIMD and threaded implementations. Its README distinguishes the uncontracted `demo` driver from `claim`, whose `main` carries a whole-program contract around the same renderer.

A verified component does not automatically give every wrapper, configuration and invocation the same proof scope. Trace the contract to the entry point that actually runs.

The cover uses the project's public room-scene image. It is author-provided artwork, not a rendering or proof reproduction performed for this article.

![Little M checks the proof scopes of a component, application entry point and environment](../../assets/images/rattle-verified-compiler-machine-code-trusted-base-review-fig-03.png)

## How ready is it for ordinary engineering?

The project labels itself an unmaintained research preview, accepts no contributions and has not been security audited. It explicitly restricts its intended deployment and untrusted-code verification uses.

Rattle currently targets x86-64 Linux. The documented complete bootstrap takes roughly four to six hours on twelve cores with 32 GiB RAM. That is the author's estimate, not our measurement. Language, standard-library, platform and package-management coverage also remain incomplete.

The `--unproved` iteration path skips proofs and carries no formal guarantees. Rust-like source or a successful execution does not replace the corresponding proof obligations.

## Scope of this review

Mycelium Protocol pinned the source and cross-read the main README, compiler and AnTT documentation, backend theorem description, expression-compiler example, ray-tracer example and trusted-base summary. We did not build either toolchain, recheck proofs, execute generated binaries, run the x86 simulator or reproduce performance.

Our host is Darwin arm64, without an existing Rattle compiler or Bazel/Lean toolchain. We did not provision the multi-hour Linux bootstrap environment; this article's independent contribution is a comparison of the documented proof boundaries.

Rattle offers a concrete direction for AI-assisted engineering: deliver proof artifacts that can be checked. Its goals, specifications, provided proofs and remaining trusted assumptions should be read together.

## FAQ

### Can Rattle prove any AI-written program correct?

No blanket claim follows. Programs need supported language features, appropriate contracts and completed proofs. Frontend behavior, trusted components and environment assumptions delimit the result; specifications still require review.

### Do matching self-compiled binaries prove compiler correctness?

No. Byte equality checks repeated build outputs. Semantic correctness needs the relevant theorem and assumptions. The official documentation retains the delivered compiler and related implementation components in its trusted scope.

### Did this review run an end-to-end machine-code proof?

No. It is a pinned-source and documentation review, without toolchain builds, proof checking or generated-program execution. Example results, resource estimates and capabilities are attributed to project materials.

## Sources

Repository: https://github.com/anthropics/rattle

Pinned compiler guide: https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/README.md

Backend theorem and limits: https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/compiler/backend/refinement/README.md

Trusted-base summary: https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL.md

Expression compiler: https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/examples/exprc/README.md

Ray tracer and cover source: https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/examples/ray_tracer/README.md

Related experimental-evidence workflow: https://blog.mushroom.cv/blog/inferrsi-inference-optimization-quality-gates-review/

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
