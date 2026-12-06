---
title: "ohmyrust：Rust工程检查，满分不等于验证完成"
titleEn: "ohmyrust: Rust Agent Checks Beyond a Passing Score"
description: "ohmyrust把Rust技能与Node命令行工具放在一起，帮AI助手建立诊断、初始化、静态扫描和交付检查流程。我们固定源码，运行原测试与隔离样例，核对零依赖含义、换行unwrap漏检及degraded总状态边界。它能组织工程纪律，但仍依赖Rust工具链和外部检查器，不能把扫描满分当成类型安全证明。"
descriptionEn: "ohmyrust combines Rust agent guidance with dependency-free Node scripts. Local checks expose audit blind spots, degraded gates and external tool requirements."
wechatTitle: "ohmyrust：Rust检查满分不等于验证完成"
wechatDigest: "实跑原测试与隔离样例，区分零运行依赖、静态扫描和真正完成的交付检查。"
pubDate: "2026-12-06"
updatedDate: "2026-12-06"
category: "Tech-News"
tags: ["ohmyrust", "Rust", "agent skills", "AI编程", "Clippy"]
heroImage: "../../assets/images/ohmyrust-rust-agent-cli-audit-gate-boundaries-banner.jpg"
lastPublishedAt: "2026-12-06T08:10:15Z"
---

> **一句话结论**：ohmyrust把Rust工程规范做成Agent技能和可执行检查工具，适合整理构建、lint与测试流程；但“零依赖”只描述Node脚本，扫描满分和总状态pass也不能替代逐项验证。

## ohmyrust解决的是哪一层问题？

ohmyrust帮助AI编程助手按固定顺序检查Rust项目。我们核对的是 agnogad/ohmyrust，MIT许可证，版本0.1.0，固定提交 `8eb89b3aae5e000929a833edf1868db6f6f077e1`；核查日期为2026年12月6日。

一手仓库：https://github.com/agnogad/ohmyrust

它同时包含技能说明、参考指南、配置模板和7个Node脚本。统一入口支持 `new`、`doctor`、`init`、`audit`、`clean`、`gate` 等命令；技能则告诉Agent什么时候选缓存工具、检查所有权、处理异步阻塞，以及何时转向其他迁移工具。

这类工具的价值，是把“应该检查一下”变成能执行、能保存结果的步骤。它没有训练新的Rust模型，也不自带证明任意迁移正确的验证器。“专治工程债”更适合理解为工作流目标，而不是已经完成效果评测的保证。

## 零依赖，为什么还需要安装其他工具？

源码的package.json没有第三方运行依赖，脚本使用Node内置模块，要求Node.js18以上。这个描述可以核实，但其含义有边界：脚本要执行构建、Clippy和测试，仍然需要Rust工具链；`cargo-deny`、`cargo-machete`、缓存与清理工具也分别来自外部项目。

| 工具入口 | 自己做什么 | 依赖什么或不保证什么 |
|---|---|---|
| doctor | 检测环境、配置与wrapper冲突 | 不是自动修复全部工具链 |
| init / new | 写入lint配置与项目骨架 | 生成的Rust项目可以包含第三方crate |
| audit | 按文本规则扫描Rust和Cargo文件 | 不是Rust编译器或完整AST分析 |
| gate | 组织fmt、Clippy、测试及额外检查 | 需要逐项查看fail与degraded |
| clean | 统计target并调用清理工具 | 实际清理由外部程序完成 |

![小M把轻量工具盒与外接Rust工具架分开连接，说明零运行包依赖不等于完整工具链零安装](../../assets/images/ohmyrust-rust-agent-cli-audit-gate-boundaries-fig-01.png)

脚手架提供cli、lib、service、workspace、rune-gui共5种选项。我们实际生成的lib模板包含 `thiserror` 依赖，因此“生成的Rust项目也没有依赖”并不成立。技能中提及的构建加速与经验证迁移路线，同样需要分别评估对应工具，而非安装此技能就自动获得全部能力。

## 本机原测试为什么是16通过、1失败？

Mycelium Protocol没有将它安装进当前用户的全局技能目录。测试在隔离克隆与临时项目中完成，实际环境为macOS ARM64、Node.js26.10.0、rustc与Cargo1.98.1；脚本直接运行，无须先安装npm依赖。

执行原仓库 `npm test` 后，共17项测试，16通过、1失败、0跳过。失败项是预期完整gate通过的真实Rust二进制样例；其fmt、Clippy和cargo test通过，但本机安装的cargo-deny返回失败，cargo-machete则显示缺失。

我们另外保存了完整cargo-deny诊断：无许可证声明的临时crate被判为unlicensed。源码中的该脚手架清单也没有设置package的license字段。这说明同一个“gate应该成功”的测试，会受本机安装了哪些额外检查器影响，不能把README里的命令视为任何环境都已经验证通过。

这里没有修改上游源码、补许可证让失败消失，也没有把缺失的工具自动装到全局。原结果与诊断都作为这次研究的证据保留。Cargo清单的license/license-file字段说明可查官方参考：https://doc.rust-lang.org/cargo/reference/manifest.html#the-license-and-license-file-fields

## 为什么audit得到100分仍可能漏检？

我们通过真实命令行补充了7个隔离场景，覆盖项目级安装、脚手架依赖、单行与换行扫描、wrapper冲突、真实Cargo gate及受控缺工具状态。一次明确的反例是下面这段有效Rust写法：

```rust
pub fn demo() -> u8 {
    None::<u8>.unwrap
    ()
}
```

它通过真实 `cargo check --offline` 的编译检查，但audit没有报告PROD_UNWRAP，评分为100；把方法调用合到同一行，audit则检测到并返回退出码2。我们没有执行该函数，也没有因此声称它是可用业务代码。

原因在于该版本的规则逐行查找 `.unwrap(` 一类文本模式。这个例子说明评分衡量的是这些规则找到的内容，不是程序不panic、没有未定义行为或业务逻辑正确的证明。Clippy、类型设计、测试与人工审查仍有各自的位置。

![小M用扫描尺检查单行代码，却看到换行调用穿过空隙，满分牌旁仍保留编译和测试工具](../../assets/images/ohmyrust-rust-agent-cli-audit-gate-boundaries-fig-02.png)

技能说明会提醒Agent避免生产代码随意unwrap，也要求解释unsafe和lint豁免；这些工程约定有价值。但用字符串模式实现的检查器，并不会因为约定写得严格，就自动拥有Rust语义分析能力。

## gate的pass和degraded怎样一起出现？

源码会逐项报告检查结果，而顶层状态只要没有任何子项fail，就返回pass和退出码0。缺失cargo-deny或cargo-machete时，子项可以是degraded，顶层仍然pass。因此不能只检查进程返回码就宣布“完整交付验证通过”。

我们用一个受控工具可见性实验复核了这一点：临时PATH适配器只将deny、machete和nextest子命令标为不可用，fmt、Clippy及cargo test委托给本机真实Cargo。结果缺失项显示degraded，顶层pass、退出码0。这个实验验证的是汇总语义，不是声称额外审计真的执行了。

![小M翻开总通过标签，逐一核对内部检查格子，把缺工具的空格留作待补而非盖通过章](../../assets/images/ohmyrust-rust-agent-cli-audit-gate-boundaries-fig-03.png)

技能自身要求不要把degraded说成通过，这是一条给Agent的约定；自动化接入还应读取JSON里的 `gates[]`。如果团队要求完整验证，就明确列出必需项，再判断这些项是否均为pass。这是本文建议的接入策略，不是说上游已经提供了统一的严格模式。

## 怎样把它接进现有Rust项目？

先对一个可丢弃项目运行doctor和audit，再查看init的dry-run。确认要写入哪些配置后，才对业务仓库执行apply。安装时也可先使用项目级目录，避免一次修改所有编码助手的全局技能。

```sh
node bin/install.js --project /path/to/disposable-project
node skills/ohmyrust/scripts/ohmyrust.mjs doctor --cwd /path/to/rust-project --json
node skills/ohmyrust/scripts/ohmyrust.mjs init --cwd /path/to/rust-project --dry-run
```

这些路径需要替换为自己的目录。已有团队规范不一定要接受模板全部规则；更重要的是知道每个检查由谁执行，豁免有何理由，以及缺失项会不会阻止交付。

对于相邻的Agent工程问题，可对照本站FreeHand上下文与执行边界分析：https://blog.mushroom.cv/blog/freehand-model-managed-context-bash-agent-harness/

本文只验证该版本工具、合成项目与状态汇总行为，没有运行AI Agent长期写Rust对照实验，没有测得缓存提速，也没有执行真实应用迁移或GUI部署。

## 常见问题

### ohmyrust是Rust写的零依赖编译工具吗？

不是。这里核对的CLI由Node.js脚本实现，零依赖指没有第三方Node运行包。构建和检查仍调用Rust工具链及可选外部工具，生成项目也可以依赖crate。

### gate退出码0就能作为CI全部通过吗？

不能只看退出码。该版本没有子项fail时会返回pass，即使存在degraded。要求完整检查的CI应读取gates数组，并明确哪些检查必须执行且通过。

### 原测试全部通过了吗？

没有。本机是16通过、1失败，失败落在真实cargo-deny检查。另有7个隔离验证场景，用于核查状态、扫描边界与实际命令行为，不代表长期代码质量或迁移效果评测。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。第三方源码保留MIT许可证。

<!--EN-->

> **TL;DR**: ohmyrust turns Rust engineering guidance into an agent skill and executable checks. Its Node scripts have no third-party runtime packages, but Rust tools remain external, and an audit score or top-level pass does not establish complete verification.

## What does ohmyrust organize?

This review pins agnogad/ohmyrust version 0.1.0 at `8eb89b3aae5e000929a833edf1868db6f6f077e1`, under MIT, checked on December 6, 2026. It combines skill instructions, reference guides, templates and seven Node scripts for diagnosis, initialization, scaffolding, scanning, cleanup and delivery checks.

Primary repository: https://github.com/agnogad/ohmyrust

The useful idea is to turn a vague request to check a project into executable steps with saved results. This is not a new Rust model or an included proof system for arbitrary migrations. Better engineering discipline is the intended workflow, not an independently established outcome across coding agents.

## What does zero dependency mean?

The package declares no third-party runtime dependencies and its scripts use Node built-ins, requiring Node.js 18+. Cargo, rustfmt and Clippy still come from the Rust toolchain. Optional caching, cleanup, dependency-policy and unused-dependency tools are separately installed projects.

| Entry | Responsibility | Boundary |
|---|---|---|
| doctor | Detect tools and configuration conflicts | Not a complete automatic repair service |
| init / new | Write lint configuration and scaffolds | Generated crates may have external dependencies |
| audit | Scan Rust and Cargo text using rules | Not Rust AST or type analysis |
| gate | Run and summarize checks | Inspect individual fail/degraded states |
| clean | Measure target and delegate cleanup | Requires external cleanup tools for actual compaction |

![Little M connects a lightweight toolkit to a separate rack of external Rust tools](../../assets/images/ohmyrust-rust-agent-cli-audit-gate-boundaries-fig-01.png)

Five scaffold choices cover cli, lib, service, workspace and rune-gui. Our generated library manifest includes `thiserror`, so the zero-dependency description does not extend to every generated Rust project. Build acceleration and verified porting also belong to the separate tools referenced by the skill.

## What happened in the original test suite?

Mycelium Protocol ran the scripts in an isolated clone with temporary projects, without globally installing the skill. The actual environment was macOS ARM64, Node.js 26.10.0 and rustc/Cargo 1.98.1. No npm dependencies were installed first.

The original `npm test` run reported 17 tests: 16 passed, 1 failed and none skipped. The failing test expected a complete gate to pass on a real binary fixture. Formatting, Clippy and cargo test passed, but the installed cargo-deny failed; cargo-machete was missing.

A separate complete cargo-deny diagnostic identified an unlicensed temporary crate with no package license declaration. The scaffold used by the original test also omits that field. Installed optional tools can therefore change whether an assertion that the gate should succeed actually holds. We preserved the failure without modifying upstream source to make it disappear. Cargo documents the license/license-file manifest fields here: https://doc.rust-lang.org/cargo/reference/manifest.html#the-license-and-license-file-fields

## Can a 100-point audit miss an unwrap?

We added seven isolated command-line scenarios for project installation, scaffold dependencies, wrapper conflicts, real Cargo checks, controlled tool absence and scan boundaries. A valid Rust function with a line break between `.unwrap` and its parentheses passed actual `cargo check --offline`, while audit returned 100 and exit 0. Joining the call onto one line caused audit to report PROD_UNWRAP and exit 2.

```rust
pub fn demo() -> u8 {
    None::<u8>.unwrap
    ()
}
```

We did not execute that function. This is a focused demonstration of line-oriented matching, not evidence that the function is safe or useful. A score measures what those rules found; it does not establish absence of panics, undefined behavior or business defects.

![Little M sees a line-broken call slip through a text-scanning ruler](../../assets/images/ohmyrust-rust-agent-cli-audit-gate-boundaries-fig-02.png)

The skill's restrictions on production unwraps, unsafe documentation and justified lint waivers can still help an agent. Their strict wording does not give the scanner compiler-level semantic understanding.

## Can degraded checks coexist with an overall pass?

Yes. In the pinned version, the top-level summary fails when any child gate fails. Otherwise it returns pass and exit 0, including when optional checks are degraded because tools are missing.

We verified the aggregation through an explicit availability experiment. A temporary PATH adapter hid only Cargo's deny, machete and nextest subcommands. Formatting, Clippy and cargo test delegated to the actual installed Cargo binary. Required core checks passed, optional checks were degraded, and the overall result remained pass. The experiment does not claim the hidden checks actually ran.

![Little M opens an overall pass label to inspect incomplete individual checks](../../assets/images/ohmyrust-rust-agent-cli-audit-gate-boundaries-fig-03.png)

The skill separately instructs agents not to claim degraded checks passed. CI integration should also inspect `gates[]` and define which checks must be present and pass. That is our integration recommendation, not an assertion that upstream already ships a universal strict mode.

## How should a team try it?

Start with a disposable project, run doctor and audit, and inspect init's dry-run before applying templates to a business repository. A project-level installation avoids modifying all global agent skill folders.

```sh
node bin/install.js --project /path/to/disposable-project
node skills/ohmyrust/scripts/ohmyrust.mjs doctor --cwd /path/to/rust-project --json
node skills/ohmyrust/scripts/ohmyrust.mjs init --cwd /path/to/rust-project --dry-run
```

Replace the example paths. Teams can retain their existing conventions while deciding which missing checks block delivery and which waivers require justification.

Related agent engineering analysis: https://blog.mushroom.cv/blog/freehand-model-managed-context-bash-agent-harness/

This review did not compare long-running coding agents, measure cache acceleration, migrate a real application or deploy a GUI. The evidence concerns this pinned toolkit, synthetic projects and its reporting behavior.

## FAQ

### Is ohmyrust a dependency-free Rust compiler?

No. Its CLI is implemented in Node scripts without third-party Node runtime packages. Rust compilation and optional checks require external tools, and generated projects may use crates.

### Does gate exit 0 establish complete CI verification?

No. In this version a top-level pass may include degraded child checks. Inspect the gates array and explicitly require the checks your delivery policy needs.

### Did every original test pass?

No. We observed 16 passes and 1 failure, involving the actual cargo-deny check. Seven additional isolated scenarios explored reporting and command behavior; they are not a long-term coding-quality or migration benchmark.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted. Third-party code retains its MIT license.
