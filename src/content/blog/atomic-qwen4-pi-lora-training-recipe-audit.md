---
title: "Atomic Pi LoRA：训练参数与权重公开到哪一步？"
titleEn: "Atomic Pi LoRA: Training Recipe and Weights Audit"
description: "核对Atomic Chat为Qwen4和Pi训练的step070适配器：整理SFT、同步GRPO、LoRA参数、权重下载与评测条件，实际校验102400个参数及F16导出，复算四任务耗时与办公任务区间，并明确完整训练脚本、SFT数据和优化器状态等缺失材料。"
descriptionEn: "Audit Atomic Chat's Pi step070 LoRA: published training settings, weights and evaluation arithmetic, missing reproduction artifacts and separate HF reference code."
wechatTitle: "Atomic Pi：训练参数与权重核对"
wechatDigest: "最终适配器可下载，训练参数有说明，但完整原版训练复现材料尚未找齐。"
pubDate: "2026-12-12"
updatedDate: "2026-12-12"
category: "Tech-News"
tags: ["AI Agent", "LoRA", "GRPO", "模型后训练", "Pi", "本地模型"]
heroImage: "../../assets/images/atomic-qwen4-pi-lora-training-recipe-audit-banner.jpg"
lastPublishedAt: "2026-12-12T06:27:40Z"
---
> **一句话结论**：Atomic Chat 已公开 Pi step070 的权重、训练说明和逐次评测数据；完整原版训练脚本、SFT 数据及训练状态尚未在所查公开来源中找到。

这是一项让本地模型更适应编程智能体工作方式的后训练实践。对应发布物是 `AtomicChat/Qwen4-35B-A3B-Pi-LoRA`，不是此前 Harness Hub 的 Inkling Pi 适配器，也不是 Hugging Face 另一个 Qwen4 Pi 训练实验。

截至 2026 年 12 月 12 日，我们检查了模型发布文件、历史版本、官方应用与核心仓库目录及代码搜索，并下载小型适配器、复算公开评测 JSON。本文把能下载的材料、已披露参数、尚缺材料和独立参考代码分开列出，方便真正准备训练的开发者判断下一步。

官方模型与训练说明：https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Pi-LoRA

## 先确认：哪些东西真的公开了？

| 材料 | 核对结果 |
|---|---|
| 最终 step070 适配权重 | PEFT Safetensors、F16 GGUF 均可下载 |
| LoRA 配置 | adapter_config.json 可下载，含目标层、rank、alpha 和底座版本 |
| 独立可运行的合并模型 | 五档 GGUF，下载体积约 21.20～53.51GB |
| 训练过程说明 | 模型卡描述 SFT 初始化、同步 GRPO、奖励、部分超参数与硬件迁移 |
| 评测记录 | swe.json、ultra.json，包含逐次耗时、输出量、工具调用及通过标记 |
| 完整 Atomic 专用训练程序与启动配置 | 未在本次检查的公开来源中找到 |
| SFT 示范数据与初始 SFT checkpoint | 未找到下载入口；样本数、学习率、epochs、batch 未披露 |
| 完整训练任务清单、轨迹、逐步日志与优化器状态 | 未找到；公开的是统计说明和部分评测记录 |

当前模型版本固定为 `ae51b31112e4eb683e09bea57301e7ea4116f939`，发布目录有 19 个文件，未包含 Atomic 的训练脚本。官方 Atomic-Chat 和 atomic-chat-core 的完整主分支树，以及组织内 GRPO/SFT 代码搜索，也未定位到这次实验的 trainer。这不排除今后补发或另有未被搜索收录的仓库。

因此，准确的状态是：可以复用最终权重、复核部分评测、参考已披露配方；现在还不能据此声称能从原始底座完整重建同一个 step070。

![小M把可下载的权重和参数放在桌上，给尚缺的训练材料留出明确空位](../../assets/images/atomic-qwen4-pi-lora-training-recipe-audit-fig-01.png)

## 训练流程怎样从公开说明中复原？

第一步是准备原生 Pi 的示范。模型卡说，团队从 Qwen4-35B-A3B 出发，用记录下来的工具使用 episode 中的 assistant actions 训练监督适配器，再把它作为强化学习初始策略。底座固定版本是 `849378c8db0d4537b7c6731738147378729d8920`。示范的来源细节、完整数据与 SFT 训练配置没有同时发布。

第二步是让当前策略真正运行 Pi。收集阶段使用 Pi 0.74.2，在隔离工作区调用 read、edit、bash；每个任务以不同 seed 尝试四次，最后由可执行 verifier 对产物给出 0/1 奖励。采样时关闭 thinking，温度 0.8、top-p 1，并保留完整词表支持。

第三步是挑出组内有差异的任务。四次全成功或全失败，很难提供相对比较信号；说明中采用同时含成功与失败的 mixed groups。每次更新后，再用新策略收集新尝试。早期混合本地修复题与基于 UltraTerminal 材料的紧凑任务，从生成 checkpoint040 的 policy039 起，改为经过审核的 UltraTerminal 环境及其原始 grader。

第四步是同步 GRPO 更新。模型卡描述，在四次尝试的组内对奖励居中、缩放，记录动作 token 和行为策略 log probability，再由可微策略对 completion 评分。最终阶段使用等轨迹权重、完整 completion 梯度及概率比裁剪，限制一次更新偏离收集时策略的程度。

第五步是恢复训练与一致性检查。训练从 RTX A6000 迁移到八张 A100 SXM4 40GB，从 checkpoint037 连同优化器状态恢复。团队检查了量化行为策略与可微策略的 token 支持和概率一致性。最后一次更新覆盖八个任务的八组、61,935 个 completion token，报告平均概率比为 1.001。

第六步是导出与成对评测。最终适配器转成 F16 GGUF，再与 PEFT 张量核对。累计到 checkpoint070，记录了 5,172 次尝试，其中 5,088 次外部评分且基础设施有效；优化器消费了来自 39 个任务 ID 的 492 个 mixed groups。它们不是 5,172 道不同训练题，也不能把“070”当作已披露的 70 个 SFT epochs。

![小M把同一任务的四次尝试交给验收器，再用有成功也有失败的一组调整小适配器](../../assets/images/atomic-qwen4-pi-lora-training-recipe-audit-fig-02.png)

## Atomic 已披露的训练参数

以下来自模型卡与实际配置文件。学习率等优化器设置明确属于最终 GRPO 阶段，不应复制到尚未披露的 SFT 配置里。

| 项目 | Atomic step070 的公开设置 |
|---|---|
| 底座 | Qwen/Qwen4-35B-A3B，固定版本 849378c8… |
| 更新范围 | 文本层索引 39 的 q_proj、v_proj；底座冻结 |
| 层索引含义 | 配置有 40 层，39 是从零计数的最后一层 |
| LoRA rank / alpha / dropout | 8 / 16 / 0 |
| 收集 Harness 与工具 | Pi 0.74.2；read、edit、bash |
| 每任务组尝试数 | 4，使用不同 seed |
| 收集采样 | thinking off；temperature 0.8；top-p 1；完整词表 |
| GRPO 方式 | 同步；使用组内标准化奖励和 mixed groups |
| 后期每次更新组数 | 7～8 个不同任务的 mixed groups；最终为 8 |
| 轨迹与梯度 | 等轨迹权重，完整 completion 梯度 |
| 概率比裁剪范围 | [0.8, 1.2] |
| 优化器与学习率 | AdamW；常数 2×10⁻⁵ |
| weight decay / 梯度范数裁剪 | 0 / 1 |
| 奖励 | 任务 verifier 的二值完成结果 |
| 未披露细节 | SFT 超参数、完整各阶段配置、Adam β/ε、KL 系数等 |

这里最容易混淆的是奖励。Atomic 的说明写明奖励只来自任务完成，不能擅自补成“每少调用一个工具就加分”或“输出越短奖励越高”。后两种确实出现在别的 Harness 适配实验里，但不是这份说明所给出的 Atomic 奖励。

## 权重究竟有多小？怎样下载？

我们实际下载并读取了两份小权重，校验 SHA-256 与发布记录一致。四个 LoRA 张量合计 102,400 个参数；对 GGUF 的四段 F16 载荷逐一比较，结果与对应 F32 PEFT 张量转成 F16 后的字节完全一致。

| 文件 | 实际字节数 | 用途 |
|---|---:|---|
| adapter_model.safetensors | 410,152 | F32 PEFT 增量权重 |
| adapter.gguf | 205,792 | F16 GGUF 增量权重 |
| adapter_config.json | 1,169 | LoRA 参数与固定底座版本 |

这只是增量权重，仍需底座。LoRA 小，不代表训练时不需要底座前向、反向中的相关计算和激活内存；也不代表 35B 模型被压缩到 206KB。

下载小适配器和评测记录，无需下载完整合并模型：

```sh
hf download AtomicChat/Qwen4-35B-A3B-Pi-LoRA \
  --revision ae51b31112e4eb683e09bea57301e7ea4116f939 \
  --include adapter_model.safetensors adapter_config.json adapter.gguf LICENSE swe.json ultra.json \
  --local-dir atomic-pi-step070
```

PEFT SHA-256：`c88ff5e82288fc2c550847cfe57601dd81a16fc42485a880755079bb3c38b939`

GGUF SHA-256：`135fa675f82ff8399207c94bcb3a746ab24ae8f6b3cc8e1de078b9d8031179f7`

直达 PEFT：https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Pi-LoRA/blob/ae51b31112e4eb683e09bea57301e7ea4116f939/adapter_model.safetensors

直达 GGUF：https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Pi-LoRA/blob/ae51b31112e4eb683e09bea57301e7ea4116f939/adapter.gguf

发布许可为 Apache 2.0。旧 step020 仍可在历史版本 `1b7a84435433988c1184d876bbcdc3df0b30b095` 找到，不能把旧文件与 step070 的哈希混用。

## 42 分钟变 28 分钟，数据支持什么？

我们用 swe.json 重算四个 Open Library 代码任务：总时间为 2501.906→1678.545 秒，即约 41:42→27:59。耗时减少 32.91%，对应约 1.49 倍完成速度。这是同一结果的两种表达，不能说“耗时减少 49%”。

按发布记录，两者都通过四个任务；合计输出 token 只减少 3.15%，工具调用减少 4.23%。四个任务中，适配器两个更快、两个更慢。最大改善来自 Best Book Awards 任务，约 20:35→4:10。

做一个简单的敏感性检查：去掉这一个最大受益任务，其余三个任务合计反而慢约 12.81%。这不否定那次节省，而是说明四题、单仓库、每题单 seed 的试点不能稳定估计一般工作负载的收益。

UltraTerminal 是另一个面板：32 道办公任务、每题三个 seed，成功尝试由 79/96 提高到 85/96，增加 6.25 个百分点。我们按来源分层、以任务为单位重采样 10,000 次，得到约 [-1.04, +13.54] 个百分点的 95% 区间，与发布说明吻合，区间仍含零。

双方都成功的 72 次尝试中，平均时间反而从 47.02 秒到 48.40 秒，输出也略增。因此，这个面板应描述为观察到成功次数改善，不能描述为普遍更快、更省 token。

两组评测条件也不同。办公面板关闭 thinking、16,384 上下文，每次最多八个模型请求、每请求 512 输出 token；代码试点使用 Pi 0.85.1、xhigh、131,072 上下文、每请求 32,768 输出 token，最多 100 轮、两小时，运行在同一张 A100 40GB 上。

上述是对发布数据的算术和统计复核，没有重跑这些模型、任务或 grader。

## 有没有可供研究的训练参考代码？

有，但要明确它属于另一项实验。Hugging Face 的 TRL Recipes 提供同一 Qwen4 底座的 Harness 适配代码，包括数据准备、模型准备、训练器与 HF Jobs 启动脚本：

https://huggingface.co/spaces/trl-lib/trl-recipes/tree/2664e991c6bfebf7deeda4aa89b67dd15618caa1/recipes/harness-adapters/Qwen4-35B-A3B

重点文件是 `prepare_data.py`、`prepare_model.py`、`async_grpo_harbor.py`、`prepare_and_launch.py`、`train_hf_jobs.sh` 和 `recipe.yaml`。我们读取了这些文件，对四份 Python 文件做了语法解析，对 shell 启动脚本做了语法检查，没有运行 GPU 训练或提交云端 Job。

| 区别 | Atomic step070 | HF 参考实验的已发布运行 |
|---|---|---|
| GRPO | 同步 | AsyncGRPO |
| LoRA | rank 8；最后一层 q/v | rank 32；10 个全注意力层 q/k/v/o |
| 奖励 | 任务完成二值结果 | 完成结果加工具效率与长度项 |
| 产物 | checkpoint070 | step30、step50 的增量权重平均再压回 rank32 |
| 收集推理模式 | thinking off | high |

HF 配方还区分了已发布的 B300 运行和较早的 HF Jobs 脚本默认配置，并注明后者没有在 HF Jobs 的 GPU 上跑过。不能把一份可读启动脚本包装成已经验证的一键复现，更不能把这份脚本换个模型名就称为 Atomic 原版训练流程。

UltraTerminal 数据入口：https://huggingface.co/datasets/harness-hub/UltraTerminal

有公开数据集，不等于 Atomic 使用的 39 个训练任务、筛选过程和轨迹都已完整公开。正式复现前，还需要向发布方补齐这些材料。

![小M把原版实验和参考配方放在两张独立工作台上，逐项核对后再开始复现](../../assets/images/atomic-qwen4-pi-lora-training-recipe-audit-fig-03.png)

## 本地使用与训练复现分开做

如果当前目标是使用它，可以选底座加独立 LoRA，也可以下载已合并的 GGUF。五档合并文件分别约 21.20、23.39、34.80、35.92、53.51GB，都是磁盘下载体积，不能直接当作运行内存。

发布方用于独立适配器评测的底座是 AD-IQ4_XS，并给出 llama.cpp 版本 `c1ba741d4b2f9f4a05b3689f21ccfd74c59e3b06`。以下为其运行路径，本文未启动完整模型服务：

```sh
llama-server -m Qwen4-35B-A3B-AD-IQ4_XS.gguf \
  --jinja -ngl 99 -c 16384 --lora atomic-pi-step070/adapter.gguf
```

Pi 连接本机的 OpenAI 兼容端点，再按目标面板设置推理模式与预算。可以用 `/lora-adapters` 核对实际载入文件及 scale。若用 Pi070 合并 GGUF，适配更新已经在里面，不能再叠加同一 LoRA。

如果目标是训练，则先准备固定 Harness、独立验收器、干净的训练/评测划分和可回放轨迹。记录成功率、完成时间、工具调用、token 与失败类型，再决定是否修改奖励。不要只看四题总耗时，也不要用参考配方中的默认值填补 Atomic 未披露的参数。

## 常见问题

### 完整原版训练代码已经开源了吗？

本次核对未找到 Atomic 专用 trainer、完整启动配置、SFT 数据和优化器状态。公开说明较详细，但尚不足以完整重建同一个 step070；HF 的相关代码属于另一项实验。

### 206KB 就能独立运行 Qwen4 吗？

不能。205,792 字节对应 F16 LoRA 增量，需要匹配的完整底座。五档已合并 GGUF 仍需约 21.20～53.51GB 下载空间，运行时还有额外内存开销。

### 这个方法能让所有 Local Agent 快 49% 吗？

现有数据不支持。约 1.49 倍来自四个代码任务的总时间比，其中两个更慢；办公面板的共同成功样本也没有加速。需要在自己的任务与固定配置下重新评测。

## 来源与本次验证范围

Mycelium Protocol 下载了两份小适配器，核对哈希、张量形状及 F16 导出，复算了公开评测、任务分层 bootstrap 与去掉单题后的敏感性结果。未训练模型、下载完整底座或合并 GGUF，也未进行本机推理、速度或峰值内存测试。

训练参数清单、复算脚本、原始指标与查询记录保存在本次 source 归档。原帖地址已定位，但 X 原站抓取失败，关键结论采用可直接获取的官方模型卡与 JSON，而非转帖摘要：
https://x.com/atomic_chat_hq/status/2130356205969182752

此前 Inkling Pi 适配器的分析可作对照，但其参数与成绩不属于本实验：
https://blog.mushroom.cv/blog/inkling-pi-adapter-local-agent-evaluation-guide/

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->
> **TL;DR**: Atomic Chat publishes Pi step070 weights, a training description and paired evaluation metrics. The checked public sources do not provide its complete original training code, SFT data or resumable training state.

This audit concerns AtomicChat/Qwen4-35B-A3B-Pi-LoRA, not the earlier Inkling adapter or Hugging Face's separate Qwen4 Pi experiment. On December 12, 2026, we inspected the model files, history and official application repositories, downloaded the small adapters and recomputed the published measurements.

Official release: https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Pi-LoRA

## What is available?

| Artifact | Public status in our check |
|---|---|
| Final step070 weights | PEFT Safetensors and F16 GGUF |
| LoRA configuration | Target modules, rank, alpha and pinned base |
| Merged standalone models | Five GGUF choices, approximately 21.20–53.51GB |
| Training description | SFT initialization, synchronous GRPO and selected settings |
| Paired evaluation records | swe.json and ultra.json |
| Atomic-specific trainer and full launch configuration | Not located |
| SFT corpus, initialization checkpoint and full SFT settings | Not located |
| Complete training task inventory, trajectories, logs and optimizer state | Not located |

Release revision ae51b31112e4eb683e09bea57301e7ea4116f939 contains 19 files and no Atomic training script. We also checked complete main-branch trees for Atomic-Chat and atomic-chat-core and organization code searches. This is a statement about the checked public sources, not proof that no other repository can exist.

The practical conclusion is reusable weights and partially auditable evaluations, with an informative recipe that still lacks material needed to reconstruct the same training run.

![Little M separates downloadable release artifacts from missing training materials](../../assets/images/atomic-qwen4-pi-lora-training-recipe-audit-fig-01.png)

## How does the documented process work?

The team began with native Pi tool-use demonstrations, supervising assistant actions on Qwen4-35B-A3B. The base revision is 849378c8db0d4537b7c6731738147378729d8920. The SFT corpus, its exact configuration and initial checkpoint are not linked as downloadable artifacts.

The current policy then ran Pi 0.74.2 with read, edit and bash in isolated workspaces. Four differently seeded attempts formed a group. An executable verifier assigned a binary outcome. Collection used thinking off, temperature 0.8, top-p 1 and full vocabulary support.

Synchronous GRPO centered and scaled rewards within each group. Mixed groups containing successes and failures supplied relative learning signals. Action tokens and behavior log probabilities were recorded, and the differentiable policy scored completions. Early tasks mixed local repairs with compact UltraTerminal-derived material; policy 039, producing checkpoint 040, switched to reviewed UltraTerminal environments and their original graders.

Training moved from an RTX A6000 to eight A100 SXM4 40GB GPUs, resuming checkpoint 037 with optimizer state. The final update used eight groups from eight tasks and 61,935 completion tokens, with reported token support and a mean probability ratio of 1.001. These are publisher descriptions; the underlying complete training logs are not available in the release.

Through checkpoint 070, the team reports 5,172 attempts, 5,088 externally graded infrastructure-valid rollouts, and 492 consumed mixed groups from 39 task IDs. Attempts are not unique tasks, and checkpoint 070 does not establish 70 SFT epochs.

![Little M compares four graded attempts and uses a mixed-outcome group to update a small adapter](../../assets/images/atomic-qwen4-pi-lora-training-recipe-audit-fig-02.png)

## Which training settings are disclosed?

| Setting | Atomic documentation or configuration |
|---|---|
| Targets | q_proj and v_proj at text layer index39, the last of 40 layers |
| LoRA rank / alpha / dropout | 8 / 16 / 0; base frozen |
| Collection harness | Pi 0.74.2; read, edit, bash |
| Group size | Four attempts with different seeds |
| Collection sampling | Thinking off; temperature 0.8; top-p 1; full vocabulary |
| GRPO | Synchronous; mixed groups, within-group standardized rewards |
| Later update size | Seven or eight groups on distinct tasks; final update eight |
| Weighting and gradients | Equal trajectory weight, full completion gradients |
| Probability-ratio clip | [0.8,1.2] |
| Final-stage optimizer | AdamW, constant learning rate 2e-5 |
| Weight decay / gradient-norm clip | 0 / 1 |
| Reward | Binary task completion only |
| Missing settings | SFT hyperparameters, full stage configurations, Adam beta/epsilon and KL coefficient |

The learning rate belongs to the final GRPO stage, not an inferred SFT recipe. Likewise, tool-efficiency and token-length rewards used in other experiments should not be silently added to Atomic's completion-only reward.

## What did the weight inspection establish?

We downloaded 410,152-byte F32 PEFT weights and a 205,792-byte F16 GGUF adapter. Their SHA-256 hashes match the release. Four tensors contain 102,400 parameters; every GGUF F16 tensor payload exactly matches the corresponding PEFT tensor cast to F16.

These are incremental weights requiring the base. A small adapter does not remove the base computation or activation requirements during training.

```sh
hf download AtomicChat/Qwen4-35B-A3B-Pi-LoRA \
  --revision ae51b31112e4eb683e09bea57301e7ea4116f939 \
  --include adapter_model.safetensors adapter_config.json adapter.gguf LICENSE swe.json ultra.json \
  --local-dir atomic-pi-step070
```

PEFT SHA-256: c88ff5e82288fc2c550847cfe57601dd81a16fc42485a880755079bb3c38b939

GGUF SHA-256: 135fa675f82ff8399207c94bcb3a746ab24ae8f6b3cc8e1de078b9d8031179f7

Weights: https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Pi-LoRA/tree/ae51b31112e4eb683e09bea57301e7ea4116f939

The release uses Apache 2.0. Earlier step 020 remains at revision 1b7a84435433988c1184d876bbcdc3df0b30b095; its hashes must not be substituted for step070's.

## What does the time reduction show?

Recomputing swe.json gives 2501.906→1678.545 seconds across four Open Library issues: 32.91% less time, or a 1.49× completion-speed ratio. These are different expressions of the same observation, rather than a 49% reduction in duration.

Both models are recorded as passing4/4. Total output falls 3.15% and tool calls 4.23%. The adapter is faster on two issues and slower on two. The largest benefit is the Best Book Awards issue, approximately 20:35→4:10. Excluding that issue, the other three collectively take 12.81% longer with the adapter. This sensitivity check illustrates how strongly one task drives the four-item result.

UltraTerminal is a separate panel: 32 tasks, three seeds each,79/96→85/96 successes. Our 10,000-draw task-level bootstrap stratified by source gives an approximately [-1.04,+13.54] percentage-point 95% interval, consistent with the card and including zero. On the 72 attempts both models solve, mean time is 47.02→48.40 seconds and output tokens increase slightly. This panel does not demonstrate a general speed improvement.

Office-task evaluation disables thinking with 16,384 context tokens, at most eight model requests and 512 output tokens per request. The coding pilot instead uses Pi 0.85.1, xhigh, 131,072 context tokens, 32,768 output tokens per request, 100 turns and a two-hour budget on the same A100 40GB. Mixing those setups would misrepresent the results.

These are calculations on published records, not reruns of the models or graders.

## Is there related public training code?

Hugging Face provides a separate Qwen4 harness-adapter recipe:
https://huggingface.co/spaces/trl-lib/trl-recipes/tree/2664e991c6bfebf7deeda4aa89b67dd15618caa1/recipes/harness-adapters/Qwen4-35B-A3B

Its files include prepare_data.py, prepare_model.py, async_grpo_harbor.py, prepare_and_launch.py, train_hf_jobs.sh and recipe.yaml. We parsed four Python files and checked shell syntax without starting GPU training or submitting a cloud job.

| Difference | Atomic step070 | HF's released reference experiment |
|---|---|---|
| Optimizer loop | Synchronous GRPO | AsyncGRPO |
| LoRA | Rank 8, final-layer q/v | Rank 32, q/k/v/o on ten full-attention layers |
| Reward | Binary task result | Task result plus tool and length terms |
| Release | Checkpoint070 | Averaged step 30/50 weight deltas, compressed to rank 32 |
| Collection reasoning | Off | High |

The HF recipe also distinguishes its released B300 run from earlier HF Jobs script defaults and marks those scripts as not run on HF Jobs GPUs. Readable launch code is not evidence of a validated one-command reproduction, and it is not Atomic's original trainer.

UltraTerminal data: https://huggingface.co/datasets/harness-hub/UltraTerminal

A public source dataset does not establish that Atomic's exact 39-task selection and trajectories are published.

![Little M keeps Atomic's experiment separate from the reference recipe while checking reproduction requirements](../../assets/images/atomic-qwen4-pi-lora-training-recipe-audit-fig-03.png)

## Separate local use from retraining

The release offers five baked GGUF choices of roughly 21.20, 23.39, 34.80, 35.92 and 53.51GB. These are disk sizes, not measured runtime memory. Alternatively, use a compatible base with the separate adapter.

The runtime-adapter measurements used AD-IQ4_XS and llama.cpp revision c1ba741d4b2f9f4a05b3689f21ccfd74c59e3b06. The documented serving path is:

```sh
llama-server -m Qwen4-35B-A3B-AD-IQ4_XS.gguf \
  --jinja -ngl 99 -c 16384 --lora atomic-pi-step070/adapter.gguf
```

Connect Pi to the local compatible endpoint and match the intended reasoning mode and budgets. Check /lora-adapters for the loaded file and scale. Do not add the same adapter on top of a Pi070 baked GGUF: that applies the update twice. We did not start full-model inference.

For retraining, first establish a fixed harness, executable verifiers, separate evaluation tasks and replayable trajectories. Track quality alongside time, output and tool calls. Do not fill Atomic's missing values with defaults from a different experiment.

## FAQ

### Is the complete original training pipeline public?

Not in the sources checked here. Atomic's trainer, complete SFT material and resumable optimizer state were not located. HF's related scripts belong to a separate experiment.

### Can the 206KB adapter run on its own?

No. It needs a matching complete base model. Baked alternatives still require 21.20–53.51GB downloads and additional runtime memory.

### Does this make every local agent 49% faster?

The data do not establish that. The 1.49× ratio comes from four coding tasks, two of which become slower; jointly solved office attempts are not faster either.

## Sources and validation scope

Mycelium Protocol checked adapter hashes, tensor shapes and F16 conversion, recomputed paired metrics and a stratified bootstrap, and inspected release inventory and reference-code syntax. No training, full-base download, model inference, local speed benchmark or peak-memory measurement was performed.

The original post was located but X direct retrieval failed; the official card and JSON records support the analysis:
https://x.com/atomic_chat_hq/status/2130356205969182752

Earlier Inkling comparison, with different settings and results:
https://blog.mushroom.cv/blog/inkling-pi-adapter-local-agent-evaluation-guide/

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
