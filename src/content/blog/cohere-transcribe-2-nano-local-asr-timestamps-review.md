---
title: "Cohere Transcribe 2：MLX量化与时间戳实测"
titleEn: "Cohere Transcribe 2 Nano: MLX 8-bit and Timestamps"
description: "Cohere Transcribe 2 Nano的MLX 8-bit社区包约0.56GB。本文核对113倍实时、0.7GB内存与0.03%字符差异的统计口径，在Apple M4上完成中英文六种配置功能检查，给出固定版本接入方式，并区分量化一致性、真实识别质量和8GB Mac部署边界。"
descriptionEn: "Test Cohere Nano MLX 8-bit on Apple M4: six timestamp checks, pinned setup, and what the 113x speed, 0.7 GB memory and 0.03% agreement claims actually mean."
wechatTitle: "Nano MLX实测：0.03%到底是什么"
wechatDigest: "中英文六种配置检查通过；拆解113倍实时、0.7GB内存与0.03%字符差异，分清一致性和准确率。"
pubDate: "2026-12-09"
updatedDate: "2026-12-10"
category: "Tech-News"
tags: ["Cohere", "语音识别", "本地AI", "语音模型", "开源", "MLX"]
heroImage: "../../assets/images/cohere-transcribe-2-nano-local-asr-timestamps-review-banner.jpg"
lastPublishedAt: "2026-12-10T00:18:17Z"
---

> **一句话结论**：Nano的MLX 8-bit社区包降低了Mac本地转录门槛，中英文六种配置功能检查通过；但0.03%是相对参考实现的字符差异，113倍实时与0.7GB内存也不能直接当作8GB Air的一小时录音实测。

## 12月10日更新：MLX 8-bit把本地部署门槛降到了哪里？

这次新增的不是Cohere官方重新发布的Nano，而是`mlx-community/cohere-transcribe-2.0-nano-8bit`社区转换包，适配Apple Silicon上的MLX。模型卡标注Apache 2.0，基于原来的450M Nano；运行库mlx-audio采用MIT许可，两者需要分别保留许可证。

模型卡：https://huggingface.co/mlx-community/cohere-transcribe-2.0-nano-8bit

本文固定权重提交`a672c2ff33b580749bd81473b4526a1a0b021e9f`。量化采用8-bit affine、group size 64；两个词级时间戳输出头仍保留float32。因此，“8-bit模型”不意味着每个张量都被压成8位。

| 模型卡数字 | 可以怎样理解 | 不能直接推出什么 |
| --- | --- | --- |
| 约0.56 GB文件 | 下载和存储负担较低 | 整套Python环境也只有0.56 GB |
| 峰值内存约0.7 GB | 社区报告的运行资源指标 | 进程RSS、系统总内存以及8GB Air办公并行均已验收 |
| M4 Pro、启用词级时间戳、113倍实时 | 特定机器上的转录速度报告 | 任何Mac或任意一小时录音都能32秒完成 |
| 54/56文本完全一致 | 与参考实现的输出一致性较好 | 对真实录音的识别准确率达到99.97% |

模型卡没有完整交代上述速度测试的音频长度、冷启动范围和内存计量口径。`3600÷113≈31.9秒`只是按该倍率线性换算，不是本文跑过一小时录音后的结果。8GB Mac值得尝试，但能否边开办公软件边后台转写，要连同应用内存、交换空间与并发任务一起验证。

### 0.03%不是对人工标注的识别错误率

这组比较用的是28段FLEURS音频，每种语言两段，各跑clean和verbatim两种文本模式，形成56份输出；不是56段独立录音。

8-bit MLX与Transformers参考输出有54/56份完全一致，模型卡报告的平均字符差异率为0.03%。未量化BF16 MLX与Transformers的比较也有54/56份一致；直接比较8-bit与BF16 MLX，同样是54/56份一致。这几组对照不应混为同一个实验。

关键在于参考对象：它衡量的是转换前后实现的输出差异，不是对人工转录的WER／CER。假如原模型把一个人名听错，两种实现都写错也会被计为“一致”。词时间差也只针对词语匹配的部分统计，不能当作所有边界对人工标注的误差。

这仍然是有用的转换质量证据。我的判断是：它降低了“换后端会不会改输出”的担忧，却没有消除“自己的会议录音能否准确识别”的问题。部署前应该分别验收实现一致性、真实识别质量、字幕时间轴与资源占用。

### Mac接入：固定版本，先跑一个文件

本次在独立Python环境安装mlx-audio源码提交`c69a7fcefa35b98f1fe891edddfc124e02afeb91`，没有替换日常环境。安装和模型下载需要联网；准备齐本地文件后，可以对本地音频推理。

```bash
python3.12 -m venv .venv-asr
source .venv-asr/bin/activate
python -m pip install --upgrade pip
python -m pip install 'mlx-audio[stt] @ git+https://github.com/Blaizzy/mlx-audio.git@c69a7fcefa35b98f1fe891edddfc124e02afeb91'
```

```python
from huggingface_hub import snapshot_download
from mlx_audio.stt import load

path = snapshot_download(
    "mlx-community/cohere-transcribe-2.0-nano-8bit",
    revision="a672c2ff33b580749bd81473b4526a1a0b021e9f",
)
model = load(path)
result = model.generate(
    "audio.wav", language="zh", transcript_mode="verbatim",
    word_timestamps=True,
)
print(result.text)
for segment in result.segments:
    for word in segment.get("words", []):
        print(word["start"], word["end"], word["word"])
```

MLX接口用`language="auto"`选择自动语言，不能照搬Transformers的`None`配置而不核对接口。超过35秒的音频会按较安静的位置切块，并把词时间戳映射回整段音频；分块文件处理不等于流式麦克风服务。该实现采用贪心、自回归解码，模型卡明确列出尚无批处理、beam search和独立强制对齐入口，不能因为上游具备某个接口就默认转换包也具备。

MLX实现：https://github.com/Blaizzy/mlx-audio/tree/c69a7fcefa35b98f1fe891edddfc124e02afeb91/mlx_audio/stt/models/cohere_asr_v2

### 本次MLX功能检查：两段音频、六种配置

12月10日，在Apple M4上用MLX 0.32.5、mlx-audio 0.6.10运行同一组英语10.02秒、中文25.02秒FLEURS音频。每段测试显式语言的verbatim和clean，以及自动语言的clean，共6种配置，全部启用词级时间戳。6份输出均非空，时间戳起止及顺序检查通过。

英语三份输出一致；中文仍把参考人名写成`Mala Ballasbah-Lamanian`，自动语言与显式语言还出现“29岁”和“二十九岁”的格式差异。此前12月9日的PyTorch检查保留在下文，属于不同后端的历史功能证据，未把其float32结果冒充BF16对照。

本次没有运行完整28段对照、人工WER／CER评分、一小时录音、8GB Air办公并行或113倍实时复现。机器同时有其他负载；这里仅报告功能检查，不给速度排名，也不把MLX分配器计数当作整机峰值内存。

新增复核脚本、版本与原始输出：https://github.com/MushroomDAO/blog/tree/main/source/20261210-cohere-nano-mlx

## 两个模型解决什么问题？

把录音变成文字，只是语音工作流的第一步。用户还想知道某句话在录音哪里、保不保留口头语、切换语言时要不要手动设置，以及音频能否留在自己的设备上。

Cohere在2026年12月7日发布Transcribe 2与Transcribe 2 Nano，分别为2B和450M参数，均采用Apache 2.0许可。它们是语音识别模型：输入音频，输出原语言文字及可选时间戳，不是语音合成或自动翻译模型。

官方公告：https://cohere.com/blog/transcribe-2

模型与使用说明：
https://huggingface.co/CohereLabs/cohere-transcribe-2.0
https://huggingface.co/CohereLabs/cohere-transcribe-2.0-nano

官方文档：https://docs.cohere.com/docs/transcribe

本文核对日期为12月9日。Nano固定模型提交`5c711e69110b7a9759876fe2e1ad4d831ab7bdc8`，2B模型卡固定`48365bd792a8542f8a833ee468c261106a9dc80d`；本地运行范围另列，不把模型卡示例输出当成自己的结果。

![小M把一条声音带分别交给大、小两个转录装置，文字能力与运行负担需要一起选择](../../assets/images/cohere-transcribe-2-nano-local-asr-timestamps-review-fig-01.png)

## 14种语言，不等于每种场景都有同样表现

两者覆盖英语、法语、德语、意大利语、西班牙语、葡萄牙语、希腊语、荷兰语、波兰语、中文普通话、日语、韩语、越南语和阿拉伯语。范围与用户素材一致；普通话支持不应扩写成所有中文方言已验证。

| 选择 | 更适合优先考察的方向 | 仍要测什么 |
| --- | --- | --- |
| Transcribe 2，2B | 更重视准确率、复杂录音的服务 | 实际语种、噪声、资源占用 |
| Transcribe 2 Nano，450M | 本地听写、算力敏感批处理 | 首次加载、短句等待、专有名词 |

450M是2B的22.5%，即参数约减少77.5%。但模型文件之外还有运行库、音频特征和中间张量，不能把参数比例直接换算成手机内存或速度提升。

我的选型建议是先准备自己的小样本集：清楚独白、嘈杂会议、中英混说、数字与人名，以及静音和短促指令。给这些类别分别记错，比只看一个跨语言平均分更能判断是否适合迁移。

## 时间戳与两种文本，改变的是后续工作流

词级时间戳让搜索结果可以回到音频位置，也便于剪辑与字幕对齐。模型卡说明，中日文按token对齐，其他语言主要按词；10毫秒输出分辨率不代表每个边界都有10毫秒误差保证。

更要分清两条路径：模型自己先识别再对齐，错误的识别文字仍可能被对齐；强制对齐则输入已有文字，要求它覆盖音频内容。这两种结果不能混作“转录准确”的证据。

逐字模式保留口头语与重复，适合核对原话；清理模式尝试移除这些不流畅成分，适合听写。它不是摘要，也不应该替代需要忠实保留原意的记录。中文标点、字幕行长与断句，仍是应用层要处理的事。

![小M把同一条声音带分成保留原话与清理口头语两路，并用小夹子把文字接回音频位置](../../assets/images/cohere-transcribe-2-nano-local-asr-timestamps-review-fig-02.png)

自动语言检测也有接口区别：官方HTTP接口使用`language=auto`，Transformers处理器示例使用`language=None`。模型卡建议，对不足4秒且已知语言的短音频，显式指定语言。自动模式不会额外返回一个可直接当作检测报告的语言标签。

## 12月9日PyTorch检查：结果与范围

本次实际下载Nano权重，在Apple M4、Python 3.12.15、Torch／torchaudio 2.11.0和Transformers 5.28.0.dev0中运行。Transformers固定提交为`a1cb35ed6e4f49ff107f37a796857be3d49a94cc`。识别设为MPS、float32，允许不支持的MPS操作回退CPU；因此也不宣称这是纯GPU路径的速度测试。

取模型仓库随附的两段FLEURS音频：英语10.02秒、中文25.02秒。每段分别组合逐字／清理模式与已知语言／自动语言，共8种配置，均得到非空文字及对齐结果。检查了时间片段顺序及是否落在音频时长内，没有人工逐帧测量边界精度。

英语样例的主要词语与随附参考一致。中文样例能还原大意，但参考人名`malar balasubramanian`被识别成`Mala Ballasbah-Lamanian`，提示专名仍需人工核对；同一录音在不同配置下还出现“二十九岁”与“29岁”等表示差异。它们不能被简单当作语义错误，也不宜把所有格式变化都归因于清理模式。

这两段朗读音频没有覆盖丰富的口头语，所以本次不能证明清理模式对真实会议填充词的处理质量。也没有验证静音幻觉、短于4秒的指令、中英混说、手机实机、流式麦克风交互、完整WER／CER榜单或2B模型。

接入过程先遇到缺少音频依赖与Torch／torchaudio版本不配套的问题，后在隔离环境补齐。主分支还需显式关闭未安装的可选kernel路径；这些步骤与失败日志均保留，未修改模型权重或上游实现来获得结果。

复核脚本与结果：https://github.com/MushroomDAO/blog/tree/main/source/20261209-cohere-transcribe

## 本地接入，从一个文件开始

发布时模型实现位于Transformers主分支。本文原有5.16.1环境不能识别`cohere_asr_v2`，因此使用隔离环境安装包含新架构的版本，并保留运行版本与提交信息。生产环境应固定验证过的依赖，避免每次部署都追随浮动主分支。

模型卡的核心调用方式如下；这是接入示例，需先按模型卡安装对应依赖：

```python
from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor

model_id = "CohereLabs/cohere-transcribe-2.0-nano"
processor = AutoProcessor.from_pretrained(model_id)
model = AutoModelForSpeechSeq2Seq.from_pretrained(model_id)
inputs = processor.apply_transcription_request(
    "meeting.wav", language="zh", transcript_mode="verbatim"
)
outputs = model.generate(**inputs)
text = processor.decode(
    outputs, skip_special_tokens=True,
    audio_chunk_index=inputs["audio_chunk_index"],
)[0]
print(text)
```

先用短文件检查语言、数字、专名和空白段，再接入长录音。模型卡中的处理器会将超过35秒的音频按安静位置分块并重组；这与官方托管API的25MB文件限制是不同层次，不能把一个接口的限制套给所有本地实现。

离线运行也要有具体条件：模型、处理器、依赖和音频读取组件须提前准备，应用不能再把录音上传给别的服务。开放权重提供了自行部署的可能，并不会自动关闭宿主应用的日志或网络请求。

## 两万倍实时，为什么不是手机听写延迟？

官方宣传的约8700倍与超过20000倍实时，来自GPU优化引擎在H200上的批量离线吞吐。另一组H100 vLLM长音频服务结果为2B约4310倍、Nano约8120倍，并采用128并发。它们有不同硬件、负载与调度条件。

RTFx衡量处理时间内吞掉多少秒音频；批量足够大时可以很高，却不说明单条麦克风输入多久能显示第一行字。下载、加载、录音结束检测、排队和后处理也影响交互等待。本次不复现这些GPU吞吐基准，不据此给出Mac或手机速度承诺。

同样，官方榜单中的英文7集合平均WER与9集合平均、以及包含中日文CER的多语言汇总，不宜直接横比。实际采用时，固定数据集、归一化与评分方式，比复述“排名第一”更重要。

![小M在一边搬运成批录音箱，另一边等单条声音变成文字，批量吞吐与单次等待是两把尺子](../../assets/images/cohere-transcribe-2-nano-local-asr-timestamps-review-fig-03.png)

## 我会把它放在哪一层？

它适合作为会议资料、个人录音或字幕流程中的识别与对齐层。官方文档明确没有说话人分离、关键词词表提示和语音翻译；多人会议需要另外处理“谁说了什么”，词级时间戳本身不会补上这一能力。

Apache 2.0降低了自行集成的许可门槛；分发时仍须遵循许可证要求，录音本身的使用权限也要另行处理。对个人开发者，更稳妥的起点是先保留原音频、逐字稿和时间边界，把清理稿作为派生结果。这样当数字或专名有疑问时，用户仍能回到原话核对。

## 常见问题

### Nano是否支持中文？

官方列出中文普通话，与其他13种语言共享模型。不能据此推断所有方言、行业术语或中英混说都同样准确。

### 有词级时间戳，就能区分说话人吗？

不能。时间位置和说话人归属是不同任务，官方文档明确不提供说话人分离。

### 开放权重是否等于所有应用都免费且离线？

不等于。权重采用Apache 2.0，可以按条款自行部署；托管算力、第三方应用及网络行为各自独立，本地运行也要先备齐依赖和模型。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: The community Nano MLX 8-bit package passed six local transcription and timing checks on an M4. Its reported 0.03% character difference measures agreement with a reference implementation, while 113× speed and 0.7 GB memory do not establish one-hour or 8 GB Air results.

## December 10 update: the community MLX 8-bit package

`mlx-community/cohere-transcribe-2.0-nano-8bit` is a community conversion of the existing 450M Nano for Apple Silicon, rather than a separate official Cohere release. The weights use Apache 2.0; mlx-audio uses MIT. Keep their license notices separately.

Card: https://huggingface.co/mlx-community/cohere-transcribe-2.0-nano-8bit

We pinned weights at `a672c2ff33b580749bd81473b4526a1a0b021e9f`. Quantization is 8-bit affine with group size 64, while the two word-timing heads remain float32. “8-bit” does not describe every tensor.

The card reports about 0.56 GB of model files, 0.7 GB peak memory and 113× real time on an M4 Pro with word timestamps enabled. It does not fully specify workload duration, cold-start scope or the memory measurement method. These figures do not establish complete environment size, process RSS, or comfortable office-app concurrency on an 8 GB Air. Dividing 3,600 by 113 gives approximately 31.9 seconds; that is an extrapolation, not our measured transcription time for a one-hour recording.

### The 0.03% figure measures implementation agreement

The comparison uses 28 FLEURS clips, two per language, each decoded in clean and verbatim modes: 56 outputs, not 56 independent recordings. Quantized MLX matches 54/56 Transformers reference transcripts exactly, with a reported mean character difference of 0.03%. Unconverted BF16 MLX also matches 54/56 reference transcripts. A separate direct 8-bit-versus-BF16 MLX comparison likewise reports 54/56 matches; these are distinct comparisons.

The reference is another implementation's output, not human ground truth. Two implementations can reproduce the same wrong name and still agree perfectly. Timing differences are calculated where words match, not against human-labeled boundaries for every word. This supports conversion fidelity, but does not establish a 0.03% recognition error rate on real meetings. Evaluate transcription quality, timing, implementation agreement and memory separately.

### Reproducible Mac setup

We installed mlx-audio revision `c69a7fcefa35b98f1fe891edddfc124e02afeb91` in a separate Python environment. The Chinese section provides the pinned installation and model download commands; download dependencies and weights before expecting local-file inference to work offline. The core call is:

```python
from mlx_audio.stt import load

model = load("/path/to/pinned-local-model")
result = model.generate(
    "audio.wav", language="en", transcript_mode="verbatim",
    word_timestamps=True,
)
print(result.text)
for segment in result.segments:
    for word in segment.get("words", []):
        print(word["start"], word["end"], word["word"])
```

For MLX, automatic language selection uses `language="auto"`. Quiet-boundary splitting above 35 seconds maps word times back to the original file; this is not a streaming microphone service. The card lists greedy sequential decoding and no batching, beam search or standalone forced-alignment API. Do not assume all upstream interfaces exist in the conversion.

Pinned implementation: https://github.com/Blaizzy/mlx-audio/tree/c69a7fcefa35b98f1fe891edddfc124e02afeb91/mlx_audio/stt/models/cohere_asr_v2

### Our MLX functional check

On December 10, an Apple M4 with MLX 0.32.5 and mlx-audio 0.6.10 processed the same English 10.02-second and Mandarin 25.02-second clips. Each ran explicit-language verbatim, explicit-language clean and automatic-language clean, all with word timestamps: six configurations. All produced nonempty text and passed timestamp ordering and bounds checks.

The three English outputs matched one another. Mandarin still rendered the reference name as `Mala Ballasbah-Lamanian`, while automatic versus explicit language produced number-format differences. The December 9 PyTorch checks below remain dated historical evidence; their float32 outputs are not presented as a BF16 comparison.

We did not reproduce the full 28-clip comparison, human-scored WER/CER, a one-hour recording, 8 GB Air multitasking or 113× real time. Other workloads were active. This is a functional check, without a speed ranking; MLX allocator counters are not whole-system peak memory.

Scripts, versions and raw outputs: https://github.com/MushroomDAO/blog/tree/main/source/20261210-cohere-nano-mlx

## What was released?

Cohere announced the 2B Transcribe 2 and 450M Transcribe 2 Nano on December 7, 2026, both under Apache 2.0. They transcribe speech rather than generate speech or translate it.

Announcement: https://cohere.com/blog/transcribe-2

Model cards:
https://huggingface.co/CohereLabs/cohere-transcribe-2.0
https://huggingface.co/CohereLabs/cohere-transcribe-2.0-nano

Documentation: https://docs.cohere.com/docs/transcribe

We checked the sources on December 9. Nano revision is `5c711e69110b7a9759876fe2e1ad4d831ab7bdc8`; the 2B card is pinned at `48365bd792a8542f8a833ee468c261106a9dc80d`. Model-card example outputs are not presented as our own results.

![Little M chooses between large and small transcription devices for the same audio](../../assets/images/cohere-transcribe-2-nano-local-asr-timestamps-review-fig-01.png)

## Coverage and workflow choices

Both cover English, French, German, Italian, Spanish, Portuguese, Greek, Dutch, Polish, Mandarin Chinese, Japanese, Korean, Vietnamese and Arabic. Mandarin support does not establish support for every Chinese dialect.

Nano has 22.5% of the larger model's parameter count. Runtime libraries, features and activations still matter; that ratio is not a measured memory or speed reduction.

Word timing connects searchable text back to audio. Chinese and Japanese use token-level timing in the model card. Timestamp resolution is not a guaranteed boundary-error tolerance. Aligning an existing transcript and timing a model's own possibly incorrect transcript are different validation tasks.

Verbatim mode preserves disfluencies, while clean mode aims to remove them. Clean output is neither a summary nor a substitute for faithful records. Subtitle wrapping and punctuation remain application concerns.

![Little M separates verbatim and cleaned text and clips each back to its audio position](../../assets/images/cohere-transcribe-2-nano-local-asr-timestamps-review-fig-02.png)

For automatic language selection, the HTTP API uses `language=auto`; the Transformers example uses `None`. The card recommends specifying a known language for clips shorter than four seconds. Automatic mode does not add a language label to its output.

## December 9 PyTorch check

We ran Nano on an Apple M4 with Python 3.12.15, paired Torch/torchaudio 2.11.0 and Transformers 5.28.0.dev0 at revision `a1cb35ed6e4f49ff107f37a796857be3d49a94cc`. Recognition used float32 MPS with CPU fallback enabled, not a claimed pure-GPU speed benchmark.

Two bundled FLEURS clips, English 10.02 seconds and Mandarin 25.02 seconds, were each run in both transcript modes with explicit and automatic language selection: eight configurations. All returned nonempty text and alignment results. We checked timestamp bounds and ordering, not human-labeled boundary accuracy.

The English sample's main words matched its bundled reference. The Mandarin output conveyed the sentence but rendered reference name `malar balasubramanian` as `Mala Ballasbah-Lamanian`; names still need review. Number formatting also varied across configurations and should not automatically be counted as semantic error or attributed solely to clean mode.

Read speech with few fillers does not establish disfluency-removal quality in meetings. We did not test silence, sub-four-second commands, code-switching, phones, streaming microphone interaction, full WER/CER benchmarks or the 2B weights. Setup failures from missing audio dependencies and incompatible runtime versions were preserved; paired packages and an explicitly disabled optional kernel path resolved setup without modifying upstream code or weights.

Reproduction script and evidence: https://github.com/MushroomDAO/blog/tree/main/source/20261209-cohere-transcribe

## Integration and deployment boundaries

The implementation was on Transformers main at release. Our existing 5.16.1 installation could not recognize `cohere_asr_v2`, so we used an isolated environment and recorded its revision. Pin tested dependencies in a real deployment instead of following main indefinitely.

The Chinese section shows the processor and generation calls. Start with short, representative recordings, including names, numbers and silence. The processor's automatic splitting above 35 seconds is distinct from the hosted API's 25 MB upload limit.

Offline operation requires locally prepared weights, processor, dependencies and audio readers. Inspect the host application's network and logging behavior too; open weights alone do not keep every integration offline.

## Throughput is not single-request latency

The advertised roughly 8,700× and over 20,000× real-time figures describe GPU-optimized offline batches on H200. A separate H100 vLLM long-audio serving configuration uses 128 concurrent requests and reports about 4,310× for 2B and 8,120× for Nano. We did not reproduce either benchmark.

Those aggregate rates do not predict how quickly a single phone or Mac dictation request displays text. Loading, endpoint detection, scheduling and formatting also affect waiting. Likewise, seven-set and nine-set English averages and multilingual WER/CER summaries require their own scoring definitions.

![Little M compares moving batches of audio with waiting for one short recording](../../assets/images/cohere-transcribe-2-nano-local-asr-timestamps-review-fig-03.png)

## Where it fits

Treat this family as a recognition and alignment layer. It does not provide diarization, custom vocabulary prompting or speech translation. For meeting workflows, determining who spoke needs another component.

My recommendation is to preserve audio, verbatim text and timing as the reviewable record, with cleaned text as a derivative. Judge your own categories separately rather than relying on an overall leaderboard rank. Apache 2.0 supports integration under its terms; audio rights and hosted service costs remain separate.

## FAQ

### Does Nano support Chinese?

The official list includes Mandarin. This does not guarantee equal performance on all dialects, terminology or mixed-language recordings.

### Do word timestamps identify speakers?

No. Timing and speaker attribution are separate tasks; diarization is not included.

### Do open weights make every application free and offline?

No. Self-hosting is possible under Apache 2.0, but compute, applications and their network behavior are separate matters.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
