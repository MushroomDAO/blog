---
title: "沙发怎么打出双踩？Jav 的九区电子鼓 Sofa Drums"
titleEn: "Sofa Drums: How Jav Mapped a Couch to Nine Drum Zones"
description: "对照 Jav 的 X 原帖和演示视频预览图，拆解 Sofa Drums 如何结合计算机视觉、音频瞬态检测和金属乐鼓采样，读懂九路鼓件、MIDI 力度，以及军鼓漏拍和实时延迟还缺哪些证据。"
descriptionEn: "Jav’s original post and video still explain nine drum zones, audio transients and metal samples. What can the display tell us about timing and missed hits?"
wechatTitle: "沙发怎么打出双踩？Jav 的九区电子鼓"
wechatDigest: "沙发怎么打出九路鼓声？从作者原帖和演示界面，看视觉、音频瞬态检测和鼓采样如何配合。"
pubDate: "2027-01-01"
updatedDate: "2027-01-01"
category: "Tech-News"
tags: ["Sofa Drums", "计算机视觉", "音频瞬态检测", "电子鼓", "MIDI"]
heroImage: "../../assets/images/jav-sofa-drums-vision-audio-transient-detection-banner.jpg"
lastPublishedAt: "2027-01-01T02:06:27Z"
---

打开 [Jav 在 X 发布的原始视频](https://x.com/javpixel_art/status/2138019181140320747)，先看右边最上面的两行。一个写着 LEFT KICK，一个写着 RIGHT KICK。左边是客厅里的灰沙发，面前摆了几个浅色靠垫，右边却给金属乐里常听到的双踩单独留了两路。

> **一句话结论**　Jav 说，他把计算机视觉和音频瞬态检测结合起来，将鼓棒和踏板的击打映射到九个区域，再根据估计的速度和强度触发金属乐鼓采样。

这段原帖发于 2026 年 12 月 29 日，视频时长约 62 秒。本文核对了作者署名原文、视频元数据和[原始预览图](https://pbs.twimg.com/amplify_video_thumb/2138019071811620864/img/olGvrhvOEmW4wgrc.jpg)，没有完整回放或逐帧测量音画，也没有运行模型。下面先读图，再看作者披露的技术细节能解释到哪一步。

## 沙发上有几个靠垫，和鼓有几路是两回事

预览图左上是演奏画面，左下是同一机位的深色画面，标着 HIT MAP。右侧列了九个乐器名称，每行旁边都有击打历史和 MIDI 力度栏。

![按演示界面整理的九路鼓件，包括两个底鼓通道、军鼓、两路通鼓和四路镲](../../assets/images/jav-sofa-drums-vision-audio-transient-detection-fig-01.jpg)

按演奏用途来读，九路就很好记了。脚下有左、右底鼓。鼓棒可以打军鼓、架子通鼓和落地通鼓。镲片还占了四路，分别是踩镲、叮叮镲和两路碎音镲。

这里有个容易看错的细节。界面把左右脚分开列出，所以即使两下都是底鼓声，也可以分别显示击打记录。至于左边哪个靠垫对应军鼓、靠背上的圆盘对应哪片镲，预览图没有标清边界。按照片给每件家具贴上鼓名，反而会把猜测画成事实。

## 为什么看见鼓棒落下，还要听声音？

拿一支笔在桌面上方做两次相同的下挥动作。第一次在碰到桌面之前收住，第二次轻轻敲到桌面。从侧面看，两段动作可能非常像。听录音时，第二次多了一个短促的起音。

声音刚发生时，信号在短时间内出现的明显变化，就是这里说的“瞬态”。它能给出一个值得检查的时间点。反过来，单听一下闷响，很难说清它来自哪个靠垫。画面里的位置和动作轨迹可以补充空间线索。

![作者披露的三项信息，视听结合、九区映射和根据估计力度触发采样](../../assets/images/jav-sofa-drums-vision-audio-transient-detection-fig-02.jpg)

这个桌面例子解释了两种线索为何互补。Jav 的原帖只确认两者结合使用，没公布哪一种信号先触发、两者相隔多久还算同一次击打，也没说左右脚和鼓棒是否共用同一套判断规则。

[中文转述视频](https://www.douyin.com/video/7725153669603282218)把原理概括成视觉判断位置、声音捕捉瞬间。这个说法便于理解，但如果据此画出一条“麦克风先触发、摄像头再分类”的程序流程，就比作者披露的内容多走了一步。

## 沙发的闷响，怎么变成金属乐鼓声？

关键在作者提到的 sample，也就是采样。敲靠垫产生的声音能为检测提供线索，听众听到的鼓音则来自系统触发的鼓声素材。靠垫本身不用发出军鼓响弦的声音。

右侧的 MIDI VELOCITY 也值得看。电子乐器常用这个值表达一次演奏动作的轻重。这里的力度由系统估计，不能当作以牛顿为单位的力传感器读数。作者没有给出换算公式，也没有说明轻敲和重敲究竟会切换不同录音，还是改变同一段录音的播放参数。

## 军鼓好像少了一拍，怎么判断？

有观众觉得军鼓偶尔漏拍。要核实这个听感，最好把同一时刻的演奏动作、击打记录和输出声音并排看。三者分别回答“想打什么”“系统记了什么”和“最后听见什么”。

![复核漏拍时依次对照预期动作、击打历史与输出音轨，图中没有实测误差数据](../../assets/images/jav-sofa-drums-vision-audio-transient-detection-fig-03.jpg)

假如预期是军鼓，军鼓那一行没有记录，先看相邻鼓件有没有多一条。别的行多了一条，值得核对分区；所有行都空着，才值得查这次动作是否被记下来。如果军鼓行已经亮了，声音却听不清，还需要单独检查输出音轨。这里列的是复核办法，没有据此认定演示出了哪一种故障。

预览图里还有一处线索。计数器停在 000 / 524，时间轴的 NOW 右边已经画着波形。它提醒我们，成片可以展示事后整理过的时间线。仅凭这张图，既不能证明演奏者当场听到了低延迟返听，也不能断定整套系统只能离线工作。

## 常见问题

### Jav 开源了代码吗？

在[原帖讨论的公开镜像](https://www.teapaw.org/javpixel_art/status/2138019181140320747)里，Jav 回复说，等项目打磨得更好后可能会开源。截至本文整理时，未找到能从作者账号或作品页确认归属的代码仓库。

### 这是用哪款 AI 模型做的？

作者明确提到了计算机视觉和音频瞬态检测，没有披露具体模型、视觉库或训练方式。仅凭这些术语无法判断是否使用了神经网络。

### 524 是测出来的准确击打次数吗？

预览图只显示一个计数器。要计算识别准确率，还需要独立标注的实际击打、误触发和漏检记录。分母本身说明不了识别质量。

---

> © 2027 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

Look at the first two rows on the right of [Jav’s original X video](https://x.com/javpixel_art/status/2138019181140320747). LEFT KICK and RIGHT KICK get separate entries. On the left, the player sits in front of a gray couch and a few pale cushions. The display makes room for double-kick drumming in a living room.

> **TL;DR** Jav combines computer vision and audio transient detection to assign stick and pedal hits to nine zones. Estimates of velocity and intensity guide the triggering of metal drum samples.

The December 29, 2026 post contains a clip of about 62 seconds. I checked the attributed post, media metadata and [original video still](https://pbs.twimg.com/amplify_video_thumb/2138019071811620864/img/olGvrhvOEmW4wgrc.jpg). I did not review the full recording, measure synchronization or run a model.

## Count the instrument rows

The upper-left panel shows the player. A darker view below it carries the label HIT MAP. The panel on the right lists nine instruments with columns for hit history and MIDI velocity.

![Two kick channels, three drums and four cymbal entries on the display](../../assets/images/jav-sofa-drums-vision-audio-transient-detection-fig-01.jpg)

There are two kick entries, a snare, a rack tom, a floor tom, a hi-hat, a ride and two crashes. Separate kick rows allow a viewer to follow each foot independently. The still does not establish which cushion is the snare or which cymbal corresponds to a particular object on the backrest.

## Why listen when you can see the stick?

Lower a pen toward a desk twice. Stop just above the surface the first time and tap it gently the second time. From the side, the motions can look similar. The second produces a brief onset in the recording.

A transient is a rapid change in a signal. It can mark a moment worth examining. A muffled tap alone may tell you little about which cushion was struck. The position and motion in the image add spatial information.

![The three disclosed elements of sensing, zone mapping and sample triggering](../../assets/images/jav-sofa-drums-vision-audio-transient-detection-fig-02.jpg)

The pen example illustrates why the cues complement each other. Jav has not specified which signal arrives first in the decision process, how far apart two observations can fall or whether feet and sticks share a detector. A [Chinese video summary](https://www.douyin.com/video/7725153669603282218) describes vision for location and sound for timing. That useful shorthand leaves the actual processing order open.

## How does a cushion produce a metal snare sound?

The word *sample* matters. The impact on the cushion can provide evidence of a strike. The system triggers recorded drum audio, so the cushion need never produce the rattle of snare wires.

The MIDI VELOCITY column represents playing dynamics. It does not establish a force measurement in newtons. Jav gives no conversion formula and does not say whether a harder hit selects another recording or changes playback parameters.

## What would establish a missed snare hit?

A viewer reported occasional gaps in the snare part. To investigate, line up three observations at one instant. Which instrument did the player intend to strike? What event appeared in the history? What came through the output?

![A proposed comparison of the motion, event history and output audio](../../assets/images/jav-sofa-drums-vision-audio-transient-detection-fig-03.jpg)

An extra event on another row would warrant checking the zone assignment. An empty history across all rows would raise a detection question. A recorded snare event with an inaudible output would call for a separate audio check. These are ways to investigate the observation, not findings about the clip.

The display starts at 000 / 524 with waveform peaks already visible to the right of NOW. A presentation timeline can contain information assembled after a performance. The still establishes neither low-latency monitoring nor an exclusively offline system.

## FAQ

### Has Jav released the code?

In a [public mirror of the thread](https://www.teapaw.org/javpixel_art/status/2138019181140320747), Jav said a release was possible after further polishing. I could not verify a repository linked to the creator.

### Which AI model powers the kit?

Jav names computer vision and audio transient detection. The post identifies no model, training procedure or vision library. Those terms alone do not establish the use of a neural network.

### Does 524 represent correctly detected hits?

The still shows a counter. Measuring accuracy would require independently labeled strikes and a record of missed and spurious events.

---

> © 2027 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
