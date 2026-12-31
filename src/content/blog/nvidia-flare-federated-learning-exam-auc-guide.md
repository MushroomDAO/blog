---
title: "NVIDIA FLARE：联邦学习的16%和38%怎么算？"
titleEn: "NVIDIA FLARE and EXAM: What Did 16% and 38% Measure?"
description: "NVIDIA FLARE 让多家机构在本地训练并汇总模型更新。回到 20 家机构参与的 EXAM 研究，拆解 24 小时氧疗预测中两组平均 AUC 的比较基线，区分跨站点评估与独立验证，梳理联邦学习项目的出站数据、授权和验收问题。"
descriptionEn: "Read the two AUC baselines behind EXAM’s 16% and 38% gains, trace its link to NVIDIA FLARE and review what leaves each site during federated learning."
wechatTitle: "NVIDIA FLARE：20家机构的两组提升怎么算？"
wechatDigest: "同一个0.920，为什么能算出16%和38%？回到原论文，看单院模型在哪里参加考试。"
pubDate: "2026-12-31"
updatedDate: "2026-12-31"
category: "Tech-News"
tags: ["NVIDIA FLARE", "联邦学习", "医疗AI", "数据隐私", "开源工具"]
heroImage: "../../assets/images/gpuworks-gpu-pooling-sharing-network-boundaries-guide-banner.jpg"
lastPublishedAt: "2026-12-31T03:31:24Z"
---

> **一句话结论**：NVIDIA FLARE 支持各机构在本地训练、汇总模型更新。常被引用的 16% 和 38% 来自 EXAM 研究同一项预测的两种比较。要读懂差别，先问单院模型在哪些医院的测试集上参加了考试。

假设甲医院训练了一个模型。院长想知道，把它换成多院合作的版本，本院能得到多少改善？乙医院关心的却是另一件事，甲医院训练出来的模型，到了自己这里还好用吗？

这两个问题都可以用平均 AUC 来讨论。只要换一换考试地点，就会得到两条不同的起跑线。

## 16% 和 38% 为什么都指向 0.920？

2021 年，Nature Medicine 发表了 EXAM 研究。20 家机构参与，研究团队用胸部 X 光片、生命体征和实验室数据，预测有症状的 COVID-19 患者到急诊后可能需要的氧疗支持。下面两组数字都来自论文图 2 的 **24 小时预测**。

**先让各家模型在自己的医院考试。** 各单站模型在各自测试集上的平均 AUC 为 0.795，联邦模型达到 0.920。差值是 0.125，除以原来的 0.795，得到约 16% 的相对提升。

**再把各家模型放到所有参与站点的测试集上。** 单站模型的平均 AUC 降到 0.667，联邦模型仍为 0.920。差值变为 0.253，除以 0.667，得到约 38%。论文把这种跨站点表现称为泛化能力。

![EXAM 的两组平均 AUC 比较，单站基线分别为 0.795 和 0.667，联邦模型均为 0.920](../../assets/images/nvidia-flare-federated-learning-exam-auc-guide-fig-01.jpg)

把这两行盖住右半边，最值得注意的数字反而是左边的 0.667。它提醒接收模型的一方，原医院的成绩单很难回答本院能否直接采用。这个平均值也没有告诉乙医院，它自己究竟会改善多少。

AUC 衡量模型区分不同结局的能力。0.920 不能读作每 100 名患者中有 92 人预测正确。16% 和 38% 不能相加，更不能据此推算患者获益。换成 72 小时预测，作者报告的两项相对提升也变成了 18% 和 34%。

论文另设了三家没有参与训练的医院做独立验证，直接评估既有模型。**38% 来自参与站点之间的比较**，不能拿它当作这三家医院的验证成绩。

论文原文及图 2：https://www.nature.com/articles/s41591-021-01506-3

## EXAM 用的是哪一代 NVIDIA 软件？

论文方法部分写的是 TensorFlow 和 NVIDIA Clara Train SDK。NVIDIA 在介绍 FLARE 2.0 时说明，FLARE 是 Clara Train 联邦学习软件的底层引擎。这解释了为什么今天讨论 FLARE 会提到 EXAM，也限定了这份证据的用途。研究比较了联邦训练和单站训练，没有比较今天几个软件框架的优劣。

NVIDIA 技术说明：https://developer.nvidia.com/blog/creating-robust-and-generalizable-ai-models-with-nvidia-flare/

容易混淆的还有项目名。做联邦计算的 Python SDK 是 NVIDIA/NVFlare。本站此前介绍过的 NVIDIA/flare-local-inference 则用 Rust 提供本地推理服务，两个仓库各自独立。

联邦学习仓库：https://github.com/NVIDIA/NVFlare

同名推理项目辨析：https://blog.mushroom.cv/blog/nvidia-flare-local-inference/

## 一轮联邦学习，有什么离开医院？

在 NVIDIA 给出的典型流程里，协调服务器向各站点分发模型。每家医院用本地数据训练，再把更新交给服务器聚合。下一轮，各家接收更新后的共享模型。这样就省去了把原始病历和影像集中到同一个数据库的步骤。

![同一协调服务先分发共享模型，两个站点分别本地训练，再由协调服务汇总更新](../../assets/images/nvidia-flare-federated-learning-exam-auc-guide-fig-02.jpg)

这里有个容易漏掉的细节。框架也支持联邦统计。如果合作方还想知道各院有多少样本、缺失哪些字段，作业就可能另外交换统计结果。审批材料里只写“病历不出院”，接收方还是无法知道自己会收到哪些文件。

可以把问题落到一条具体规则上。例如，某院某个分组只有一人，报表里是否仍然显示这一行？谁能看到站点名称？日志里是否保留了原始文件路径？这些问题要看实际作业和访问权限，单靠框架名称无法作答。

## 如果由你负责合作，先要哪三份材料？

**给数据负责人一份出站清单。** 将模型更新、样本统计、评估指标和故障日志分行列出。每行写清接收方、保留期限和删除责任人。对人数很少的分组，事先约定何时合并或省略。

**给研究负责人一张逐院成绩表。** 每行写一家医院，列出预测时点、样本量、单院基线、联邦结果和不确定性。把没参加过训练的医院单列。若某家医院的表现下降，先让该院看到自己的那一行，再讨论整体平均值。

**给运维负责人一份中止方案。** 如果乙院临时退出，谁可以暂停当轮聚合？已经分发的版本如何识别？下一轮能否继续，谁来签字？这些约定能让参与方知道退出究竟意味着什么。

![项目评审中，数据负责人核对出站清单，研究负责人核对比较口径，运维负责人确认中止与恢复安排](../../assets/images/nvidia-flare-federated-learning-exam-auc-guide-fig-03.jpg)

以上是 Mycelium Protocol 建议的项目评审方法。回到甲乙两家医院的讨论，我会请乙院先提出一个验收条件：“请把我们医院那一行单独给我看。”这句话能把一个漂亮的平均数变成可讨论的合作方案。

## 常见问题

### NVIDIA FLARE 可以商用吗？

仓库代码采用 Apache License 2.0，允许商业使用。再分发时要按许可处理许可证副本、修改说明和适用的署名通知。病历、模型权重和第三方依赖各有自己的使用条件。

### 原始数据留在本地，能保证隐私吗？

仅凭这一点无法保证。还要检查具体发送的更新和统计信息、接收权限、日志内容与保留规则。

### 每家医院都能提升 16% 吗？

不能这样推断。这个数字来自特定研究、特定时点和一组站点的平均值。本文仅静态核对论文、项目说明和许可，未安装或运行框架，未调用模型验证，未接触患者数据。

固定版说明：https://github.com/NVIDIA/NVFlare/blob/945a77e614c55e2ff96b8cb354e4e066ca31ee36/README.md

代码许可：https://github.com/NVIDIA/NVFlare/blob/945a77e614c55e2ff96b8cb354e4e066ca31ee36/LICENSE

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: NVIDIA FLARE supports local training and aggregation of model updates. EXAM’s reported 16% and 38% gains describe one prediction task with two baselines. The key question is where the single-site models took their tests.

Hospital A wants to know how much a collaborative model could improve performance on its own patients. Hospital B wants to know how well a model trained at A would travel. Both questions involve AUC, but they call for different test sets.

## Why do both comparisons end at 0.920?

In 2021, Nature Medicine published the EXAM study involving 20 institutions. The researchers used chest radiographs, vital signs and laboratory data to predict oxygen support needs for symptomatic patients with COVID-19 after emergency department presentation. Both figures below refer to the **24-hour prediction** in Figure 2.

**Test each local model at home.** Mean AUC was 0.795 for single-site models on their respective test sets and 0.920 for the federated model. Dividing the 0.125 difference by 0.795 gives a relative gain of about 16%.

**Evaluate across all participating test sets.** The single-site baseline fell to 0.667. The federated model again scored 0.920. Dividing the 0.253 difference by 0.667 gives about 38%. The authors used this comparison to assess generalizability.

![Two single-site AUC baselines, 0.795 and 0.667, lead to the same federated AUC of 0.920](../../assets/images/nvidia-flare-federated-learning-exam-auc-guide-fig-01.jpg)

Cover the right side of the chart. The 0.667 on the left explains why a receiving hospital should ask for local evidence. A score from the original hospital cannot tell B how well the model will work there. Neither can a pooled summary tell B its individual gain.

AUC measures discrimination. A value of 0.920 does not mean 92 correct decisions per 100 patients. The relative improvements cannot be added or translated directly into patient benefit. At 72 hours the authors reported different gains of 18% and 34%.

Three additional hospitals independently evaluated the model without retraining it. The 38% figure came from the participating sites, separate from that external validation.

Study and Figure 2: https://www.nature.com/articles/s41591-021-01506-3

## How does EXAM relate to NVIDIA FLARE?

The methods section names TensorFlow and NVIDIA Clara Train SDK. NVIDIA’s introduction to FLARE 2.0 identifies it as the engine behind Clara Train’s federated learning software. The study compared training arrangements. It cannot rank current software frameworks.

NVIDIA’s account: https://developer.nvidia.com/blog/creating-robust-and-generalizable-ai-models-with-nvidia-flare/

The Python SDK for federated computing lives in NVIDIA/NVFlare. The similarly named NVIDIA/flare-local-inference project covered here previously is a separate Rust inference runtime.

Repository: https://github.com/NVIDIA/NVFlare

Earlier coverage of the inference runtime: https://blog.mushroom.cv/blog/nvidia-flare-local-inference/

## What leaves a hospital during a round?

In NVIDIA’s example, a coordinator distributes a model. Each institution trains on local records and returns updates. The coordinator aggregates them and distributes the revised model for another round. The hospitals can keep source images and records in their own systems.

![A coordinator distributes a model and later aggregates the updates from two sites](../../assets/images/nvidia-flare-federated-learning-exam-auc-guide-fig-02.jpg)

FLARE also supports federated statistics. A job that reports sample counts or missing fields may exchange additional summaries. Knowing that medical records stay on site tells the recipient little about which files will arrive.

Consider a subgroup containing a single person. Will that row appear in a report? Who can see the site name? Will a diagnostic log retain a source file path? The answers depend on the job and its permissions.

## Which three documents should a partnership request?

**An outbound inventory for the data owner.** Give updates, counts, evaluation metrics and logs separate rows. Record the recipient, retention period and deletion owner. Agree when to combine or suppress small groups.

**A site-level scorecard for the research lead.** Include the prediction horizon, sample size, local baseline, federated score and uncertainty for each hospital. List independent sites separately. If performance falls at one site, give that hospital its own row before discussing the average.

**A stop plan for the operations lead.** If B withdraws, who can pause aggregation? How will the team identify the versions already distributed? Who decides whether another round can proceed?

![A data inventory, a site-level comparison and a stop plan answer different governance questions](../../assets/images/nvidia-flare-federated-learning-exam-auc-guide-fig-03.jpg)

These are Mycelium Protocol’s suggested review documents. Hospital B can start the discussion with one simple request. “Show us our row.”

## FAQ

### Can companies use NVIDIA FLARE commercially?

The repository uses Apache License 2.0, which allows commercial use. Redistribution carries obligations for license copies, notices of changes and applicable attribution. Data, weights and dependencies have separate terms.

### Does keeping records local guarantee privacy?

Local storage addresses only part of the question. Review updates, summaries, access rights, logs and retention for the actual job.

### Should every hospital expect a 16% gain?

No. The estimate averages results for a specific study and horizon. This static review covers the paper, documentation and license. We did not install or run the framework, test a model or access patient records.

Pinned README: https://github.com/NVIDIA/NVFlare/blob/945a77e614c55e2ff96b8cb354e4e066ca31ee36/README.md

License: https://github.com/NVIDIA/NVFlare/blob/945a77e614c55e2ff96b8cb354e4e066ca31ee36/LICENSE

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
