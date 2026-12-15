---
title: "Unlimited-SVG：图片变矢量，0.5B指什么？"
titleEn: "Unlimited-SVG: Image-to-SVG, Weights and Deployment"
description: "百度Unlimited-SVG把图片重绘为可编辑SVG，基于DeepSeek-OCR与稀疏MoE。核对0.5B激活参数、约3.34B总参数、6.67GB权重数据与CUDA部署要求，并用离线检查区分前端回放时长、模型生成耗时以及SVG格式与实际质量。"
descriptionEn: "Baidu Unlimited-SVG redraws images as editable vectors. We check active versus total parameters, CUDA requirements, playback timing and nested SVG parsing."
wechatTitle: "Unlimited-SVG：图片变矢量的部署边界"
wechatDigest: "核对激活参数、完整权重与官方示例，区分页面回放、推理速度和SVG质量。"
pubDate: "2026-12-15"
updatedDate: "2026-12-15"
category: "Tech-News"
tags: ["AI", "多模态", "SVG", "开源模型", "图像生成"]
heroImage: "../../assets/images/unlimited-svg-image-to-vector-deployment-review-banner.jpg"
lastPublishedAt: "2026-12-15T07:13:15Z"
---

> **一句话结论**：Unlimited-SVG 是百度的图片转 SVG 模型，适合探索可编辑的图形重绘；0.5B 是每个 Token 的激活参数，完整权重仍约 6.67GB，官方本地示例采用 Linux 与 NVIDIA GPU。

## Unlimited-SVG 怎样把图片变成可编辑图形？

Unlimited-SVG 根据输入图片生成 SVG 代码，把视觉内容表示为有坐标、颜色、路径和层次关系的图形。百度 ERNIE 多模态团队于 2026 年 12 月 1 日在仓库公告发布，代码和 Hugging Face 模型均标注 MIT 协议。

它基于 DeepSeek-OCR，使用 DeepEncoder 压缩视觉输入，再由稀疏 MoE 解码器输出长 SVG。作者强调的不只是沿着像素描边，还包括前后遮挡、元素位置和场景分层。复杂图形可能需要超过一万个输出 Token，这也是项目试图降低计算成本的环节。

![小M把一张图片拆解为有顺序的可编辑图形层](../../assets/images/unlimited-svg-image-to-vector-deployment-review-fig-01.png)

可编辑的价值很具体：在插画、图表、设计草稿或技术示意图中，后续可能需要改颜色、移动局部元素或继续排版。但能够生成路径，并不自动保证文字正确、每个对象都有理想的语义分组，或者满足 CAD 的尺寸与工程约束。

四个一手入口：

- 模型：https://huggingface.co/baidu/Unlimited-SVG
- 代码：https://github.com/baidu/Unlimited-SVG
- 技术博客：https://unlimited-svg.github.io/
- 在线页面：https://unlimited-svg.github.io/demo/

本文检查日期为 2026 年 12 月 15 日。GitHub 固定提交为 `ce85aa4c17bd2f2fa52a6f0e1d862223bbe407cb`，模型固定版本为 `cc45db73d62f570bc36e40fbee094ef09b132a2f`。封面采用官网城市案例的原始输入照片，图像权利归原作者；本文没有用模型生成该案例。

## 0.5B 激活参数，为什么权重还有 6.67GB？

| 项目 | 当前公开信息 | 口径 |
|---|---|---|
| 每个输出 Token 的激活参数 | 约 0.5B | 作者的 MoE 计算口径 |
| 模型总参数 | 3,336,106,240 | Hugging Face Safetensors 元数据 |
| BF16 张量数据 | 6,672,212,480 字节，约 6.67GB / 6.21GiB | 权重索引；不含运行开销 |
| 最大位置长度 | 32,768 | 模型配置 |
| 示例最大新增 Token | 30,000 | 当前推理脚本 |
| 全局输入尺寸 | 2048 × 2048 | README 与显式推理配置，无切片 |

**激活参数描述一次计算用了多少权重，不能直接用来估算完整模型的驻留内存。** 配置列出每个 MoE 层的 64 个路由专家、每 Token 选择 6 个，以及 2 个共享专家。推理时仍要为完整权重、视觉编码、激活值、KV Cache 和框架开销安排空间。

![小M只点亮本轮需要的专家，但身后的整组权重架仍需存放](../../assets/images/unlimited-svg-image-to-vector-deployment-review-fig-02.png)

我们核对了权重索引中的 2710 个张量键，BF16 参数数乘以 2 与声明的总数据字节数一致。这里只下载配置、索引和代码，没有下载或载入那份完整权重。因此，6.21GiB 是张量数据量，不是显存峰值，也不能据此承诺某张显卡或某台 Mac 能流畅运行。

作者所说的 1024 个视觉 Token，也不等于完整输入上下文只有 1024 个 Token。当前源码在 32 × 32 视觉网格之外加入行与结束标记；我们隔离执行对应列表构造表达式，得到 1057 个图像占位槽，另外还有提示词等文本。

模型配置：https://huggingface.co/baidu/Unlimited-SVG/blob/cc45db73d62f570bc36e40fbee094ef09b132a2f/config.json

权重索引：https://huggingface.co/baidu/Unlimited-SVG/blob/cc45db73d62f570bc36e40fbee094ef09b132a2f/model.safetensors.index.json

## 本地部署先看哪几项？

当前 README 的运行前提是 x86-64 Linux、`uv`、兼容的 NVIDIA 驱动和支持 BF16 的空闲 GPU。Transformers 示例采用 PyTorch 2.6.0、Transformers 4.46.3，并显式调用 `.cuda()`；vLLM 是另一套单独环境，还要求将其 DeepSeek-OCR 图像处理器调整为 2048 全局输入、不切片。

这不是已经验证过的 macOS / MLX 路径。本次在 Apple Silicon 上只做外围代码检查，没有把 `.cuda()` 改成 MPS 后尝试运行。两个示例还使用 `trust_remote_code=True`；复现时应固定模型版本并审阅自定义代码，而非只固定仓库文件。

输入预处理有几个值得保留的细节：先应用 EXIF 方向，再把透明像素合成到白底，然后保持比例缩放并居中填充到灰色 2048 方形画布。直接转 RGB 而忽略 Alpha，可能让透明区域变黑；把长方形硬拉成正方形，则会改变图形比例。

默认示例采用贪心解码。作者建议 CAD、图表等使用较低温度；自然图片可尝试更高温度以减少重复。但这些是作者的设置建议，我们没有验证不同温度对细节、重复或失败率的影响。

推理说明：https://github.com/baidu/Unlimited-SVG/blob/ce85aa4c17bd2f2fa52a6f0e1d862223bbe407cb/README.md

## 页面上的十几秒，是模型生成耗时吗？

不是可直接用于推理结论的数据。官网画廊当前目录列出 8 类共 87 个案例，覆盖自然场景、人物、书法、科学图、建筑、图表和 CAD 等。它们是展示案例，不是本文重新运行的测试集，也不是统计成功率的分母。

我们查看前端后发现，回放时长由下面的表达式按形状数量计算，限制在 6–14 秒：

```javascript
Math.max(6, Math.min(14, 6 + Math.round(item.shapes / 36)))
```

形状数为 0、36、403 时，隔离执行该表达式分别得到 6、7、14 秒。页面上的绘制回放，以及目录里的预制视频，都不能据此当成端到端生成计时。作者关于长输出“实时生成”的描述，在本文范围内仍是公开宣称。

Demo 主页面是 iframe 包装，指向一个 Cloudflare Tunnel 地址。本次读取包装页面和嵌入的前端页面均返回 HTTP 200；没有上传图片、提交推理请求或测试服务排队情况。因此，我们只能确认页面可读取，不能确认一项转换任务已经跑通。

画廊前端：https://unlimited-svg.github.io/case-gallery/gallery.js

## 本次离线检查发现了什么？

25 项 Python 检查与 3 项前端表达式检查均按预期完成，范围包括 Alpha 合成、调色板透明度、EXIF 转向、等比填充、权重数据核对、图像占位符构造，以及已发布 SVG 的格式处理。执行时仅抽出审阅过的函数或表达式，未运行模型导入与推理入口。

| 检查 | 观察结果 | 不能推导的结论 |
|---|---|---|
| 两个推理脚本的预处理 | 20 个输入/填充案例通过 | 不代表模型保留了全部细节 |
| 官网城市 SVG | 完整文件是有效 XML，包含 2 层 SVG 元素 | 不代表视觉还原精确 |
| 两个示例的正则提取 | 都会截断该有效嵌套 SVG，随后 XML 解析失败 | 不代表模型生成了坏文件 |
| 权重索引与占位符 | 数据字节一致；图像占位槽为 1057 | 不代表实际内存或推理耗时 |
| 画廊时长表达式 | 3 个输入得到预期回放长度 | 不代表生成速度 |

当前示例先用非贪心正则 `<svg\b.*?</svg>` 提取 SVG，再调用 XML 解析器。合法 SVG 可以包含另一个 SVG 元素，这个正则会在内层的第一个结束标签处停止，使外层标签没有闭合。我们用官网公开城市案例复现了这一点，完整原文件本身可以正常解析。

![小M分别核对完整代码、渲染画面和原图，避免用单项通过代替整体正确](../../assets/images/unlimited-svg-image-to-vector-deployment-review-fig-03.png)

这里应分开验收三个问题：文件结构是否完整、浏览器渲染是否符合预期、文字和几何关系是否正确。Mycelium Protocol 的判断是，Unlimited-SVG 值得作为可编辑设计素材的生成入口来试用；进入自动化流程前，还需要结构感知的输出提取、渲染回读、内容审查和必要的人工修订。

XML 能解析也不代表 SVG 适合直接嵌入业务页面。面向外部输入的流程还应限制脚本、外部资源引用等能力。这属于结果接入策略，本次没有进行安全评估。

相关阅读：结构化生成与验证也适用于三维程序，但 SVG 元素不等于三维建模操作。
https://blog.mushroom.cv/blog/awesome-3d-coding-research-map-evaluation-guide/

## 常见问题

### Unlimited-SVG 是文字生成 SVG 的模型吗？

当前公开示例以图片和 SVG 提示为输入，重点是图像重绘为 SVG。不能把这些示例直接扩展成已经验证的纯文本绘图、多轮编辑或工程 CAD 系统。

### 0.5B 是否表示只需约 1GB 内存？

不是。0.5B 是作者描述的每 Token 激活参数；HF 元数据列出约 3.336B 总参数，BF16 张量数据约 6.67GB。实际运行还包含视觉编码、KV Cache 与框架开销，需要另行实测。

### 本文验证了模型画质、生成速度或 Mac 推理吗？

没有。本文只执行离线预处理、XML、元数据和前端表达式检查，读取了 Demo 页面；未下载完整权重、运行模型、提交线上转换任务或测量性能和峰值内存。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Baidu's Unlimited-SVG redraws images as editable SVG. Its advertised 0.5B refers to active parameters per token; the full BF16 tensor payload is about 6.67GB, and the documented local examples use Linux and NVIDIA GPUs.

## What does Unlimited-SVG produce?

Unlimited-SVG represents an input image as SVG code with explicit paths, coordinates, colors and layers. Baidu ERNIE's multimodal team announced it on December 1, 2026. Both the code repository and Hugging Face model declare the MIT license.

Built on DeepSeek-OCR, it combines DeepEncoder visual compression with a sparse MoE decoder. The authors emphasize spatial placement, overlap and scene layering rather than simple pixel tracing. A complex drawing can require more than 10,000 output tokens, making sparse decoding relevant to conversion cost.

![Little M separates an input picture into ordered editable graphic layers](../../assets/images/unlimited-svg-image-to-vector-deployment-review-fig-01.png)

Editable paths can be useful for illustration drafts, charts and technical figures that need recoloring, repositioning or further layout work. They do not guarantee correct text, ideal semantic grouping or engineering-grade CAD dimensions.

Primary sources:

- Model: https://huggingface.co/baidu/Unlimited-SVG
- Repository: https://github.com/baidu/Unlimited-SVG
- Technical page: https://unlimited-svg.github.io/
- Demo wrapper: https://unlimited-svg.github.io/demo/

Checked December 15, 2026, at GitHub commit `ce85aa4c17bd2f2fa52a6f0e1d862223bbe407cb` and model revision `cc45db73d62f570bc36e40fbee094ef09b132a2f`. The cover adopts the original input photograph from the official city example, credited to its source. We did not generate that example with the model.

## Why does a “0.5B” model have 6.67GB of weights?

| Item | Published value | Interpretation |
|---|---|---|
| Active parameters per output token | Approximately 0.5B | Author-reported sparse-compute scope |
| Total parameters | 3,336,106,240 | HF Safetensors metadata |
| BF16 tensor payload | 6,672,212,480 bytes: 6.67GB / 6.21GiB | Weight index, excluding runtime overhead |
| Position limit | 32,768 | Model configuration |
| Maximum new tokens in examples | 30,000 | Inference scripts |
| Global input canvas | 2048 × 2048, no tiling | Explicit README recipe |

**Active compute does not specify how little memory the full model requires.** The configuration lists 64 routed experts, six selected per token and two shared experts in each MoE layer. Deployment still needs space for weights, visual processing, activations, KV cache and framework overhead.

![Little M activates selected experts while the complete weight store remains present](../../assets/images/unlimited-svg-image-to-vector-deployment-review-fig-02.png)

We checked 2710 tensor keys in the index; the BF16 parameter count multiplied by two matches its declared payload size. No full weight shard was downloaded or loaded. The 6.21GiB value is therefore tensor data, not measured peak RAM or VRAM, and establishes no GPU or Mac capacity guarantee.

The advertised 1024 visual tokens also do not describe the entire input context. At 2048 resolution, the source adds row and end markers around a 32 × 32 grid. Isolating its list-building expression produces 1057 image placeholder slots, before text prompts and other tokens.

Configuration: https://huggingface.co/baidu/Unlimited-SVG/blob/cc45db73d62f570bc36e40fbee094ef09b132a2f/config.json

Index: https://huggingface.co/baidu/Unlimited-SVG/blob/cc45db73d62f570bc36e40fbee094ef09b132a2f/model.safetensors.index.json

## What does local deployment require?

The README targets x86-64 Linux with `uv`, a compatible NVIDIA driver and an available BF16-capable GPU. Its Transformers recipe uses PyTorch 2.6.0 and Transformers 4.46.3, explicitly calling `.cuda()`. The separate vLLM environment also requires configuring its DeepSeek-OCR processor for a 2048 global view without tiling.

This review did not demonstrate a macOS or MLX inference path, or try to replace CUDA with MPS. The examples use `trust_remote_code=True`; pin the model revision and review its custom code when reproducing the recipe.

Preprocessing applies EXIF orientation, composites transparency onto white, preserves aspect ratio and centers the result on a gray 2048-square canvas. Ignoring alpha can turn transparent regions black; stretching a rectangle into a square changes geometry.

The provided examples default to greedy decoding. The authors suggest lower temperatures for CAD and diagrams, and potentially higher temperatures for natural images to reduce repetition. We did not compare those settings, detail retention or failure rates.

Inference recipe: https://github.com/baidu/Unlimited-SVG/blob/ce85aa4c17bd2f2fa52a6f0e1d862223bbe407cb/README.md

## Does a fourteen-second replay measure generation?

No inference result follows directly from that display. The gallery catalog currently contains 87 examples across eight categories, including natural scenes, people, calligraphy, science, architecture, charts and CAD. They are showcase material, not a benchmark we reran or a denominator for estimating success rate.

The frontend derives playback duration from shape count, clamped to six through fourteen seconds:

```javascript
Math.max(6, Math.min(14, 6 + Math.round(item.shapes / 36)))
```

Isolating the expression for shape counts 0, 36 and 403 produces 6, 7 and 14 seconds. Drawing replays and prerecorded catalog videos do not establish end-to-end inference latency. The authors' real-time long-output description remains a reported claim here.

The demo is an iframe wrapper pointing to a Cloudflare Tunnel hostname. Both the wrapper and embedded frontend returned HTTP 200 when read. We uploaded no image, submitted no generation request and tested no queue behavior; page availability does not establish a successful conversion.

Gallery code: https://unlimited-svg.github.io/case-gallery/gallery.js

## What did the offline checks establish?

Twenty-five Python checks and three frontend-expression checks completed as expected. They cover alpha modes, EXIF orientation, aspect-preserving padding, tensor metadata, placeholder construction and parsing a published SVG. We executed only inspected functions or expressions, never the model imports or inference entrypoints.

| Check | Observation | Limit |
|---|---|---|
| Preprocessing from both scripts | 20 image/padding cases passed | No model detail-retention result |
| Official city SVG | Valid XML with two SVG elements | No fidelity score |
| Regex extraction in both scripts | Truncates that valid nested SVG, causing XML parsing failure | Not evidence that the model produced invalid output |
| Metadata and placeholders | Payload agrees; 1057 image slots | No memory or latency measurement |
| Playback expression | Three inputs give expected durations | No inference speed result |

The current scripts extract with the non-greedy pattern `<svg\b.*?</svg>` before XML parsing. SVG may contain a nested SVG element. The pattern stops at the inner closing tag, leaving the outer one unclosed. We reproduced this with the official public city example; its complete source parses successfully.

![Little M checks complete code, rendered output and source content separately](../../assets/images/unlimited-svg-image-to-vector-deployment-review-fig-03.png)

Structure, rendering and visual correctness need separate acceptance checks. Mycelium Protocol sees Unlimited-SVG as a useful candidate for generating editable design material. An automated workflow still needs structure-aware extraction, rendering feedback, content review and human correction where necessary.

Parseable XML is not enough to make arbitrary SVG suitable for a business webpage. Integrations should also restrict scripting and external-resource capabilities. This review did not conduct a security assessment.

Related reading on structured generation and verification in 3D:
https://blog.mushroom.cv/blog/awesome-3d-coding-research-map-evaluation-guide/

## FAQ

### Is Unlimited-SVG a text-to-SVG model?

The current examples take an image plus an SVG prompt and focus on image redrawing. They do not establish pure-text drawing, multi-turn editing or a complete engineering CAD system.

### Does 0.5B imply about 1GB of required memory?

No. It refers to author-reported active parameters per token. HF lists roughly 3.336B total parameters and 6.67GB of BF16 tensor data. Visual processing, KV cache and framework overhead require additional memory that must be measured.

### Did this review test generation quality, speed or Mac inference?

No. It ran offline preprocessing, XML, metadata and frontend-expression checks and read the demo frontend. We downloaded no full weights, ran no model, submitted no hosted conversion task and measured neither performance nor peak memory.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
