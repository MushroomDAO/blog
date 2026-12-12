---
title: "ACE Music Flash：48kHz人声歌曲怎样在本地生成"
titleEn: "ACE Music Flash: Local Songs, Pipeline and Hardware"
description: "ACE Music v1 Flash把歌词与风格描述转成48kHz立体声歌曲，采用循环语言模型、DiT与音频解码器管线。本文核对固定源码和模型许可，实际编译原生CLI、运行17项无权重测试，并检查合成信号的FLAC导出。说明ABC乐谱、流式窗口、M4内存配置估计与整曲生成实测之间的区别。"
descriptionEn: "Trace ACE Music Flash's local song pipeline, hardware estimates and licenses, with native CLI, protocol and FLAC-export checks rather than a song-quality claim."
wechatTitle: "ACE Music Flash：本地歌曲生成怎么跑"
wechatDigest: "拆解三阶段音乐管线，核对硬件条件，并区分无权重检查与整曲生成实测。"
pubDate: "2026-12-12"
updatedDate: "2026-12-12"
category: "Tech-News"
tags: ["本地推理", "Apple Silicon", "音乐生成", "AI Research", "ACE Music"]
heroImage: "../../assets/images/ace-music-v1-flash-local-song-pipeline-guide-banner.jpg"
lastPublishedAt: "2026-12-12T01:26:38Z"
---

> **一句话结论**：ACE Music v1 Flash提供歌词与描述驱动的本地歌曲生成管线，官方输出规格为48kHz立体声；我们核对源码并验证CLI、协议与FLAC导出，没有下载模型权重或完成整曲生成，不能据此承诺本机听感与速度。

这次素材对应官方新仓库 ACE-Music/ACE-Music-V1-Flash，与已有的ACE-Step 1.5是不同模型与实现。输入可以是歌词，再加一句“女声、节奏明快的合成器流行”；官方命令支持把生成结果保存为FLAC。

源码：https://github.com/ACE-Music/ACE-Music-V1-Flash

本文固定提交：54cc0996633b726a1d01c7cec9e05816ef9b758e。模型卡另核对到修订5d871e92f030e22ff9f2f8b1c61c78ffc7de6549，避免把不同时间的说明混在一起。

## 从歌词到声音，三阶段各做什么？

第一阶段是语言模型。它根据描述规划速度、调性、拍号与时长，可以先写ABC乐谱，再生成音乐Token。ABC是可读的乐谱表达，不是最终音频；关闭乐谱规划也不意味着跳过音乐Token阶段。

第二阶段是DiT。它结合音乐Token、描述与歌词，把离散表示转换成音频潜表示。第三阶段由音频解码器把潜表示还原为可播放的48kHz立体声音频。源码文档给出的过程包括预测频谱与逆STFT。

这里“循环”的具体含义值得单独说明：语言模型复用中间8层的权重，前后各有8层，默认中间部分运行2次。于是每个Token经过8+8×2+8=32次层计算，保存的主干层权重仍是24层。改变重复次数会改变计算深度，不能简单理解成免费增加模型规模。

官方还带有DSpark草稿模型用于加速Token生成。因此，“三阶段”描述的是主生成过程，并不等于安装目录里只有三份模型文件。

架构说明：https://github.com/ACE-Music/ACE-Music-V1-Flash/blob/54cc0996633b726a1d01c7cec9e05816ef9b758e/docs/HOW_IT_WORKS.md

![小M把歌词与计划送入音乐Token、潜表示和声音的生成过程](../../assets/images/ace-music-v1-flash-local-song-pipeline-guide-fig-01.png)

## 流式窗口的30.72秒，是什么时间？

官方实现以每秒音乐25个Token组织时间轴。首个窗口需要768帧，对应30.72秒音频；后续窗口回看256帧，再增加512帧。换算如下：

| 数量 | 对应音频时间 | 作用 |
|---|---|---|
| 768帧 | 30.72秒 | 首个音频窗口 |
| 256帧 | 10.24秒 | 后续窗口的重叠上下文 |
| 512帧 | 20.48秒 | 每个后续窗口新增的内容 |

这是音乐时间轴上的长度，不能直接当作用户等待时间。首次听到声音，要经历模型加载、计划与Token生成，再由音频侧渲染窗口；机器与后端不同，等待也不同。

我的理解是，窗口重叠把“怎样继续已经听到的声音”变成了管线的一部分。不过，时间轴单元测试通过，只能说明相关状态与切片规则符合测试，不能证明接缝听起来总是自然，也不能替代人声、节奏与歌曲结构的试听。

![小M把重叠的音频纸带对齐，区分已有上下文与新增片段](../../assets/images/ace-music-v1-flash-local-song-pipeline-guide-fig-02.png)

## 本地运行，先看哪些硬件条件？

安装文档提供MLX、PyTorch/vLLM和C++等路线，并给出约13GB模型目录磁盘占用，推理环境还需额外空间。文中的“8GB”方案涉及GPU内存和分阶段执行，不能直接等同于“8GB系统内存的任意电脑都可流畅运行”。

本次实际运行原生CLI的硬件检测，识别到Apple M4、16GB统一内存；推荐MLX、INT4与分阶段运行。检测结果同时明确写着basis为estimate，并注明这套配置未在该芯片运行过，建议先写完歌曲再渲染音频。

因此，本文把这条结果视为配置估计，而不是整曲推理通过的证据。我们没有用作者在M5 Max或其他显卡上的数字替代本机结果，也没有把“48kHz采样率”写成生成速度或听感质量分数。

安装与模型说明：https://github.com/ACE-Music/ACE-Music-V1-Flash/blob/54cc0996633b726a1d01c7cec9e05816ef9b758e/docs/INSTALL.md

## 安装完成后，可以怎样尝试？

先按官方安装文档选择平台和模型文件。初次安装需要取得依赖与模型；本文没有执行setup、download或run生成命令。下面是已安装完整环境后的使用示例，歌词为本文自拟：

```text
[Verse]
窗外的灯一点点亮
把今天收进旧行囊
[Chorus]
向前走让节奏发光
把明天唱成新的方向
```

将其保存为lyrics.txt，再使用：

```bash
acemusic hardware --json
acemusic examples --language zh
acemusic run "female vocals, upbeat synth-pop" \
  --lyrics-file lyrics.txt --duration 30 --seed 42 -o demo.flac
```

`--abc`可请求先写乐谱；生成后也可以通过`acemusic show SONG`查看该首歌的计划、歌词和乐谱。命令行参数与可编辑的中间产物，让它适合接进脚本，但参数被接受不等于模型一定准确唱出每个字。

我会先用短歌词验证三个方面：歌词是否清楚、段落与编配是否合理、交付文件参数是否正确。前两项要试听，第三项可以读取文件元数据。固定种子有助于记录实验条件，跨后端和精度的结果仍应分别比较。

命令参考：https://github.com/ACE-Music/ACE-Music-V1-Flash/blob/54cc0996633b726a1d01c7cec9e05816ef9b758e/docs/CLI.md

## 这次实际验证了什么？

我们从固定提交编译出acemusic 0.1.0原生程序，实际运行help、examples、中文筛选与hardware命令。离线示例列表有200项，其中14项标为中文；31个类别代码包含instrumental，不应把它说成31种人声语言。

另外，选取上游loop_depth、lm_prompt、encoding与timeline四个测试模块，最终17项通过。它们检查循环深度、计划参数、跨进程UTF-8和音频时间轴。部分用例采用脚本化语言模型、合成张量或假工作进程，不需要真实音乐模型权重。

首次测试因环境缺少loguru与NumPy而未能完成；在任务独立依赖环境中补齐后，重新运行上述模块通过，没有修改全局环境来取得这个结果。

音频侧则直接调用了源码中的write_audio：输入本文合成的双声道正弦测试信号，实际生成一个0.5秒FLAC，读取到48000Hz、2声道、24000帧、PCM_24，样本有限且未超出幅度范围。这个文件用于核对导出链路，不是模型生成的人声或歌曲。

| 已验证 | 尚未验证 |
|---|---|
| 原生CLI编译与离线示例 | 模型权重下载与完整加载 |
| 17项选定无权重上游测试 | 歌词到整首歌曲的真实推理 |
| 合成信号的48kHz立体声FLAC导出 | 唱词、音乐质量、接缝与长曲稳定性 |
| 本机硬件识别与配置估计输出 | 首音延迟、实时倍率与生成峰值内存 |

![小M把命令与合成音频检查放在已验证一侧，把完整歌曲试听留在待验证一侧](../../assets/images/ace-music-v1-flash-local-song-pipeline-guide-fig-03.png)

## 代码许可和模型许可要分别读

仓库源代码采用Apache-2.0；模型权重使用ACE Music v1 Flash Community License Agreement。后者包含收入门槛及以音乐生成为主要目的对外提供服务的单独授权条款，因此不能把代码许可直接套到模型权重上。

这里只核对并标明许可来源，没有将其概括为“无限制商用”。具体用途应对照当时的完整模型协议，而不是仅看GitHub显示的代码许可。

权重与许可：https://huggingface.co/ACE-Music/ACE-Music-V1-Flash/blob/5d871e92f030e22ff9f2f8b1c61c78ffc7de6549/LICENSE

## 常见问题

### 这篇文章已经在M4上生成完整人声歌曲了吗？

没有。本次运行了无权重命令、协议测试和合成信号导出，未进行完整音乐模型推理。硬件命令给出的分阶段配置本身也标为估计。

### 48kHz和FLAC能否证明歌曲质量好？

它们说明采样与文件编码规格。唱词、编曲、失真、结构与接缝表现仍需试听评估；合成信号导出通过不能代替这些评价。

### ABC乐谱和音乐Token是什么关系？

ABC是语言模型可选生成的可读乐谱。音乐Token承接计划与可选乐谱，再进入DiT和音频解码器；ABC本身不是最终声音文件。

## 来源与复核记录

固定源码：https://github.com/ACE-Music/ACE-Music-V1-Flash/tree/54cc0996633b726a1d01c7cec9e05816ef9b758e

模型卡：https://huggingface.co/ACE-Music/ACE-Music-V1-Flash

随文记录保留源码版本、模型许可哈希、CLI输出、硬件估计、上游测试日志与合成音频导出脚本。正文插图为示意，合成测试信号也没有被包装成AI生成歌曲。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: ACE Music v1 Flash offers a local lyrics-to-song pipeline with 48kHz stereo output. We checked source code, compiled its CLI and tested protocols and FLAC export, without downloading weights or generating a complete song. Sound quality and inference speed remain untested here.

This material concerns ACE-Music/ACE-Music-V1-Flash, distinct from ACE-Step 1.5. The documented workflow accepts a description and optional lyrics and can save the resulting audio as FLAC.

Source: https://github.com/ACE-Music/ACE-Music-V1-Flash

We inspected code revision 54cc0996633b726a1d01c7cec9e05816ef9b758e and separately checked model revision 5d871e92f030e22ff9f2f8b1c61c78ffc7de6549.

## What do the three stages do?

The language model writes a plan, optionally an ABC score, then music tokens. The DiT turns those tokens, description and lyrics into audio latents; the decoder produces playable 48 kHz stereo through spectrum prediction and inverse STFT. ABC is an editable intermediate representation, not the audio file.

Looping reuses the middle eight layers of the language model between eight prelude and eight coda layers. Two middle passes give 8+8×2+8=32 layer evaluations while retaining 24 layers of main-model weights. More repeated computation is not a free increase in model scale.

DSpark is an auxiliary draft model for faster token generation. Three core stages therefore do not imply only three model directories.

Architecture: https://github.com/ACE-Music/ACE-Music-V1-Flash/blob/54cc0996633b726a1d01c7cec9e05816ef9b758e/docs/HOW_IT_WORKS.md

![Little M turns lyrics and a plan into music tokens, audio latents and sound](../../assets/images/ace-music-v1-flash-local-song-pipeline-guide-fig-01.png)

## What does the 30.72-second window mean?

At 25 music tokens per second, 768 frames represent 30.72 seconds of audio. Later windows reuse 256 frames, or 10.24 seconds, and add 512 frames, or 20.48 seconds.

These lengths belong to the music timeline, not the wall clock. Time to first sound also depends on loading, planning, token generation and audio rendering. Testing timeline slicing cannot establish that joins always sound natural or that lyrics and structure are convincing.

![Little M aligns overlapping audio strips and separates context from new content](../../assets/images/ace-music-v1-flash-local-song-pipeline-guide-fig-02.png)

## What hardware conditions matter?

The install guide describes MLX, PyTorch/vLLM and C++ routes and approximately 13 GB for model directories, with additional inference-environment storage. An 8 GB GPU staged-execution option does not establish smooth operation on every computer with 8 GB of system memory.

The compiled CLI detected our Apple M4 and 16 GB unified memory. It recommended MLX, INT4 and staged execution, but explicitly labeled its basis as an estimate, untested on this chip, with write-first rendering suggested.

We treat that as configuration advice, not a completed generation test. We did not substitute another machine's published numbers for local measurements, or confuse 48 kHz sampling with throughput or listening quality.

Installation: https://github.com/ACE-Music/ACE-Music-V1-Flash/blob/54cc0996633b726a1d01c7cec9e05816ef9b758e/docs/INSTALL.md

## How can a prepared installation be used?

Follow the official platform and model setup first. Initial installation needs dependencies and model downloads; we did not execute setup, download or a song-generation run here. After completing installation, an example using your own lyrics is:

```bash
acemusic hardware --json
acemusic examples --language zh
acemusic run "female vocals, upbeat synth-pop" \
  --lyrics-file lyrics.txt --duration 30 --seed 42 -o demo.flac
```

`--abc` requests score planning, and `acemusic show SONG` exposes a song's plan, lyrics and score. Accepted parameters do not establish accurate singing of every word.

My first evaluation would use short original lyrics, then separately check intelligibility, musical structure and file metadata. The first two require listening. A seed records an experimental condition; backend and precision differences should still be evaluated separately.

CLI reference: https://github.com/ACE-Music/ACE-Music-V1-Flash/blob/54cc0996633b726a1d01c7cec9e05816ef9b758e/docs/CLI.md

## What actually ran locally?

We compiled acemusic 0.1.0 from the pinned source and ran help, examples, Chinese filtering and hardware detection. The offline list contained 200 examples, 14 marked Chinese. Its 31 category codes include instrumental; they are not 31 vocal languages.

Seventeen tests passed across the upstream loop_depth, lm_prompt, encoding and timeline modules. They cover depth selection, plan parameters, UTF-8 process boundaries and audio timelines. Some use scripted language models, synthetic tensors or fake workers, without music weights.

Initial execution could not complete because loguru and NumPy were missing. The selected modules passed after preparing task-local dependencies and rerunning; no global environment change was needed.

We also called the actual write_audio exporter with our synthetic two-channel sine signal. It produced a 0.5-second FLAC with 48000 Hz, two channels, 24000 frames and PCM_24 encoding; samples were finite and bounded. This is an export check, not generated vocals or music.

| Verified | Not verified |
|---|---|
| Native build and offline examples | Weight download and complete loading |
| Seventeen selected model-free tests | Real lyrics-to-song inference |
| Synthetic-signal stereo FLAC export | Singing, musical quality, joins and long-song stability |
| Hardware detection and estimated configuration | First audio latency, real-time factor and peak inference memory |

![Little M separates CLI and synthetic export checks from full-song listening that remains untested](../../assets/images/ace-music-v1-flash-local-song-pipeline-guide-fig-03.png)

## Code and weights have separate licenses

Source code is Apache-2.0; weights use the ACE Music v1 Flash Community License Agreement. The latter includes revenue-threshold provisions and separate authorization for services primarily offering music generation. The code license should not be substituted for the model terms.

This review identifies the source rather than labeling use unrestricted. Compare an intended use with the full, applicable model agreement.

Model license: https://huggingface.co/ACE-Music/ACE-Music-V1-Flash/blob/5d871e92f030e22ff9f2f8b1c61c78ffc7de6549/LICENSE

## FAQ

### Did this review generate a complete vocal song on the M4?

No. It tested model-free commands, protocols and synthetic-signal export. The hardware configuration returned by the program is itself labeled an estimate.

### Do 48 kHz and FLAC establish good music quality?

They establish sampling and encoding specifications. Lyrics, arrangement, distortion, structure and joins still require listening; a synthetic export does not assess those qualities.

### How do ABC scores relate to music tokens?

ABC is an optional readable score produced by the language model. Music tokens follow the plan and optional score before the DiT and decoder; ABC itself is not playable generated audio.

## Sources and evidence

Pinned code: https://github.com/ACE-Music/ACE-Music-V1-Flash/tree/54cc0996633b726a1d01c7cec9e05816ef9b758e

Model card: https://huggingface.co/ACE-Music/ACE-Music-V1-Flash

Research records preserve source and license revisions, CLI output, hardware estimates, upstream test logs and the synthetic exporter check. Body illustrations are explanatory drawings. The synthetic signal is not presented as an AI-generated song.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
