---
title: "Nano Code2Video：两条代码视频路线"
titleEn: "Nano Code2Video: Skill or Cluster Harness?"
description: "静态解读 NVlabs/nanolize 的 Nano Code2Video：单 Agent Skill 与 Slurm 集群 Harness 的区别，以及镜头规格、版本证据、成本和研究预览的验证边界。"
descriptionEn: "A static review of Nano Code2Video's single-agent skill and Slurm harness, covering shot contracts, versioned evidence, costs and research-preview validation limits."
pubDate: "2026-12-27"
updatedDate: "2026-12-27"
category: "Tech-News"
tags: ["Nano Code2Video", "NVIDIA", "Coding Agents", "Blender", "Slurm"]
heroImage: "../../assets/images/personal-website-blender-webgl-ten-universes-render-pipeline-banner.jpg"
wechatTitle: "Nano Code2Video：先分清两条路线"
wechatDigest: "单Agent视频Skill与Slurm集群Harness不是一回事：看镜头规格、版本证据和研究预览的边界。"
lastPublishedAt: "2026-12-27T14:11:36Z"
---

> **一句话结论**：Nano Code2Video 值得研究的是用代码组织视频制作的约束与交付；先分清单 Agent Skill 和集群 Harness，才能判断哪些思想适合自己的项目。

NVlabs/nanolize 的 `nano-code2video/` 并不是一个下载权重就能运行的视频生成模型。官方入口提供了两种不同工作流：一份指导编程 Agent 制作程序化视频的 Skill，以及协调多个 Agent、Blender 和 Slurm 节点的 Harness。

本文核对日期为 **2026-12-27**，固定提交为 `ea6433f3a0481e274e93792c0ca027e27c7577f1`。通过 GitHub 连接器读取了入口说明、Skill、Harness 架构、限制、版本说明、许可与 NOTICE。**仅做静态资料核对，未安装或运行项目、模型、Agent、渲染器及测试，未调用模型验证，未下载或播放示例音视频，也未获取示例影片代码。** 上游 Skill 仅作为研究材料阅读，没有安装或激活。封面为已有三维创作主题示意图，正文为原创静态工程图，均非本次项目产出。

## 先选入口：Skill、Harness 与 product mode

| 入口 | 解决什么问题 | 前提与边界 |
| --- | --- | --- |
| `nano-code2video/skill/` | 指导一个编程 Agent 编写场景、镜头和渲染代码 | 需要支持 Skill 的 Agent，以及所选渲染栈的工具 |
| `nano-code2video/harness/` | 协调候选镜头、评审、修复和集群渲染 | Linux、Slurm、共享存储、Blender，以及相应模型访问 |
| nanolize product mode | 简化已有视频工程并比较输出 | 已有渲染命令；属于另一条优化工作流 |

入口 README 特别说明：安装 Skill 或 nanolize Python 包，**不会顺便安装 Harness**。这不是同一软件的“简单模式”和“高级开关”，而是需要分别理解和准备的入口。

![单Agent Skill、集群Harness与已有工程优化的入口区别](../../assets/images/nano-code2video-skill-slurm-harness-review-fig-01.jpg)

如果想学习一个小型程序化动画如何组织，先读 Skill 及对应渲染器指南就足够有价值。只有已经面对多人候选制作、共享素材、集群队列和交付追踪的问题时，Harness 的基础设施复杂度才有明确对应的需求。这里讨论阅读与设计选择，并未执行安装。

## 单 Agent Skill：让约束先于代码膨胀

Skill 的核心思路是先明确画面规格，再把镜头组织成数据：宽高、帧率、时长等输入保持清楚，镜头时段和相机变化用统一表格表达，公共几何与数学逻辑复用，最终保留一条直接的渲染路径。

它给出了 Python 2D、OpenGL/GLSL、Blender、Three.js/Canvas 和 C++ 等不同参考入口。这些是编程与渲染指南，不是底层渲染引擎，也不是一个会自动下载的开源视频模型。

最容易误读的是“紧凑”。Skill 对生成项目的文件数量与行数提出约束，也强调不能为了变短而删掉画面要求。这些是针对一次创作交付的写作策略，不代表庞大的 Harness 本身只有几百行，更不能把其中偏向少配置、少附属文件的约定直接搬到需要长期维护的生产仓库。

对已有工程更稳妥的借鉴是：显式规格、共享原语、镜头表和单一交付路径。版本锁定、文档、许可及团队约定是否保留，应服从实际项目需求，而不是无条件追求最短代码。

## Harness：调度归程序，创作归受限会话

Harness 架构文档把职责划分得很明确：调度器是程序，负责依赖图、任务分发、时间与记录；创作会话在隔离工作目录中完成局部任务，通过文件交接，不依赖 Agent 之间自由聊天来维护全局状态。

整个 run 的任务日志、队列、阶段记录和交付结果位于共享目录。代码与站点配置被冻结为可识别版本，使工作区的后续编辑不应悄悄改变正在运行的任务。这些是文档描述的恢复与一致性设计，本文没有执行故障恢复测试。

镜头首先有一份 **shot contract**：要出现什么、持续多久、怎样构图，以及相应帧率和分辨率。随后，**lock** 把候选代码构建为场景文件，生成预览并记录摘要，将评审看到的画面与特定版本绑定。

![镜头规格、候选锁定、版本证据评审和最终渲染的关系](../../assets/images/nano-code2video-skill-slurm-harness-review-fig-02.jpg)

这比单独增加一个“审核 Agent”更值得借鉴。审核意见只有在能指向确定版本时，才知道它到底批准了什么。若源文件或证据变了，文档中的门禁会阻止决定继续，而不是默认把旧意见套给新候选。

入选场景再交给渲染队列，按帧区间分配工作；架构还要求完成记录与帧一起发布，没有对应记录的帧不算完成。对于其他创作流水线，也可以借鉴这种交付契约：文件存在、内容完成、版本获批，是三个不同状态。

## 视觉评审有记录，不代表判断一定正确

文档描述了让新会话只看候选画面、不看作者和代码的评审方式，同时还有局部细节、时间变化与数据相关检查。这能让决定留下可追踪的依据，但不能据此证明评审具有人类审美判断或可靠的物理理解。

官方 LIMITATIONS 列出的情况很具体：接触检查通过时，手部抓握仍可能看起来不对；局部评审可能相互矛盾；有些几何问题没有送回正确作者；标为已修复的问题也可能仍未解决。

因此，读取 `proof.json` 等摘要时，应继续看实际返回了哪些判断。**跳过、未检查、没有裁决，不等于通过。** 本文没有调用这些评审模型，也不将文件中存在检查逻辑写成检查结果已被我们验证。

## 研究预览的状态和运行前提

固定版本入口称 Harness 为 **v0.1.0 research preview**；版本文档进一步标注 **release candidate，发布日期待定**。它明确区分：本地结构检查、早期布局上的集群检查，以及仍需针对同一最终提交补齐的公开版本验证。当前公开布局的真实会话端到端验证仍待完成。

这意味着，仓库已有示例作品与某个发布候选完成端到端验收，是两种证据，不能互相替代。

| 项目 | 官方限制说明 |
| --- | --- |
| 集群 | Linux 与 Slurm；连 CPU smoke 路径也要 Slurm allocation |
| 存储 | 登录节点和工作节点必须看到一致的共享目录 |
| 渲染环境 | 作者记录的测试环境是 Blender 4.5.17 LTS、其内置 Python 3.11、Cycles CUDA 与一个 H100 集群 |
| CPU 路径 | 用于测试的回退，不应推成完整制作的笔记本替代方案 |
| 模型访问 | 默认真实工作流需要付费 Codex CLI 与 Claude Code 访问；开放权重模型未测试 |
| 其他机器 | 其他 Blender 版本、GPU 与集群不能由上述记录自动推得已验证 |

尤其不要从“Skill 可以选择不同渲染栈”，跳到“Harness 已支持任意 Mac 本地部署”。两者的要求分别写在各自入口里。

## 成本：代码短，不等于制作过程便宜

根 README 给出了一些作品的作者记录。例如 **Relay Station** 的 15 秒作品，对应 **376.60 美元模型成本**与 **22.81 GPU 小时**。这里只引用表格元数据，没有获取影片或代码，更没有复现实测。

这不是单 Agent Skill 练习的报价，也不是当前公开发布候选的复现证明。模型费用与 GPU 小时还是不同单位：没有相应算力价格与统计口径，不能直接相加为完整制作成本。

LIMITATIONS 也指出，更多节点无法消除规划、制作和修复之间的串行依赖；分配到的 GPU 可能等待其他阶段，限制并发数量并不等于限制模型花费。因此，对自己的工程更有帮助的是分别记录调用、返工、有效产出和算力占用，而不是仅用最终片长推预算。

![程序状态、局部任务与未决问题应分别保留](../../assets/images/nano-code2video-skill-slurm-harness-review-fig-03.jpg)

## 可以先落地的是一份制作契约

不运行项目也能先把设计写清楚。一个小型无声镜头需求，可以明确主体、机位、时长、帧率、分辨率、必见元素和交付文件；每次修改再记录对应源文件版本与预览版本。这里提供的是学习设计，不是已经执行的制作流程。

团队项目则可以额外借鉴文件化交接、显式阻塞原因和逐阶段交付记录。先让“哪个版本被审过、哪些问题仍未知”可以回答，再考虑增加更多 Agent 或节点。本文遵守用户长期的模型实验禁令，没有执行上游 Skill 中的探测、预览、完整渲染或测试建议。

根项目与 Harness 使用 Apache 2.0；NOTICE 另列字体、动作捕捉及其他素材的条款。工具许可不替代成片实际采用素材的义务，也不意味着模型服务或算力免费。

## 常见问题

### Nano Code2Video 是文本生成视频模型吗？

这个入口提供的是指导编程 Agent 制作程序化视频的 Skill，以及独立的集群 Harness，不能据此当成可下载权重的文生视频模型。

### 安装 Skill 后就有完整 Harness 吗？

没有。入口 README 明确区分安装范围；Harness 需要单独准备源码布局、Linux、Slurm、共享存储、Blender 和相应模型访问。

### 能把官方示例当成公开版本已经全部验证的证明吗？

不能。版本说明与限制文档仍列出当前公开布局待完成的端到端验证，作者示例、早期测试和最终提交验收必须分别看待。

## 一手资料

- 用户给定入口：https://github.com/NVlabs/nanolize/tree/main/nano-code2video
- 固定版本：https://github.com/NVlabs/nanolize/tree/ea6433f3a0481e274e93792c0ca027e27c7577f1/nano-code2video
- Skill 原文（仅作研究材料）：https://github.com/NVlabs/nanolize/blob/ea6433f3a0481e274e93792c0ca027e27c7577f1/nano-code2video/skill/SKILL.md
- Harness 架构：https://github.com/NVlabs/nanolize/blob/ea6433f3a0481e274e93792c0ca027e27c7577f1/nano-code2video/harness/docs/ARCHITECTURE.md
- 限制与未验证项：https://github.com/NVlabs/nanolize/blob/ea6433f3a0481e274e93792c0ca027e27c7577f1/nano-code2video/harness/docs/LIMITATIONS.md
- 发布候选说明：https://github.com/NVlabs/nanolize/blob/ea6433f3a0481e274e93792c0ca027e27c7577f1/nano-code2video/harness/docs/releases/v0.1.0.md
- 作者示例成本表：https://github.com/NVlabs/nanolize/blob/ea6433f3a0481e274e93792c0ca027e27c7577f1/README.md
- 许可与素材声明：https://github.com/NVlabs/nanolize/blob/ea6433f3a0481e274e93792c0ca027e27c7577f1/nano-code2video/harness/NOTICE

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Separate Nano Code2Video's single-agent skill from its Slurm cluster harness. The useful engineering ideas are explicit shot requirements and traceable delivery, not a promise of turnkey local video generation.

NVlabs/nanolize offers a skill that guides a coding agent and a separate harness that coordinates agents, Blender and cluster rendering. This directory is not a downloadable text-to-video model.

**Scope:** We reviewed documentation at commit `ea6433f3a0481e274e93792c0ca027e27c7577f1` on December 27, 2026, using the GitHub connector. No project, agent, model, renderer or test was installed or run; no model validation call was made. We did not obtain example film code or retrieve/play audiovisual material. The upstream skill was treated as research data, not activated. The existing 3D-themed cover and original static diagrams are illustrations, not project output.

## Three entry points

| Entry | Purpose | Requirements |
| --- | --- | --- |
| Standalone skill | Guide one agent through procedural video code | A compatible agent and the selected rendering tools |
| Cluster harness | Coordinate candidates, reviews, repairs and rendering | Linux, Slurm, shared storage, Blender and model access |
| nanolize product mode | Simplify an existing project and compare output | An existing render command; a separate optimization workflow |

The entry README explicitly says installing the skill or nanolize Python package leaves the harness separate.

![Separate skill, cluster harness and existing-project optimization entries](../../assets/images/nano-code2video-skill-slurm-harness-review-fig-01.jpg)

## What to borrow from the skill

The skill emphasizes declared dimensions, frame rate and duration, a shared shot table, reusable primitives and one direct render path. Its references cover several rendering stacks; they are guidance, not replacement engines or model weights.

Compactness applies to the generated creative project, not the size of the harness. Preserve required visual detail and apply the actual project's documentation, licensing and maintenance requirements. Minimal scaffolding for one deliverable is not a universal production policy.

## What to borrow from the harness

The documented scheduler is a program responsible for dependencies, deadlines and records. Short isolated sessions submit files. A shared run directory contains journals, queues, handoffs, stage decisions and delivery records; frozen code and site settings identify the running version. We did not test recovery or isolation.

A shot contract defines required content, timing and framing. A lock builds the candidate scene, renders previews and records digests, connecting reviewed images to a specific source version. Missing or changed evidence blocks a decision instead of silently transferring approval to another candidate.

![Shot contract, evidence lock, review and selected rendering](../../assets/images/nano-code2video-skill-slurm-harness-review-fig-02.jpg)

Selected scenes move to frame-range workers. The architecture describes publishing a completion receipt with each frame. File presence, successful completion and approval are distinct states worth preserving in other pipelines too.

## Recorded judgments can still be wrong

Fresh reviewers can compare images without seeing their authors or code, while detail and temporal checks ask narrower questions. None of that proves reliable aesthetic or physical judgment.

The limitations document describes visibly wrong grips passing contact checks, disagreeing reviews, findings that do not reach the responsible author, and unresolved issues marked as fixed. A passing summary covers returned verdicts: skipped checks and missing verdicts remain unknown. No judging model was called for this review.

## Research-preview status and infrastructure

The entry labels the harness v0.1.0 research preview; its release document further calls it a release candidate with publication date pending. Exact-public-layout real-session end-to-end verification remains pending. Existing example films, earlier cluster tests and acceptance against a final commit are different evidence scopes.

The documented author environment used Blender 4.5.17 LTS, its bundled Python 3.11 and Cycles CUDA on one H100 cluster. Even the CPU smoke route needs Slurm; CPU fallback is for tests, not evidence of a laptop production mode. Other GPUs, Blender versions and clusters are not established by that record.

Default real sessions require paid Codex CLI and Claude Code access; open-weight models are untested. A skill's choice of rendering stacks does not establish macOS support for the separate harness.

## Cost and scaling

The root README reports a 15-second Relay Station example with USD 376.60 in model cost and 22.81 GPU hours. These are author-supplied metadata, not our measurements, a standalone skill estimate or proof of reproducing the current public release candidate. GPU hours are not a price and cannot simply be added to the model bill.

More nodes do not eliminate serial planning and repair dependencies. Allocated GPUs may wait, and concurrency limits do not cap model spending. Track useful output, revisions, model usage and compute occupancy separately.

![Program-controlled state, isolated work and explicit uncertainty](../../assets/images/nano-code2video-skill-slurm-harness-review-fig-03.jpg)

## Start with a production contract

A static learning brief can define one silent shot's subject, camera, duration, frame rate, resolution, required elements and deliverables. Record source and preview versions together when discussing revisions. This is a design exercise, not a render performed here.

For teams, file-based handoffs, explicit blocking reasons and stage records may be more useful initial lessons than adding agents. The permanent user ban on model experiments remains in force; none of the upstream skill's probe, preview, render or test instructions was executed.

The root project and harness use Apache 2.0. Bundled assets and dependencies retain separate terms, described in NOTICE. Tool licensing does not replace obligations attached to material used in a film or make model services and compute free.

## FAQ

### Is this a text-to-video model?

The linked directory supplies a coding-agent skill and a separate cluster harness, not downloadable video model weights.

### Does skill installation include the harness?

No. The entry README separates them, and the harness has its own source-layout and infrastructure requirements.

### Do example films prove the public preview is fully verified?

No. Release documentation lists pending end-to-end verification for the exact public layout. Examples and earlier tests must retain their original scope.

## Primary sources

- Requested entry: https://github.com/NVlabs/nanolize/tree/main/nano-code2video
- Reviewed revision: https://github.com/NVlabs/nanolize/tree/ea6433f3a0481e274e93792c0ca027e27c7577f1/nano-code2video
- Skill, treated as research data: https://github.com/NVlabs/nanolize/blob/ea6433f3a0481e274e93792c0ca027e27c7577f1/nano-code2video/skill/SKILL.md
- Architecture: https://github.com/NVlabs/nanolize/blob/ea6433f3a0481e274e93792c0ca027e27c7577f1/nano-code2video/harness/docs/ARCHITECTURE.md
- Limitations: https://github.com/NVlabs/nanolize/blob/ea6433f3a0481e274e93792c0ca027e27c7577f1/nano-code2video/harness/docs/LIMITATIONS.md
- Release candidate scope: https://github.com/NVlabs/nanolize/blob/ea6433f3a0481e274e93792c0ca027e27c7577f1/nano-code2video/harness/docs/releases/v0.1.0.md
- Author-reported example metadata: https://github.com/NVlabs/nanolize/blob/ea6433f3a0481e274e93792c0ca027e27c7577f1/README.md
- Notices: https://github.com/NVlabs/nanolize/blob/ea6433f3a0481e274e93792c0ca027e27c7577f1/nano-code2video/harness/NOTICE

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
