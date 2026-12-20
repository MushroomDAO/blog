---
title: "small_tts：单核流式TTS的13ms，怎么算才准确？"
titleEn: "small_tts: CPU Streaming, 13ms and License Boundaries"
description: "small_tts公开了轻量多语种TTS代码、配方和权重，但许可限制非商业用途。本文核对13ms的计算口径，在CPU上运行固定音色模型，并以逐字符输入检查英中塞三种文本的音频分块，说明中文收尾、前端依赖和参数量之外的部署成本。"
descriptionEn: "A CPU smoke test of small_tts: real waveform emission, Chinese input boundaries, the scope of 13ms, frontend assets and noncommercial code and model licenses."
wechatTitle: "small_tts：13ms流式语音的边界"
wechatDigest: "CPU已跑出音频，但13ms不等于全链路延迟，许可也并非自由商用。"
pubDate: "2026-12-20"
updatedDate: "2026-12-20"
category: "Tech-Experiment"
tags: ["TTS", "语音合成", "端侧AI", "开放权重", "AI Agent"]
heroImage: "../../assets/images/ming-3-tts-small-model-evaluation-banner.jpg"
lastPublishedAt: "2026-12-20T15:22:21Z"
---

> **一句话结论**：small_tts值得做端侧语音研究：本次CPU运行已产生音频，分块行为也可检查；但13ms是特定计算口径，中文输入边界需要实测，当前代码和权重不能当成自由商用资源。

small_tts把文字转成语音，并尝试在文字还未全部到达时输出音频。对应论文是《Small Enough for One Core: Multilingual Streaming TTS with 4.6M Parameters》，2026年12月15日提交。

论文：https://arxiv.org/abs/2612.24460

作者仓库：https://github.com/andrijaster/small_tts

我们检查的提交为`b9b1b9fcf1394e2ca4d188f902872e2170e25d44`。以下重点是一次固定音色模型的本地复跑和部署判断，既没有重训，也没有复现论文的音质与克隆排名。

## 先把13ms放回测量口径

论文报告的固定音色首段音频计算时间为13–80ms，使用Xeon Platinum 8480C的一个处理器核；它不是等待文本、加载模型和播放设备全部算进去的体验延迟。其5.0M变体在论文克隆比较中的WER优于XTTS-v2和OmniVoice，并不意味着声音更像参考者，论文同时报告了较低的说话人相似度。

对产品来说，我会把计时点拆开：文字可用、TTS接收足够输入、首块生成、播放器开始出声。某一段很快，不能替其余环节作答。我们的本地复跑只检查功能，不把CLI打印的单次耗时当成稳定基准，也没有尝试复现13ms。

![小M只给CPU计算段计时，把等待文字和播放路径留在计时框外](../../assets/images/small-tts-one-core-streaming-license-review-fig-01.png)

## 下载权重后，我们查到了什么？

本次使用官方v1.0的`small_tts_voices.pt`，文件为18,528,199字节。以`weights_only=True`读取，再按模型定义加载，统计得到4,611,331个参数，配置采样率为24kHz。

配置里有704个音色—语言条件条目，去重后是88个音色与8种语言的组合，不是704个不同的人声。语言代码为`ar、de、en、es、fr、ru、sr、zh`，分别对应阿拉伯语、德语、英语、西班牙语、法语、俄语、塞尔维亚语和中文。

这些是我们对下载文件的检查。模型文件大小不等于安装目录大小，也不等于运行时内存；文本前端、词典和框架都在这份权重之外。

## 实测：能生成中文，不等于这条输入会提前出声

在Python 3.12.14、PyTorch 2.16.0的CPU环境中，我们设置PyTorch计算线程与互操作线程均为1，选择已有的`ljspeech_f1`固定音色。没有设置操作系统核心亲和性，因此这里只称“CPU、单线程设置”，不称已复现论文的单核基准。

先用CLI生成英文和中文WAV，再直接调用`TextStream`，每次喂入一个字符，记录`close()`前后实际返回的音频块：

| 本次输入 | close前返回块数 | close时返回块数 |
|---|---:|---:|
| 英文：A small model can turn these words into speech. | 2 | 1 |
| 中文：我们正在检查本地语音合成。 | 0 | 1 |
| 塞尔维亚语：Ovo je mala proba za glas na mom racunaru. | 2 | 1 |

三个样本均返回非空、有限数值的波形。这里没有用转写模型评分，也没有做听感、自然度或音色相似度评测。

中文结果值得单独保留：这条无空格句子直到关闭输入才输出。我们没有给它插入人工空格，也没有改模型。读取当前适配器可见，开放句子的推进仍检查空格边界；这与“模型能读中文”是不同层面的能力。

这不能推出所有中文流式方案都不可用。它说明接LLM之前，要把自己的真实Token片段、标点和收尾信号送进同一个适配器测试。先看到真实的提前输出，再谈体验优化。

![小M检查本次英文输入的提前音频块与中文输入等待收尾的差别](../../assets/images/small-tts-one-core-streaming-license-review-fig-02.png)

## 第一次运行卡在哪里？

安装`dizione`包后，英文首次仍因缺少phonemizer数据失败。补齐其上游文档指定的数据，并设置`DIZIONE_DATA`后，相同英文输入成功输出。中文路径还安装了`pypinyin`、`zhconv`与`num2words`。

下面整理的是本次复跑所需的主要步骤；这是研究用固定音色路径，不包含训练、参考音色克隆或八种语言的完整依赖：

```bash
git clone https://github.com/andrijaster/small_tts
cd small_tts
git checkout b9b1b9fcf1394e2ca4d188f902872e2170e25d44
python -m venv .venv
source .venv/bin/activate
pip install -e '.[own]' pypinyin zhconv num2words huggingface-hub
hf download n4ze3m/tiny-voca --include 'phonemizer/*' --local-dir frontend-data
export DIZIONE_DATA="$PWD/frontend-data/phonemizer"
curl -fLO https://github.com/andrijaster/small_tts/releases/download/v1.0/small_tts_voices.pt
voca speak --run small_tts_voices.pt --voice ljspeech_f1 --lang en \
  --text 'A small model can turn these words into speech.' \
  --device cpu --threads 1 --stream --out sample.wav
```

前端数据说明：https://github.com/n4ze3m/dizione

我们的下载权重SHA-256为`bb7a3dc13337224da896924ea711a6f5be79adb51d0e9eb15a2832ef0553e6a4`。复跑时应记录自己的文件校验值、源码提交和依赖版本，避免把安装环境变化误认为模型能力变化。

## 配方公开，怎样理解“可复现”？

我们读取的`paper.json`预设为60,000步，`chunk_words=3`、`cep_causal=200`，训练参数还包括`batch-frames=9000`、`max-batch=32`。`smoke`预设只有30步，用于检查安装和数据流程，不能当成已训练好的语音模型。

另一个需要分别记录的字段是下载权重中的`step=346000`。预设步数与已有权重的训练记录不是同一个数字，不能只凭运行了某个预设就声称重现了同一训练历程。

我的理解是，可复现需要把数据版本、预处理、训练设置、权重和评测条件连起来。公开脚本是起点，成功下载文件则是更早的一步。本次没有运行任何训练或微调，也没有复跑论文的WER比较。

## “全开源”不能代替许可核对

当前新增代码采用PolyForm Noncommercial 1.0.0；继承自tiny-voca的部分保留Apache 2.0许可。权重另有`MODEL_LICENSE.md`，允许研究和其他非商业用途，商业使用需Factory Group事先书面同意，衍生权重也受同样条款约束。

因此，更准确的描述是“公开代码、配方与权重，附非商业限制”。不能只看到仓库里有Apache许可文件，就把整个项目和权重理解成自由商用。

代码许可：https://github.com/andrijaster/small_tts/blob/main/LICENSE

权重许可：https://github.com/andrijaster/small_tts/blob/main/MODEL_LICENSE.md

克隆路径还会调用独立的WavLM声纹模型。合成网络的参数数目不能代表新音色处理链路的全部依赖。本次只用了已发布的固定音色，没有测试克隆；许可也明确要求获得被模仿者同意。

![小M把公开文件放上研究台，并在产品使用前核对商业授权](../../assets/images/small-tts-one-core-streaming-license-review-fig-03.png)

## 常见问题

### 13ms能直接用来承诺产品延迟吗？

不能。先确定文本到达、分块、模型加载、计算和播放各自的计时边界，再在目标设备上测量。本次没有做延迟基准。

### 可以直接做商业语音服务吗？

当前代码和权重包含非商业限制，商业用途需要核对授权；不能用底层部分代码的Apache许可替代整套授权。

### 下一步最值得测试什么？

先检查目标语言的真实流式输入能否在结束前返回音频，再验证读音、停顿、取消和播放。音频非空只证明执行路径走通，不能替代质量评估。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: small_tts is worth investigating for CPU speech generation. Our fixed-voice run emitted audio, but timing boundaries, Chinese input handling and noncommercial licenses matter before product integration.

Paper: https://arxiv.org/abs/2612.24460
Repository: https://github.com/andrijaster/small_tts
Inspected commit: `b9b1b9fcf1394e2ca4d188f902872e2170e25d44`.

This is a local functional review, not a replication of training or quality rankings.

## Interpret the timing claim carefully

The paper's 13–80ms is first-audio computation on one Xeon Platinum 8480C core, not the entire input-to-playback path. Its 5.0M cloning variant has lower WER than XTTS-v2 and OmniVoice but lower speaker similarity.

For a product, distinguish text availability, enough input for synthesis, first generated chunk and audible playback. We did not reproduce 13ms or treat a CLI's single elapsed-time printout as a benchmark.

![Little M times only CPU computation, outside text waiting and playback](../../assets/images/small-tts-one-core-streaming-license-review-fig-01.png)

## What the downloaded model contains

We loaded the official v1.0 `small_tts_voices.pt` with `weights_only=True` and matched it to the model definition. It is 18,528,199 bytes and contains 4,611,331 model parameters, with a 24kHz sample rate.

There are 704 voice-language condition entries: 88 distinct voices across eight languages, rather than 704 independent voices. The language codes are `ar, de, en, es, fr, ru, sr, zh`. Weight-file size is separate from installed dependencies and process memory.

## Actual character-by-character emission

Our isolated CPU environment used Python 3.12.14, PyTorch 2.16.0, one intra-op thread and one inter-op thread. We did not set CPU-core affinity. We used the existing `ljspeech_f1` voice rather than a new cloned speaker.

English and Chinese CLI runs produced WAV files. Feeding one character at a time to `TextStream` then gave these results:

| Input language and sample | Chunks before close | Chunks on close |
|---|---:|---:|
| English: A small model can turn these words into speech. | 2 | 1 |
| Unspaced Chinese: 我们正在检查本地语音合成。 | 0 | 1 |
| Serbian: Ovo je mala proba za glas na mom racunaru. | 2 | 1 |

All returned nonempty finite waveforms. This was not ASR scoring, listening evaluation or a naturalness/speaker-similarity test.

The Chinese result is specific and useful: this unspaced sentence emitted only on close. We did not insert artificial spaces or modify the model. Inspection of the current adapter shows a space-boundary check for advancing an open sentence.

That does not rule out all Chinese streaming implementations. Test actual LLM fragments, punctuation and end-of-input signals through the adapter you will use. Language support and early emission are separate acceptance questions.

![Little M checks early English chunks and the tested Chinese sentence waiting for close](../../assets/images/small-tts-one-core-streaming-license-review-fig-02.png)

## Frontend assets are part of installation

The first English attempt failed after installing `dizione` because its phonemizer data was missing. Downloading the assets specified by its upstream documentation and setting `DIZIONE_DATA` resolved that failure. We also installed `pypinyin`, `zhconv` and `num2words` for the Chinese path.

Frontend instructions: https://github.com/n4ze3m/dizione

Our weight SHA-256 is `bb7a3dc13337224da896924ea711a6f5be79adb51d0e9eb15a2832ef0553e6a4`. Record the source revision, weight checksum and dependency versions when reproducing a result.

## A recipe is one part of reproducibility

The inspected paper preset has 60,000 steps, `chunk_words=3`, `cep_causal=200`, `batch-frames=9000` and `max-batch=32`. The 30-step smoke preset checks installation and data flow; it is not a trained speaking model.

The downloaded checkpoint records `step=346000`. Preset length and an existing checkpoint's history are distinct evidence. Do not infer an identical training history just from choosing a preset. We ran neither training nor fine-tuning.

A useful reproduction connects data versions, preprocessing, settings, checkpoints and evaluation conditions. Public scripts make that possible to investigate; downloading a model alone does not complete it.

## Public files have noncommercial terms

New code uses PolyForm Noncommercial 1.0.0, while inherited tiny-voca portions retain Apache 2.0. The separately licensed weights permit research/noncommercial use; commercial use needs Factory Group's prior written agreement, and derived weights retain those terms.

Code: https://github.com/andrijaster/small_tts/blob/main/LICENSE
Weights: https://github.com/andrijaster/small_tts/blob/main/MODEL_LICENSE.md

Cloning also calls an independent WavLM speaker model. Synthesizer parameter counts do not describe the complete new-speaker pipeline. We did not test cloning; the model terms require the person's consent.

![Little M uses public files at a research bench and checks authorization before product use](../../assets/images/small-tts-one-core-streaming-license-review-fig-03.png)

## FAQ

### Can 13ms be a product latency promise?

No. Define input, buffering, loading, synthesis and playback boundaries, then measure the target system. We did not benchmark latency.

### Can I immediately offer a commercial service?

Check the code and weight terms and obtain the required authorization. An inherited component's Apache license does not replace the project's additional restrictions.

### What should I test next?

Check early emission for real target-language fragments, then pronunciation, pauses, cancellation and playback. A nonempty waveform establishes execution, not output quality.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
