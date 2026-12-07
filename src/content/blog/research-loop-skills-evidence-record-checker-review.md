---
title: "Research Loop Skills：让AI研究留下可核对的证据"
titleEn: "Research Loop Skills: Evidence Records and Their Limits"
description: "Research Loop Skills用七个Markdown技能组织提问、证据、假设、执行、核验与交付，并提供零依赖Python记录检查器。我们复跑十四项原测试、七项格式检查与九个CLI场景，区分引用完整、预算记账和科学结论正确。合成检索示例可以复现，但项目尚无研究质量、效率或成本改善的对照评测。"
descriptionEn: "Research Loop Skills structures agent research with seven skills and a Python record checker. Local tests verify bookkeeping rules and expose semantic limits."
wechatTitle: "Research Loop：研究记录过关不等于结论正确"
wechatDigest: "复跑原测试和九个CLI场景，看七个研究技能如何保留证据、记录疑点并及时收尾。"
pubDate: "2026-12-07"
updatedDate: "2026-12-07"
category: "Tech-News"
tags: ["Research Loop", "agent skills", "AI研究", "开源", "证据核验"]
heroImage: "../../assets/images/research-loop-skills-evidence-record-checker-review-banner.jpg"
lastPublishedAt: "2026-12-07T01:12:50Z"
---

> **一句话结论**：Research Loop Skills帮助AI助手把研究问题、来源、检查结果和不确定性留成可交接的记录；它提供研究方法和格式检查，结论是否成立仍要回到原始证据。

## Research Loop Skills解决什么问题？

Research Loop Skills让AI做调研时留下“哪条证据支持哪个判断、检查过什么、为什么停止”的记录。项目来自wrencanfly，采用MIT许可，本次核对固定提交 `52333290066262c448e423795eac7eddee5f51e5`，日期为2026年12月7日。

一手仓库：https://github.com/wrencanfly/research-loop-skills

它适合工具选型、技术方案评估、资料综述和已有分析复核：下一位读者不必只接受上一位Agent的结论，而能顺着来源定位、执行结果和局限继续检查。它没有自带搜索引擎、模型服务或自主科研调度器；这些能力由使用它的客户端和工具提供。

这套方法值得关注的一点，是允许研究以“当前证据不足”结束。问题可能已经得到有用回答，例如暂不推广某个工具，但关于工具真实效果的假设仍然没有定论。记录完整与假设成立，是不同结果。

## 七个技能，是不是每次都要全部执行？

不是。`research-loop`按当前缺少的研究材料选择下一步；它的六个同伴分别处理问题定义、证据、可区分的解释、执行、核验与表达。已有一份分析时，可以直接进入核验，而不必重建一条完整流水线。

| 技能 | 需要解决的问题 | 主要交付物 |
|---|---|---|
| research-loop | 现在该做什么、何时停？ | 当前状态、下一步与交接 |
| research-frame | 问题是否能影响决定？ | 范围、证据标准、停止条件 |
| research-evidence | 哪条来源支持或反对判断？ | 主张与来源对应表、缺口 |
| research-hypothesize | 哪个检查能区分不同解释？ | 对照、判断规则和测试计划 |
| research-execute | 实际做了什么？ | 原始结果、失败与方法变更 |
| research-verify | 结论与证据是否相符？ | 检查记录、异议和局限 |
| research-synthesize | 现在能回答到哪一步？ | 答案、未知项、下一步 |

默认最多三轮实质研究迭代，是技能给出的工作约定；一轮指为解决重要不确定性而新增的检索或测试，不是每次工具调用。这个约定需要Agent遵守，Python脚本并不会在后台计费超限时自动切断服务。

![小M沿研究纸带检查证据，在分岔处返回问题或走向明确停止点](../../assets/images/research-loop-skills-evidence-record-checker-review-fig-01.png)

## 怎样留下能继续核对的研究记录？

仓库给出的材料目录包含 `plan.md`、`evidence-map.md`、`checks.md` 和 `decision-brief.md`。结构化 `run.json` 是可选补充，只有Markdown也能使用这套方法。

可选命令行工具要求Python3.9以上，仅使用标准库。它提供 `init` 创建记录和 `check` 检查记录，不需要安装Python第三方包。这个“零依赖”描述的是记录工具，并不表示使用AI、联网检索或运行其他实验没有依赖与费用。

例如，在克隆仓库内可以这样创建一个有边界的问题：

```bash
python3 scripts/research_run.py init runs/tool-review \
  --question "现有证据是否支持下季度向全团队推广工具X？" \
  --max-iterations 3
python3 scripts/research_run.py check runs/tool-review
```

`init`创建的是初始记录骨架，不会自动执行调研。随后需要Agent或研究者填写来源、主张、检查和收尾信息。`check`通过也可能只表示一份planning记录格式合格，不代表任务已完成。

技能目录符合Agent Skills的元数据加Markdown结构。本轮七个目录的格式检查通过，但没有在多个客户端测试自动触发；使用时应保留七个同级文件夹，避免总控技能的相对链接失效。

格式规范：https://agentskills.io/specification
记录字段说明：https://github.com/wrencanfly/research-loop-skills/blob/52333290066262c448e423795eac7eddee5f51e5/docs/run-format.md

## 多篇材料，为什么可能只有一份证据？

项目自带一个虚构的工具推广练习：试点笔记报告解决率从68%升至76%，供应商文章又复述同一试点。一篇复述不会增加一份独立效果证据；这两个数字的差是8个百分点，也不能在没有对照、工单构成发生变化时直接解释成工具的因果效果。

练习还列出无法取得正文的论文，以及夹在素材中的无关指令。已保存的示例结论将这些限制明确保留。它展示了方法想要求Agent做什么，但我们本轮只是阅读这些既有材料，没有重新运行一次AI抗提示注入实验。

![小M发现三张转述卡片的线索都接回同一份原始试点记录，避免把重复来源算成独立验证](../../assets/images/research-loop-skills-evidence-record-checker-review-fig-02.png)

这类来源依赖判断，比增加摘要长度更能改变研究结论。适合保留在证据表中的，不只是链接，还包括原文位置、访问范围，以及它到底支持、反对还是不足以判断当前主张。

## 本地跑了什么，结果如何？

Mycelium Protocol没有把项目安装进当前用户的全局技能目录。我们在隔离克隆上使用macOS ARM64、Python3.12.15，运行未修改的原始测试和脚本，并保留源码哈希与结果。

| 检查 | 本轮结果 | 结果能支持的范围 |
|---|---|---|
| 原始unittest套件 | 14项通过 | 已覆盖的记录校验行为 |
| 七个技能的quick_validate格式检查 | 7项通过 | 元数据与基本格式合规 |
| 仓库合成检索示例 | 结果文件逐字节一致 | 固定输入的可复现性 |
| 另做的CLI场景检查 | 9项断言通过 | 创建、拒绝条件和语义不检查的边界 |

检索示例只有3条语料、8条手工挑选的查询。精确字符串匹配得到4/8，先去掉两端空白并统一大小写则得到8/8。标签本就接受这些变体，因此这组结果演示了如何保存输入、方法和输出，不能证明真实检索或科研效率提高。

示例内的 `record_date` 固定来自输入夹具，复跑仍显示2026年11月7日；它不是这次执行的计时时间。我们的复现记录另存实际日期，避免把为了稳定输出而保留的日期当成执行凭证。

## 为什么写错结论仍能通过check？

我们构造的本地证据文件写着 `2+2=4`，却把引用它的主张改成 `2+2=5`。当引用ID、定位、关系标签、review和收尾字段齐全时，原始CLI仍返回0，并提示科学有效性与来源准确性还需检查。

这符合工具声明的范围：它没有读取正文并推理引用是否支持主张。另一项检查把来源地址换成保留的 `.invalid` 域名、将access声明为full，仍通过格式检查；脚本只校验URL结构，不会联网确认内容可访问。

相对地，把来源明确标成unavailable却继续作为支持证据、引用不存在的ID、记录超预算轮数或缺少reviewer名称，都会被拒绝。`complete`也允许保留unresolved假设，只要其任务收尾满足规则。

![小M把记录卡送过字段检查孔，随后仍拿放大镜对照原始证据，说明格式通过之后还要内容核验](../../assets/images/research-loop-skills-evidence-record-checker-review-fig-03.png)

因此，接入自己的研究流程时，应保留两个步骤：先用CLI查记账错误，再根据来源和结果检查结论。reviewer字段里有名字，不等于验证过复核者身份，也不能证明独立复核实际发生。

## 适合怎样开始使用？

我建议选一个会影响当前决定的小问题，先写“什么证据会让我改变判断”，再保存来源定位和实际检查结果。遇到无法访问的原始材料，就写清楚只能回答到哪一步，避免用转述数量制造确定感。

项目说明其设计受Anthropic研究启发，同时明确并非Anthropic关联产品，也未由该研究验证其工作流效果。本轮同样没有测量真实研究质量、节省时间、成本或跨模型表现。MIT覆盖项目自身文件，外链材料仍遵循各自条款。

项目验证说明：https://github.com/wrencanfly/research-loop-skills/blob/52333290066262c448e423795eac7eddee5f51e5/docs/validation.md
来源与解释边界：https://github.com/wrencanfly/research-loop-skills/blob/52333290066262c448e423795eac7eddee5f51e5/docs/source-notes.md

如果还需要把研究材料保存为跨会话可查询的本地笔记，可结合另一类工具阅读；技能规定研究方法，知识编译工具负责材料组织，两者职责不同：https://blog.mushroom.cv/blog/knowledge-compiler-okf-local-memory-offline-boundaries/

## 常见问题

### Research Loop Skills会自动搜索论文和运行实验吗？

不会自行启动后台服务。技能告诉已有Agent如何选择和执行步骤，实际检索、模型调用和实验工具由客户端及当前环境提供。

### check返回成功，是否代表结论已经核实？

不是。它检查结构、引用关系和收尾规则，不判断正文是否忠于证据，也不确认URL内容、来源可信度或独立复核是否发生。

### 本轮是否证明了研究质量或效率提升？

没有。本轮完成14项原测试、7项格式检查、合成示例复现和9项CLI断言，没有进行真实任务对照、独立评审或效率成本评估。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。第三方代码与材料保留各自许可。

<!--EN-->

> **TL;DR**: Research Loop Skills helps an agent leave an inspectable trail of questions, sources, checks and uncertainty. Its optional checker validates records; conclusions still need verification against evidence.

## What problem does Research Loop Skills address?

Research Loop Skills records which evidence supports a judgment, what was checked and why an investigation stopped. We reviewed wrencanfly's MIT-licensed repository at commit `52333290066262c448e423795eac7eddee5f51e5` on December 7, 2026.

Primary repository: https://github.com/wrencanfly/research-loop-skills

It suits tool selection, technical evaluation, evidence synthesis and reviewing an existing analysis. A successor can inspect source locators and actual results instead of inheriting a verdict alone. The package does not supply a search engine, model service or autonomous research scheduler; the host agent provides those capabilities.

A useful design choice is allowing an investigation to end with insufficient evidence. A team can decide against a rollout for now while the tool's effectiveness remains unresolved. Concluding a bounded task does not require confirming its hypothesis.

## Must every task run all seven skills?

No. The research-loop orchestrator routes work according to the missing artifact. Its six companions address framing, evidence, hypotheses, execution, verification and synthesis. Reviewing an existing analysis can begin with verification rather than restarting a pipeline.

| Skill | Main question | Artifact |
|---|---|---|
| research-loop | What next, and when should we stop? | State, next step and handoff |
| research-frame | Can the question change a decision? | Scope, evidence standard and stopping rule |
| research-evidence | What supports or contradicts each claim? | Claim-source map and gaps |
| research-hypothesize | Which check distinguishes alternatives? | Comparison and test plan |
| research-execute | What actually happened? | Results, failures and deviations |
| research-verify | Does the evidence warrant the conclusion? | Checks, objections and limits |
| research-synthesize | What can we answer now? | Answer, uncertainty and next step |

The default of three substantive iterations is guidance for the agent. An iteration is a new retrieval or test addressing a material uncertainty, not an individual tool call. The Python utility does not interrupt spending or schedule execution.

![Little M follows a research paper trail, returning to the question or taking a bounded exit](../../assets/images/research-loop-skills-evidence-record-checker-review-fig-01.png)

## What does a research run preserve?

The suggested directory contains plan.md, evidence-map.md, checks.md and decision-brief.md. A structured run.json is optional; Markdown-only work remains supported.

The command-line utility uses Python 3.9+ and the standard library. Its zero-dependency claim concerns record creation and checking, not the external agent, search tools, experiments or model costs.

```bash
python3 scripts/research_run.py init runs/tool-review \
  --question "Does existing evidence support a team-wide rollout next quarter?" \
  --max-iterations 3
python3 scripts/research_run.py check runs/tool-review
```

Run these from the cloned repository. Init creates a planning skeleton rather than conducting research. An agent or researcher must populate sources, claims, decisions and closeout fields. A successful check can describe a valid planning record, not a completed investigation.

The seven folders passed our quick_validate metadata checks. We did not test automatic triggering across clients. Keep sibling folders together so the orchestrator's relative references remain intact.

Format specification: https://agentskills.io/specification
Record contract: https://github.com/wrencanfly/research-loop-skills/blob/52333290066262c448e423795eac7eddee5f51e5/docs/run-format.md

## Why can several articles amount to one source?

The repository's fictional rollout exercise reports a pilot's resolution rate increasing from 68% to 76%, then has a vendor article repeat that pilot. Repetition adds no independent outcome evidence. The change is eight percentage points; without a control and with changed ticket composition, it does not establish the tool's causal effect.

The exercise includes an inaccessible paper and an unrelated instruction embedded in source material. Its saved brief preserves these limitations. We inspected those existing artifacts; we did not rerun an AI prompt-injection resistance experiment.

![Little M traces three retellings back to one underlying pilot record](../../assets/images/research-loop-skills-evidence-record-checker-review-fig-02.png)

An evidence map therefore needs source dependence, access scope and a recoverable passage, not just a long list of URLs. It should say whether each source supports, contradicts or leaves a claim unresolved.

## What did we actually run?

Mycelium Protocol used an isolated clone, macOS ARM64 and Python 3.12.15 without installing skills into the user's global configuration. We ran unchanged upstream code and preserved source hashes and outputs.

| Check | Result | Scope |
|---|---|---|
| Original unittest suite | 14 passed | Covered record-validation behaviors |
| Skill metadata validation | 7 passed | Basic format compliance |
| Synthetic retrieval example | Byte-identical result file | Reproducibility on fixed inputs |
| Additional CLI scenarios | 9 assertions passed | Creation, rejection rules and documented semantic limits |

The retrieval example uses three corpus strings and eight manually chosen queries. Exact matching scores 4/8; strip-plus-casefold matching scores 8/8. Its labels intentionally accept those variants. The result demonstrates inspectable artifacts, not realistic retrieval performance or improved research productivity.

The result's record_date comes from the fixture, so reruns retain November 7, 2026. It is not our execution timestamp. We saved the actual reproduction date separately.

## Why can an incorrect claim still pass check?

Our local evidence file states 2+2=4, but a claim citing it states 2+2=5. With complete identifiers, locators, relation labels, review metadata and closeout fields, the original CLI returns 0 and explicitly says scientific validity and source accuracy still need review.

This matches its stated scope: it does not interpret prose to determine evidential support. Another case supplies a reserved .invalid URL and declares full access. That also passes the format check because the utility validates URL structure without fetching the source.

In contrast, unavailable evidence used as support, unknown source identifiers, recorded iteration overruns and missing reviewer names are rejected. A completed investigation may legitimately retain an unresolved hypothesis when the closeout requirements are satisfied.

![Little M first checks record fields, then compares the claim with the actual evidence](../../assets/images/research-loop-skills-evidence-record-checker-review-fig-03.png)

Use two steps in an integration: check bookkeeping, then inspect sources and results. A nonempty reviewer field neither authenticates an identity nor proves independent review happened.

## How should you start?

Choose a narrow question that affects a current decision. Before gathering more material, write down what evidence would change your judgment. Preserve source locators and completed checks. If primary material is unavailable, explain the resulting limit rather than treating repeated summaries as corroboration.

The project attributes inspiration to Anthropic research while explicitly disclaiming affiliation or validation of its workflow by that study. We likewise measured no real research quality, time savings, cost effectiveness or cross-model behavior. MIT covers the project's own files; external material retains its own terms.

Project validation notes: https://github.com/wrencanfly/research-loop-skills/blob/52333290066262c448e423795eac7eddee5f51e5/docs/validation.md
Source interpretation notes: https://github.com/wrencanfly/research-loop-skills/blob/52333290066262c448e423795eac7eddee5f51e5/docs/source-notes.md

For organizing materials as persistent local notes, see our related review. Research skills define a method; knowledge compilation organizes its inputs and outputs: https://blog.mushroom.cv/blog/knowledge-compiler-okf-local-memory-offline-boundaries/

## FAQ

### Does Research Loop Skills automatically search papers or run experiments?

It does not start a background research service. Skills guide an existing agent; the host client and environment supply retrieval, models and experimental tools.

### Does a successful check verify the conclusion?

No. The checker validates structure, references and closeout conditions. It does not establish evidential support, URL contents, source credibility or actual independent review.

### Did this review demonstrate productivity or quality gains?

No. We ran 14 original tests, 7 metadata checks, a synthetic reproduction and 9 CLI assertions. We conducted no matched real-task study, independent review or time-and-cost evaluation.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted. Third-party code and sources retain their own licenses.
