---
title: "OfficeRL：让办公智能体交付可验证的文件"
titleEn: "OfficeRL: Verifiable Office Editing, Beyond the Demo"
description: "OfficeRL把办公文档修改拆成可执行规则、任务合成和强化学习训练。本文核对百度开源仓库与OfficeRL-500数据卡，澄清525条训练任务、96条验证任务与675条规则的区别，记录3300项测试和8582个子测试通过，分析文件保真、奖励漏洞、许可与部署边界，说明为何测试通过不等于完整训练复现。"
descriptionEn: "OfficeRL combines document tasks, verifiable rules and RL training. We check its dataset, run scorer tests, and explain preservation, licensing and limits."
wechatTitle: "OfficeRL：办公智能体如何交付合格文件"
wechatDigest: "核对525条训练任务与675条规则，实跑评分测试，分析文件保真、奖励漏洞与复现边界。"
pubDate: "2026-12-09"
updatedDate: "2026-12-09"
category: "Tech-News"
tags: ["OfficeRL", "强化学习", "AI编程", "办公自动化", "开源"]
heroImage: "../../assets/images/officerl-office-editing-verified-rules-dataset-review-banner.jpg"
lastPublishedAt: "2026-12-09T02:26:40Z"
---

> **一句话结论**：OfficeRL值得关注的地方，是把办公智能体的训练目标落实到可检查的Office文件；本地原始评分测试通过，但规则覆盖、文件保真和实际渲染仍须分别验证，不能把它直接当成成熟办公助手。

## OfficeRL是什么：先定义交付，再训练智能体

让AI“把这张表修好”，最容易得到的是一段完成说明。真正需要交付的，却是仍然能打开、原有内容未被破坏、指定修改确实生效的文件。

百度前沿研究团队开源的OfficeRL围绕这个差距组织了一套环境：Word、Excel、PowerPoint编辑任务，确定性评分器，经过验证的任务合成，以及多轮强化学习配方。它不是安装后即可接管桌面的Office插件，也不能仅凭运行评分器就获得一个训练完成的助手。

仓库：https://github.com/baidu-frontier-research/OfficeRL

论文：https://arxiv.org/abs/2612.13448

数据：https://huggingface.co/datasets/baidu-frontier-research/OfficeRL-500

模型：https://huggingface.co/baidu-frontier-research/OfficeRL-9B

本文核对日期为2026年12月9日，代码固定在`8dc1e478dd5a534ed2a5b961a8d3711a993d67c5`。公开数据卡、模型卡和仓库分别提供不同层次的证据；下文把作者报告与本地运行结果分开。

![小M把办公文件交给检查台，交付结果由文件证据判断，而不是口头完成说明](../../assets/images/officerl-office-editing-verified-rules-dataset-review-fig-01.png)

## 名称是OfficeRL-500，训练集实际有525条

Hugging Face数据查看器的规模接口与数据卡一致：训练集525条，验证集96条，合计621条。本文核对了公开元数据，没有下载并逐条审计约504MB的两个Parquet文件。

| 对象 | 数量 | 应如何理解 |
| --- | ---: | --- |
| 训练任务 | 525 | Excel、Word、PPT各175条 |
| 验证任务 | 96 | 三种应用各32条 |
| 可执行规则目录 | 675 | Word233、Excel204、PPT238，不是任务数 |
| 训练任务使用的不同规则 | 493 | 数据卡统计，不等于覆盖全部规则 |

任务还区分1、2、4、6个修改目标。训练集共有1275个目标，验证集312个目标，均为数据卡统计。一个文件上的多个目标，也不应该被拆成互相独立的完整任务来宣传规模。

每条记录不只是一句指令。它包括对话提示、任务元数据、初始Office文件的base64内容，以及`officerl_rules_task_json`评分配置。这样的组织让“从什么文件开始、要求改什么、如何判断”可以一起分发。

另一个容易混淆的点是来源：任务合成代码既支持完全合成，也提供Common Crawl真实文档处理路线。作者明确说明，这次发布的数据是完全合成的，并非把抓到的真实办公文件重新打包公开。这是数据卡的来源声明，不代表本文完成了全部样本的隐私审计。

## 675条规则解决什么，又没有解决什么？

Office文件通常是OOXML压缩包：文字、样式、工作表、幻灯片和关系文件分散在内部XML结构里。OfficeRL把具体要求转换成可以执行的规则，再按任务分组计分。

这比只问另一个模型“做得好不好”更容易复查。对于单元格内容、标题文本或特定样式，规则可以指出文件中的实际证据。评分配置还支持组合条件，满足一个局部条件不代表整个目标组已经完成。

但确定性并不自动等于正确。选择器找错对象、把新增的模仿对象当成原对象、读取缓存公式值，都可能让模型得到不该得到的奖励。仓库因此还提供内容保留、XML及内容类型、包结构、反模仿和LibreOffice公式重算等整文件检查。

![小M沿着初始文件、修改任务和检查结果走一圈，保留原文件作为比较依据](../../assets/images/officerl-office-editing-verified-rules-dataset-review-fig-02.png)

举个工程上的例子：要求把指定单元格改成目标内容，除了检查新值，还要确认别的工作表没有被删掉。要求保留原标题并调整格式，也不能让智能体用一份看起来相似的新文档替换原文件。这些是理解检查目的的示例，并非本文新增的一组真实办公实测。

我的判断是，最有价值的复用单元是“任务约束加初始文件加检查证据”。规则目录可以帮助团队把验收条件写清楚，但视觉阅读体验、语义是否得体、图表是否误导，还需要渲染检查或人工抽查。结构正确与用户满意是相关却不同的目标。

## 本地实测：3300项通过，不等于全链路复现

本次在独立Python 3.12.15虚拟环境中安装测试依赖，保持上游源码不变，执行原始测试目录：

```bash
python -m pytest tests/officerl_rules -q \
  --junitxml=scorer-pytest.xml
```

结果是3300项测试通过，另有8582个子测试通过，6条警告。子测试是单个测试内部的参数化检查，不能与主测试相加，包装成更多独立测试。警告来自重复ZIP条目的测试样本。

第一次直接使用已有环境运行失败，原因是缺少文档与校验测试依赖；后续改用隔离环境补齐依赖，并切换到能收集函数式测试的pytest。原失败日志保留，没有通过修改源码隐藏问题。

这组结果验证的是当前提交在该环境下的评分组件行为。它没有验证完整Docker镜像、LibreOffice实际重算、Office桌面渲染、模型推理、强化学习训练或外部基准。部分测试使用固定样本或替身，更不能将它写成675条规则在所有真实文件上都可靠。

可复查的测试输出与研究快照：https://github.com/MushroomDAO/blog/tree/main/source/20261209-officerl

## 如何开始，才能避免一上来就掉进训练工程？

建议先选自己业务里一个有明确验收条件的文件任务。保存初始文件、最终文件和评分配置，同时准备一个“表面符合要求但破坏其他内容”的负样本。确认评分器能区分这两种结果后，再扩大任务范围。

第二步再核验官方沙箱。README给出的镜像使用`linux/amd64`，包含LibreOffice 26.2.4.2：

```bash
docker build --platform linux/amd64 \
  -t officerl-sandbox:v1-lo26.2.4.2 examples/office_rl
docker run --rm --platform linux/amd64 \
  officerl-sandbox:v1-lo26.2.4.2 verify-office-image
```

这是上游入口，本次没有执行。Apple Silicon上跑通Python测试，不等于确认整个amd64容器及训练栈都已原生适配Mac。

最后才考虑训练。仓库整合`uni_agent`与`verl`，提供DPPO-TV多轮训练配置；模型卡说明OfficeRL-9B基于Qwen3.5-9B训练。模型权重、训练资源、任务数据和外部评测依赖需要另外准备。

作者模型卡报告，SpreadsheetBench Verified从基座9B的42.0%提高到60.8%，相差18.8个百分点；WordEval从13.1%提高到19.8%。这些是作者在其评测协议下的结果，本次没有复现。提升也不表示办公编辑已经可靠到无需验收，例如19.8%的指标本身仍提示很大的能力缺口。

![小M同时检查目标修改与未被破坏的原内容，旁边留出人工阅读和渲染复核的位置](../../assets/images/officerl-office-editing-verified-rules-dataset-review-fig-03.png)

## 论文补充：文件更合格，交互也可能更长

2026年12月9日补充核对论文表4(a)：在96个验证任务上，作者报告完整性检查清零的回合占比，从基座的19.5%降至训练step32的1.0%；但step16到step32，触及轮次上限的比例从1.0%升至27.1%。这些是论文结果，本次未复现训练或评测。

这提醒我们，把文件交付得更可靠与缩短处理过程，是两个需要同时观察的目标。业务试验除了检查最终文件，也应记录完成率与交互成本，避免只用一个平均得分判断能否上线。上述原始评分测试保留为此前结果，没有因补充论文而重新运行。

## 许可和采用判断

仓库代码采用Apache 2.0；OfficeRL-500数据卡为CC BY 4.0。模型卡列出Apache 2.0，同时须遵循Qwen3.5-9B基座的适用条款。PersonaHub、外部基准和其他随附资源仍应分别检查，不应把整个研究栈归为一种许可。

OfficeRL适合希望研究文件编辑奖励、构建办公智能体验收集、或开展可验证任务训练的团队。若只是需要日常改几份文档，先写少量可复查的验收条件，往往比立即搭建完整RL系统更有收益。

它提供了一个很好的工程起点：将“成功”从助手的叙述转到交付物的证据。不过，奖励系统本身也要接受审计；一旦规则有漏洞，强化学习可能把漏洞利用得更熟练。

## 常见问题

### OfficeRL-500是不是恰好500个任务？

不是。当前数据卡和查看器元数据列出525条训练任务与96条验证任务。675是代码中的规则目录数量，不能混用。

### 能否下载仓库后直接获得办公助手？

不能。仓库包含评分、任务合成和训练环境；模型权重及运行依赖需要单独准备。本文只运行了评分组件测试。

### 规则通过就代表文件可以交付吗？

不一定。还要检查原内容保留、公式重算与文件结构，并根据业务需要做视觉渲染和人工抽查；没有写进规则的要求不会自动得到保证。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: OfficeRL turns office editing into tasks with verifiable file outputs. Its scorer tests pass locally, but this does not reproduce model training, LibreOffice recalculation or real-world document quality.

## What OfficeRL actually provides

Baidu's OfficeRL combines Word, Excel and PowerPoint tasks, deterministic OOXML scoring, verified task synthesis and a multi-turn reinforcement-learning recipe. It is research infrastructure rather than a ready-to-install desktop assistant.

Repository: https://github.com/baidu-frontier-research/OfficeRL

Paper: https://arxiv.org/abs/2612.13448

Dataset: https://huggingface.co/datasets/baidu-frontier-research/OfficeRL-500

Model: https://huggingface.co/baidu-frontier-research/OfficeRL-9B

This review fixes code revision `8dc1e478dd5a534ed2a5b961a8d3711a993d67c5`, checked on December 9, 2026. Author-reported benchmarks are distinguished from our component checks.

![Little M delivers an Office file to an evidence-based checking desk](../../assets/images/officerl-office-editing-verified-rules-dataset-review-fig-01.png)

## Dataset size and rule coverage are different quantities

The dataset card and Hugging Face viewer size endpoint report 525 training tasks and 96 validation tasks. Each application contributes 175 training and 32 validation tasks. We checked metadata, rather than downloading and auditing every row of the roughly 504 MB Parquet release.

The executable registry contains 675 rules: 233 for Word, 204 for Excel and 238 for PPT. According to the card, training tasks use 493 distinct rules, so the release should not be presented as complete coverage of the catalog.

Tasks contain one, two, four or six goals. The card counts 1,275 training goals and 312 validation goals. Rows package prompts, metadata, base64 seed documents and `officerl_rules_task_json` scoring configuration together.

Although the synthesis pipeline includes a Common Crawl document route, the authors state that the released dataset is fully synthetic. This provenance statement is not our independent privacy audit of all samples.

## Deterministic rewards still need scrutiny

OOXML files are packages of XML parts, styles, relationships and document contents. Executable rules make many edits inspectable without asking another model for an overall impression. Grouped conditions also mean that satisfying one local condition may not complete a goal.

The failure modes remain important: wrong selectors, imitation objects and stale formula caches can all produce misleading rewards. OfficeRL therefore includes whole-file checks for content preservation, XML and content types, package structure, anti-imitation and headless LibreOffice recalculation.

![Little M follows a loop from seed document and requested edit to inspectable evidence](../../assets/images/officerl-office-editing-verified-rules-dataset-review-fig-02.png)

For example, a target cell can contain the expected value while another sheet has been deleted. That is an engineering illustration of why preservation matters, not an additional real-document experiment performed here.

The reusable idea is to distribute the starting file, requested changes and acceptance evidence together. Structural correctness still differs from readable layout, appropriate meaning and trustworthy charts. Rendering checks and human sampling remain useful for requirements outside the rule set.

## What we ran locally

In an isolated Python 3.12.15 environment, with upstream source unchanged, we ran:

```bash
python -m pytest tests/officerl_rules -q \
  --junitxml=scorer-pytest.xml
```

The original suite reported 3,300 passed tests, 8,582 passed subtests and six warnings from duplicate ZIP-entry fixtures. Subtests are nested checks and should not be added to the main count as independent tests.

An initial attempt failed because the existing environment lacked test dependencies. We preserved that log, installed dependencies in a separate environment, and used pytest to collect function-style tests as well. No upstream source was changed to obtain a pass.

This verifies scorer-component behavior under this environment. It does not verify Docker, actual LibreOffice recalculation, desktop rendering, model inference, RL training or external benchmarks. Fixtures and mocks also limit what these results establish about arbitrary real files.

Research snapshot and logs: https://github.com/MushroomDAO/blog/tree/main/source/20261209-officerl

## A practical adoption path

Start with one business task whose acceptance conditions can be stated precisely. Preserve the seed, result and scoring configuration. Include a negative example that satisfies the visible edit while damaging unrelated content. Establish that the checker separates these outcomes before expanding coverage.

Next inspect the official `linux/amd64` sandbox and its `verify-office-image` entry point, using the build commands in the Chinese section and upstream README. We did not execute that container. Passing Python tests on Apple Silicon does not establish native compatibility of the full training stack.

Only then consider the `uni_agent` and vendored `verl` integration and DPPO-TV training configuration. The authors train OfficeRL-9B from Qwen3.5-9B; weights, compute, data and external evaluation dependencies are separate requirements.

The model card reports SpreadsheetBench Verified improving from 42.0% for the 9B base model to 60.8%, an increase of 18.8 percentage points. WordEval rises from 13.1% to 19.8%. These are author-reported results, not our reproduction or evidence that manual acceptance is unnecessary.

![Little M checks both the requested change and preserved content, leaving room for visual review](../../assets/images/officerl-office-editing-verified-rules-dataset-review-fig-03.png)

## Paper update: better files can require longer interactions

Our December 9 review of Table 4(a) found an important tradeoff. Across 96 validation tasks, the authors report integrity-zeroed episodes falling from 19.5% for the base model to 1.0% at training step 32. Between steps 16 and 32, however, the turn-cap rate rises from 1.0% to 27.1%. We did not reproduce these training or evaluation results.

Reliable delivery and shorter interactions deserve separate measurement. A business trial should track completion and interaction cost alongside file checks. The earlier scorer-test results remain historical; we did not rerun them merely to add this paper source.

## Licensing and judgment

Code is Apache 2.0; the dataset card specifies CC BY 4.0. The model card lists Apache 2.0 alongside applicable Qwen3.5-9B base terms. PersonaHub, benchmarks and other resources require their own license review.

OfficeRL is useful for teams building document-editing acceptance tests or studying verifiable rewards. For ordinary document work, a small set of inspectable checks may deliver value before a full RL deployment does. The reward system must also be audited: training can make exploitation of a flawed checker more effective.

## FAQ

### Does OfficeRL-500 contain exactly 500 tasks?

No. Current metadata lists 525 training and 96 validation tasks. The 675-rule registry is a separate count.

### Is cloning the repository enough to get an office assistant?

No. It supplies scoring, synthesis and training infrastructure. Model weights and runtime dependencies must be prepared separately.

### Is passing the rules sufficient for delivery?

Not always. Preservation, recalculation and package checks matter, while visual and semantic requirements may still need rendering and human review.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
