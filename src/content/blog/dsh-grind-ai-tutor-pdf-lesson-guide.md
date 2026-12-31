---
title: "DSH-Grind 会排课了，老师还要听什么？"
titleEn: "DSH-Grind can plan a lesson. What should a teacher listen for?"
description: "DSH-Grind 是一款第三方 DeepSeek Harness 白板教学插件，能按 PDF 章节排课，支持圈选追问、讲回去和间隔复习。用一道小学分数题看清答对和理解的差别，也看看默认语音、联网费用、试卷隐私和作者披露的测试范围。"
descriptionEn: "Explore DSH-Grind’s PDF lessons, whiteboard questions and teach-back through one fractions exercise, with notes on voice costs, privacy and test limits."
wechatTitle: "DSH-Grind 会排课了，老师还要听什么？"
wechatDigest: "孩子说二分之一比四分之一大，答对了。换两盒积木再问一句，就能听出他懂了多少。"
pubDate: "2026-12-31"
updatedDate: "2026-12-31"
category: "Tech-News"
tags: ["DSH-Grind", "DeepSeek Harness", "AI教育", "小学数学", "开源工具"]
heroImage: "../../assets/images/jane-street-socratic-tutor-agent-skills-guide-banner.jpg"
lastPublishedAt: "2026-12-31T03:14:21Z"
---

> **一句话结论**：DSH-Grind 能把一章 PDF 排成交互课。对小学老师来说，最值得借用的是课末那几分钟，收起板书，让孩子自己讲一遍，再换个条件听他怎么解释。

孩子说：“二分之一比四分之一大，因为分母越小，分到的就越多。”这道比较题可以打勾。可如果你手里有两盒积木，下一句话会问什么？

一节录好的课到了这里，通常会继续往下播。DSH-Grind 留了两个可以停下来的地方。一个由学生决定，圈出没听懂的图。另一个在讲解结束时，学生接过话头，轮到导师听。

项目仓库：https://github.com/SenmuuuuW/dsh-Grind

## 一页 PDF 怎么变成一节课？

SenmuuuuW 开发的 DSH-Grind 是 DeepSeek Harness 的第三方插件。按项目文档，你可以说出学习目标，先答几道摸底题，再修改每天学什么、每节多长。手里有教材，就勾选章节。上课时，白板可以把对应书页摆出来，直接在原图上圈出疑问。

如果你只想弄懂一道题，就删掉暂时用不上的课，确认安排后再开始。没有教材时，内置书单可以建议从哪章读起，文件仍需自己取得。另有联网搜课和读取网页的选项，登录后才能看的页面可能读不到。

![从选择 PDF 章节到圈出疑问，再到学生看图复述的三个教学环节](../../assets/images/dsh-grind-ai-tutor-pdf-lesson-guide-fig-01.jpg)

白板可以写字、画线、加批注。课后有笔记和小测。项目安排在第 1、3、7、14、30 天重问做过的题，答错的题第二天再问。想判断孩子能不能把办法用到新题上，老师还得准备一道看起来不太一样的题。

## 孩子说“分母越小分得越多”，该怎么接？

下面是我设计的课堂例子。你可以拿积木在桌上做，也可以画在纸上。先准备两盒，每盒都有 12 块同样大小的积木。

**第一问，怎么分？** 从第一盒拿出一半，从第二盒拿出四分之一。让孩子把每盒分成相等的几堆，再各拿走一堆。桌上出现了 6 块和 3 块。先别收起来，请他指一指题目里的“全部”在哪里。

**第二问，换两盒还成立吗？** 现在第一盒只有 8 块，第二盒有 20 块。先猜哪一份多，再动手分。第一盒的一半是 4 块，第二盒的四分之一是 5 块。

![两盒都装12块时取出6块和3块，换成8块和20块后取出4块和5块](../../assets/images/dsh-grind-ai-tutor-pdf-lesson-guide-fig-02.jpg)

**第三问，到底什么变了？** 如果孩子说“四分之一现在比二分之一大”，请他把这句话补完整。可以这样说：“20 块的四分之一，比 8 块的一半多 1 块。”两个分数的大小关系没变，变的是每一盒原来有多少块。

这里恰好用得上插件里的“我来讲一遍”。文档说，板书会收起，图和几个数字还在，学生可打字或开口讲，导师再指出遗漏和错误。家长可以多等十秒，记下孩子第一次解释的原话。如果一开口就提醒他“先看整体”，这次便很难知道他自己有没有想到。

第二天换成两条纸带，请孩子自己选长度，让一条的四分之一恰好等于另一条的一半。一条 16 厘米、一条 8 厘米就行。能自己造出这个例子，比再答一遍昨天的选择题更能说明他知道该改哪个条件。

## 默认声音生硬，换语音能解决什么？

“电子音生硬”是使用者的听感。插件默认使用电脑自带的声音，具体听感会随系统和音色变化。项目还列出 DeepSeek 配音和兼容的第三方语音服务。给孩子讲分数时，我会先看朗读有没有把两盒的数量和分数对应清楚。听不明白就停下来指着图读一遍。

插件本身免费，排课、讲解和答疑会用掉所选模型的额度。按项目说明，使用 DeepSeek 搜课或抓取网页需要 DSH 0.4 或更新版本及相应账号配置，按成功请求收费。默认系统配音免费，换用云端配音可能另收费。

## 把孩子的卷子交给插件前，哪些内容会发出去？

项目说明区分了两种处理方式。导师读课本时按需发送相关页面，给试卷按考点分类时会发送全部题目。选用外部语音服务后，要朗读的文字也会交给对应服务商。

![课本按需发送、试卷分类发送全部题目、导出课件可能保留口述信息](../../assets/images/dsh-grind-ai-tutor-pdf-lesson-guide-fig-03.jpg)

备课时，拿一道自己重画的题就够了。别把姓名、学校、学号和老师的手写评语一起带进去。分享导出的单课网页前，还要听一遍讲解。即使导出时排除了原始书页和提问，导师在讲课时复述过的个人信息仍可能留下来。

## 小测能证明它取代了老师吗？

作者在 README 的“已知问题”里写得很具体。用真实 DeepSeek 走过的流程包括少量课程和白板交互，课本、往年卷子等功能当时只用自编材料和模拟导师试过。作者还指出，程序无法核对口头讲出的数字和题目数字是否一致。拿刚才那道题来说，白板画的是 20 块，声音却念成 12 块，就足以把一道好题讲乱。

我会把重复讲解和隔天提醒交给工具，把孩子第一次答对后的追问留给自己。孩子说“因为四比二大”，和他说“同一盒分四份，每份就少了”，可能点中了同一个选项，却值得听到两句不同的回应。

延伸阅读：https://blog.mushroom.cv/blog/jane-street-socratic-tutor-agent-skills-guide/

## 常见问题

### DSH-Grind 是 DeepSeek 官方网课吗？

项目作者声明它是独立开发的插件。代码采用 MIT 许可，导师角色插画另有非商业使用限制。

### 能边听边问，也能记笔记吗？

按文档，可以圈选白板区域或选中一句板书追问，也可以手写、打字和保存批注。每节课还有课后笔记。

### 这篇文章验证过孩子的学习效果吗？

没有。Mycelium Protocol 仅静态核对项目说明和许可，未安装或运行插件，未调用模型验证，也未试听配音。积木和纸带是原创教学示例，封面为教学概念图。

固定版说明：https://github.com/SenmuuuuW/dsh-Grind/blob/71d59cd4f028cd6d5f5974f71ebde62ca93f2bb8/README.md

代码许可：https://github.com/SenmuuuuW/dsh-Grind/blob/71d59cd4f028cd6d5f5974f71ebde62ca93f2bb8/LICENSE

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: DSH-Grind can turn a PDF chapter into an interactive lesson. For a primary school teacher, the most revealing moment comes when the board clears and the child explains the idea in their own words.

“One half is bigger than one quarter because a smaller denominator gives you more.” A child can earn a tick for that comparison. If you had two boxes of blocks, what would you ask next?

A recorded lecture might move on. DSH-Grind gives the learner two opportunities to take the floor. They can circle a confusing part of a diagram during the lesson. At the end, they can explain the diagram to the tutor.

Project repository: https://github.com/SenmuuuuW/dsh-Grind

## How does a PDF chapter become a lesson?

SenmuuuuW’s independent plugin for DeepSeek Harness starts with a goal and a few diagnostic questions. The learner can change the proposed schedule, remove lessons and confirm the plan. With a textbook, they can select chapters and ask about a specific part of the displayed page.

Without a book, the built-in reading list suggests where to start. Learners still obtain the files themselves. Web search and page retrieval are separate options. Pages behind a login may be inaccessible.

![Choose a chapter, interrupt the explanation and teach the idea back](../../assets/images/dsh-grind-ai-tutor-pdf-lesson-guide-fig-01.jpg)

Learners can draw, highlight and type on the board. Each lesson has notes and a quiz. The documented review schedule revisits questions after 1, 3, 7, 14 and 30 days, with missed questions returning the next day. To check whether an idea transfers, try changing the problem.

## What does a correct answer leave out?

Here is an original classroom exercise. Start with two boxes of 12 identical blocks each. Ask the child to take half of the first box and a quarter of the second. Have them divide each collection into equal groups and take one group. Leave the six blocks and the three blocks on the table. Ask them to point to the whole in each case.

Now put eight blocks in the first box and twenty in the second. Ask for a prediction before anyone moves a block. Half of eight gives four. A quarter of twenty gives five.

![Equal sets give shares of six and three. Different sets give shares of four and five.](../../assets/images/dsh-grind-ai-tutor-pdf-lesson-guide-fig-02.jpg)

If the child says “a quarter is bigger now,” ask for a complete sentence. “A quarter of twenty blocks is one block more than half of eight.” The fractions kept their order. The two collections changed size.

The plugin’s teach-back mode hides the written explanation while retaining diagrams and a few numbers. Students can speak or type, and the tutor flags errors and omissions. Give the child ten seconds before offering a hint. Writing down the first explanation tells you whether they noticed the change of whole independently.

The next day, offer two paper strips. Ask the child to choose lengths so that a quarter of one equals half of the other. Sixteen and eight centimetres work. Inventing a pair shows which condition the child knows how to vary.

## What does changing the voice fix?

A listener described the default voice as mechanical. The plugin uses the computer’s system voice by default, so the experience can vary. I would listen for whether each fraction is clearly paired with its box. If the pairing is unclear, pause and read it aloud while pointing at the drawing.

The plugin is free. Planning, teaching and answering questions consume the selected model’s quota. The README lists DSH 0.4 or later and account configuration for DeepSeek search and fetching, billed per successful request. System narration is free. DeepSeek or compatible external speech providers may charge separately.

## Where does a worksheet go?

According to the README, the tutor sends textbook pages to the model as needed. Grouping exam questions by topic sends every question. An external speech service also receives the text it reads aloud.

![Textbook pages, exam questions and exported narration have different privacy implications](../../assets/images/dsh-grind-ai-tutor-pdf-lesson-guide-fig-03.jpg)

Redraw a single problem for lesson preparation. Leave out names, schools, student numbers and handwritten comments. Listen to exported lessons before sharing. Narration can repeat personal details even when the original pages and questions are excluded.

## Can quiz results show that a tutor replaces a teacher?

The author reports limited use with real DeepSeek sessions. At the reviewed revision, textbook and exam workflows had been tried with mock materials and a simulated tutor. The program could not check spoken quantities against the question. Imagine a board showing twenty blocks while the voice says twelve.

I would use the tool for repeated explanations and reminders. I would keep the follow-up question. “Four is bigger than two” and “dividing the same box into four groups leaves less in each” can lead to the same click and call for very different responses.

Related reading: https://blog.mushroom.cv/blog/jane-street-socratic-tutor-agent-skills-guide/

## FAQ

### Is DSH-Grind an official DeepSeek course?

The author describes an independent plugin. The MIT license covers code. Separate noncommercial restrictions apply to character artwork.

### Can students interrupt and take notes?

The documentation describes selecting a line or circling an area, writing or typing annotations, saving them and reviewing notes after class.

### Did this review measure learning outcomes?

No. Mycelium Protocol reviewed the README and license only. We did not install or run the plugin, call a model or sample narration. The activities are original teaching examples. The cover is conceptual artwork.

Pinned documentation: https://github.com/SenmuuuuW/dsh-Grind/blob/71d59cd4f028cd6d5f5974f71ebde62ca93f2bb8/README.md

Code license: https://github.com/SenmuuuuW/dsh-Grind/blob/71d59cd4f028cd6d5f5974f71ebde62ca93f2bb8/LICENSE

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
