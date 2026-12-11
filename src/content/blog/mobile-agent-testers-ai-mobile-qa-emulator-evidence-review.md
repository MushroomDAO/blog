---
title: "mobile-agent-testers：20种环境找漏洞，怎样验收"
titleEn: "Mobile Agent Testers: What 20 Device Profiles Actually Prove"
description: "mobile-agent-testers 用 Claude Code 在 iOS 与 Android 模拟器中做探索测试。本文核对默认四角色与二十环境矩阵、并发上限和报告证据，运行离线测试，区分发现候选问题、人工复现与 Android 回归重放。"
descriptionEn: "Audit mobile-agent-testers: emulator personas, job concurrency, reported bugs, offline checks and Android replay, with clear limits on cost and QA coverage."
wechatTitle: "20个AI测试员，怎样验收它们找的漏洞"
wechatDigest: "核对模拟器矩阵、并发与报告证据，把探索发现和确定性回归分开。"
pubDate: "2026-12-11"
updatedDate: "2026-12-11"
category: "Tech-News"
tags: ["AI", "Open Source", "Testing", "Mobile", "Claude Code"]
heroImage: "../../assets/images/mobile-agent-testers-ai-mobile-qa-emulator-evidence-review-banner.jpg"
lastPublishedAt: "2026-12-11T09:28:20Z"
---

> **一句话结论**：mobile-agent-testers 把手机模拟环境、人物任务和 Claude Code 组合成探索式测试；20 是一轮可选的环境任务数，报告仍需复现，不能当成 20 台实体手机同时完成的验收证明。

mobile-agent-testers 让 AI 打开 App、点击、输入、切换页面，再用截图说明哪里卡住了。官方仓库是 pierridotite/mobile-agent-testers，采用 MIT 许可；本文固定 2026 年 12 月 11 日核对的提交 918aa668810769d9599bd7635e5faf9ee4d4f146。

封面采用作者公开的 LocalSend 演示拼图。本次验证的是源码、设备矩阵与离线工具，没有替用户的 App 启动二十个环境，也没有调用模型跑一轮探索测试。

## “20 台手机同时测”应怎样理解？

每个测试员对应一个 Claude Code 会话，以及 GitHub Actions 上的 Android emulator 或 iOS Simulator。角色带有目标、语言、字体、深浅主题等参数，例如大字号阅读、阿拉伯语布局或小屏输入。它们是可执行的环境差异，加上一段人物与任务提示，不是二十位真实用户，也不是二十种不同实体机型。

| 说法 | 固定版本里的实际配置 |
| --- | --- |
| 默认开二十个测试员 | 默认是 Android anna、malik，加 iOS clara、jonas，共四个 |
| 选择全部角色 | Android 十个、iOS 十个，共二十个环境任务 |
| 二十个任务同刻启动 | Android job 的 max-parallel 为 10，iOS 为 5，还受账户配额与 runner 排队影响 |
| 每台都是独立型号 | 部分角色使用同型号但不同字体、主题或语言，也包含平板 |

因此，更准确的价值是“一轮覆盖多种可观察的使用条件”。并行矩阵可以减少串行等待，却不能省略构建、启动模拟器和排队，更不能用角色数量代替真实硬件兼容性覆盖率。

![小M给多个模拟环境分发不同任务，队列仍按并发槽位启动](../../assets/images/mobile-agent-testers-ai-mobile-qa-emulator-evidence-review-fig-01.png)

## 不写测试脚本，哪些工作还要做？

它省掉的是逐步编写点击路径的工作。你仍要提供可以构建或安装的 App、标识符、测试目标、所需凭证和可用测试账号。仓库包含多种框架的构建适配，但“有适配脚本”不代表任意项目的签名、依赖和登录流程都会自动成功。

Agent 根据 brief 和当前截图选择操作，适合寻找大字体溢出、遮挡、缺失翻译、令人困惑的状态和意料之外的流程。这种探索每次可能走不同路径；一次没报错，不能证明业务规则正确或关键流程没有回归。

建议把“扮演首次使用者”收窄成可验收任务。例如：创建一个事项，修改文字，重启后确认仍存在；不要只写“全面测试一下”。任务、允许使用的数据和什么算失败，需要先说清楚。角色的年龄或职业提示可以激发不同探索方向，但不等于经过真人研究验证的行为模型。

## 作者的 46 个问题，证据有多强？

仓库公开了 2026 年 11 月 18 日的 LocalSend 案例：十个 Android 环境、十个 iOS 环境，覆盖十四种语言。作者记录 103 条报告，人工归为 46 组问题，另外排除了两组测试环境伪影；总耗时 69 分钟，模型用量成本 4.62 美元。

我们核对了仓库中的原始 JSON 与问题表：二十个 agent 的报告条数合计为 103，表中有 46 组，只有 8 组标记 checked。这些是作者公开记录的内部一致性，不能写成我们独立确认了 46 个缺陷，更不是检出率或准确率指标。

截图能支持“按钮被遮住”这类观察；“发送一直没有完成”还需要核对网络、测试服务和对端是否具备预期条件。多个角色重复报告同一现象，也不自动增加独立证据强度。真正的验收链应是：保留截图和操作路径，归并候选，人工复现，确定预期，再补回归检查。

![小M把多张候选报告交给人工复现，再把确认问题收进回归集合](../../assets/images/mobile-agent-testers-ai-mobile-qa-emulator-evidence-review-fig-02.png)

## 我们本地验证了什么？

本次使用 Python 3.12 执行上游现有离线测试：共运行 313 项，307 项通过，6 项跳过。它们使用固定数据、命令替身等方式检查矩阵、报告、加密产物和相关工具，不需要真实手机或模型。这个结果不能当作 App 在二十种环境里的测试结果。

另外直接运行 scripts/matrix.py 的七种输入，保存实际输出：

| 检查 | 结果 |
| --- | --- |
| Android / iOS 各选 all | 分别生成十条环境配置 |
| 两个平台各选默认双角色 | 分别生成两条，共四条 |
| iOS 选 none | 生成空矩阵 |
| 把 iOS 角色放进 Android 列表 | 非零退出，拒绝错误平台 |
| 不存在的角色 ID | 非零退出，拒绝未知角色 |

同一份源码的 persona 数据另外包含四个 web 角色，不能把它们悄悄混进“二十台手机”的统计。我们没有触发 GitHub Actions、运行模拟器、调用付费模型，也没有复测作者案例的速度、价格或缺陷真实性。

## 怎样把探索路径变成回归测试？

项目的 Android 工具会记录操作路径，再通过 Explore-Compile-Replay（ECR）与 Maestro 做无模型重放。这里有一个必须保留的区别：路径只说明“能走到这里”，检查项才说明“业务结果符合预期”。

源码说明初始 trace 还没有 checks。只重放点击路径，可能只在找不到按钮时失败，却无法判断错误金额、丢失数据或错误状态。项目允许在地图上增加检查，让重放区分 bug 与 fixed；这一步仍需要明确预期。

固定版本的这条 ECR 重放路径是 Android-only，不能外推为 iOS 已有同等能力。App 换文案、初始数据随机变化，或重放没有清空状态，都可能影响定位和结果。归档时应同时记录 App 构建、设备配置、trace 与检查项，而不是只留一张绿色截图。

![小M将探索路线变成带验收条件的回归轨道，路径抵达不等于结果正确](../../assets/images/mobile-agent-testers-ai-mobile-qa-emulator-evidence-review-fig-03.png)

## 首次接入应该从哪里开始？

先用项目自带 demo 验证安装与收集链路，再换自己的 App。官方模板的起步命令如下；它们会创建仓库、配置密钥并触发 CI，本文只提供操作指南，没有代为执行：

```bash
gh repo create my-testers --public --template pierridotite/mobile-agent-testers --clone
cd my-testers
./setup.sh
gh workflow run agent-testers.yml
bash scripts/collect.sh <run-id>
```

示例创建的是公开 demo 仓库。私有 App 应使用私有工作流仓库，并按文档配置只读 SOURCE_REPO_TOKEN 或提供预构建包。

这默认是四角色 demo。对自己的 App，可以先缩到一个平台的两个角色，验证构建、登录和报告收集，再扩充环境：

```bash
gh workflow run agent-testers.yml \
  -f source_repo=OWNER/APP \
  -f app_dir=. \
  -f app_id=com.example.app \
  -f android_personas=anna,malik \
  -f ios_personas=none
```

示例假设 App 位于仓库根目录，因此显式设置 app_dir=.，避免沿用 demo-app 默认值。OWNER/APP 和 App ID 需要替换；项目位于子目录或需要特定构建参数时，再按 configuration 文档设置。收集报告后，先审阅原始截图与路径，再选择适合自动回归的检查，不要一开始把所有模型报告直接发成团队缺陷单。

## 免费、隐私和覆盖率应该怎样算？

GitHub 官方计费文档说明，公开仓库的标准 GitHub-hosted runner 计算用量免费；大型 runner、私有仓库用量和产物存储有各自条件。模型调用仍有成本。作者案例的 4.62 美元是那一轮模型用量记录，不是你这次测试的总价或报价。README 中“私库 macOS 分钟十倍”等说法也应结合 GitHub 当前计费文档理解，不应当作永久费率。

工具在上传前加密测试产物，私钥用于本机解密。但 Agent 要读取画面并调用你选择的模型服务，产物加密不等于推理全程离线。模型分组、Webhook 通知和创建 issue 又是另外的可选动作，不能把所有报告处理都理解为默认本地、默认零调用。

我的建议是把它放在发布前探索与问题分流的位置：先找传统脚本可能没覆盖的异常，再由人确认并转换成有断言的回归测试。模型探索扩大的是观察入口，确定性测试守住的是已经确认的规则；二者配合，比用“无需脚本”替代整个 QA 流程更有实际价值。

## 常见问题

### 它真的能同时调用二十台实体手机吗？

当前官方工作流用 iOS Simulator 与 Android emulator。全部移动角色是二十个环境任务；默认四个，实际并发还受固定工作流上限和 runner 可用性影响，不是实体设备农场。

### 不写脚本是否意味着没有测试准备？

不是。你仍需提供可安装构建、任务目标、测试数据和账号。Agent 自选操作路径，报告也需要人工复现与预期判断，不能以一次探索替代固定回归测试。

### 报告或重放通过，能否证明 App 没有缺陷？

不能。探索只覆盖走过的路径，报告可能误判或重复。重放还需要明确检查项；固定版本的 ECR 路径目前只覆盖 Android，不构成跨平台完整验收。

来源：

https://github.com/pierridotite/mobile-agent-testers

https://github.com/pierridotite/mobile-agent-testers/tree/918aa668810769d9599bd7635e5faf9ee4d4f146

https://github.com/pierridotite/mobile-agent-testers/blob/918aa668810769d9599bd7635e5faf9ee4d4f146/docs/runs/localsend-20.md

https://github.com/pierridotite/mobile-agent-testers/blob/918aa668810769d9599bd7635e5faf9ee4d4f146/docs/replay.md

https://docs.github.com/en/billing/concepts/product-billing/github-actions

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: mobile-agent-testers combines emulator profiles, persona goals and Claude Code for exploratory QA. Twenty is the optional mobile job count, not proof that twenty physical phones ran simultaneously or that every reported issue is confirmed.

The tool opens an app, taps, types and navigates, then reports friction with screenshots. The official repository is pierridotite/mobile-agent-testers, licensed under MIT. We inspected commit 918aa668810769d9599bd7635e5faf9ee4d4f146 on December 11, 2026.

The cover uses the author's public LocalSend demonstration collage. Our work here was a source and offline-tool audit, not a twenty-device test of your app.

## What do the twenty phones represent?

Each tester is a Claude Code session paired with an Android emulator or iOS Simulator on GitHub Actions. Personas combine goals with settings such as language, text size and theme. These are configured environments and behavioral prompts, not human research participants or twenty distinct physical handset models.

| Claim | Pinned implementation |
| --- | --- |
| Twenty testers by default | Two Android plus two iOS personas |
| Select all mobile personas | Ten Android and ten iOS jobs |
| All twenty start together | Android max-parallel is 10; iOS is 5, with further account and queue limits |
| Twenty different hardware models | Some personas share a model with different settings; tablets are included |

The useful promise is broader environmental coverage in one run. Parallel jobs still incur build, simulator startup and scheduling time.

![Little M distributes tasks across emulator profiles while concurrency slots control starts](../../assets/images/mobile-agent-testers-ai-mobile-qa-emulator-evidence-review-fig-01.png)

## What does scriptless testing still require?

It removes the need to specify every tap in advance. You still need an installable app, identifiers, a task, test data and any required credentials. Build adapters do not guarantee every application's signing, dependencies or authentication flow will work unchanged.

Exploration can expose large-text overflow, occlusion, missing translations and confusing states. Paths vary between runs. A clean report is not proof of correct business logic or regression coverage.

Give the agent an assessable goal, such as creating an item, editing it and confirming persistence after relaunch. A demographic persona can suggest exploration directions; it is not a validated substitute for observing real users.

## How strong is the LocalSend evidence?

The author's November 18, 2026 record describes twenty emulator/simulator profiles in fourteen languages: 103 reports, manually grouped into 46 issue groups, with two artifact groups set aside. It records 69 minutes including builds and USD4.62 in model usage.

We checked that the twenty agents' report counts sum to 103 and that the table contains 46 groups. Only eight groups are marked checked. This is consistency checking of the author's records, not independent confirmation of 46 defects or a measured detection rate.

A screenshot can support an observation about a hidden control. A stalled network operation also requires checking the backend, peer and environment assumptions. Duplicate reports are not automatically independent corroboration. Preserve evidence, group candidates, reproduce them, establish expected behavior and then add regression checks.

![Little M sends candidate findings through human reproduction before promoting them into regressions](../../assets/images/mobile-agent-testers-ai-mobile-qa-emulator-evidence-review-fig-02.png)

## What did we run locally?

We ran the existing offline suite with Python 3.12: 313 tests ran, with 307 passing and six skipped. The suite uses fixtures and command substitutes to check infrastructure such as matrices, reports and encrypted artifacts. It does not demonstrate an app working on twenty phones.

Seven direct matrix CLI cases confirmed ten rows per platform for all, two per platform for the defaults, an empty iOS matrix for none, and nonzero exits for an unknown persona or an iOS persona placed in Android's list. The persona file also has four web profiles, outside the twenty mobile jobs.

We did not trigger GitHub Actions, start emulators, call paid models or reproduce the author's timing, cost or defects.

## When does exploration become regression coverage?

Android tooling records actions as Explore-Compile-Replay traces and uses Maestro for model-free replay. A path says where the agent went; assertions say whether the result was correct.

The trace generator explicitly starts without checks. Replaying navigation may fail when a button disappears yet miss an incorrect amount or lost data. The project lets you add checks through its map, but expected outcomes must still be defined.

This ECR replay path is Android-only at the inspected revision. Changed labels, random initial data and incomplete resets can affect replay. Keep the app build, device profile, trace and checks together when interpreting a result.

![Little M turns an exploration path into a regression route with explicit expected outcomes](../../assets/images/mobile-agent-testers-ai-mobile-qa-emulator-evidence-review-fig-03.png)

## How should you start?

First use the bundled demo to validate setup and result collection. These official starter commands create a repository, configure credentials and trigger CI; we did not execute them:

```bash
gh repo create my-testers --public --template pierridotite/mobile-agent-testers --clone
cd my-testers
./setup.sh
gh workflow run agent-testers.yml
bash scripts/collect.sh <run-id>
```

The example creates a public demo repository. For a private app, use a private workflow repository and configure the documented read-only SOURCE_REPO_TOKEN or supply prebuilt artifacts.

That is the four-persona demo. For your app, start with two personas on one platform before increasing coverage:

```bash
gh workflow run agent-testers.yml \
  -f source_repo=OWNER/APP \
  -f app_dir=. \
  -f app_id=com.example.app \
  -f android_personas=anna,malik \
  -f ios_personas=none
```

This example assumes the app is at the repository root: app_dir=. overrides the demo-app default. Replace the repository and app identifier. Set the app subdirectory and build arguments as needed using the configuration guide. Review screenshots and paths before turning findings into team issues.

## What should you count as cost and coverage?

GitHub's current billing documentation makes standard hosted runner compute free for public repositories. Larger runners, private repository usage and artifact storage have separate conditions. Model usage remains a cost; the author's USD4.62 is a historical model-use record, not a quote for your run. Interpret the project's older private-macOS minute multiplier against current GitHub billing documentation.

Encrypting artifacts before upload does not make inference offline: the agent still reads screens through the selected model service. Optional grouping, webhooks and issue creation introduce additional data flows or calls; they should not be mistaken for the default local collection path.

Use the tool for exploratory discovery and triage before a release, then convert confirmed cases into explicit regressions. Exploration broadens observations; deterministic checks preserve already-agreed rules.

## FAQ

### Does it control twenty physical phones simultaneously?

The standard workflow uses emulators and simulators. All mobile personas create twenty jobs, while the default is four. Fixed workflow caps and runner availability determine actual concurrency.

### Does scriptless mean no preparation?

No. You still provide a working build, task, test data and accounts. Agents select their paths, while people establish expected behavior and reproduce candidates.

### Can a clean report or replay prove the app is defect-free?

No. Exploration covers visited paths, and reports can be mistaken or duplicated. Replay requires assertions; the inspected ECR path is currently Android-only.

Sources:

https://github.com/pierridotite/mobile-agent-testers

https://github.com/pierridotite/mobile-agent-testers/tree/918aa668810769d9599bd7635e5faf9ee4d4f146

https://github.com/pierridotite/mobile-agent-testers/blob/918aa668810769d9599bd7635e5faf9ee4d4f146/docs/runs/localsend-20.md

https://github.com/pierridotite/mobile-agent-testers/blob/918aa668810769d9599bd7635e5faf9ee4d4f146/docs/replay.md

https://docs.github.com/en/billing/concepts/product-billing/github-actions

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
