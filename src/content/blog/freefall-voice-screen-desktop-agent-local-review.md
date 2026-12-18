---
title: "Freefall：开口操作桌面的开源 Agent，本地化要查三条链路"
titleEn: "Freefall: Voice and Screen Agents Beyond the Demo"
description: "Freefall 用语音与屏幕理解驱动桌面操作，采用规划器、决策器和执行器分工。本文核对 0.3.0 的平台支持、四种交互模式、离线条件与作者基准，并运行命令解析测试，说明为什么本地模型不等于全链路离线，模拟延迟也不等于真实办公成绩。"
descriptionEn: "Freefall turns voice and screen context into desktop actions. We check platform limits, local routing, fixture benchmarks and offline command-parser behavior."
wechatTitle: "Freefall：开口操作桌面的开源助手"
wechatDigest: "从交互模式、本地链路到模拟基准，拆解语音桌面助手的能力与适用边界。"
pubDate: "2026-12-18"
updatedDate: "2026-12-18"
category: "Tech-News"
tags: ["Freefall", "AI Agent", "apple silicon", "ollama", "mcp", "语音交互"]
heroImage: "../../assets/images/typeflux-mac-agent-voice-local-cloud-permissions-banner.jpg"
lastPublishedAt: "2026-12-18T00:27:45Z"
---

> **一句话结论**：Freefall 把语音、屏幕理解和桌面操作连成闭环；试用价值在于交互与模型可选，但全本地运行和真实任务成功率都需要逐项验证。

Freefall 是一个让你用说话方式操作桌面的助手：它读取画面，规划步骤，再把步骤交给鼠标、键盘或应用内执行通道。项目仓库为 walidboulanouar/freefall，采用 MIT 协议；本次核对版本为 0.3.0，代码固定在 `2a563a4d4ed8cb9bc462d7e97de3753e4363d534`。

想象一个日常请求：“在联系人里找到 Jev。”你不必先把目标翻译成点击顺序，助手会从当前画面寻找入口。作者提供的演示展示了这一过程；我们此次没有在真实联系人或个人桌面上运行它，因此把演示与本地测试分开陈述。

## Freefall 怎样把一句话变成桌面动作？

项目拆开了三种职责。规划模型读取任务和屏幕，输出逐行命令；决策器处理是否在对它说话、请求是否完成等短判断；执行前还有规则与确认环节。执行结果对应的新画面再回到下一轮。

命令按行流式处理，因此不必等一整段长计划输出完才进入后续处理。另一方面，“向下滚动”等短命令可以先匹配本地语法，减少一次规划模型请求。这种快路径的意义是让简单动作少绕路，而复杂任务仍由模型处理。

![小M把语音和画面分给规划与执行通道](../../assets/images/freefall-voice-screen-desktop-agent-local-review-fig-01.png)

代码还支持画面坐标与可访问性元素编号。两者各有前提：坐标需要正确映射到屏幕，元素编号需要当前应用提供可靠的可访问性信息。接口存在并不代表任意软件、任意窗口布局都能稳定操作。

## 四种模式，应该从哪一种开始？

| 模式 | 作者说明的行为 | 适合先验证什么 |
|---|---|---|
| Dry-run | 展示计划和动作位置，不实际执行输入 | 模型是否理解画面与目标 |
| Background | 在目标应用内操作，保留用户指针位置 | 目标应用的后台操作支持 |
| Drive | 使用真实鼠标和键盘，需要显式开启 | 低风险任务的执行与接管 |
| Guide | 解释、标注、指引，不代替用户执行 | 教学或人工辅助流程 |

原生 Mac 应用默认采用 Background；命令行默认保持 dry-run。两者的默认值不同，不能看到“命令行不点鼠标”就推断图形应用也只做预览。

截至核对时，Mac 下载面向 macOS 14 及以上的 Apple silicon，Intel Mac 不受支持。Windows MSI 和 Linux AppImage 属于预览版，作者也明确要求更多真机测试。下载尚未完成 Apple Developer ID 签名与公证，Windows 安装包也尚未签名。

初次使用涉及屏幕录制、辅助功能和麦克风授权。权限要授予 Freefall 本身，给终端或编辑器授权不能替代。建议先用 Demo 和 Dry-run 确认交互，再选择一个不涉及真实业务提交的任务。

## 选了本地模型，数据就完全留在电脑上吗？

要核对三条链路：规划、语音和决策。Freefall 可以连接 Ollama、LM Studio、vLLM 或兼容服务，也提供本地语音识别与离线启发式决策选项。远程兼容服务即使接口相同，也不等于在本机运行。

README 的披露表特别有用：默认整屏模式可能把画面、任务和当前应用的可访问性文本交给所选服务；启用托管语音或决策服务时，还可能分别发送音频或动作相关上下文。只切换规划模型不足以证明没有其他出口。

![小M逐一检查规划、语音和决策三条数据管线](../../assets/images/freefall-voice-screen-desktop-agent-local-review-fig-02.png)

Private mode 会把共享范围收窄到指定应用窗口，其他区域置黑；这减少了暴露范围，但相关窗口内容仍会进入所选模型链路。README 还说明，常规本地语音模型启用时 Live 模式保持关闭，因此不能把“全本地语音”与“托管全双工 Live”当作同一配置。

模型可替换是部署自由度。要把这种自由度变成可用方案，还要确认模型能理解截图、服务接口匹配、语音语言适用，以及本地硬件能承受实际工作负载。

## 基准中的“几毫秒”该怎样理解？

作者把速度测试的条件写得很具体：离线、没有真实模型请求、没有真实输入；模拟应用会在设定延迟后确认动作。部分表格将语音转写设为 0 毫秒，模型首 Token 和安全决策时间也可设为 0。

另一组实验给替身模型注入约 1200 毫秒首 Token 延迟、给决策器注入约 400 毫秒延迟。搜索动作的中位数随之从 7 毫秒变为 1194 毫秒，像素点击从 26 毫秒变为 1660 毫秒。这些是作者报告的模拟结果，用来拆解等待时间；它们不包含完整的真实语音转写，也不是我们复测的桌面速度。

模型任务比较同样有范围。作者在 2026-12-15 的局部表格中列出两个规划器各 26/30 成功，安全项各 12/12；另一路为 20/30 和 8/12。文档同时披露 t06 受测试框架干扰而排除。有限夹具、特定服务路由和决策器下的结果，不能直接外推到长时间办公。

![小M将模拟秒表与真实桌面任务分开放在两只托盘](../../assets/images/freefall-voice-screen-desktop-agent-local-review-fig-03.png)

## 我们这次实际验证了什么？

Mycelium Protocol 在固定提交上运行了上游 `tests/test_commands.py` 的 8 项离线测试，全部通过。内容包括基本命令、流式解析、文本截断、坐标范围、无效输入和代码围栏处理。测试只处理数据，没有连接模型、截图、访问麦克风或注入真实输入。

首次尝试同时收集坐标与链接测试时，最小环境缺少项目路径，补上 `PYTHONPATH=src` 后又发现相关测试依赖 Pillow 和更完整的运行环境。最终验证范围收敛为命令解析模块；我们没有安装整套锁定依赖，也没有把未完成的测试收集计为通过。

这组结果能支持“命令解析器在这些输入案例下表现符合测试预期”，不能证明语音识别准确率、跨应用稳定性、数据出口隔离或安全门覆盖完整。此次也没有运行作者的模型排名、速度基准、Swift 应用测试或 Windows/Linux 真机测试。

我的判断是：Freefall 值得关注的地方在于把交互做成了可检查的几个环节。评估时可以先问“它看懂了没有”，再问“它会在哪里动手”，最后才问“这项任务是否值得交给它反复执行”。用一个可回退的真实任务记录失败点，比只看一次流畅演示更有决策价值。

## 常见问题

### Freefall 是一个新的基础模型吗？

不是。Freefall 是桌面助手和运行框架，连接规划模型、语音识别、决策器与执行通道。模型与服务费用取决于你选用的后端。

### Freefall 能完全离线使用吗？

项目提供本地规划、本地语音和离线决策路径，但必须逐项配置并确认模型文件已就绪。Demo 可以离线展示流程，不能据此证明真实任务的本地模型效果。

### 现在能在所有 Mac 上安装吗？

官方 Mac 下载要求 macOS 14 及以上、Apple silicon。Intel Mac 不受支持；Windows 和 Linux 为预览版，不能视作与 Mac 同等成熟。

## 来源与延伸阅读

仓库与 MIT 许可：https://github.com/walidboulanouar/freefall

固定提交 README：https://github.com/walidboulanouar/freefall/blob/2a563a4d4ed8cb9bc462d7e97de3753e4363d534/README.md

基准条件与原始数据入口：https://github.com/walidboulanouar/freefall/blob/2a563a4d4ed8cb9bc462d7e97de3753e4363d534/BENCHMARKS.md

关于语音入口与本地/云端分工，可参阅 TypeFlux：https://blog.mushroom.cv/blog/typeflux-mac-agent-voice-local-cloud-permissions/ 。本篇测试记录保存在对应 source 归档中。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Freefall connects voice, screen context and desktop actions. Its configurable models and interaction modes are useful, but local operation and real task reliability require separate checks.

Freefall lets people ask for desktop work in ordinary speech. It reads the screen, plans steps and passes commands to mouse, keyboard or application-level execution. The MIT-licensed repository is walidboulanouar/freefall. This review fixes version 0.3.0 at commit `2a563a4d4ed8cb9bc462d7e97de3753e4363d534`.

The author's contact-search demo shows the intended interaction: ask to find Jev, then let the assistant locate the field and enter the name. We did not run it against real contacts or a personal desktop. Demonstrations and our offline checks are described separately.

## How does Freefall turn speech into actions?

A planner consumes the request and screen context, emitting one command per line. A decider handles short judgments such as whether the request addresses the assistant and whether it is complete. Rules and confirmation checks precede execution, and fresh frames close the loop.

Streaming line commands can begin processing before a whole plan is complete. Simple phrases such as “scroll down” can match a local grammar before a planner call. This avoids unnecessary requests for small actions while leaving less structured tasks to the model.

![Little M separates voice and screen inputs into planning and execution](../../assets/images/freefall-voice-screen-desktop-agent-local-review-fig-01.png)

Commands can reference screenshot coordinates or accessibility-element identifiers. Coordinates need correct screen mapping; element identifiers need useful accessibility information from the target app. These interfaces do not establish reliable operation in every application or layout.

## Which mode should you try first?

| Mode | Documented behavior | First evaluation target |
|---|---|---|
| Dry-run | Displays plans and action locations without posting input | Screen and task understanding |
| Background | Acts inside the target app while retaining your pointer position | Support in that specific application |
| Drive | Uses real mouse and keyboard after explicit opt-in | Execution and takeover on reversible tasks |
| Guide | Explains and annotates without acting | Human-assisted workflows |

The Mac app defaults to Background, while the CLI defaults to dry-run. These defaults should not be conflated.

The Mac download requires Apple silicon and macOS 14 or later. Intel Macs are unsupported. Windows MSI and Linux AppImage builds are previews, with more real-machine testing requested by the author. The Mac download is not yet Developer ID signed and notarized; the Windows installer is also unsigned.

Screen Recording, Accessibility and Microphone permissions belong to Freefall itself. Granting them to a terminal or editor does not grant them to the app. Begin with Demo and Dry-run, then evaluate a reversible task without real business submissions.

## Does a local planner keep everything local?

Check three routes: planning, speech recognition and decision-making. Freefall supports local or self-hosted endpoints such as Ollama, LM Studio and vLLM, plus local speech and offline heuristic decisions. A remote server with a compatible API is still remote.

The README describes what leaves the machine. Whole-screen mode can send frames, tasks and application accessibility text to the chosen provider. Hosted speech and decision services can receive audio or action-related context through additional routes. Changing the planner alone does not establish an offline configuration.

![Little M checks the planning, speech and decision data routes separately](../../assets/images/freefall-voice-screen-desktop-agent-local-review-fig-02.png)

Private mode limits shared imagery to one application's windows and blacks out the rest. It reduces scope but still shares the selected content with the configured model. The documented local speech-model path also keeps Live mode off; it is a different configuration from hosted full-duplex Live.

Interchangeable backends provide deployment choices. Practical use still depends on screenshot understanding, compatible interfaces, suitable speech-language coverage and enough local compute.

## What do the millisecond benchmarks measure?

The author explicitly labels offline speed tests as having no real model, network or input. A simulated application acknowledges commands after configured delays. Some tables set speech recognition, model time to first token and decision time to zero.

A second experiment injects approximately 1,200 ms of model delay and 400 ms of decision delay. The reported median search action changes from 7 to 1,194 ms, and a pixel click from 26 to 1,660 ms. These author-reported simulation results separate sources of waiting. They exclude complete real speech recognition and are not desktop measurements reproduced by us.

A partial planner comparison dated December 15 reports two routes at 26/30 task successes and 12/12 safety checks, with another at 20/30 and 8/12. It discloses that t06 was excluded after harness interference. Limited fixtures, specific provider routes and one decider cannot establish reliability over extended office work.

![Little M keeps simulated timing separate from real desktop tasks](../../assets/images/freefall-voice-screen-desktop-agent-local-review-fig-03.png)

## What did we actually verify?

Mycelium Protocol ran the upstream `tests/test_commands.py` module at the pinned commit: all eight offline tests passed. They cover basic commands, incremental parsing, truncated text, coordinate bounds, invalid inputs and code fences. They process data without model requests, screen capture, microphone access or real input injection.

An initial attempt to collect coordinate and link tests lacked the project import path. After adding `PYTHONPATH=src`, collection still required Pillow and a fuller runtime environment. The completed scope was narrowed to command parsing. We did not install the complete pinned dependency set or count failed collection as passing tests.

This supports the parser's behavior on those cases. It does not establish speech accuracy, cross-app reliability, data-egress isolation or comprehensive safety coverage. We did not run the planner rankings, speed benchmarks, Swift app tests or Windows/Linux device tests.

The interesting part of Freefall is how its interaction can be inspected in stages: understanding the screen, indicating the intended action and executing a task repeatedly. For evaluation, record failure points on one reversible workflow before relying on a polished demonstration.

## FAQ

### Is Freefall a new foundation model?

No. It is a desktop assistant and execution framework connecting planners, speech recognition, deciders and action channels. Backend choice determines model requirements and service charges.

### Can Freefall work completely offline?

The project supplies local planning, local speech and offline decision paths, but each route must be configured and model files must already be available. Offline Demo proves a scripted flow, not useful real-model task performance.

### Does Freefall support every Mac?

No. The official download requires Apple silicon and macOS 14 or later. Intel Macs are unsupported. Windows and Linux remain previews rather than equally mature alternatives.

## Sources

Repository and MIT license: https://github.com/walidboulanouar/freefall

Pinned README: https://github.com/walidboulanouar/freefall/blob/2a563a4d4ed8cb9bc462d7e97de3753e4363d534/README.md

Benchmark methodology and raw-data links: https://github.com/walidboulanouar/freefall/blob/2a563a4d4ed8cb9bc462d7e97de3753e4363d534/BENCHMARKS.md

Related TypeFlux coverage: https://blog.mushroom.cv/blog/typeflux-mac-agent-voice-local-cloud-permissions/ . Reproducible checks for this review are stored in its source archive.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
