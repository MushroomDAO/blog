---
title: "SenseNova Decision 4B：Q4、Q8 文件怎么选？"
titleEn: "SenseNova Decision 4B: Which Files Do Q4 and Q8 Need?"
description: "核对商汤 SenseNova Decision 4B 的 GitHub、Hugging Face 与 ModelScope 文件清单，区分原版 GGUF 和 Q4、Q8，说明视觉投影文件、五种决策输出与 256K 上下文限制。"
descriptionEn: "Compare SenseNova Decision 4B files on Hugging Face and ModelScope, identify the shared projector and map five decision tasks to their outputs."
wechatTitle: "商汤 Decision 4B：装 Q4 为什么要两个文件？"
wechatDigest: "通用 GGUF 页面里的文件有 9.11 GB。真正的 Q4 和 Q8 各有独立仓库，还要配一个共用文件。"
pubDate: "2027-01-01"
updatedDate: "2027-01-01"
category: "Tech-News"
tags: ["SenseNova Decision 4B", "商汤", "GGUF", "多模态决策", "Hugging Face", "ModelScope"]
heroImage: "../../assets/images/sensenova-decision-4b-gguf-q4-q8-guide-banner.jpg"
lastPublishedAt: "2027-01-01T04:17:02Z"
---

想找 2.76 GB 的 Q4，却在商汤的 [GGUF 文件列表](https://huggingface.co/sensenova/SenseNova-Decision-4B-GGUF/tree/main)里看到一个 9.11 GB 的 `model.gguf`。页面没找错，量化文件放在另外两个仓库。

> **一句话结论**　用商汤官方量化版命令行时，从 Q4 和 Q8 中选一个主文件，再配同一个 F16 视觉投影文件。即使请求只有文字，官方也要求同时传入两个路径。

本文核对了[商汤代码仓库](https://github.com/OpenSenseNova/SenseNova-Decision/tree/main)、模型卡和公开文件清单。封面与三张示例图均来自项目方。未下载权重、安装运行环境或调用模型，文中的容量指文件大小，示例来自官方材料。

## 四个版本，按文件名找最稳

**Python 或 PyTorch 项目**可以从 [Safetensors 模型页](https://huggingface.co/sensenova/SenseNova-Decision-4B)开始。主文件 `model.safetensors` 约 9.09 GB。官方列出 CUDA、Apple 芯片上的 MPS 和 CPU 三种路径，这条路线不需要编译项目的 C++ 后端。

**原版 GGUF** 对应 [SenseNova-Decision-4B-GGUF](https://huggingface.co/sensenova/SenseNova-Decision-4B-GGUF)，文件名是 `model.gguf`。模型卡顶部有量化版链接，文件列表里放的是原版。只看仓库名末尾的 GGUF，判断不了量化精度。

**Q4 和 Q8** 各自有单独的文件页。两个目录里的投影文件同名，公开清单中的 SHA-256 也相同。

- [Q4 文件页](https://huggingface.co/sensenova/SenseNova-Decision-4B-GGUF-Q4/tree/main)的主文件是 `SenseNova-Decision-4B-Q4_K_M.gguf`，约 2.763 GB。
- [Q8 文件页](https://huggingface.co/sensenova/SenseNova-Decision-4B-GGUF-Q8/tree/main)的主文件是 `SenseNova-Decision-4B-Q8_0.gguf`，约 4.502 GB。
- 两者共用 `mmproj-SenseNova-Decision-4B-F16.gguf`，约 0.672 GB。它负责把视觉特征接入模型，别把它当成另一份主权重。

按十进制 GB 计算，两个文件合计，Q4 约 **3.435 GB**，Q8 约 **5.174 GB**。两套都保留且共用一份投影文件，总计约 7.937 GB。运行时还要为上下文、输入媒体和中间计算留空间，不能拿这三个数字当作最低内存要求。

国内可以看 [ModelScope 的 Q4 仓库](https://modelscope.cn/models/SenseNova/SenseNova-Decision-4B-GGUF-Q4)。我逐项比较了两边公布的文件名、字节数和 SHA-256，主文件与投影文件均一致。这个结论只涉及平台公布的元数据。

## 先看业务要收什么结果

SenseNova Decision 4B 使用 Qwen3.5-4B 视觉语言骨干。理解它最快的办法，是把一张破损纸箱的照片交给三个不同的岗位，看看每个人需要什么答案。

质检员需要在“通过、退回、人工复核”里选一个。用 `choice` 可以拿到所选项和各选项的概率。若想按破损程度排队，`score` 接受从低到高的等级，返回期望得分和等级分布。若只问“纸箱有没有明显破口”，`noul` 在默认 raw 配置下返回陈述为真的概率。

![商汤官方质检示例将完整纸箱和新鲜草莓标为通过，破损纸箱和发霉草莓标为拒绝](../../assets/images/sensenova-decision-4b-gguf-q4-q8-guide-fig-01.jpg)

这三种提问产生的数字含义不同。“退回”的概率、损坏等级的期望值和“发现破口”的概率，不能共用同一条阈值规则。纸箱可能压扁却没有破口。要让人能接手难判断的订单，首先得在业务流程里留出复核选项。

调度员可能需要知道目标**在哪里**。官方交通示例中，一侧框出了画面中的车辆，另一侧按颜色、车道和方向找出指定卡车。图像定位任务用 `bbox` 返回归一化坐标与置信度。要把框画回原图，需要按图像宽高换算坐标。

![商汤交通示例按描述定位蓝色厢式货车、白色卡车和黄色卡车](../../assets/images/sensenova-decision-4b-gguf-q4-q8-guide-fig-02.jpg)

剪辑师关心的是某个事件**何时发生**。`temporal_grounding` 给出起止秒数与置信度。官方示例里，主持人出镜的参考区间是 0 至 13 秒，预测区间是 0.36 至 11.70 秒。拿它定位素材很方便，直接按预测边界剪辑却会丢掉开头和结尾。保留前后余量，再让剪辑师定切点，更符合这个例子展示的精度。

![官方视频时序定位示例对照主持人出镜和甜品旋转事件的参考区间与预测区间](../../assets/images/sensenova-decision-4b-gguf-q4-q8-guide-fig-03.jpg)

## 让 Agent 帮忙之前，先把任务写清楚

[官方构建说明](https://github.com/OpenSenseNova/SenseNova-Decision/blob/e78a47b6483fc01d0c57d6d3a5146a464216d4e3/docs/en/build.md)给出的 GGUF 路线是 Linux 或 Windows 上的 NVIDIA CUDA，以及 Apple 芯片 Mac 上的 Metal。项目有专门的决策接口。桌面工具能够打开某种 GGUF 文件，仍需另外确认它是否支持这些输出。

下面是根据官方说明整理的只读检查提示词。它适合在决定安装之前核对文件和平台，不会要求 Agent 下载或试跑模型。

> 请对照 OpenSenseNova/SenseNova-Decision 的构建说明和官方模型卡，按我提供的操作系统、芯片、可用内存和任务类型列出可选后端。若选择量化版，列出主文件与投影文件的完整名称、官方页面、文件总大小和缺少的依赖。把文件容量和运行内存分开写。资料没有说明的兼容性标为待确认。只输出清单，不下载安装，不运行模型。

再看[请求格式](https://github.com/OpenSenseNova/SenseNova-Decision/blob/e78a47b6483fc01d0c57d6d3a5146a464216d4e3/docs/en/requests.md)。共享材料放在 `state`，不同问题放在 `questions`。同一份质检记录可以问三个问题，模型会分别处理。共享文本若占 2,000 个词元，三个问题仅这部分就会累计约 6,000 个输入词元。统计值是各题之和，单题仍受自己的上下文限制。

## 常见问题

### Q4 比 Q8 更适合我的电脑吗？

如果限制是磁盘或下载流量，Q4 两个文件合计少约 1.74 GB。仅凭文件大小，无法判断哪版在你的机器上更快，或对你的质检样本更准。

### 只做文字分类也要视觉投影文件吗？

官方 Q4 和 Q8 命令行要求两个路径，纯文本同样如此。这项要求不能照搬到原版单文件 GGUF 或 Python 路线。

### 256K 能直接换算成几小时视频吗？

不能。262,144 个词元是上下文上限。视频采样、画面分辨率、文本长度和可用内存都会影响实际容量。做剪辑检索时，先明确要找的事件和时间精度，再决定素材如何分段。

---

> © 2027 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

Looking for a 2.76 GB Q4 file on the [official GGUF file list](https://huggingface.co/sensenova/SenseNova-Decision-4B-GGUF/tree/main) turns up a 9.11 GB file called `model.gguf`. The quantized releases have their own repositories.

> **TL;DR** For the official quantized CLI, choose one Q4 or Q8 main file and supply the shared F16 vision projector. The CLI requires both paths even for text-only requests.

I checked the [SenseNova repository](https://github.com/OpenSenseNova/SenseNova-Decision/tree/main), model cards and published manifests. The cover and examples come from the project. I did not download weights, install a runtime or run inference.

## Identify the release by filename

For Python and PyTorch, the [Safetensors release](https://huggingface.co/sensenova/SenseNova-Decision-4B) provides a 9.09 GB `model.safetensors`. The documented paths include CUDA, MPS on Apple silicon and CPU. This route does not require building the C++ backend.

The [original GGUF repository](https://huggingface.co/sensenova/SenseNova-Decision-4B-GGUF) contains `model.gguf`. Its card links out to the quantized versions. GGUF identifies a container format and leaves the precision question open.

- [Q4](https://huggingface.co/sensenova/SenseNova-Decision-4B-GGUF-Q4/tree/main) uses `SenseNova-Decision-4B-Q4_K_M.gguf`, about 2.763 GB.
- [Q8](https://huggingface.co/sensenova/SenseNova-Decision-4B-GGUF-Q8/tree/main) uses `SenseNova-Decision-4B-Q8_0.gguf`, about 4.502 GB.
- Both use `mmproj-SenseNova-Decision-4B-F16.gguf`, a 0.672 GB projector that connects visual features to the model.

In decimal units, Q4 with its projector totals **3.435 GB** and Q8 totals **5.174 GB**. Keeping both with one shared projector takes about 7.937 GB. Runtime memory also depends on context, media and intermediate buffers.

The [ModelScope Q4 listing](https://modelscope.cn/models/SenseNova/SenseNova-Decision-4B-GGUF-Q4) and Hugging Face publish matching filenames, byte counts and SHA-256 values for both Q4 files. This comparison covers published metadata only.

## Choose the output your application needs

SenseNova Decision uses a Qwen3.5-4B vision-language backbone. Imagine three people looking at a photograph of a damaged parcel.

An inspector choosing between acceptance, rejection and manual review can use `choice` for the selected option and probabilities. To prioritize repairs, `score` returns an expected score and a distribution over ordered levels. To ask whether the carton has a visible tear, `noul` returns the probability of a true statement under the default raw profile.

![Official inspection examples show intact and crushed cartons alongside fresh and moldy strawberries](../../assets/images/sensenova-decision-4b-gguf-q4-q8-guide-fig-01.jpg)

A carton can be crushed without being torn. A rejection probability, an expected damage grade and a tear probability therefore call for different policies. Include manual review among the available actions if borderline cases need human attention.

A dispatcher may need a location. In the traffic example, descriptions narrow the search to trucks of specific colors, lanes and directions. The `bbox` task returns normalized coordinates and confidence. Scale the coordinates to the image dimensions before drawing the box.

![The traffic example identifies three trucks from their descriptions](../../assets/images/sensenova-decision-4b-gguf-q4-q8-guide-fig-02.jpg)

An editor wants a time range. The `temporal_grounding` task returns start and end times in seconds plus confidence. In the official example, the anchor appears from 0 to 13 seconds in the reference. The prediction spans 0.36 to 11.70 seconds. Using those boundaries as final cuts would lose footage at both ends. Add some margin and let the editor choose the cuts.

![Reference and predicted intervals for a news anchor and a rotating sundae](../../assets/images/sensenova-decision-4b-gguf-q4-q8-guide-fig-03.jpg)

## Give an agent a bounded planning task

The [build guide](https://github.com/OpenSenseNova/SenseNova-Decision/blob/e78a47b6483fc01d0c57d6d3a5146a464216d4e3/docs/en/build.md) lists NVIDIA CUDA on Linux or Windows and Metal on Apple silicon for GGUF. Check whether a client supports the decision outputs in addition to loading the file format.

Here is a read-only planning prompt adapted from the documentation.

> Compare my OS, processor, available memory and task with the official SenseNova build guide and model cards. List supported backends. For a quantized release, identify both filenames, source pages, combined size and missing dependencies. Separate disk space from runtime memory. Flag unknown compatibility. Return a checklist without downloading, installing or running anything.

The [request guide](https://github.com/OpenSenseNova/SenseNova-Decision/blob/e78a47b6483fc01d0c57d6d3a5146a464216d4e3/docs/en/requests.md) puts shared material in `state` and individual tasks in `questions`. Each question is processed separately. Three questions sharing 2,000 tokens contribute about 6,000 input tokens from that material alone. Usage sums the questions while the context limit applies to each one.

## FAQ

### Should I choose Q4 over Q8?

Q4 saves about 1.74 GB of downloads and storage. File sizes alone cannot predict latency or accuracy on your samples.

### Do text-only requests need the projector?

The official quantized CLI requires both file paths. The original single-file GGUF and Python paths have separate instructions.

### How many hours of video fit into 256K?

The 262,144-token ceiling has no fixed duration equivalent. Sampling, resolution, text and memory all matter. Decide which event and timing precision you need before segmenting footage.

---

> © 2027 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
