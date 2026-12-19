---
title: "LycheeAudio：整段提示生成多角色对话，权重待发布"
titleEn: "LycheeAudio Preview: Multi-Speaker Dialogue in One Prompt"
description: "LycheeAudio Preview 用一段自然语言描述场景、角色与表演，共同生成连续立体声对话。本文核对三份权重依赖、CPU/CUDA 边界、官网与仓库版本差异，并跑通10项随机小模型离线测试，区分推理链路验证与正式语音质量。"
descriptionEn: "LycheeAudio Preview generates dialogue from one scene prompt. We inspect pending weights, stereo output, device limits and ten offline random-model tests."
wechatTitle: "LycheeAudio：一段提示编排多人对话"
wechatDigest: "推理代码已公开，权重仍待发布；用10项离线测试核对整段对话生成的实现路径。"
pubDate: "2026-12-19"
updatedDate: "2026-12-19"
category: "Tech-News"
tags: ["LycheeAudio", "TTS", "语音合成", "多角色对话", "本地推理", "Gemma"]
heroImage: "../../assets/images/higgs-tts3-emotional-voice-game-assistant-guide-banner.jpg"
lastPublishedAt: "2026-12-19T00:48:20Z"
---

> **一句话结论**：LycheeAudio Preview 把场景、角色和说话方式放进同一段提示，在共享时间轴上生成对话；代码链路已可检查，正式权重与完整效果仍要分开核验。

LycheeAudio 想解决的是“让几个人自然地说完一场戏”：不仅合成台词，还要一起考虑语气、语速、停顿与接话。仓库为 LycheeAILab/LycheeAudio，本次固定提交 `322cf65c182c359b64b5fc08532be969112191fa`，Python 包版本为 0.1.0，对外称 Preview。

先说发布状态：README 在 2026 年 12 月 18 日公布模型结构与推理代码，同时仍将 Hugging Face 权重列为下一步计划。仓库没有随附正式权重；Lite 和 Pro 也列为后续版本。因此，当前能拿到的代码和样例，不等于已经拿到一套可直接部署的完整模型。

## 一段提示，怎样组织整场对话？

传统工作流常把每句台词分别生成，再安排停顿、切换说话人并拼接。LycheeAudio 的描述是把整场内容作为一个输入：场景背景、角色声音、台词和表演说明一起进入文本条件，同一条音频潜变量时间轴容纳全部轮次。

例如，可以自行编写这样的待测试输入：

```text
场景：安静的咖啡店，顾客刚推门进来。
角色甲：成年女性，语气轻松，语速稍快。
角色乙：成年男性，声音平稳，说话简短。
甲带着期待问：“今天还有热面包吗？”
停顿片刻，乙温和地回答：“还有一盘，刚刚出炉。”
甲松一口气，轻快地说：“那我来两份，谢谢。”
```

这是我们用于解释输入组织方式的例子，没有用正式模型生成对应音频。它的重点是把“说什么”和“怎么说”放在一起，而不是把自然语言描述误当成精确到毫秒的时间码。

![小M把角色、台词和表演说明放上同一条对话时间轴](../../assets/images/lycheeaudio-multi-speaker-dialogue-preview-local-check-fig-01.png)

作者公开了五个普通话双说话人样例及原始提示，可用于观察其目标用法。精选样例展示了方向，但不能单独证明角色稳定性、逐字准确率或在新场景下的泛化表现。

## 文本如何变成连续立体声？

实现分成三个主要环节。Gemma 编码完整提示，连接器把文本特征映射到音频模型使用的条件空间；音频 Transformer 在多个采样步中共同更新整段场景的潜变量；最后由音频 VAE 解码器与声码器还原波形。

参考实现默认 32 次 Euler 更新、CFG 2.0、随机种子 44。CFG 需要有条件和空提示两条预测路径；当 CFG 设为 1 时，可以跳过空提示分支。我们在小模型测试中确认，两步默认采样触发四次 Transformer 调用，一步 CFG=1 则触发一次。

这说明了计算流程的区别，不能据此推导真实模型快多少。正式耗时还取决于权重、层数、音频长度、设备和实现开销。

另一个容易混淆的点是输出声道。这里的两个声道承载的是全部角色的立体声混音，不是“左声道角色甲、右声道角色乙”，也没有据此得到可单独编辑的角色分轨。

输出采样率来自声码器配置。我们对作者公开的 backstage MP3 做了容器探测：时长为 18.32 秒、48 kHz、双声道；这只确认这一份文件的格式，没有听感评分，也不意味着任意兼容权重都固定输出相同采样率。

## 为什么不能下载仓库就立刻生成对白？

本地调用需要三份相互兼容的 safetensors 文件：

| 文件角色 | 包含的组件 |
|---|---|
| 音频 checkpoint | 音频 Transformer 与连接器 |
| 文本编码器 | 打包的 Gemma、分词信息与音频投影 |
| 音频 VAE | 解码器与声码器 |

文件名可以由调用者指定，组件、键名、形状和元数据却需要匹配。命令行的 `--check` 能在 CPU 上检查相关权重结构；它不是模型下载命令，也不能替代缺失的正式文件。

![小M检查三份权重组件，代码与正式权重分别放置](../../assets/images/lycheeaudio-multi-speaker-dialogue-preview-local-check-fig-02.png)

当前 runner 默认设备为 `cuda:0`，代码只接受 CUDA 与 CPU，显式拒绝其他设备类型。因此，Mac 能执行这次 CPU 小模型测试，并不代表已支持 MPS、MLX 或完整模型的 Apple Silicon 加速。

对于准备评估的开发者，现阶段可以先查看 CLI、组件加载规则与离线测试。等三份正式兼容权重及其配置公开后，再评估显存、延迟和实际语音；当前资料不足以可靠给出这些硬件与性能数字。

## 官网的 Lychee Audio 2.0 与仓库 Preview 是同一份能力吗？

核对时，产品页使用 Lychee Audio 2.0 名称，介绍音色克隆、文本音色设计、导演式指令与两分钟级创作。仓库则使用 Preview 名称，其现有 CLI 接收文本提示、时长与采样参数，没有参考音频输入参数。

这意味着不能把网页上的功能说明直接映射到当前本地接口。我们只抓取了产品页面，没有登录、调用生成 API、上传参考音频或运行线上创作；也没有验证“两分钟级”能力。

许可信息也要按组件读取。核对时根目录未见统一 LICENSE，项目元数据未填写总许可字段；`_core` 内附 Apache-2.0，并说明其源自 LTX Core 1.6.2 的音频适配，还保留了 BigVGAN 重采样代码的 MIT 说明。该 NOTICE 明确把模型权重条款与适配源代码分开。

因此，本篇只报告可核对的文件范围，不把内嵌组件的 Apache-2.0 扩展表述为未来权重的许可。等权重正式发布后，还需要阅读相应模型卡与条款。

## 我们真正跑通了什么？

Mycelium Protocol 在独立 Python 3.12 环境安装当前包，使用 PyTorch 2.16.0、Transformers 5.14.1、Tokenizers 0.22.2，并开启 Hugging Face 离线开关。上游 `tests/test_inference.py` 的 10 项测试全部通过。

测试在本机创建随机小权重，包括微型文本编码器、音频模型、解码器和声码器，实际走过加载、采样、解码和 WAV 写入。覆盖点还包括缺失连接器报错、递减采样序列、非法参数、固定种子复现、旧文件保护与文本长度限制。

其中一套夹具使用 400 Hz 的极小声码器，生成 0.12 秒、每声道 48 个采样点；另一套嵌套声码器夹具走通 48 kHz 路径，得到每声道 5760 个点。这里的测试信号来自随机权重，不能当作有意义的语音，更不能用于评价情感或多人对话自然度。

![小M把随机小模型的链路检查与正式语音效果测试分开](../../assets/images/lycheeaudio-multi-speaker-dialogue-preview-local-check-fig-03.png)

我的判断是：这个项目目前最有价值的地方，是把“整场对话共同生成”的实现路径和输入范式公开出来。后续真正需要验证的是，完整权重能否在同一场景里同时保持角色身份、台词准确和接话自然，而不仅是某一句声音是否悦耳。

## 常见问题

### 现在已经能下载正式权重了吗？

在本次固定提交的 README 中，Preview 的 Hugging Face 权重仍列为待发布，仓库不包含三份必需文件。文章没有把代码公开等同于正式权重已开放。

### 立体声能直接得到每个角色的独立轨道吗？

不能这样推断。参考实现输出的是全部角色的双声道混音，声道不是说话人标签，当前接口没有据此提供每个角色的独立音轨。

### 10 项测试通过能证明 Mac 上语音效果好吗？

不能。测试使用 CPU 与随机小权重验证推理链路，没有使用训练好的 Preview 权重，没有 MPS/MLX 加速测试，也没有语音质量或实时率成绩。

## 来源与延伸阅读

仓库与发布说明：https://github.com/LycheeAILab/LycheeAudio

固定版本架构：https://github.com/LycheeAILab/LycheeAudio/blob/322cf65c182c359b64b5fc08532be969112191fa/ARCHITECTURE.md

推理实现与设备限制：https://github.com/LycheeAILab/LycheeAudio/blob/322cf65c182c359b64b5fc08532be969112191fa/lychee_audio/model.py

离线测试：https://github.com/LycheeAILab/LycheeAudio/blob/322cf65c182c359b64b5fc08532be969112191fa/tests/test_inference.py

组件来源与许可说明：https://github.com/LycheeAILab/LycheeAudio/blob/322cf65c182c359b64b5fc08532be969112191fa/lychee_audio/_core/NOTICE.md

产品页：https://lab.lycheeai.com.cn/lychee-audio

若关注不同音频生成流程，也可参阅 ACE Music 的歌曲生成路径：https://blog.mushroom.cv/blog/ace-music-v1-flash-local-song-pipeline-guide/

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: LycheeAudio Preview conditions a shared dialogue timeline on one scene prompt. Its inference path is inspectable, while trained weights and full speech quality remain separate verification steps.

LycheeAudio aims to synthesize a conversation with coordinated voices, delivery, pacing and pauses. The repository is LycheeAILab/LycheeAudio. This review fixes commit `322cf65c182c359b64b5fc08532be969112191fa`, whose Python package is version 0.1.0 and whose public model label is Preview.

The README announced architecture and inference code on December 18, 2026, while listing Hugging Face weights as forthcoming. The repository does not bundle trained weights; Lite and Pro are also upcoming. Available code and examples therefore do not constitute a complete deployable model package.

## How does one prompt describe a whole conversation?

A common workflow generates each line separately before assembling speaker changes and pauses. LycheeAudio instead describes a scene, character voices, dialogue and performance instructions in one input. All turns occupy one audio-latent timeline.

An original, untested prompt might read:

```text
Scene: a quiet cafe as a customer enters.
Speaker A: adult woman, relaxed, speaking slightly quickly.
Speaker B: adult man, steady voice and concise delivery.
A asks hopefully: “Do you still have warm bread?”
After a brief pause, B answers warmly: “One tray, just out of the oven.”
A responds with relief: “Then two portions, please. Thank you.”
```

We wrote this to illustrate input organization, not as a generated result. Natural-language timing instructions should not be confused with exact millisecond timecodes.

![Little M places characters, lines and delivery instructions on one dialogue timeline](../../assets/images/lycheeaudio-multi-speaker-dialogue-preview-local-check-fig-01.png)

The author supplies five Mandarin two-speaker demos with their prompts. Curated examples illustrate intended use but cannot alone establish speaker consistency, word accuracy or generalization to new scenes.

## How does text become continuous stereo audio?

Gemma encodes the full prompt, and a connector maps those features into audio conditioning. An audio Transformer updates the whole scene's latents across sampling steps. An audio VAE decoder and vocoder then reconstruct the waveform.

Defaults are 32 Euler updates, CFG 2.0 and seed 44. CFG uses conditioned and empty-prompt predictions; setting it to one skips the empty-prompt branch. Our tiny-model test confirms four Transformer calls for two default-guidance steps, versus one call for one step at CFG=1. This verifies control flow, not real-model speed.

The two channels contain a stereo mix of all speakers. They are neither one channel per character nor independently editable speaker stems.

Output rate comes from the vocoder configuration. A container probe of the author's backstage MP3 reported 18.32 seconds, 48 kHz and two channels. This checks that file's format without a perceptual rating, and does not establish one fixed rate for all compatible checkpoints.

## Why is cloning the repository insufficient?

Local synthesis requires three compatible safetensors files:

| Component file | Contents |
|---|---|
| Audio checkpoint | Audio Transformer and connector |
| Text encoder | Packed Gemma, tokenizer information and audio projection |
| Audio VAE | Decoder and vocoder |

Names can vary, but keys, shapes and metadata must match. The CLI's CPU `--check` operation validates weight structure; it does not download or replace missing trained files.

![Little M checks three required weight components separately from the source code](../../assets/images/lycheeaudio-multi-speaker-dialogue-preview-local-check-fig-02.png)

The runner defaults to `cuda:0` and accepts only CUDA or CPU devices. It explicitly rejects other device types. Passing CPU tests on a Mac therefore does not demonstrate MPS, MLX or accelerated full-model Apple Silicon support.

Developers can currently examine the CLI, component loading and offline tests. Once compatible trained files and configurations become available, hardware requirements, latency and actual speech can be evaluated. We cannot reliably provide those figures from the current materials.

## Is the website's Lychee Audio 2.0 equivalent to Preview?

The product page uses Lychee Audio 2.0 branding and describes voice cloning, text-designed voices, directing instructions and two-minute-level creation. The Preview CLI accepts text, duration and sampling parameters, with no reference-audio argument.

Website descriptions should therefore not be mapped directly onto this local interface. We fetched the page without signing in, invoking generation APIs or uploading reference audio. We did not verify two-minute synthesis.

Licensing also needs component-level reading. At the pinned revision, no root-level umbrella LICENSE or project-wide license metadata was present. `_core` contains Apache-2.0 terms for an audio adaptation of LTX Core 1.6.2, plus MIT notices for BigVGAN-derived resampling. Its NOTICE explicitly treats model-weight terms separately.

We report those file scopes rather than assigning the embedded component's license to future weights. Their release will require checking the corresponding model card and terms.

## What did our local tests establish?

Mycelium Protocol installed the package in an isolated Python 3.12 environment with PyTorch 2.16.0, Transformers 5.14.1 and Tokenizers 0.22.2. With Hugging Face offline switches enabled, all ten upstream `tests/test_inference.py` cases passed.

They create tiny random local components and exercise loading, sampling, decoding and WAV writing. Checks cover missing connector data, descending schedules, invalid options, fixed-seed reproducibility, existing-file protection and text limits.

One fixture uses a 400 Hz toy vocoder and returns 48 samples per channel for 0.12 seconds. Another nested-vocoder fixture exercises the 48 kHz path and returns 5,760 samples per channel. Random-weight signals are not meaningful speech and cannot assess expressiveness or conversational naturalness.

![Little M separates random-model pipeline checks from trained speech evaluation](../../assets/images/lycheeaudio-multi-speaker-dialogue-preview-local-check-fig-03.png)

The useful contribution today is an inspectable implementation of joint dialogue generation. The next important evaluation is whether trained weights maintain character identity, accurate lines and natural turn-taking across a whole scene, beyond making an isolated line pleasant to hear.

## FAQ

### Are trained weights already downloadable?

The pinned README still lists Preview's Hugging Face release as forthcoming and the repository lacks the three required files. This article does not equate published code with released trained weights.

### Does stereo output provide independent speaker tracks?

No. The reference output is a two-channel mix of every speaker. Channels are not speaker labels, and the current interface does not provide individual tracks on that basis.

### Do ten passing tests prove good speech on a Mac?

No. They validate a CPU pipeline with tiny random weights, without trained Preview weights, MPS/MLX qualification, speech-quality scores or real-time-factor measurements.

## Sources

Repository and release notes: https://github.com/LycheeAILab/LycheeAudio

Pinned architecture: https://github.com/LycheeAILab/LycheeAudio/blob/322cf65c182c359b64b5fc08532be969112191fa/ARCHITECTURE.md

Inference and device restrictions: https://github.com/LycheeAILab/LycheeAudio/blob/322cf65c182c359b64b5fc08532be969112191fa/lychee_audio/model.py

Offline tests: https://github.com/LycheeAILab/LycheeAudio/blob/322cf65c182c359b64b5fc08532be969112191fa/tests/test_inference.py

Component provenance and notices: https://github.com/LycheeAILab/LycheeAudio/blob/322cf65c182c359b64b5fc08532be969112191fa/lychee_audio/_core/NOTICE.md

Product page: https://lab.lycheeai.com.cn/lychee-audio

Related song-generation pipeline: https://blog.mushroom.cv/blog/ace-music-v1-flash-local-song-pipeline-guide/

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
