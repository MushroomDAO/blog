---
title: "Granite Docling V2 500M：把页面变成可追溯的结构"
titleEn: "Granite Docling V2 500M: Structure Before Retrieval"
description: "Granite Docling V2 500M把页面图像转换为保留位置、阅读顺序和表格结构的DocLang。核对模型卡、参数规模与官方吞吐条件，说明密度路由、特殊token解码和格式导出的接入约定，并区分本地验证与官方评测，帮助团队判断它适合放在文档入库流程的哪个位置，避免将小模型误解为低内存保证。"
descriptionEn: "Review Granite Docling V2 500M for structured document ingestion: DocLang, routing, memory accounting, official benchmark conditions and local validation."
wechatTitle: "Granite Docling：小模型保留文档结构"
wechatDigest: "把页图转为带位置的结构，再进入检索；先看部署约定与验收边界。"
pubDate: "2026-12-01"
updatedDate: "2026-12-01"
category: "Tech-News"
tags: ["OCR", "文档解析", "本地AI", "RAG", "IBM Granite"]
heroImage: "../../assets/images/granite-docling-v2-500m-doclang-local-guide-banner.jpg"
lastPublishedAt: "2026-12-01T13:04:33Z"
---

> **一句话结论**：Granite Docling V2 500M把页面图像变成保留阅读顺序、位置和表格结构的DocLang，适合给本地文档流水线增加一个结构化入口。它不是通用问答模型；选型时应同时检查结构保留、部署依赖和自己的文档样本。

## 它比普通OCR多做了什么？

IBM的模型把标题、段落、页眉页脚、公式、表格和图片信息放进同一份结构化输出。DocLang记录元素类型、位置和阅读顺序，再经docling-core转换成Markdown、HTML或JSON。对于检索系统，这让“文字来自哪一页、哪个区域、哪个表格”有机会跟随内容进入后续索引。

模型采用Apache 2.0许可。本篇以2026年12月1日固定提交54ee27705cf09546fe711a6641a30fc65db52bf9核对；素材中的11月30日没有被当作已核验的首次发布日期。模型卡会更新，比较成绩时必须连同版本保存。

来源：https://huggingface.co/ibm-granite/granite-docling-v2-500m
固定模型卡：https://huggingface.co/ibm-granite/granite-docling-v2-500m/blob/54ee27705cf09546fe711a6641a30fc65db52bf9/README.md

![小M把页面里的文字和表格连同位置一起装进结构化文件](../../assets/images/granite-docling-v2-500m-doclang-local-guide-fig-01.png)

## 500M意味着多少内存？

模型卡列出约157M视觉编码器、387M语言解码器和0.1M密度路由器，总体约0.54B；检查点还带33M多token预测头，用于推测解码，合计约0.58B。Hugging Face文件元数据登记576,574,722个BF16参数，单按每参数两字节估算约1.07GiB，尚未计激活、KV缓存、图像张量和运行时开销。

因此不能从“500M”推出“500MB内存即可运行”，也不能用权重体积代替显存峰值。本地设备还要单独验证算子支持与数据类型；官方CUDA示例不是Apple Silicon的性能承诺。

密度路由器对普通页面使用每块64个视觉token，对密集页面可改用256个。增加预算有助于小字和复杂排版，但也增加计算与缓存压力。官方示例先运行路由判断，再按选择重新准备图像；服务请求不传对应处理参数时会固定走64-token路径。

![小M给普通页与密集页分配不同大小的观察格子](../../assets/images/granite-docling-v2-500m-doclang-local-guide-fig-02.png)

## 官方分数和速度应该怎样读？

固定版本模型卡给出的内容相似度是94.0%，汇总十组、20,502页，指标为字符加权的content 1−NED。它不是“94%的页面全部正确”，也不是表格结构准确率或企业账单验收率。官方统一转写了各系统输出，并包含未公开的内部留出集，不能把这张表直接拼接到原始榜单上。

吞吐测试用单张H100 80GB、32个CPU核心、2,078页ParseBench素材，从8、64和256个并发请求中取最佳结果。500M版配MTP为18.5页/秒，不配为14.2页/秒。这是官方特定服务配置的批处理成绩，不能解释为笔记本处理一份PDF的速度或单页响应时间。

模型卡的Flash点标注属于IBM watsonx版，也不应自动当作本仓库公开检查点的另一个免费下载版本。对个人或小团队，更实用的比较是拿自己的扫描件、中文小字、跨栏论文和合并单元格表格，分别检查漏字、阅读顺序、单元格关系与处理失败率。

## 接入时，哪些设置容易丢结构？

| 环节 | 需要保留的约定 | 常见后果 |
|---|---|---|
| 输入 | 一页图像与明确任务提示 | 整份PDF并不等于一次图像请求 |
| 提示 | 默认`<doclang>`；表格可用`<doclang> [<table>]` | 自由问句不是受支持的聊天接口 |
| 解码 | `skip_special_tokens=False` | 跳过特殊token会同时丢掉标签和坐标 |
| 导出 | 先解析为DoclingDocument，再输出目标格式 | 直接把原始标记塞进Markdown会污染后续检索 |
| 验收 | 保留源页、位置、原始输出和错误日志 | 只存纯文本后难以追溯错误 |

模型卡要求Transformers至少5.23.0，vLLM示例使用预发布安装路径。初次部署应固定依赖与模型提交，先跑单页，确认格式和结束条件后再增加并发。配置中的32768上下文长度并不意味着默认可以无限制处理长PDF；图像、提示和生成内容都要占用预算。

本地验证记录会明确区分模型推理、输出解析和纯配置检查。任何小样本成功都不代表已经复现官方评测，也不能外推为中文文档的批量准确率。

本次在Apple Silicon、macOS 26.6.2上使用PyTorch 2.14.0、Transformers 5.23.0和MPS，以FP32加载固定检查点。自制768×768英文单页含标题、编号和金额三行；路由选择普通路径，生成34个token，三段预期文字均出现，随后成功导出Markdown与JSON。原图、DocLang输出、脚本和环境记录已保存。

这证明当前环境可以完成这张简单页面的推理和导出，不证明中文、合并单元格或密集版面的质量。本次没有量化、MTP服务、吞吐或峰值内存测试，也没有验收输出坐标的精度。

![小M把源页、原始结构和导出文件分格保留并检查](../../assets/images/granite-docling-v2-500m-doclang-local-guide-fig-03.png)

## 适合放在什么位置？

Mycelium Protocol更倾向把它作为文档入库前的可替换解析器：先保留源页，再解析DocLang，抽查表格和阅读顺序，最后分块、嵌入和检索。它不直接替代知识库、检索排序器或问答模型。结构化输出减少了一部分后处理猜测，但没有免除内容校验。

对于主要处理可复制文本PDF的团队，先比较已有原生文本提取流程，避免每页都额外做视觉生成。对扫描件、复杂版面和需要回指位置的资料，它更值得用真实任务做对照实验。

Docling项目：https://github.com/docling-project/docling
Docling Core：https://github.com/docling-project/docling-core
技术报告：https://arxiv.org/abs/2611.37727

## 常见问题

### 能直接问它文档里的问题吗？

模型卡明确限定DocLang及任务提示，不支持自由问答。应先转换文档，再交给检索和问答模型。

### 支持中文就等于中文扫描件都能准确识别吗？

不等于。官方报告多语言改善，但模糊、旋转、小字和复杂表格仍需用自己的资料抽样验收。

### 18.5页每秒是本次本地实测吗？

不是。这是官方H100服务配置的批处理结果，本篇本地验证范围单独记录，没有复现该吞吐实验。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Granite Docling V2 500M converts page images into DocLang with content, reading order and locations. It is a structured document parser for a larger ingestion pipeline; its small parameter count does not establish a minimum memory footprint or laptop throughput.

## What does it preserve beyond OCR text?

IBM’s Apache 2.0 model emits document elements, including headings, tables, formulas and picture information. DocLang keeps element types and bounding boxes alongside content; docling-core can turn the parsed document into Markdown, HTML or JSON. Preserving source-page references gives downstream retrieval a way to trace a passage back to its original region.

This review pins revision 54ee27705cf09546fe711a6641a30fc65db52bf9, checked on December 1, 2026. The November30 note supplied with the topic is not treated as a verified first-release date.

Model: https://huggingface.co/ibm-granite/granite-docling-v2-500m
Pinned card: https://huggingface.co/ibm-granite/granite-docling-v2-500m/blob/54ee27705cf09546fe711a6641a30fc65db52bf9/README.md

![Little M packs page text and tables together with their locations](../../assets/images/granite-docling-v2-500m-doclang-local-guide-fig-01.png)

## Does 500M mean a 500MB runtime?

No. The card describes approximately 0.54B parameters for the main model and another 33M in MTP heads. Hugging Face metadata lists 576,574,722 BF16 parameters in the checkpoint. At two bytes each, that is roughly 1.07GiB for parameter storage alone, before activations, KV cache, image tensors and runtime overhead. This is an arithmetic estimate, not a measured memory requirement.

The density router selects 64 vision tokens per tile for ordinary pages and 256 for dense pages. Extra visual detail has a compute and memory cost. The official workflow makes a routing decision before preparing the selected representation; omitting the per-request processing setting in the serving example leaves all pages on the 64-token route.

![Little M assigns different observation grids to ordinary and dense pages](../../assets/images/granite-docling-v2-500m-doclang-local-guide-fig-02.png)

## What do the official results establish?

The pinned card reports 94.0% content 1−NED across 20,502 pages in ten benchmark groups. This is character-weighted content similarity, not the share of completely correct pages or a table-structure score. The evaluation uses a common conversion/scoring path and includes internal held-out material, so its numbers should not be mixed directly with original leaderboard scores.

The reported 18.5 pages/s uses an H100 80GB, 32 CPU cores, 2,078 ParseBench pages and the best result from 8, 64 or 256 concurrent requests, with MTP enabled. Without MTP the reported result is 14.2. Neither is a laptop measurement or single-page latency. The Flash points are identified as IBM watsonx editions; their presence in the chart does not establish another public checkpoint here.

## Which integration settings matter?

| Stage | Contract | Failure to watch for |
|---|---|---|
| Input | Render and submit individual pages | A PDF file is not automatically one supported image input |
| Prompt | `<doclang>` or exact task syntax | Free-form questions are unsupported |
| Decode | Keep `skip_special_tokens=False` | Removing special tokens discards structure and coordinates |
| Export | Deserialize into DoclingDocument first | Raw markup can contaminate retrieval text |
| Audit | Keep page, raw output and errors | Plain text alone makes failures harder to trace |

The card requires Transformers 5.23.0 or later and gives a prerelease vLLM installation path. Pin the environment, validate one page and its termination before increasing concurrency. A 32768-token context limit still includes image, prompt and generated tokens; it is not an unlimited PDF-processing allowance. The CUDA example does not promise Apple Silicon compatibility or speed.

Our smoke test ran the pinned checkpoint in FP32 on Apple Silicon/MPS, macOS 26.6.2, PyTorch 2.14.0 and Transformers 5.23.0. A generated 768×768 English page contained a title, an invoice number and an amount. The router chose the ordinary path; generation ended after 34 tokens, retained all three expected strings, and exported to Markdown and JSON. The input, output, script and environment evidence are saved.

This verifies inference and export for one simple page only. It does not validate Chinese, merged cells, dense layouts or coordinate accuracy. We did not measure throughput, peak memory, quantization or MTP serving.

![Little M checks separate source-page, structured-output and export records](../../assets/images/granite-docling-v2-500m-doclang-local-guide-fig-03.png)

## Where would we use it?

Mycelium Protocol would place this behind a replaceable ingestion interface: preserve the source, parse DocLang, inspect reading order and tables, then chunk, embed and retrieve. It does not replace the knowledge base, retriever or answering model. For text-native PDFs, compare it with direct text extraction before paying the cost of visual generation on every page.

Docling: https://github.com/docling-project/docling
Docling Core: https://github.com/docling-project/docling-core
Technical report: https://arxiv.org/abs/2611.37727

## FAQ

### Can it answer arbitrary document questions?

No. The documented interface accepts DocLang/task prompts. Convert first, then use a retrieval and answering system.

### Does multilingual support guarantee accurate Chinese scans?

No. Small print, blur, rotation and complex tables require checks on representative documents from your own workflow.

### Did we reproduce 18.5 pages/s locally?

No. That is IBM’s reported H100 serving result. Our local validation scope is stated separately and does not reproduce the throughput study.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
