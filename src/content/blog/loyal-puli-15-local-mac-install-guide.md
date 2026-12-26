---
title: "Loyal Puli 1.5 本地部署：6.9GB模型该怎么装？"
titleEn: "Loyal Puli 1.5: A Practical Local Mac Install Guide"
description: "Loyal Puli 1.5 的6.98GB文件需要专用加载器，下载量不等于运行内存。本文核对官方MLX脚本与TQ1_G补丁路线，在M4上验证小矩阵Metal内核、聊天模板和磁盘拦截，提供固定版本安装脚本，并明确尚未下载权重、未完成整模推理。"
descriptionEn: "Install Loyal Puli 1.5 with the right packed backend, pinned files and checksums. Includes Mac runtime checks, disk guards and clear full-inference limits."
wechatTitle: "Loyal Puli 1.5：6.9GB模型怎样装到Mac"
wechatDigest: "先选专用后端，再检查磁盘与内存；附固定版本安装脚本，区分运行时验证和整模推理。"
pubDate: "2026-12-26"
updatedDate: "2026-12-26"
category: "Tech-News"
tags: ["本地AI", "MLX", "Apple Silicon", "模型量化", "部署"]
heroImage: "../../assets/images/loyal-puli-15-local-mac-install-guide-banner.jpg"
lastPublishedAt: "2026-12-26T01:18:16Z"
---

> **一句话结论**：Apple Silicon 上优先用官方 `puli_mlx.py` 保留小体积，想提供本地 API 再评估打补丁的 llama.cpp；6.98GB 是下载量，不是安装空间或整机内存需求。我们已验证运行时与小矩阵路径，尚未下载权重或完成整模推理。

Loyal Puli 1.5 是把 Muse Glimmer 1.5 30B 改为以三值权重为主的文本模型，实际参数量标为 27.85B。它的工程价值在于降低权重存储和部分推理路径的开销，不能仅凭“缩小八倍”推断任意轻薄本都能舒适运行。

官方模型：https://huggingface.co/LoyalAI/Loyal-Puli-1.5-30B

GGUF：https://huggingface.co/LoyalAI/Loyal-Puli-1.5-30B-GGUF

核对日期为 2026 年 12 月 26 日，原始包固定到 `0a1513241ed08e53fcc3e6695f7bb0b69249c4a4`，GGUF 说明固定到 `1942c4667ec1ac4ba2c64513739f3b99390ab983`。注意使用带 `1.5` 的仓库，避免与旧 Puli 或旧 MLX 页面混用。

## 先选后端：同一个模型，为什么体积差这么多？

| 路线 | 权重与依赖 | 适合什么情况 |
| --- | --- | --- |
| 官方 MLX 脚本 | 约6.98GB原始包；Apple Silicon、Python与MLX | Mac上先跑单次文本任务，保留压缩表示 |
| TQ1_G GGUF | 约7.6GB；llama.cpp b13449加官方补丁 | 希望用CPU/Metal提供本地聊天API，愿意编译 |
| 标准 Q4_K_M GGUF | 约16.9GB；支持该架构的近期llama.cpp | 接受更大体积、希望使用常规GGUF生态 |
| CUDA 原始包 | 专用PyTorch/Triton脚本与兼容GPU | 已有合适NVIDIA环境，按作者依赖验证 |
| 解包后 vLLM | 下载外另需约56GB的16位副本 | 面向能容纳大权重的GPU服务环境 |

原始包使用自定义 `glimmer-ternary-v1` 格式。安装 `mlx-lm` 是准备它所依赖的运行时，不代表能直接用普通 `mlx_lm.load` 或 `mlx_lm.server` 加载该文件夹。Ollama、LM Studio也不会因为支持普通GGUF，就自动识别这个原始包或新增的TQ1_G类型。

三值也不是所有张量都只有三个数：大部分投影为三值，K/V投影、输出头、嵌入和归一化使用其他表示。MLX脚本把磁盘上的编码转换为每权重2位的内存表示；短步进直接走Metal内核，较长提示块会按矩阵展开到16位再计算并释放。因此，加载与长提示的临时内存同样需要预算。

![小M把不同格式的模型包放到各自匹配的加载器上，而不是把它们当作同一种文件](../../assets/images/loyal-puli-15-local-mac-install-guide-fig-01.png)

## 当前这台16GB Mac，真正卡在哪里？

我们能访问的测试机器是Apple M4、16GiB内存、macOS26.6.2。它不是作者测速的M5 Max。检查开始时，系统卷只剩约5.9GiB，安装隔离运行时后约5GiB，连约6.50GiB的模型目录都放不下，更不应继续挤压交换空间。

所以本次只下载源码、配置与tokenizer，没有下载任何检查点权重，也没有删除用户文件。准备好的安装器会在创建安装目录和下载模型之前，检查目标磁盘是否至少有20GiB空闲。这个数是我们给下载、运行时、缓存与余量设置的保守部署策略，不是官方声明的最低要求。

可以先释放空间，或把整个安装目录放到空间足够的外接SSD。脚本会检查目标路径所在卷，不要求模型必须占用系统盘。16GiB机器还应先关闭其他占用较大的模型服务，从短输入、单请求开始；这仍不等于整模已经在该机器上验证成功。

作者报告的9.6GB峰值内存与54 tokens/s，来自M5 Max上163-token提示和94-token输出的短样例。不能把它当成本次M4结果，更不能推导长上下文也占相同内存。

## 给自己的电脑安装，按什么顺序做？

本次准备了可审阅的安装与启动脚本，放在博客仓库的：

```text
source/20261226-loyal-puli15-local-deployment/deploy/
```

文件目录：https://github.com/MushroomDAO/blog/tree/main/source/20261226-loyal-puli15-local-deployment/deploy

先确保有原生Apple Silicon的Python3.11以上版本，再从博客仓库执行：

```bash
# 只检查，不下载模型
python3 source/20261226-loyal-puli15-local-deployment/deploy/preflight.py \
  "$HOME/Models/loyal-puli-1.5"

# 空间通过后，安装隔离环境、下载固定版本并核对校验和
bash source/20261226-loyal-puli15-local-deployment/deploy/install-mac.sh \
  "$HOME/Models/loyal-puli-1.5"

# 安装完整后，做一个受限的单次文本测试
bash "$HOME/Models/loyal-puli-1.5/run-mac.sh" \
  "用一句话解释为什么冰会浮在水上。" --max-tokens 512 --strength low
```

外接盘只需把安装目标替换成实际挂载盘中的目录。不要照抄一个不存在的卷名。我们的安装器没有执行清理、卸载或后台启动操作；在本机测试时，它按预期以退出码2拦截低磁盘状态，且没有创建目标安装目录。

脚本把Python环境、模型和下载缓存放在同一安装根目录。它固定依赖版本与模型revision，并在执行官方加载器前验证发布的 `SHA256SUMS`；校验清单本身也绑定到本次核对的版本。中断后可以针对同一目录重试下载，但校验失败时应停止排查，不能忽略错误继续运行。

启动包装器还会计算套用聊天模板后的输入长度，默认不超过2,048 tokens，生成预算默认512，保持低推理强度。它是一次性命令行入口，不是已经完成多轮会话与常驻缓存管理的桌面聊天软件。

![小M先检查磁盘和校验清单，再允许模型包进入本地运行环境](../../assets/images/loyal-puli-15-local-mac-install-guide-fig-02.png)

## 我们具体验证了哪些东西？

隔离环境实际安装了MLX0.33.0、MLX-LM0.32.2、Transformers5.27.1与Hugging Face Hub2.8.0，完整依赖记录随脚本保存。验证包括：

- 官方脚本的帮助入口能运行，未触发权重加载。
- 用自行构造的16×512三值矩阵执行真实Metal路径，分别测试1、8、9个token的投影，并与独立NumPy Hadamard变换和稠密乘法参考比较，通过设定的数值容差。它覆盖压缩与较长块展开两种路径，但不是整模正确性证明。
- 本地tokenizer可以加载；低/高推理强度的聊天模板不同，工具schema可进入模板。没有执行真实工具调用，也未评价模型调用工具的可靠性。
- 安装脚本通过Shell语法检查，并在低磁盘状态下正确停止。

MLX路线在这里仅用Transformers处理tokenizer，不依赖PyTorch执行模型。我们看到过缺PyTorch的提示，但本地模板和Metal检查仍通过；不要把CUDA路线的依赖无差别装进这个Mac环境。

这些结果可以缩小部署问题的范围，却不能替代整模验收。本次没有测模型问答质量、完整加载峰值、M4吞吐、长上下文稳定性、TQ1_G编译或API服务。不要把“运行时可用”写成“模型已经装好并跑通”。

## 131K上下文应该怎样设？

先不要开满。官方MLX命令没有通用服务端那样的 `-c` 参数，我们通过限制模板化输入与输出预算控制第一轮规模。模型先思考再回答，生成预算也包含内部思考；如果512 tokens内没有最终答案，可以在资源允许时提高到1,024，同时保持短输入，而不是立刻拉长上下文。

根据本次脚本的13层全局注意力、39层2,048窗口滑动注意力、2个KV头、128维与FP16 K/V计算，单序列KV张量容量在4K位置约0.127GiB，131K约1.701GiB。这只是容量算术，不包括权重、临时展开、激活、内存池或系统开销，也没有把分配器行为当成实测峰值。

真正扩容时，应逐步测试自己的4K、8K等输入，记录提示处理时间、内存压力和最终输出，而不是只看文件大小。16GiB机器上的短任务可尝试性，不意味着满窗口一定舒适。

## 如果想接网页界面或自己的Agent呢？

可以把终端验收和API服务分开。官方TQ1_G路线要求对llama.cpp的 `b13449` 打 `llama.cpp-puli-tq1g.patch`，不是直接升级普通安装包就必然支持。官方示例使用32K上下文；较小内存机器应先考虑更小窗口、单请求，并确认实际资源占用。

该服务路线可提供OpenAI兼容接口，再接支持该接口的客户端。它是本文核对过的官方部署说明，本次没有构建或启动这个服务。普通Q4_K_M虽然更容易进入现有生态，但16.9GB约等于15.7GiB，仅权重就几乎用完16GiB机器，不适合作为这台机器的省内存首选。

工具调用也要拆成两层：模型生成调用格式，宿主程序校验参数、执行被允许的函数并把结果送回。官方单次MLX命令并没有替你实现完整工具循环。先用计算器等可控小工具做集成测试，不能因为模型卡写“支持工具”，就把任意命令执行权直接交给它。

![小M把命令行验证、常驻API和受控工具执行分成三个逐步推进的阶段](../../assets/images/loyal-puli-15-local-mac-install-guide-fig-03.png)

## 许可会影响工程接入吗？

会。Loyal修改部分采用No Anthropic License v1.0，底座另保留Apache2.0条款与使用政策，不能笼统称为无限制开源。NAL第11节限制与Anthropic产品的自动化集成，包括Claude和Claude Code；不要默认能把该模型接入这类链路。第10节还要求相应模型署名，我们的启动包装器保留了Loyal Puli1.5的展示归属。

许可原文：https://huggingface.co/LoyalAI/Loyal-Puli-1.5-30B/blob/0a1513241ed08e53fcc3e6695f7bb0b69249c4a4/LICENSE-NAL.txt

如果你只是想把本地模型纳入更大的工作台，还需要分别考虑任务队列、模型生命周期和接口兼容。相关部署边界可参考：https://blog.mushroom.cv/blog/local-model-station-mac-memory-queue-review/ 。

## 常见问题

### 原始6.9GB包可以直接拖进Ollama或LM Studio吗？

不能按普通模型文件夹处理。原始包要使用专用加载器；7.6GB TQ1_G也需要作者补丁。标准GGUF是另一组更大的文件，仍需客户端支持该模型架构。

### 本次是否已经在16GB Mac上完成整模推理？

没有。运行时、小矩阵Metal路径、tokenizer与安装拦截已经验证，但磁盘不足，未下载权重，也没有整模问答或速度结果。

### 安装后能直接成为一个自动化助手吗？

不能自动完成。单次CLI、常驻API、聊天状态与工具执行循环是不同工程层次，需要逐步实现和验收，并遵守模型许可。

封面采用Loyal官方Puli1.5形象，经浅色背景处理与裁切；三张正文图为原创解释图。上游脚本、模型形象与许可保留原有归属，本文没有重新授权这些素材。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。第三方代码、权重及形象不纳入本文文字授权。

<!--EN-->

> **TL;DR**: On Apple Silicon, start with the official packed MLX runner. Evaluate patched llama.cpp for an API later. A 6.98 GB download is not the disk or memory budget. We validated runtime readiness and synthetic kernels, but did not download checkpoint weights or run full inference.

Loyal Puli 1.5 is a text-only, primarily ternary derivative of Muse Glimmer 1.5 30B, listed at 27.85B parameters. We reviewed the packed repository at `0a1513241ed08e53fcc3e6695f7bb0b69249c4a4` and the GGUF repository at `1942c4667ec1ac4ba2c64513739f3b99390ab983` on December 26, 2026.

Packed model: https://huggingface.co/LoyalAI/Loyal-Puli-1.5-30B

GGUF: https://huggingface.co/LoyalAI/Loyal-Puli-1.5-30B-GGUF

## Which backend keeps the model small?

| Route | Storage and requirements | Intended use |
| --- | --- | --- |
| Official MLX runner | About 6.98 GB; Apple Silicon and Python/MLX | Initial single-prompt local experiments |
| TQ1_G GGUF | About 7.6 GB; llama.cpp b13449 plus the supplied patch | CPU/Metal execution and a local API after building |
| Standard Q4_K_M GGUF | About 16.9 GB; a compatible recent runtime | Conventional GGUF integration with a larger footprint |
| Packed CUDA runner | Custom PyTorch/Triton code and a compatible GPU | An appropriately verified NVIDIA environment |
| Unpacked vLLM | An additional roughly 56 GB 16-bit copy | GPU serving with the required memory capacity |

The original files use `glimmer-ternary-v1`. Installing mlx-lm provides dependencies; it does not make the folder loadable by a generic MLX-LM server. Standard GUI support for GGUF likewise does not establish support for the new TQ1_G type.

Not every tensor is ternary. KV projections, embeddings, the output head and normalization use other formats. The Mac loader retains ternary weights at 2 bits each in memory. Small decode steps use packed Metal multiplication; larger prompt blocks expand matrices to 16 bits temporarily. Loading and prefill still need headroom.

![LittleM matches each model format to its required loader](../../assets/images/loyal-puli-15-local-mac-install-guide-fig-01.png)

## What blocks the current 16 GB Mac?

The available host is an Apple M4 with 16 GiB RAM and macOS 26.6.2. Its system volume initially had about 5.9 GiB free, falling to roughly 5 GiB after preparing the isolated runtime. This cannot accommodate the approximately 6.50 GiB model directory, let alone comfortable working space.

We downloaded only code, configuration and tokenizer files, not checkpoint weights. No user files were deleted. The prepared installer requires 20 GiB free on its destination volume before creating the installation directory or downloading the model. This is a conservative deployment policy, not an official minimum. A sufficiently large external SSD is also an option.

The author's 9.6 GB peak and 54 tokens/s figure comes from a short 163-token prompt and 94-token response on an M5 Max. It is not an M4 measurement and says nothing conclusive about long-context memory.

## What is the installation sequence?

Review the prepared scripts at:

https://github.com/MushroomDAO/blog/tree/main/source/20261226-loyal-puli15-local-deployment/deploy

They require native Apple Silicon Python 3.11+. From this blog checkout:

```bash
python3 source/20261226-loyal-puli15-local-deployment/deploy/preflight.py \
  "$HOME/Models/loyal-puli-1.5"

bash source/20261226-loyal-puli15-local-deployment/deploy/install-mac.sh \
  "$HOME/Models/loyal-puli-1.5"

# Only after installation and checksum verification finish:
bash "$HOME/Models/loyal-puli-1.5/run-mac.sh" \
  "Explain in one sentence why ice floats." --max-tokens 512 --strength low
```

Use an existing mounted external volume path if placing the installation elsewhere. The installer keeps its virtual environment, model and download cache under one root, pins dependencies and the model revision, and verifies the release checksum manifest before executing the loader. The manifest itself is bound to the reviewed revision.

The wrapper defaults to at most 2,048 templated prompt tokens and 512 generated tokens with low reasoning strength. It does not implement a persistent desktop chat application or a complete multi-turn tool loop. The installer correctly stopped with exit code 2 on our low-disk host, without creating its target directory.

![LittleM checks disk capacity and the checksum manifest before allowing installation](../../assets/images/loyal-puli-15-local-mac-install-guide-fig-02.png)

## What was actually validated?

The isolated environment used MLX 0.33.0, MLX-LM 0.32.2, Transformers 5.27.1 and Hugging Face Hub 2.8.0. The full dependency record accompanies the scripts.

The official help entry point ran without loading weights. Three synthetic 16×512 ternary projection checks executed real Metal kernels for 1, 8 and 9 tokens and matched an independent NumPy Hadamard/dense reference within the stated tolerances. These exercise packed and expanded paths, not full-model correctness.

The tokenizer loaded locally, low/high reasoning templates differed and a tool schema rendered into the prompt. No real tool call was executed. Shell syntax and low-disk blocking were also checked. We did not measure full loading, answer quality, M4 throughput, long-context stability, a TQ1_G build or API serving.

The MLX route uses Transformers for tokenization, not PyTorch model execution. A missing-PyTorch notice appeared during tokenization, but the local template and Metal checks passed. CUDA dependencies should not be installed indiscriminately into this Mac environment.

## How should context and generation be limited?

Start small. The official Mac CLI has no generic server-style `-c` option; the wrapper bounds templated input and output instead. Generation includes reasoning tokens. If a 512-token budget produces no final answer, a larger budget such as 1,024 may be necessary while retaining a short prompt.

For the reviewed runner, 13 full-attention layers and 39 sliding-window layers with a 2,048 window,2 KV heads,128 dimensions and FP16 K/V imply approximately 0.127 GiB of KV tensor capacity at 4K positions and 1.701 GiB at 131K for one sequence. This is arithmetic, not peak memory: weights, temporary matrices, activations, allocation and system overhead remain additional.

Increase real workloads gradually and observe both prompt processing time and memory pressure. A short task on 16 GiB is not evidence that the entire window will be comfortable.

## What comes after the CLI smoke test?

For an API, the official TQ1_G route patches llama.cpp `b13449`. Ordinary binaries do not automatically acquire support. The author's example reserves 32K context; a smaller-memory machine should begin with a smaller window and one request, then validate actual consumption. We did not build or run this backend.

Standard Q4_K_M is approximately 15.7 GiB of weights alone, making it a poor memory-saving choice for this 16 GiB host. Once a compatible server works, an OpenAI-compatible client can connect to it. Model-generated tool requests still require host-side argument validation, permitted handlers and a result-return loop.

![LittleM advances separately through CLI validation, API serving and controlled tool execution](../../assets/images/loyal-puli-15-local-mac-install-guide-fig-03.png)

## Does the license affect integration?

Yes. Loyal's modifications use the No Anthropic License v1.0, while the base retains Apache2.0 terms and its usage policy. This is not unrestricted open source. Section 11 restricts automated integration with Anthropic products, including Claude and Claude Code. Section 10 also requires attribution; the prepared wrapper displays the Loyal Puli 1.5 credit.

License: https://huggingface.co/LoyalAI/Loyal-Puli-1.5-30B/blob/0a1513241ed08e53fcc3e6695f7bb0b69249c4a4/LICENSE-NAL.txt

Related local workload and lifecycle considerations: https://blog.mushroom.cv/blog/local-model-station-mac-memory-queue-review/ .

## FAQ

### Can the original folder be loaded directly into a standard GUI?

Treat it as a custom packed format requiring its dedicated loader. TQ1_G also needs the supplied runtime patch. Standard GGUF files are separate, larger artifacts and still require architecture support.

### Did this review complete inference on the 16 GB Mac?

No. Runtime readiness, synthetic kernels, tokenizer templates and the install guard were checked. Insufficient disk prevented weight installation; no full-model answer or speed result is reported.

### Does installation create an autonomous assistant?

No. A single-prompt CLI, persistent API, conversation state and controlled tool execution are separate integration stages that need validation and license compliance.

The cover adopts Loyal's official Puli 1.5 artwork with a light background and crop. Body illustrations are original. Upstream code, weights, artwork and licenses retain their respective ownership and terms.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted. Upstream code, weights and artwork are excluded from this article-text license.
