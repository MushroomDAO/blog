---
title: "DT-OCR-1.0：0.8B识别器，整页PDF还需要什么？"
titleEn: "DT-OCR-1.0: From Region Recognition to PDF Parsing"
description: "蚂蚁数科DT-OCR-1.0以约0.853B参数识别文本、表格与公式，但完整PDF解析还依赖布局检测、页面渲染和后处理。本文静态核对官方模型卡、源码与部署文档，区分权重大小和运行内存，解释评测条件、输出坐标与人工复核边界，为文档入库提供工程设计参考。"
descriptionEn: "A static review of DT-OCR-1.0: region recognition, PDF pipeline dependencies, benchmark conditions, deployment boundaries and traceable document outputs."
wechatTitle: "DT-OCR：小识别器与完整PDF流水线"
wechatDigest: "从官方资料拆解轻量OCR的部署组件、评测条件与可追溯输出。"
pubDate: "2026-12-29"
updatedDate: "2026-12-29"
category: "Tech-News"
tags: ["OCR", "文档解析", "DT-OCR", "Qwen3.5", "工程设计"]
heroImage: "../../assets/images/indra-ocr-cpu-document-parsing-banner.jpg"
lastPublishedAt: "2026-12-29T03:56:25Z"
---

> **一句话结论**：DT-OCR-1.0是读取文本、表格和公式图块的轻量识别器；把整页PDF变成可用文档，还需要布局检测、渲染、服务和后处理。

蚂蚁数科公开了这套文档识别模型与解析工具，模型和代码标注Apache 2.0。对开发者最有用的判断，是把“模型小”与“完整系统容易部署”拆开看：前者有参数与文件元数据支撑，后者取决于另外几层组件。

本文截至2026年12月29日，核对官方模型卡、配置、源码与部署说明。静态资料核对，未安装或运行项目，未下载权重，未调用模型验证；下文成绩均来自作者，工程建议也不是已实施的测试结果。

## 0.8B到底包括什么？

Hugging Face仓库是inclusionAI/DT-OCR-1.0，工具代码位于ant-research/DT-OCR。官方模型卡把参数细分为语言部分和视觉部分，合计852,985,920，约0.853B；配置对应Qwen3_5ForConditionalGeneration，采用BF16。宣传里的0.8B是规模简称，并不代表完整文档系统的全部模型。

尤其要留意，布局检测模型不计入这个参数量。权重文件元数据约1.71GB，也只是一个文件的大小，不是运行内存或显存预算。服务运行还涉及模型加载、视觉输入、序列长度、并发与额外组件，不能凭下载大小承诺“轻薄本开箱即用”。

![参数规模、权重文件大小与系统运行资源是三类不同信息](../../assets/images/dt-ocr-document-pipeline-deployment-review-fig-01.jpg)

## 为什么整页PDF还需要一条流水线？

识别器直接处理的是裁剪后的区域：文本区域输出文字，表格区域先输出OTSL表示，再由工具转换成HTML；公式区域输出LaTeX。把这些能力叫作文档解析并没有错，但不能省略中间的工具链。

官方完整路径先把PDF渲染为页面图像，再用PP-DocLayoutV4检测区域与阅读顺序，裁剪图块交给识别服务，最后合并结果。默认启用的page_rules还会调整最终Markdown。因此，原始区域内容、转换后的表格和整页Markdown，属于不同阶段的产物。

多页文件会逐页处理。这并不自动证明跨页表格可以无损拼接，也不等于图表中的业务含义能被理解。模型支持的文本、表格、公式任务，应与这些更高层需求分别列出。

![页面渲染、布局检测、区域识别与后处理组成完整文档解析路径](../../assets/images/dt-ocr-document-pipeline-deployment-review-fig-02.jpg)

## 官方部署路径对电脑提出了什么要求？

部署说明给出的环境是Linux x86-64、Python 3.10及兼容CUDA 12.8的NVIDIA驱动。客户端负责PDF、图像和布局处理，区域识别由另一套vLLM服务承担。文档固定了vLLM 0.17.0、Transformers 5.9.0等版本；这些是作者的部署说明，不是本文检查过的本机兼容性。

布局检测存在CPU回退路径，但不能据此推出整套识别服务都能只靠CPU运行。本文也没有找到足以支持“Mac上按相同流程直接可用”的验证依据。实际规划时，应分别给布局、识别、PDF渲染和队列安排资源，而不是只给0.8B模型留位置。

DTOCR_VLLM_URL默认指向本机8000端口的/v1路径，也允许配置其他服务地址。OpenAI兼容说的是接口格式，并不意味着一定调用OpenAI云端；反过来，使用本地客户端也不意味着文档始终留在本机。服务地址、日志、输出目录和可视化文件，都需要纳入数据流说明。

官方部署说明：
https://github.com/ant-research/DT-OCR/blob/3d2c025aa911717ace0475f964711bbd7f4fb501/docs/deployment.md

## 97.83分和4.09页每秒，分别说明什么？

作者给出的OmniDocBench v1.6整体分数为97.83，评测集包含1651页。这个整体分数综合文本相似度、公式CDM和表格TEDS，并不是“97.83%的字符都正确”，更不是单个区域识别器脱离布局组件后的成绩。

Real5-OmniDocBench报告94.07。还要看比较来源：作者重跑了DT-OCR与PaddleOCR-VL-1.8，其他16个系统的数据来自Paddle模型卡，并非同一团队把18套系统在完全相同条件下全部重测。

吞吐量4.09页/秒来自单张A800、并发160的同步处理条件。它不等于一页只需约四分之一秒，也不能外推成个人电脑速度。准确率复现说明中的并发128与吞吐表的并发160，更不能拼成同一场实验。

这些资料足以说明作者认真报告了系统级结果，但不足以替代某一类扫描件的适用性判断。官方技术报告仍标记Coming Soon，本文没有把尚未公开的报告当成已阅读证据。

## 工程借鉴：保存证据，别只留下Markdown

Mycelium Protocol更看重的落点，是让每一段识别结果能回到原页。源码定义的页面宽高与bbox采用渲染后的像素坐标，原点在左上角；阅读顺序可能为空，空白页和空区域也有记录。这些信息比一个看上去整齐的Markdown文件更适合支撑后续复核。

另一个容易误用的字段是layout_score：它衡量布局检测置信度，不是文字识别准确率。把它当作“文本可信度”阈值，会在数据契约层面就混淆两类错误。

![保留原页坐标和区域内容，再组织最终文本及人工复核状态](../../assets/images/dt-ocr-document-pipeline-deployment-review-fig-03.jpg)

建议业务层另外保存原文档标识、原页引用、模型与布局版本、page_rules开关、人工复核状态，再关联工具已有的区域坐标、区域内容与最终Markdown。前面这些业务字段是本文提出的设计，不声称工具已经原生提供完整实现。

对于表格中的关键数字、公式符号和多栏阅读顺序，先保留可回看原页的入口，再决定是否进入搜索或知识库。失败页、空内容与未复核结果应有明确状态，避免把“流程结束”当成“数据正确”。

复用已有输出时同样要防止版本混淆。官方文档提醒，相同服务URL与模型名不能证明后端权重没变；切换权重后应使用新输出目录，而不是盲目依赖skip-existing。这个细节直接影响结果是否可追溯。

## 常见问题

### 它能直接把PDF交给一个模型处理吗？

完整工具支持PDF路径，但模型侧主要识别裁剪区域。官方流程还包括页面渲染、布局检测、区域合并与后处理，不能把工具能力全部归因于单个检查点。

### 权重约1.71GB，是不是2GB内存就够？

不是。文件大小不是运行内存需求，布局组件与服务并发也会消耗资源。本文没有做内存测量，也没有给出最低配置承诺。

### 能把输出直接当成知识库事实吗？

不应跳过复核。至少保留页码、坐标、原始区域内容和版本信息；检测分数不能证明文字正确。本文只提出工程设计，没有运行OCR或验证识别质量。

## 一手资料与核对范围

模型与模型卡：
https://huggingface.co/inclusionAI/DT-OCR-1.0

源码与评测说明：
https://github.com/ant-research/DT-OCR

参数统计：
https://github.com/ant-research/DT-OCR/blob/3d2c025aa911717ace0475f964711bbd7f4fb501/MODEL_CARD.md

输出用法：
https://github.com/ant-research/DT-OCR/blob/3d2c025aa911717ace0475f964711bbd7f4fb501/docs/usage.md

本次代码固定于3d2c025aa911717ace0475f964711bbd7f4fb501；Hugging Face元数据固定于5013ff115d34528a2b99fe664cc7c03041f9bb15。Apache 2.0标注不替代独立依赖和布局模型的许可核对。封面复用既有文档主题图片，正文为原创静态工程示意图，均不是识别结果。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: DT-OCR-1.0 recognizes text, tables and formulas in image regions. Complete PDF parsing additionally requires rendering, layout detection, serving and post-processing.

Ant Digital Technologies published the recognizer and a document parsing toolkit under an Apache 2.0 designation. Their practical value becomes clearer when model size and complete deployment requirements are treated separately.

This review checks public documentation, configuration, metadata and source as of December 29, 2026. No weights were downloaded, no project or model was installed or run, and no inference API was called. Performance figures below are author reports; integration recommendations are proposed designs, not implemented results.

## What does 0.8B include?

The model card counts 852,985,920 parameters, approximately 0.853B, across the language and vision components. Configuration identifies Qwen3_5ForConditionalGeneration and BF16. A separate layout detector is excluded from that count.

Weight-file metadata lists approximately 1.71 GB. This is a file size, not a RAM or VRAM requirement. Visual inputs, sequences, concurrency, loading overhead and additional components still matter. A small recognizer does not establish a minimum laptop configuration.

![Parameter count, file size and system resources describe different quantities](../../assets/images/dt-ocr-document-pipeline-deployment-review-fig-01.jpg)

## From crops to complete documents

The recognizer consumes cropped text, table and formula images. Text becomes text or Markdown; table recognition produces OTSL, which the toolkit converts to HTML; formulas become LaTeX.

The complete workflow renders PDF pages, uses PP-DocLayoutV4 to find regions and reading order, sends crops to the recognition service, and merges the results. Default page_rules can further modify final Markdown. Region content and final page text therefore describe different processing stages.

Processing multiple pages does not, by itself, establish reliable cross-page table reconstruction or semantic chart understanding. Those requirements need to remain separate from the documented recognition tasks.

![Rendering, layout, region recognition and assembly form the PDF workflow](../../assets/images/dt-ocr-document-pipeline-deployment-review-fig-02.jpg)

## Deployment has more than one component

The documented setup targets Linux x86-64, Python 3.10 and an NVIDIA driver compatible with CUDA 12.8. The client handles PDF, image and layout work; a separate vLLM environment serves recognition. Documentation specifies versions including vLLM 0.17.0 and Transformers 5.9.0. These are source requirements, not a compatibility result from this review.

A CPU fallback for layout detection does not demonstrate a CPU-only recognition stack. Nor does this review establish a supported Mac installation. Plan resources for rendering, layout, recognition and scheduling independently.

DTOCR_VLLM_URL defaults to a local /v1 endpoint and can point elsewhere. OpenAI compatibility describes the protocol, not the service provider. Document privacy depends on actual endpoints, logs, output directories and visualizations, even when the client runs locally.

## Read benchmark conditions with the scores

The authors report 97.83 overall on the 1,651-page OmniDocBench v1.6 evaluation. Overall combines text similarity, formula CDM and table TEDS; it is not character accuracy or a score for the isolated recognizer.

Real5-OmniDocBench reaches a reported 94.07. DT-OCR and PaddleOCR-VL-1.8 were rerun; the other sixteen comparison scores come from the Paddle model card. The table is not eighteen uniformly rerun systems.

Reported throughput is 4.09 pages per second on one A800 at concurrency 160. This is not single-page latency or a laptop prediction. The accuracy reproduction instructions use concurrency 128, which should not be merged with the throughput setup into one supposed experiment. The technical report remains marked Coming Soon.

## Preserve evidence before ingesting text

The output schema contains rendered page dimensions, pixel-space bounding boxes with a top-left origin, region content and reading order, which may be absent. Blank pages and empty regions also matter for completeness. layout_score is a detection confidence, not a text correctness score.

![Keep page evidence, region output and review status connected](../../assets/images/dt-ocr-document-pipeline-deployment-review-fig-03.jpg)

Mycelium Protocol recommends an application-level record connecting source document IDs, page references, recognizer and layout revisions, page_rules settings and human review status with those native region fields. The additional business fields are our proposed contract, not a claim about built-in features.

Keep original-page references available for checking important numbers, formulas and multi-column reading order. Distinguish failed pages, empty output and unreviewed text before indexing. Successful completion is not proof that the extracted data is correct.

The documentation also warns that the same endpoint and model name do not prove identical backend weights. Use a new output directory after a weight change instead of blindly trusting skip-existing. This protects traceability even before quality is considered.

## FAQ

### Does the checkpoint directly parse a PDF?

The toolkit accepts PDFs, while recognition operates on image crops. Rendering, layout and assembly remain part of the complete system.

### Does a 1.71 GB weight file imply a 2 GB memory requirement?

No. File metadata does not establish runtime memory, and additional components consume resources. No memory measurement was performed here.

### Can outputs go straight into a knowledge base?

Preserve source pages, coordinates, region content and revisions, and provide review states. Detection confidence does not validate text. This article offers static engineering analysis, not OCR quality verification.

## Primary sources

Model: https://huggingface.co/inclusionAI/DT-OCR-1.0

Toolkit: https://github.com/ant-research/DT-OCR

Parameter accounting: https://github.com/ant-research/DT-OCR/blob/3d2c025aa911717ace0475f964711bbd7f4fb501/MODEL_CARD.md

Deployment: https://github.com/ant-research/DT-OCR/blob/3d2c025aa911717ace0475f964711bbd7f4fb501/docs/deployment.md

Output documentation: https://github.com/ant-research/DT-OCR/blob/3d2c025aa911717ace0475f964711bbd7f4fb501/docs/usage.md

Code revision: 3d2c025aa911717ace0475f964711bbd7f4fb501. Hugging Face metadata revision: 5013ff115d34528a2b99fe664cc7c03041f9bb15. Dependency and layout-model licenses require separate review. The cover is existing document-themed artwork; the three original diagrams are static explanations, not OCR outputs.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
