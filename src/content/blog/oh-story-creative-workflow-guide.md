---
title: "Oh Story 写长篇网文，怎么防止主角提前知道真相？"
titleEn: "Oh Story: How to Keep a Novel’s Secrets from Its Hero"
description: "Oh Story 把 14 个网文写作技能装进编程智能体。借一把藏在车站大钟里的钥匙，看看它如何区分作者真相、读者已知和角色状态，怎样导入旧稿、检查伏笔，以及改稿后哪些细节仍要作者亲自核对。"
descriptionEn: "A mystery about a hidden key shows how Oh Story tracks author knowledge, reader clues and character state across drafts, revisions and imported chapters."
wechatTitle: "Oh Story 写网文，怎么防止主角提前破案？"
wechatDigest: "读者看见了钥匙，主角只听见钟响。写到下一章，AI 怎么知道谁该知道什么？"
pubDate: "2026-12-31"
updatedDate: "2026-12-31"
category: "Tech-News"
tags: ["Oh Story", "AI写作", "网文创作", "Agent Skills", "开源工具"]
heroImage: "../../assets/images/hemmingway-1-27b-writing-model-benchmark-claims-teardown-banner.jpg"
lastPublishedAt: "2026-12-31T06:16:49Z"
---

> **一句话结论**：Oh Story 用文件分别记录故事真相、读者看过的线索和角色掌握的信息。对连载作者来说，最值得核对的是每次改稿后，角色还剩下什么理由做出下一步行动。

第八章，午夜。车站大钟敲了两下。一只戴手套的手掀开钟面，把一把铜钥匙塞了进去。林遥站在站外的雨棚下，抬头看了看表。

第九章开头，林遥推门进站，问值班员：“钟里那把钥匙是谁放的？”

这两段接起来很顺，案子也破得太快了。读者看见了手套和钥匙，林遥只听见钟响。她有理由问的倒是另一句：“你们这儿的钟，半夜十二点只敲两下？”

## Oh Story 怎么处理同一场戏里的三种信息？

Oh Story 是 ZenStory AI 团队在 GitHub 上发布的网文写作技能包。项目把选题、拆文、长短篇写作、旧稿导入、审稿、润色和封面等工作分成 14 个技能，借用现有编程智能体的模型。长篇写作部分有个很实用的设计，允许同一件事在不同记录里呈现不同的样子。

把开头这场原创戏拆开，到第八章结束时，可以这样记。

- **作者真相**里写明，藏钥匙的是修钟师傅。这个身份决定后面的动机和行动。
- **读者已知**里只写，一只戴手套的手把铜钥匙藏在钟面后。读者还没看见脸。
- **林遥的角色状态**里记录，她在站外听见两声钟响，知道当时是午夜。她没有看见藏钥匙的过程。

![同一场戏中，作者知道藏钥匙的人，读者看见藏匿位置，林遥只听见钟声](../../assets/images/oh-story-creative-workflow-guide-fig-01.jpg)

项目的长篇文档把前两项设计成两条时间线。角色另有状态卡，记录当前位置、目标、关系、已知信息和未了线索。稳定的人设单独保存。林遥如果从小跟父亲修钟，她或许能听出机械故障。她依然得先有机会打开钟面，才能看见那把钥匙。

项目仓库：https://github.com/zenstory-ai/oh-story

## 换一个会话，智能体靠什么接着写？

项目把设定、大纲、正文和追踪分开保存。追踪目录中的 `_tracking-state.json` 是主数据，当前上下文、角色状态卡、伏笔清单和双时间线都从这里生成。要纠正记录，先找出哪次章节更新写错了。只在生成的卡片上改一句，下次重新生成时可能又会丢失。

按长篇文档的流程，动笔前先读本章细纲、相关主线和出场人物状态，明确哪些事必须发生、哪些还不能发生、这一章停在哪里。给第九章的要求可以很短：“让林遥发现钟声有问题。她走到值班室门口为止。不要打开钟面。”

写完后，检查情节点、字数、重复和前后衔接。确认修订稿后，再把谁知道了什么、哪条伏笔有了结果、故事时间推进到哪里写回追踪文件。进入下一章之前，还得确认文件确实更新了。

![写前选取细纲和人物状态，修订时核对知情范围，定稿后写回本章变化](../../assets/images/oh-story-creative-workflow-guide-fig-02.jpg)

仓库 README 展示了作者导入前 20 章、续写第 21 章，再为第 22 章整理状态的例子。这份示例适合用来看交接材料长什么样。它没有回答连续写几百章会漏掉多少条伏笔。

长篇连贯性说明：https://github.com/zenstory-ai/oh-story/blob/31cd89101807a036b8be303f51dc300ccdab4cbc/docs/ai-long-novel-character-consistency.md

## 改掉一段戏，为什么下一章也要查？

假设第九章初稿里，林遥打开了钟面。你嫌揭晓太早，定稿时让她停在值班室门口。第十章里，她却走进五金店，挑了一把和钟里那把同样长、同样齿形的钥匙。

这一次，台词里连“钟”字都可以没有，动作却泄露了已经删掉的剧情。

![第九章删掉开钟场景后，第十章也要移除依赖钥匙外形的行为](../../assets/images/oh-story-creative-workflow-guide-fig-03.jpg)

我的做法是给关键线索加一个简单的复核问题，**“她第一次知道这件事，是在哪一章、哪一幕？”** 找不到场景，就把后文里依赖这条知识的行动也圈出来。林遥可以去找修钟铺，问哪种故障会让钟少敲十下。至于照着齿形配钥匙，等她见过实物再写。

这是给作者的改稿建议。即使所有追踪文件都与主数据一致，主数据本身也可能仍然记着那份旧稿。文件一致性检查很难替作者决定哪一幕算数。

## 手上已有几十章旧稿，从哪开始？

先留一份原稿副本。项目文档建议在写作目录完成 `story-setup`，新开会话，再用 `story-import` 从旧稿整理设定、大纲和追踪资料。长篇续写前还需要核对导入结果、补好细纲。

如果只够时间核对三件事，我会选一个很久没出场的人、一条悬而未决的伏笔，以及最近删过的一场戏。对照原文，分别找他的最后位置、读者最后看到的线索、删稿前后发生变化的事实。尤其要保留“未知”这一项。读者猜到修钟师傅可疑，和书里已经揭晓身份，相隔的可能是整整一卷。

## 不同编程助手里的检查一样吗？

项目列出了七种编程智能体适配。核心脚本要求 Node.js 18 或更新版本。部署文档列出 Claude Code、Codex、OpenCode、Antigravity 和 ZCode 五端共享的自动检查钩子。OpenClaw 当前只部署技能，不部署子代理和钩子，写前细纲要求在这里依靠技能指令约束。

这会影响作者的工作习惯。换工具后，别只确认菜单里有写作命令，还要确认缺细纲时谁来叫停、谁来检查上一章有没有写回。使用托管模型时，也要单独核对稿件会发给哪家服务商。本地保存书稿不能说明推理全程离线。

宿主适配说明：https://github.com/zenstory-ai/oh-story/blob/31cd89101807a036b8be303f51dc300ccdab4cbc/docs/hosts.md

## 常见问题

### Oh Story 是独立的写作模型吗？

它是一套 MIT 许可的写作技能，使用宿主智能体已有的模型。仓库另有在线工作台入口，使用技能包与使用在线服务是两种选择。

### “去 AI 味”能保证通过检测吗？

项目把重复句式、机械标点等列为检查对象，并要求结合上下文改稿。外部检测分数没有保证。开头那句抢先破案的台词就算读起来很自然，也仍然需要改。

### story-publish 会把小说直接发到平台吗？

README 把它列为发布准备工具，当前面向番茄整理书名、简介和标签。实际投稿还需单独确认。本文由 Mycelium Protocol 静态核对仓库文档和许可，未安装或运行项目，未调用模型验证。车站故事为原创示例。

固定版说明：https://github.com/zenstory-ai/oh-story/blob/31cd89101807a036b8be303f51dc300ccdab4cbc/README.md

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Oh Story keeps separate records of story facts, reader knowledge and character state. After a revision, ask what evidence the protagonist still has for the next decision.

Chapter eight. At midnight the station clock strikes twice. A gloved hand lifts the clock face and slips a brass key behind it. Outside, under the awning, Lin checks her watch.

Chapter nine begins with Lin walking into the station. “Who put that key in the clock?” she asks the attendant.

The prose flows. The mystery has a problem. The reader saw the glove and the key. Lin heard two chimes. She has grounds for a different question. “Does your clock always strike twice at midnight?”

## Who knows what at the end of the scene?

Oh Story is a collection of 14 skills for writing serialized fiction with an existing coding agent. It covers topic research, structural analysis, drafting, manuscript import, review, revision and cover preparation. Its long-form workflow gives a writer several places to record the same event.

- **The author** knows that the clockmaker hid the key. That fact shapes the motive.
- **The reader** saw a gloved hand put the key behind the clock face. The face of the person remains hidden.
- **Lin** heard two chimes from outside and checked the time. She saw nothing inside the station.

![The author knows the identity, the reader saw the hiding place and Lin heard a sound](../../assets/images/oh-story-creative-workflow-guide-fig-01.jpg)

The first two records have their own timelines. Character cards track location, goals, relationships, knowledge and loose ends. Stable traits live separately. If Lin grew up repairing clocks with her father, she might recognize a mechanical fault by ear. She still needs a chance to see the key.

Repository: https://github.com/zenstory-ai/oh-story

## How does a fresh session pick up the story?

The project separates worldbuilding, outlines, prose and continuity records. It generates context notes, character cards, clue lists and both timelines from `_tracking-state.json`. When a card is wrong, trace the change back to a chapter update. A manual correction to a generated file may disappear on the next refresh.

The documented drafting process starts with a detailed outline, relevant plot threads and the cast for this chapter. A useful brief for chapter nine could fit on one line. “Let Lin notice the clock is wrong. Stop at the door to the staff office. Leave the clock closed.”

After checking plot beats, length, repetition and continuity, record what changed in the approved text. Who learned something? Which clue paid off? How much time passed? Confirm the files refreshed before moving on.

![Read the outline, check character knowledge and commit the changes after revision](../../assets/images/oh-story-creative-workflow-guide-fig-02.jpg)

The author’s README walks through importing twenty chapters, drafting chapter 21 and preparing the handoff for chapter 22. It shows what a handoff looks like. It provides no measured error rate for hundreds of chapters.

Continuity guide: https://github.com/zenstory-ai/oh-story/blob/31cd89101807a036b8be303f51dc300ccdab4cbc/docs/ai-long-novel-character-consistency.md

## What breaks when you cut a scene?

In the first draft of chapter nine, Lin opens the clock. You decide the reveal comes too early and stop her at the office door. In chapter ten, she visits a hardware store and selects a key with exactly the same length and teeth as the hidden one.

No dialogue need mention the clock. The action gives away a scene you deleted.

![Cutting the discovery in chapter nine changes what Lin can do in chapter ten](../../assets/images/oh-story-creative-workflow-guide-fig-03.jpg)

For each important clue, I would ask **where and when did she first learn this?** If the scene is gone, mark every later decision that depends on it. Lin can reasonably ask a clockmaker what might cause ten missing chimes. Matching the teeth of a key will have to wait.

This is an editorial suggestion. Every generated file can agree with a central record that still describes a discarded draft. The writer decides which version counts.

## Where should an author with an existing manuscript start?

Keep a separate copy. The project recommends running `story-setup` in the writing directory, starting a fresh session and using `story-import` to reconstruct notes, outlines and continuity records. Review those inferences and prepare the next detailed outline before continuing a long novel.

Start with a character absent for several chapters, an unresolved clue and a recently deleted scene. Find the character’s last location, the last clue shown to readers and the facts affected by the cut. Leave uncertain details open. A reader can suspect the clockmaker a whole volume before the story confirms it.

## Do all hosts enforce the same checks?

The project lists seven coding agents. Its core scripts require Node.js 18 or later. Claude Code, Codex, OpenCode, Antigravity and ZCode share hooks. OpenClaw currently receives skills without the hooks or subagents. The outline requirement there relies on written instructions.

When switching hosts, check what stops a draft with a missing outline and who confirms that the previous chapter was recorded. If you use a hosted model, check which provider receives manuscript excerpts. Saving files locally does not establish offline inference.

Host documentation: https://github.com/zenstory-ai/oh-story/blob/31cd89101807a036b8be303f51dc300ccdab4cbc/docs/hosts.md

## FAQ

### Is Oh Story a separate writing model?

The MIT-licensed skills use the host agent’s model. The repository also links to a separate online workspace.

### Does prose revision guarantee a particular detector score?

No. The project flags repetitive phrasing and punctuation for contextual revision. Lin’s premature question sounds natural and still needs editing.

### Does story-publish submit a novel?

The README describes preparing titles, descriptions and tags for Fanqie. Submission is a separate decision. Mycelium Protocol reviewed the documentation and license without installing the project, running its workflows or testing models. The station mystery is an original illustration.

Pinned README: https://github.com/zenstory-ai/oh-story/blob/31cd89101807a036b8be303f51dc300ccdab4cbc/README.md

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
