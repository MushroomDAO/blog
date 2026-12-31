---
title: "openGym 迁移指南：换个健身 App，别漏掉晚上的训练"
titleEn: "Moving to openGym Without Losing Your Evening Workout"
description: "openGym 能在手机上独立记训练和体重，也能连接自建服务器。本文核对训练导入和备份恢复源码，用一天两练的例子解释日期冲突，比较 CSV、JSON、带媒体的 ZIP 和 WebDAV 各能带走什么。"
descriptionEn: "A guide to openGym for people moving workout logs from Strong or Hevy. Check same-day sessions, choose a backup format and keep exercise videos safe."
wechatTitle: "换到 openGym，为什么晚上的训练可能没跟过来？"
wechatDigest: "早晚各练一次，两个应用各记一场。搬家时有个按日期去重的细节，值得先看。"
pubDate: "2026-12-31"
updatedDate: "2026-12-31"
category: "Tech-News"
tags: ["openGym", "健身记录", "数据迁移", "自托管", "WebDAV"]
heroImage: "../../assets/images/opengym-workout-tracker-guide-banner.jpg"
lastPublishedAt: "2026-12-31T13:06:00Z"
---

> **一句话结论**：openGym 可以直接在手机上记训练和体重。准备从 Strong、Hevy 或 FitNotes 搬家时，先查两边有哪些日期重叠。普通训练文件导入会跳过目标端已有训练的日期，哪怕两场训练相隔十几个小时。

周二早上七点，你第一次打开 openGym，顺手记了几组引体向上。晚上六点照旧用 Strong 记了一整套推举。周末决定正式换应用，把 Strong 的历史记录导进来。日历上周二亮着，点进去却只有早上的引体向上。

这是按导入代码推演的例子。它提醒我们，迁移训练日志时，日历上亮了多少天只能回答一个问题。想知道每一场训练有没有跟过来，还得翻开几天看看。

## 只想记训练，需要先架一台服务器吗？

DuarteSantos8 维护的 openGym 是一款开源训练和体重记录工具。按项目说明，iPhone、iPad 和 Android 应用都能独立工作，无需先创建账号。想在电脑上排计划、进健身房后用手机接着记，可以再考虑连接自己的服务器。

对于经常出差的人，我更看重它的轮换计划。假设安排了 A、B、C 三套训练，周三临时加班，周五到健身房时接着做没完成的 B 就行。器械被占了，可以换上预先设好的备选动作，保留这个位置的组数和次数。用 Apple Watch 的人还能在手腕上勾掉一组、查看休息倒计时。

![单机训练、手机直连 WebDAV 备份和自建服务分别解决记录、恢复和多端访问问题](../../assets/images/opengym-workout-tracker-guide-fig-01.jpg)

如果只是担心手机丢了，项目还提供一条更轻便的路。手机可以把备份直接写进自己的 WebDAV 文件夹，中间不需要运行 openGym 服务。换句话说，想在电脑上编辑同一份计划，和想在换手机时找回上个月的记录，是两个不同的需求。

## 为什么同一天的晚练可能被跳过？

在设置里的 Data & backup 页面，选择 Import from another app。按导入说明，应用会识别来源，尝试匹配动作库，找不到的动作会成为自定义动作。写入之前，页面会列出训练场次、组数、匹配情况和重量单位。

真正决定开头那场晚练去留的是 import-csv.js 中的 mergeImport。它先收集当前档案里已经有训练的日期，再筛掉导入文件中落在这些日期的训练。这条路径没有逐组比较动作、重量和次数。

![周二早练已经存在，文件中的周二晚练被跳过，尚无记录的周三可以进入导入流程](../../assets/images/opengym-workout-tracker-guide-fig-02.jpg)

同一个文件不小心选两次，这个做法能省不少麻烦。但如果你在两个应用之间交替记录，**日期相同并不代表场次相同**。还要注意，代码比较的是导入前已经存在的日期。仅凭这段过滤逻辑，不能断言一个空档案会把同一文件里的早晚两场合成一场。

仓库还有一份容易混淆的测试文件 import-csv.twice.test.js。它描述的是两台设备各自导入同一份 CSV，随后同步时怎样避免出现双份训练和自定义动作。开头的例子涉及两场本来就不同的训练，两者需要分开核对。

### 搬家时值得抽查哪几天？

1. **新旧应用交接的那天。** 先保留原始导出文件，列出两边都有记录的日期。逐场对照开练时间和动作，缺的那场再手动补齐。
2. **有明确重量记录的一天。** 选一组自己记得很清楚的动作，核对公斤、磅和次数。数字看着眼熟，单位仍可能选错。
3. **用过自定义器械的一天。** 找一个自己起名的动作，看看新旧名称是否对应，避免以后的进步曲线分散到两个动作里。

## 备份里到底有什么？

| 想保留的内容 | 优先查看 | 容易忽略的地方 |
| --- | --- | --- |
| 方便用表格分析的训练和身体数据 | CSV | 无法代替整个个人档案 |
| 可恢复的个人档案 | JSON | 不带自定义照片和视频 |
| 档案和动作示范素材 | 带媒体的 ZIP | 需要单独选择带媒体的导出项 |
| 自建实例的所有用户 | 服务端 data 目录 | 含通行密钥相关数据，启用审计时还有登录记录 |

WebDAV 备份使用与普通 JSON 导出相同的格式。按文档，开启后在应用打开期间每天备份一次，也可以手动触发。文件按日期命名，保留最近 14 份。长期没打开应用，就不能假定每天都有新副本。换机前最好看一眼最后一次成功时间，另外导出带媒体的 ZIP。

![JSON、包含媒体的 ZIP 和自建服务器目录所覆盖的数据范围不同](../../assets/images/opengym-workout-tracker-guide-fig-03.jpg)

## 恢复旧备份，会覆盖今天刚记的训练吗？

导入指南把恢复备份概括为替换当前数据。这个版本的前端源码还给出了一种例外。恢复页面会检查设备或服务器上有没有备份里缺少的训练。发现冲突时，会列出受影响的场次，并提供替换、合并或取消三个选择。没有检测到这类冲突时，代码走的是确认替换流程。

所以，周日备份之后又练了两次，周三想恢复旧档案，先把周三的现状也导出一份。看到替换提示时，别指望下一屏一定还有合并按钮。即使有合并选项，也不要据此假设每一项设置和媒体都能自动解决冲突。

## 常见问题

### openGym 能从哪些应用迁入训练？

项目列出了 Strong、Hevy、FitNotes 等来源。具体要选哪种导出文件，建议按下方导入指南对应的应用和平台确认。本文讨论的日期过滤针对普通训练文件，不直接套用到体重或其他专用导入路径。

### 手机自己运行，AI 教练也一定在本地吗？

AI 教练默认关闭，基础训练记录不依赖它。开启后，数据去向取决于选择的服务商和端点。项目文档说明首次向服务商发送数据前会征求同意，使用前应看清接收方和数据类别。

### 可以先看界面再决定是否迁移吗？

项目提供带示例数据的网页演示。可以先看训练页、计划页和数据设置，再决定是否转移自己的记录。

## 项目与核对资料

项目仓库与官方网页演示

https://github.com/DuarteSantos8/openGym

https://opengym.ch/demo/

训练导入指南与对应过滤逻辑

https://github.com/DuarteSantos8/openGym/blob/1160bc003c7f568482331a089dcba18e6a472036/docs/DATA_IMPORTS.md

https://github.com/DuarteSantos8/openGym/blob/1160bc003c7f568482331a089dcba18e6a472036/frontend/src/lib/import-csv.js

恢复确认流程与 WebDAV 说明

https://github.com/DuarteSantos8/openGym/blob/1160bc003c7f568482331a089dcba18e6a472036/frontend/src/components/backup-restore.js

https://github.com/DuarteSantos8/openGym/blob/1160bc003c7f568482331a089dcba18e6a472036/docs/WEBDAV_BACKUP.md

Mycelium Protocol 静态核对了项目文档、源码和已有测试用例，未安装或运行应用，未导入个人数据、执行恢复或调用模型。封面来自 openGym 官方品牌素材，文中示例用于解释代码逻辑。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: You can log workouts and weight on a phone alone with openGym. Before moving from Strong, Hevy or FitNotes, compare dates in both apps. The regular workout file importer skips dates already occupied in the destination, even when the sessions are hours apart.

At seven on Tuesday morning, you try openGym and log a few sets of pull-ups. At six that evening, you use Strong as usual for an entire pressing session. Over the weekend you import the Strong history. Tuesday lights up on the calendar, but opening it reveals only the pull-ups.

This example follows the import code. A calendar can tell you how many days contain activity. To see whether every session made the trip, open a few of those days.

## Do you need a server to log a workout?

DuarteSantos8 maintains openGym, an open-source workout and body-weight tracker. The project documents standalone use on iPhone, iPad and Android without an account. A personal server becomes useful if you want to plan on a computer and log sets on a phone.

For frequent travelers, the rotation option stands out. With sessions A, B and C, missing Wednesday means you can pick up B on Friday. If a machine is occupied, a planned substitute keeps the slot’s sets and reps. Apple Watch users can check off sets and follow a rest countdown on the wrist.

![Standalone logging, WebDAV snapshots and a self-hosted instance serve different needs](../../assets/images/opengym-workout-tracker-guide-fig-01.jpg)

If losing a phone is the main concern, the device can write backups straight to a WebDAV folder without an openGym server. Editing the same plan on a laptop and recovering last month’s records on a replacement phone are separate requirements.

## Why might the evening workout disappear?

Under Settings → Data & backup, choose Import from another app. The guide describes matching exercise names to the library and creating custom exercises for unknown names. A preview shows workouts, sets, matches and units before writing.

The decisive step is mergeImport in import-csv.js. It collects dates that already contain workouts in the destination profile. It then filters incoming workouts against that set. This check does not compare individual exercises, weights or reps.

![Tuesday morning already exists, so Tuesday evening is skipped while Wednesday remains eligible](../../assets/images/opengym-workout-tracker-guide-fig-02.jpg)

That saves work if you accidentally select the same file twice. When two apps cover different sessions on the same day, it can hide a gap. The set of dates comes from the profile before import. This filter alone does not imply that two sessions in one file will collapse into one when imported into an empty profile.

The repository’s import-csv.twice.test.js covers a different scenario. Two devices independently import the same CSV and later sync. The test describes keeping one copy of each session and custom exercise. Tuesday’s example concerns distinct sessions that happen to share a date.

### Which dates should you inspect?

1. **The handover day.** Keep the original export. Compare start times and exercises on overlapping dates and manually enter any missing session.
2. **A day with a memorable load.** Check pounds, kilograms and reps against a set you remember. A familiar number can still have the wrong unit.
3. **A day with custom equipment.** Check how a personally named exercise was matched so future progress stays on one chart.

## What survives a backup?

| Goal | Format | Caveat |
| --- | --- | --- |
| Analyze workouts and body data | CSV | A spreadsheet covers only part of a profile |
| Restore a profile | JSON | Custom photos and videos are excluded |
| Keep exercise demonstrations | ZIP with media | Select the media export explicitly |
| Preserve every self-hosted account | Server data directory | Includes passkey records and login history if auditing is enabled |

WebDAV uses the ordinary JSON format. The documentation describes daily backups while the app is open, plus a manual option. It retains the latest 14 dated copies. Check the most recent successful write before changing phones and export media separately.

![The scope of JSON, ZIP with media and the server data directory](../../assets/images/opengym-workout-tracker-guide-fig-03.jpg)

## Could an old backup overwrite today’s workout?

The import guide describes restoring a backup as replacing current data. The frontend in this revision includes a conditional choice. It checks for workouts on the device or server that are missing from the backup. On conflict it shows the affected count and offers replacement, merging or cancellation. Without such a conflict, the code asks for confirmation to replace the data.

Suppose you trained twice after Sunday’s backup and want to restore it on Wednesday. Export Wednesday’s state first. A replacement prompt may be the last step. Even when merging is offered, the workout check alone makes no guarantee about every setting or media file.

## FAQ

### Which apps can I migrate from?

The project lists Strong, Hevy and FitNotes among its sources. Check the guide for the correct export on each platform. The date filter discussed here applies to ordinary workout files. Weight readings and specialized imports have their own rules.

### Does standalone mode keep the AI coach on the phone?

The optional coach is off by default. When enabled, its provider and endpoint determine where requests go. Review the recipient and data categories on the consent screen before sharing records.

### Can I see the interface before migrating?

The project provides a browser demo with sample data. Explore the workout, planning and data settings screens before moving personal records.

## Project and sources

Repository and browser demo

https://github.com/DuarteSantos8/openGym

https://opengym.ch/demo/

Import guide and workout filter

https://github.com/DuarteSantos8/openGym/blob/1160bc003c7f568482331a089dcba18e6a472036/docs/DATA_IMPORTS.md

https://github.com/DuarteSantos8/openGym/blob/1160bc003c7f568482331a089dcba18e6a472036/frontend/src/lib/import-csv.js

Restore confirmation and WebDAV guide

https://github.com/DuarteSantos8/openGym/blob/1160bc003c7f568482331a089dcba18e6a472036/frontend/src/components/backup-restore.js

https://github.com/DuarteSantos8/openGym/blob/1160bc003c7f568482331a089dcba18e6a472036/docs/WEBDAV_BACKUP.md

Mycelium Protocol reviewed documentation, source and existing test cases only. We did not install or run the app, import data, restore a backup or invoke a model. The cover comes from the official openGym brand kit. Examples illustrate the code paths.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
