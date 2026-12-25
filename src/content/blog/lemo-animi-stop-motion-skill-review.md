---
title: "lemo-animi：把生图素材做成定格动画短片"
titleEn: "lemo-animi: Stop-Motion Shorts from Images and Code"
description: "lemo-animi为Codex和Claude Code提供八种材质的定格动画工作流，用生图制作角色、动作表与布景，再由代码逐帧合成。本文核对0.1.5源码、依赖和许可证，记录8项无声图像测试，说明完整制片、在线服务及个人创作者变现条件的边界。"
descriptionEn: "Review lemo-animi's eight-material image-and-code stop-motion workflow, with eight silent visual tests, setup requirements and noncommercial licence boundaries."
wechatTitle: "lemo-animi：生图素材做定格动画"
wechatDigest: "八种材质、逐帧合成与审片返修，先看清依赖、测试范围和变现许可。"
pubDate: "2026-12-25"
updatedDate: "2026-12-25"
category: "Tech-News"
tags: ["lemo-animi", "AI视频", "Agent Skills", "创意编程", "动画制作"]
heroImage: "../../assets/images/lemo-animi-stop-motion-skill-review-banner.jpg"
lastPublishedAt: "2026-12-25T14:37:48Z"
---

> **一句话结论**：lemo-animi把角色和布景的外观交给生图模型，再用代码控制姿态、镜头与停格节奏，形成可审片返修的定格短片流程；它需要生图权限和运行依赖，许可也不等于不限用途的免费商用。

lemo-animi是Lemomo（LemoLab）发布的动画Skill，支持Codex，也提供Claude Code接入方式。本文核对日期为2026-12-25，插件清单版本为0.1.5，固定提交为 `13f11846500b184ff53aaaa2023b723b01ea6f3e`。作者仍将首个版本标为开发中。

仓库：https://github.com/lemomo-ai/lemo-animi

画廊：https://lemomo-ai.github.io/lemo-animi/

同作者还有lemo-opuscar，提供99种代码影片风格。**lemo-animi是另一个项目**：它围绕八种材质、可复用角色素材和定格动画组织工作流，不能把两个仓库的功能或许可条件直接混用。

封面素材：lemo-animi by Lemomo (LemoLab)，取自官方角色图，已提取静态画面并裁切；采用CC BY-NC 4.0。该素材及上游源码快照保留原许可，不包含在本文CC BY 4.0文字授权范围内。

## “一句话做动画”背后有哪些步骤？

用户的一句话是创作入口，后面仍有多个阶段：确认故事、风格、时长和画幅，制定节奏与镜头表，生成角色、布景及动作表，再切分和合成素材，最后交付审片页面。

角色不是每一帧都重新生成。项目使用透明背景素材、八格动作表与近景表，将姿态切成可复用单元，再由代码安排位置、缩放、锚点、遮挡与镜头运动。视觉生成与运动控制在这里是两种不同工作。

![小M把动作表切成可复用角色卡，再放入纸质布景中合成画面](../../assets/images/lemo-animi-stop-motion-skill-review-fig-01.png)

这种方法提供了逐项修改的机会：某个姿态、切分边缘或落脚点有问题，可以定位素材和合成过程。代价是仍需处理透明度、角色比例、接触阴影和动作衔接；有脚本不代表这些问题自动消失。

## 八种材质与24fps意味着什么？

固定提交提供黏土、纸艺、铁皮玩具、针毡、纸板、木偶、钩织和拼布八种材质包。风格包包含外观提示、光线、镜头及其他制作约定，并非八个独立视频模型。

README默认方案是40秒、1920×1080、24fps；它同时支持竖屏和方形画幅。项目按定格节奏保持绘制帧，而不是要求生图模型每秒生成24张全新图片。容器帧率与素材生成次数不能混为一谈。

![小M把同一姿态保持在翻页本的相邻格中，并检查脚下接触位置](../../assets/images/lemo-animi-stop-motion-skill-review-fig-02.png)

作者给出的40秒方案约需20–26张生成图，60秒约30–38张。这些是规划估计，不是本次测得的费用、成功率或固定调用上限；返修、重试与素材不合格都可能增加工作量。

## 安装Skill之后就能离线制作吗？

文档列出的基础环境是macOS或Linux、FFmpeg，以及Python 3.11–3.13或uv。Codex需要可用的内置生图能力；Claude Code还需要接入生图工具，默认可调用同机Codex，自定义适配器仍标注为实验性。

仓库给出的Codex插件入口为：

```sh
codex plugin marketplace add lemomo-ai/lemo-animi
codex plugin add lemo-animi@lemomo-ai
```

这只是插件入口，不代表所有依赖已经就绪。README估计首次环境约1.7 GB，其中Python环境约300 MB、乐器采样约1.4 GB；需要额外抠图时，还可能下载约0.97 GB模型。这些是作者的容量说明，本次未执行完整安装或下载这些资源。

图片生成通常依赖所接服务；可选配音使用Microsoft Edge在线语音，会将配音文本发送到相应服务。因此，本地文件夹和本地合成不等于全流程离线，也不等于没有模型服务成本。

## 审片页面能解决什么，不能解决什么？

文档描述了带时间点的审片意见：在某个时刻暂停、留下问题，再让Agent逐条修改并加入下一版本，最终由用户明确批准。渲染结束和质量通过是两个状态。

![小M在胶片时间点上留下意见，修改对应片段后再单独确认通过](../../assets/images/lemo-animi-stop-motion-skill-review-fig-03.png)

Agent默认等待审片最多30分钟，超时后意见仍保存在影片目录；用户可回到会话让它继续处理。这不是一个承诺永远在线的自动审片服务。本次没有启动审片服务器，也没有验证真实意见提交、会话恢复或版本返修。

我们的判断是，这个项目的价值不止在“生成一次”，还在于把素材、时间点意见和修订过程留成工作文件。是否适合自己的故事，仍要看角色稳定性、动作表达与返修成本。

## 许可允许哪些变现方式？

固定提交的LICENSE采用 **CC BY-NC 4.0**，附加个人创作者许可。它不是MIT或Apache式的不限商业用途许可，源码能看见也不能直接推导任意商业用途都免费。

附加许可要求使用者是为自己行动的个人，并满足过去12个月全部创作者收入不超过人民币50,000元等条件；如果超过一半收入以非人民币货币支付，条款使用7,000美元限额。符合条件时，可以在本人拥有和控制的账号发布影片并取得条款列明的收入，需要署名。

该许可不覆盖代客户制作、代表组织使用、将Skill做成供他人使用的产品服务，以及商业出售改编风格包等用途。超过限额或不再符合个人条件时，原文另设30天过渡与既有合规影片保留条款。具体身份、收入口径和用途应对照完整LICENSE判断，不能只看README中的“创作者可免费变现”。

项目要求影片署名为 `lemo-animi by Lemomo (LemoLab)`。分享源码或改编版本的署名要求与影片简化署名不同；第三方素材和在线服务也保留各自条款。

许可证原文：https://github.com/lemomo-ai/lemo-animi/blob/13f11846500b184ff53aaaa2023b723b01ea6f3e/LICENSE

## 本次实际验证了什么？

Mycelium Protocol对固定源码中的图像模块编写了8项小测试，全部通过。测试使用合成色块与透明PNG，不调用生图模型，也没有下载或播放样片、运行配乐代码。

| 检查 | 本次证据 |
|---|---|
| 规则分格 | 八格顺序、尺寸与余数像素丢弃行为通过 |
| 透明素材载入 | 透明与全不透明输入的处理通过 |
| 合成 | 预乘透明度、画面边缘裁剪通过 |
| 缓存 | 返回副本不会污染下一次读取通过 |
| 无声编码 | 12帧、64×64、24fps的H.264样例通过，ffprobe确认只有视频流 |

这些结果不等于完整制片测试。规则色块分格不覆盖跨格角色、自动主体分割或复杂毛发边缘；透明PNG能读入，也不代表生图模型一定输出干净透明素材。我们没有实测生图质量、抠图模型、真实角色动画、配音、审片页面或长片性能。

适合的入门任务是一个角色、少量动作、短时长的镜头，先确认素材边缘、落脚点和停格节奏是否成立，再扩展故事。对需要稳定品牌角色、批量客户交付或嵌入商业产品的用户，制作能力和许可范围应分别核对。

## 常见问题

### 它是一个视频生成模型吗？

不是。它用生图制作素材，再由代码合成逐帧画面；仍依赖所接生图工具的能力和权限。

### 24fps是否意味着每秒调用24次生图？

不意味着。输出帧率、停格时序与素材数量属于不同层面，已有动作单元可以保持和复用。

### 我可以直接拿它给客户做商业短片吗？

个人创作者附加许可不覆盖客户工作。应按完整LICENSE核对用途及是否需要商业许可，不能由免费个人变现条款推导客户项目也免费。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: lemo-animi uses image generation for puppets and sets, then code for poses, camera movement and stop-motion timing. It includes review and revision, but needs image access and dependencies, and its licence does not grant unrestricted free commercial use.

lemo-animi is Lemomo/LemoLab's animation skill for Codex, with Claude Code integration. We reviewed plugin version 0.1.5 at commit `13f11846500b184ff53aaaa2023b723b01ea6f3e` on December 25, 2026. The author still describes the first release as under development.

Repository: https://github.com/lemomo-ai/lemo-animi

Gallery: https://lemomo-ai.github.io/lemo-animi/

The related lemo-opuscar repository offers 99 code-film styles. Animi is a separate project organized around eight materials and reusable stop-motion assets; features and licence terms should not be transferred between them.

Cover credit: lemo-animi by Lemomo (LemoLab), CC BY-NC 4.0. A static frame of the official character image was extracted and cropped. This image and upstream source snapshots retain their original terms and are excluded from this article's CC BY 4.0 text licence.

## What happens after a one-line request?

The workflow confirms story, material, length and dimensions, plans beats and shots, generates characters/backgrounds/action sheets, then cuts and composites the assets before review.

An image model does not redraw every frame. Transparent assets and pose sheets become reusable units; code controls placement, scale, anchors, occlusion and camera movement. That creates editable components while leaving edge quality, proportions, contact shadows and motion continuity as real production concerns.

![XiaoM cuts a pose sheet into reusable character cards and arranges a paper set](../../assets/images/lemo-animi-stop-motion-skill-review-fig-01.png)

## What do eight materials and 24 fps mean?

The materials are clay, papercraft, tin toys, needle felt, cardboard, wood, crochet and patchwork fabric. They are style packages, not eight separate video models.

The README defaults to 40 seconds, 1920×1080 and 24 fps, with portrait and square options. Stop-motion holds and reused pose units separate output frame rate from image-generation calls.

![XiaoM holds one pose across adjacent flipbook slots and checks foot contact](../../assets/images/lemo-animi-stop-motion-skill-review-fig-02.png)

The author's estimate is about 20–26 generated images for 40 seconds and 30–38 for 60 seconds. These are planning estimates, not our measured cost, success rate or a fixed request budget. Revisions can require additional assets and retries.

## Is installation equivalent to offline production?

The documented base environment is macOS/Linux, FFmpeg and Python 3.11–3.13 or uv. Codex needs image-generation access; Claude Code needs an image backend, with same-machine Codex as the default and custom adapters marked experimental.

The documented Codex plugin entry is:

```sh
codex plugin marketplace add lemomo-ai/lemo-animi
codex plugin add lemo-animi@lemomo-ai
```

The README estimates roughly 1.7 GB for first-time environment resources: about 300 MB of Python environment and 1.4 GB of instrument samples, with an optional 0.97 GB cut-out model. We did not run complete setup or download those resources.

Image generation depends on the connected service. Optional narration uses Microsoft Edge online voices and sends narration text to that service. Local files and compositing do not establish an entirely offline or zero-service-cost workflow.

## What does review provide?

The documented review page attaches comments to moments, lets the agent revise them and adds the next version for explicit approval. Finishing a render is separate from passing review.

![XiaoM pins a review note, replaces the relevant moment and separately approves](../../assets/images/lemo-animi-stop-motion-skill-review-fig-03.png)

The agent waits up to 30 minutes by default. Notes remain in the film folder after timeout, and the conversation can resume review. This is not a promise of a permanently running review service. We did not exercise the review server, note submission or real revision loop.

## Which commercial uses are permitted?

The pinned LICENSE uses CC BY-NC 4.0 plus an individual-creator permission. It is not an unrestricted MIT/Apache-style commercial grant.

The additional permission requires an individual acting for themselves and qualifying trailing 12-month total creator income, normally at most CNY 50,000. If more than half was paid in non-CNY currencies, the specified limit is USD 7,000. Eligible creators can publish and earn from covered films on accounts they own/control, with attribution.

It excludes client work, organizational use, product/service integration and commercial redistribution of adapted packs. The full licence also describes a 30-day transition after losing eligibility and treatment of previously eligible films. Consult its exact definitions rather than assuming that free creator monetization covers every business use.

Film credit is `lemo-animi by Lemomo (LemoLab)`. Source redistribution has different attribution requirements, and third-party assets/services keep their own terms.

Pinned licence: https://github.com/lemomo-ai/lemo-animi/blob/13f11846500b184ff53aaaa2023b723b01ea6f3e/LICENSE

## What did this review test?

Mycelium Protocol ran eight tests against the pinned visual modules using synthetic colour sheets and transparent PNGs. They cover grid order/size/remainder handling, transparent versus opaque loading, premultiplied compositing, off-canvas clipping and cache-copy independence.

A 12-frame 64×64 H.264 fixture encoded at 24 fps; ffprobe confirmed that it contained only a video stream. No image model, sample film, music module or full setup was run.

These checks do not establish complete film quality. Regular colour-grid slicing does not validate cross-cell characters, automatic subject segmentation or complex transparent edges. No cut-out model, real character animation, narration, review UI or long-film performance was tested.

Start with one character, a few poses and a short shot, then inspect edges, anchors and timing before expanding. Production suitability and licensing should be evaluated separately.

## FAQ

### Is this a video generation model?

No. It generates visual assets with an image tool and composites frames in code. Image capability and access remain prerequisites.

### Does 24 fps require 24 image-generation calls per second?

No. Output frame rate, held drawings and the number of reusable assets are separate concerns.

### Does the free individual permission cover client films?

No. Client work is excluded from that permission. Check the full licence for the relevant commercial terms.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
