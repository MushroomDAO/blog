<p align="center">
  <img src="assets/logo.svg" alt="Research Loop logo" width="88">
</p>

<h1 align="center">Contributing to Research Loop</h1>

<p align="center">
  <i>Improve the skills the way the skills ask agents to work: start from evidence, keep failures, say what you checked.</i>
</p>

<p align="center">
  <a href="#ways-to-contribute">Ways to contribute</a> ·
  <a href="#report-a-skill-failure">Report a failure</a> ·
  <a href="#change-a-skill">Change a skill</a> ·
  <a href="#pull-request-checklist">PR checklist</a> ·
  <a href="#good-first-contributions">Good first contributions</a> ·
  <a href="#中文简介">中文</a>
</p>

---

## Ways to contribute

| Contribution | Why it helps | Start here |
| --- | --- | --- |
| 🐛 **Skill failure report** | The project changes based on observed failures, not hunches | [Open a failure report](../../issues/new?template=skill-failure.yml) |
| ✏️ **Skill fix** | Small corrections to a recurring wrong decision | [Change a skill](#change-a-skill) |
| 🧪 **Worked example** | Shows the record lifecycle in a new domain or mode | [Add an example](#add-an-example) |
| 🛠️ **Checker improvement** | Catches a bookkeeping mistake that currently slips through | [Change the CLI](#change-the-cli) |
| 📏 **Evaluation** | Turns "seems useful" into a measured, falsifiable claim | [Evaluate research quality](#evaluate-research-quality) |
| 🌐 **Translation** | Fixes the doc-language gaps (e.g. `docs/principles.md` is Chinese only) | Open a PR; keep wording faithful |

Not sure where something fits? [Open a discussion issue](../../issues/new) with what you observed.

## Report a skill failure

The single most useful thing you can send. Please include:

1. **The request** you gave the agent (redacted where needed).
2. **Inputs**: relevant materials, or a minimal synthetic stand-in.
3. **Agent and model** (e.g. Claude Code + model name), and how the skills were loaded.
4. **Expected behavior** and **what actually happened**: quote the output and point at the step in the skill that misled it.
5. **Smallest proposed correction**, if you have one.

Negative results count: "the skill made no difference" or "the agent ignored the skill" are both worth reporting.

## Change a skill

Skills live in `skills/<name>/SKILL.md` and follow the [Agent Skills specification](https://agentskills.io/specification).

**Before editing**

1. Read the skill you're changing **and its callers**. `research-loop` routes to every stage skill, so a stage change can alter orchestration.
2. Reproduce the problem on a realistic task. Include at least one case where the *correct* outcome is uncertainty, an inconclusive result, or a stopped run. A fix that only works when the answer is clean is not a fix.

**While editing**

- **Fix a recurring decision, not a single transcript.** A new rule must not force unrelated tasks through extra steps.
- **Keep metadata valid.** `name` matches the folder name (lowercase, hyphens, ≤ 64 chars). `description` stays under 1024 characters and says *what* the skill does and *when* to use it.
- **Keep descriptions narrow.** Overlapping descriptions cause skills to be loaded at the wrong time.
- **Preserve the evidence language.** Keep the distinctions among observation, inference, hypothesis, and proposal, and between "not checked" and "checked and failed".
- **Keep relative links working.** The orchestrator links to `../<stage>/SKILL.md`.

**After editing**, rerun the task and report what changed. Include what you verified and what remains untested.

## Change the CLI

`scripts/research_run.py` is deliberately small: **Python 3.9+, standard library only, no network access.**

```bash
python3 -m unittest discover -s tests -v
python3 scripts/research_run.py check examples/retrieval-demo
```

- Add a test for every new rule, including a malformed-input case. The checker must return errors, never crash.
- Update [docs/run-format.md](docs/run-format.md) in the same PR when the record contract changes.
- If you add a test, update the count in [docs/validation.md](docs/validation.md).
- The checker validates **bookkeeping, not truth**. Don't add checks that pretend to judge source quality or scientific validity.

## Add an example

Examples go in `examples/<name>/` with a `README.md` that states:

- the request and the bounded plan,
- that the data is **synthetic or fictional** (label it at the top),
- the artifacts produced (`evidence-map.md`, `checks.md`, `decision-brief.md`, and/or `run.json`),
- what the example does **not** demonstrate.

If it includes computation, it must be rerunnable from the repo root with byte-identical output. If it includes `run.json`, it must pass `research_run.py check`.

## Evaluate research quality

The project makes no measured productivity or quality claim yet. Help change that honestly:

- Compare **matched tasks with and without** the skills.
- **Predeclare** assessment criteria before looking at outputs.
- Use **blinded** reviewers where practical.
- Count **reviewer time and corrections**, not just output quality.
- Publish input provenance, limitations, and **inconclusive or negative results**.

## Pull request checklist

- [ ] I described the observed failure or motivation (link the issue if there is one).
- [ ] I ran a realistic example, including an uncertain or stopped outcome where relevant.
- [ ] `python3 -m unittest discover -s tests -v` passes (for CLI changes).
- [ ] Skill `name`/`description` metadata is valid, and relative links resolve.
- [ ] Docs updated (`README.md`, `README.zh-CN.md`, `docs/`) if behavior or usage changed.
- [ ] I stated **what was verified** and **what remains untested**.

## Good first contributions

These are open ideas. Comment on or open an issue before starting a large one.

- **Claude Code plugin manifest** (`.claude-plugin/`) so the skills install with one `/plugin` command.
- **Artifact pinning**: an optional `sha256` on local sources, so `check` notices an artifact that changed after review.
- **`research_run.py report`**: render `run.json` into a Markdown evidence map so the JSON and Markdown records can't drift apart.
- **Blinded verifier subagent**: a reviewer agent definition that gets only raw materials and the claim, never the author's preferred verdict.
- **Stop hook recipe**: run `research_run.py check` before an agent may report a run as complete.
- **CI**: run the unit tests and the example checks on every PR.
- **English translation** of `docs/principles.md`.

## Please don't contribute

- Private research inputs, credentials, or personal data.
- Unlicensed source dumps or full copies of copyrighted papers.
- A model-generated endorsement presented as an independent evaluation.
- Rules that add mandatory steps to every task without evidence that they help.

By contributing, you agree your contributions are licensed under the [MIT License](LICENSE).

---

## 中文简介

**最有价值的贡献是真实的失败案例。** 请提供：原始请求（必要时脱敏）、相关输入、使用的 agent 与模型、期望行为与实际输出，以及能修正它的最小改动。“没有效果”或“agent 忽略了 skill”同样值得报告。

修改 skill 前，先阅读该 skill 及调用它的 `research-loop`；用真实任务复现问题，并至少包含一个正确结果是“不确定”或“提前停止”的案例。新规则应修正反复出现的错误决策，不应让无关任务多走步骤。

修改 CLI 时保持 Python 3.9+、仅标准库、无网络；为新规则补测试，并同步更新 [docs/run-format.md](docs/run-format.md)。提交 PR 时写明**实际验证了什么、还有什么没验证**。

不要提交私有研究数据、凭证、未授权的原文全文，或把模型生成的赞誉当作独立评估。
