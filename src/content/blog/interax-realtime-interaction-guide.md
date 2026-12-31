---
title: "Interax：打断 AI 老师之后，它还记得讲到哪儿吗？"
titleEn: "Interax: Can a Voice Agent Pick Up Where You Interrupted It?"
description: "Open Interaction Lab 的 Interax 把语音对话、后台任务和页面更新分开处理。用一堂分数课拆解 Live Lecture 如何接住临时提问、恢复讲解，以及开发者接入前要核对的录音、记忆和对话历史设置。"
descriptionEn: "How Interax keeps speech, tasks and slides in sync during a lesson, what the app must track, and which recording and memory defaults to review."
wechatTitle: "Interax：打断 AI 老师后，它记得讲到哪儿吗？"
wechatDigest: "学生突然提问时，下一页课件刚好生成。谁来决定屏幕该留在哪一页？"
pubDate: "2026-12-31"
updatedDate: "2026-12-31"
category: "Tech-News"
tags: ["Interax", "语音智能体", "实时交互", "Live Lecture", "A2A"]
heroImage: "../../assets/images/nvidia-voicechat-11b-full-duplex-tool-calling-speech-agent-banner.jpg"
lastPublishedAt: "2026-12-31T12:56:40Z"
---

> **一句话结论**：Interax 让用户在智能体工作时继续说话、查看成果、修改要求。要让一堂课在插话之后自然接上，应用还得记住学生正看着哪一页、哪幅图，以及哪个问题尚未讲完。

屏幕上有两张饼图。老师刚讲到“一半”，学生指着右边问：“这两块明明大小不同，为什么都叫一半？”恰好这时，后台把下一页“四分之一”做好了。

翻页，学生指的图就没了。留在原地，却继续念下一页，学生听到的和看到的又对不上。哪怕语音系统在学生开口的瞬间就停了下来，接下来的十秒钟仍然很难处理。

这是一个假设的课堂场景。读 Open Interaction Lab 的 Interax，最值得追的就是那个恰好同时发生的事件。**下一页准备好了，谁有权决定现在翻页？**

## 语音和画面怎样跟上同一个任务？

Interax Voice 负责听人说话、判断一轮对话何时结束、处理打断。Interax Work 负责规划和执行任务，陆续交付文件、交互式 HTML 等结果。开发者也能通过 Browser SDK 把已有网页接到 Work 的 HTTP 接口上。

团队在官方文章里画出了两条并行的路径。Voice 和界面都可以通过 BackendInterface 访问后端，由它通过 A2A 协议连接 Work 或其他兼容智能体。界面可以先画出已经完成的部分，语音端同时报告进度。字幕和设置另走一条通道。

![语音端和界面分别访问共享后端，Work 维护任务并交付文件和页面](../../assets/images/interax-realtime-interaction-guide-fig-01.jpg)

这让用户有机会在结果完成前改变方向。比如规划一日游，地图刚画出一半，你看到路线经过湖边，顺口补一句“晚饭安排在这附近吧”。按团队给出的例子，后台可以保留已有路线，把找餐厅加入当前计划。这里的“附近”有了屏幕上的参照物，用户也省去了重新交代行程的麻烦。

## 为什么停顿时可以先想，翻页却要等？

人说话时停半秒，可能在等回答，也可能只是在找词。官方文章介绍，Voice 可以在等待轮次结束时准备候选回复。如果人接着说，就丢掉草稿继续听。另一个叫 Voice Intent 的组件会留意对话中逐渐明确的目标，提前准备可能派上用场的材料。

两种提前工作的代价不同。丢掉一句没人听到的草稿，损失的是计算。提前换掉学生正在看的图，损失的是一句话里的“这两块”到底指什么。做交互设计时，可以让后台尽早准备，把改变用户视野的决定留给应用。

## Live Lecture 如何接住学生的插话？

Live Lecture 是仓库里的独立教学应用。按项目说明，它负责课程顺序、授课状态和幻灯片同步。学生提问时，应用暂停讲解，答疑后回到对应页面和进度。通用框架负责会话与任务，具体的教学顺序由应用掌握。

![分数课设计示例，暂停第三页讲解，保留被指向的图，答疑后回到原处](../../assets/images/interax-realtime-interaction-guide-fig-02.jpg)

回到开头的分数课。如果由我设计这个应用，我会把“已生成到第几页”和“学生正在看第几页”分开记录。再给当前讲解记下图形编号和停顿位置。这样，第四页抵达时只更新备课进度，第三页的两张饼图仍留在屏幕上。

老师可以先让学生看两个完整的饼有多大，再问“如果把各自的两半拼起来，会得到同样大的饼吗？”等学生回答后，再决定回到原讲解还是多留一页练习。这里的图形编号和提问方式是设计建议，项目文档没有承诺自动理解学生的指向。

如果只能给产品验收加一项，我会选择**在用户打断时，故意让旧任务的结果晚到**。观察它有没有抢走当前画面，语音有没有读出旧内容，答疑结束后能否恢复原进度。这比单看第一声回应有多快，更能暴露状态同步的问题。

## 自建前，先分清三个保存位置

仓库的 CPU 快速入门使用云端服务，需要配置 DeepSeek 和阿里云百炼的密钥。浏览器打开本机地址，只能说明它连到了本机服务。要判断音频、转写和文本会去哪里，还得逐项查看服务配置。

![录音默认保留 31 天，记忆有独立开关，对话历史另存在 data/conversations](../../assets/images/interax-realtime-interaction-guide-fig-03.jpg)

| 项目 | 仓库文档中的默认设置 | 自建时要检查的事 |
| --- | --- | --- |
| 录音 | 生成配置默认开启，保留 31 天 | 配置时可用 --no-recording 关闭 |
| 记忆 | 默认开启 | 可用 --no-memory 独立关闭 |
| 对话历史 | 单独保存在 data/conversations | 另行确认谁能读取、何时清理 |

这张表描述的是仓库生成的配置。公开演示欢迎页展示了登录、注册和邀请码申请入口，无法据此判断线上实例采用了哪套保存策略。

## 常见问题

### 只想给网页加一个能持续返回结果的助手，也要接语音吗？

可以先读 Browser SDK 和 Work 的接口文档。仓库提供独立后端安装选项，网页可以先处理任务进度与成果展示，等需要语音时再接 Voice。

### 现成的框架会自动替我处理课堂进度吗？

课程顺序和恢复位置属于 Live Lecture 的应用逻辑。换成设计评审，应用要保存的可能是画板版本、选中对象和待确认的修改。

### Interax 的 MIT 许可覆盖所有模型和媒体吗？

仓库说明 MIT 许可覆盖框架和文档。随附代码、模型和媒体仍需分别核对第三方条款。

## 原文、代码与演示

项目仓库

https://github.com/Open-Interaction-Lab/Interax

团队的架构文章与两段演示视频

https://open-interaction-lab.github.io/blog/interax/

在线演示欢迎页

https://interax.sii.edu.cn/welcome

本次核对的运行配置与教学应用说明

https://github.com/Open-Interaction-Lab/Interax/blob/905e1b61b9755439c98855ca504acc2728f3ee9a/docs/runtime.md

https://github.com/Open-Interaction-Lab/Interax/blob/905e1b61b9755439c98855ca504acc2728f3ee9a/examples/live-lecture/README.md

Mycelium Protocol 仅静态核对公开文章、欢迎页和固定版本的仓库文档，未登录演示、启用麦克风、安装或运行项目，也未调用模型验证。文中课堂示例不代表实测效果。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Interax lets people speak, inspect partial results and change direction while an agent works. To resume a lesson after a question, the application still needs to remember the slide, the diagram and the unfinished explanation.

Two pie charts are on screen. The teacher has just introduced halves when a student points to the right and asks, “How can those pieces both be halves if they’re different sizes?” At that instant, the next slide on quarters finishes rendering.

Advancing would erase the student’s reference. Staying put while narrating the next slide would separate the voice from the picture. Even if speech stops immediately, the next ten seconds are tricky.

This hypothetical classroom incident poses a useful question for anyone reading about Open Interaction Lab’s Interax. **When the next slide is ready, who gets to decide when it appears?**

## How do speech and the screen follow the same task?

Interax Voice handles speech, turn boundaries and interruptions. Interax Work plans tasks and delivers files and interactive HTML as they become available. A Browser SDK connects an existing web client to the Work HTTP API.

In the team’s architecture, Voice and the interface can independently reach a backend through BackendInterface. It connects to Work or a compatible agent over A2A. The screen can render a finished section while Voice reports progress. Captions and settings take a separate path.

![Voice and the interface share access to Work, which tracks tasks and publishes artifacts](../../assets/images/interax-realtime-interaction-guide-fig-01.jpg)

In the team’s itinerary example, a partially drawn map reveals that the route passes a lake. The traveler asks for dinner nearby. Work can add a restaurant search to the plan while keeping the itinerary and map. The visible route gives “nearby” a reference and saves the traveler from repeating the trip details.

## Why draft during a pause but wait to turn the page?

A speaker might pause to invite a reply or to find a word. According to the team, Voice can draft a candidate response while it waits for the turn to end. If the speaker continues, Voice discards the draft. Another component, Voice Intent, follows emerging goals and can prepare material for later use.

Discarding an unheard reply costs computation. Replacing the diagram too early costs the student the meaning of “those pieces.” An application can prepare work early and defer the decision to change what the user sees.

## How does Live Lecture handle an interruption?

Live Lecture is a standalone teaching application in the repository. It owns lesson order, teaching state and slide synchronization. The team describes pausing for a question and returning to the relevant point on the slide. Interax coordinates sessions and tasks while the application decides how to teach.

![An illustrative fractions lesson pauses on slide three and resumes with the same diagram](../../assets/images/interax-realtime-interaction-guide-fig-02.jpg)

For the fractions lesson, I would track the latest prepared slide separately from the slide the student is viewing. I would also save the diagram identifier and the point where narration stopped. Slide four could then arrive without moving either pie chart off screen.

The teacher could ask the student to compare the two whole pies before joining their respective halves. The answer might justify a new exercise or a return to the original explanation. These identifiers and teaching choices are design suggestions. The documentation makes no promise that the application can infer pointing gestures.

My first acceptance case would deliberately let an older task finish after an interruption. Does it take over the screen? Does the voice read outdated material? Can the lesson resume afterward? A first-response timer alone cannot answer those questions.

## What does a self-hosted installation keep?

The CPU quick start relies on cloud services and asks for DeepSeek and Alibaba Cloud Bailian keys. A localhost address identifies the listener. Check the configured providers to determine where audio, transcripts and text go.

![Recordings, memory and conversation history have separate controls and storage](../../assets/images/interax-realtime-interaction-guide-fig-03.jpg)

| Data | Generated configuration | What to review |
| --- | --- | --- |
| Recordings | Enabled with 31-day retention | Disable with --no-recording |
| Memory | Enabled | Disable separately with --no-memory |
| Conversation history | Stored under data/conversations | Set access and cleanup policies separately |

These defaults apply to generated configurations. The hosted welcome page offers sign-in, registration and an invitation request. It does not establish the hosted service’s retention settings.

## FAQ

### Does a web application need the speech layer?

Start with the Browser SDK and Work interfaces. The repository offers a backend-only profile. A page can display progress and artifacts before adding Voice.

### Does the framework manage lesson position for every app?

Live Lecture owns that behavior. A design review app might instead track a canvas version, a selected object and pending changes.

### Does MIT cover every model and media asset?

The project specifies MIT for the framework and documentation. Check the separate terms for bundled components, models and media.

## Sources and demo

Project repository

https://github.com/Open-Interaction-Lab/Interax

Architecture article and demo videos

https://open-interaction-lab.github.io/blog/interax/

Hosted welcome page

https://interax.sii.edu.cn/welcome

Pinned runtime and Live Lecture documentation

https://github.com/Open-Interaction-Lab/Interax/blob/905e1b61b9755439c98855ca504acc2728f3ee9a/docs/runtime.md

https://github.com/Open-Interaction-Lab/Interax/blob/905e1b61b9755439c98855ca504acc2728f3ee9a/examples/live-lecture/README.md

Mycelium Protocol reviewed public documents and the welcome page only. We did not sign in, enable a microphone, install or run the project, or invoke a model. The classroom example illustrates a design problem.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
