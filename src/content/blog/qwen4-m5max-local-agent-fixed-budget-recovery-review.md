---
title: "Qwen4本地Agent：固定预算续写与工具去重"
titleEn: "Qwen4 Local Agent: Fixed-Budget Recovery and Replay Guards"
description: "Qwen4 M5 Max Local Agent为指定oMLX与Qwen Code提供原生视频和定额续写补丁，围绕本地Agent的中断恢复与重复工具操作组织部署。本文核对源码，完成配置与十项组件检查，区分作者吞吐、缓存和交付统计口径，并说明模型权重、官方应用、代码执行授权及完整实机验证仍需单独准备。"
descriptionEn: "Qwen4 M5 Max Local Agent patches native video and fixed-budget recovery. We check pinned sources, isolated guards, cache claims and deployment prerequisites."
wechatTitle: "Qwen4本地Agent：续写怎样避免重复操作"
wechatDigest: "原配置检查与十项隔离检查通过；分清定额续写、工具回执和作者的M5 Max测量。"
pubDate: "2026-12-08"
updatedDate: "2026-12-08"
category: "Tech-News"
tags: ["Qwen4", "oMLX", "Qwen Code", "本地部署", "AI编程", "开源"]
heroImage: "../../assets/images/qwen4-m5max-local-agent-fixed-budget-recovery-review-banner.jpg"
lastPublishedAt: "2026-12-08T13:59:35Z"
---

> **一句话结论**：Qwen4 M5 Max Local Agent是固定版本的本地部署补丁预览，重点是原生视频、输出用尽后的有限续写，以及续写期间识别已执行工具；它没有打包模型或官方应用，也没有提供跨进程“恰好执行一次”的保证。

## 完整仓库地址与项目定位是什么？

素材里的空格把 `Local-Agent` 拆开，自动提取出的短地址返回404。补全为作者实际仓库后，Jina Reader与GitHub正文均可读取：

https://github.com/t64c6d7mc5-debug/Qwen4-M5Max-Local-Agent

本次核对固定提交 `cf335c765cabcd1f3d57ed5d850af28b28617ab9`，日期为2026年12月8日。根许可证是Apache-2.0；第三方组件仍保留各自条款。仓库明确标注v0.1.0-alpha，生产评估状态为PARTIAL。

它把oMLX 0.8.5、Qwen Code 0.29.4和固定版本的 `Qwen4-35B-A3B-oQ8e-mtp` 组织成一套可隔离部署的配置与补丁。模型实现和量化来自上游；本仓库的工作集中在接入、恢复和部署约束，不能把项目名称理解成新训练的模型。

作者指定的参考设备为M5 Max、40核GPU、64 GB统一内存。以下涉及速度、缓存与长时间工作的数字均来自作者报告，本次没有在这台设备上复测。

## 固定16,384输出预算，为什么还需要续写补丁？

配置把单次请求的输出预算设为16,384 tokens，同时开启 `xhigh` 与 `preserve_thinking`。一次复杂任务可能在思考阶段就接近预算上限，服务端返回 `finish_reason=length`；客户端若没有合适的恢复路径，已经完成一半的任务仍会停在那里。

这份补丁尝试复用客户端已有的续写机制：保持每次请求的固定预算，保留用于接续的思考内容，并在工具执行或上下文压缩之后继续处理任务。它不是把单次输出额度偷偷调大，也不是无限执行。源码中自动续写尝试有上限，耗尽后会明确报错并保留部分进度，等待后续处理。

输入配置为189,440 tokens，输出16,384是另一项单次预算。客户端可能在服务端输入上限之前压缩上下文。因此，不能由两个配置值推导出“全程保留全部原文”或任意长度任务都能一次完成。

![小M用同样大小的三只杯子接续一卷未完成的工作，杯子不变大，自动接续次数有边界](../../assets/images/qwen4-m5max-local-agent-fixed-budget-recovery-review-fig-01.png)

## 换了工具调用ID，怎样避免把同一件事做两遍？

恢复过程中的另一个难点，是模型重新提出已经执行过的操作。比如文件已经追加成功，但后续生成被截断；续写又给出一次相同追加，只是工具调用ID变了。如果客户端只按ID去重，就可能再次写入。

补丁在同一次进入恢复流程的交互中，读取可识别的工具动作指纹和既有回执。新ID若对应相同动作参数，涉及副作用的工具会在执行前被暂停，并返回明确的信息：操作没有执行，应先只读核对实际状态。正常审批路径仍保留。

这比在提示词里泛泛要求“不要重复”更具体，但保护范围也很明确：参数改变、不同命令产生同样效果、回执缺失，以及跨进程的新ID重放，都不能据此获得恰好一次执行保证。真正需要再次操作时，还应先确认状态与理由。

![小M拦下换了标签但内容相同的第二份包裹，拿已有回执先核对状态](../../assets/images/qwen4-m5max-local-agent-fixed-budget-recovery-review-fig-02.png)

仓库提供 `tests/recovery_fixture.py`：让真实暂存客户端连接本地确定性接口，模拟工具调用、输出截断、新ID重放和完成响应，并要求最终只有一次文件追加。这是公开的复现入口；本机缺少匹配的官方客户端包，因此本次没有运行它，也不把源码中写着的断言当成已通过的结果。

## 原生视频补丁解决哪一层问题？

oMLX补丁修改两个Python文件，把 `qwen4_moe` 接入原生视频路径，并沿用参考处理器的采样规则与源帧位置。它还把解码帧、处理帧及相关中间缓冲纳入内存预估，在余量不足时拒绝请求。

这属于媒体接入与资源估算工作。作者报告，原先被HTTP 400拒绝的MP4请求在补丁后能够处理，并对少量单图、多图和视频问题做了语义检查。本次只验证了补丁能按锁定源码应用、产物哈希一致，没有运行视频推理或复核时间理解能力。

同一次API请求混合图片和视频仍不支持，会返回400。“分别支持图像和视频”不能写成“任意多模态混合输入均可用”。

## 121.6 tok/s与99.9977%，分别代表什么？

这里最容易误读的，是把不同时间、不同工作负载的数字放进同一条性能故事。作者技术报告对口径有明确说明：

| 作者披露的数据 | 对应范围 |
|---|---|
| 平均生成121.6 tok/s | 本地修改之前的存档API基线，不是补丁带来的提速 |
| 128K生成103.5 tok/s、256K预填充2,991 tok/s | 分开的历史负载；256K记录不代表当前生产接口接受256K输入 |
| 170K立即重放命中99.9977% | 紧接着重复相同长前缀，分母为实际序列化token的可复用前缀 |
| 八次混合负载可复用前缀观察合计74.9982% | 中间插入其他工作后的样本，不是与上一行等价的长期表现 |
| CLI累计工作60.12分钟 | 总经过时间73.61分钟中的CLI工作时间，不能写成同一请求连续生成60分钟 |
| 126/126业务结果正确、119/126严格文件契约通过 | 七份结果缺少外层dispatch字段；业务判断正确不等于交付格式全对 |

作者明确指出，长期缓存复用仍未达到其99%目标，部分未命中与缓存接近配额相一致，但并未定位完整状态。一次热缓存重放好看，并不足以证明多任务切换后仍能维持同样命中率。

![小M刚放回的长卷可立即取用，穿插许多别的卷轴后，原卷所在的缓存位置可能已被腾出](../../assets/images/qwen4-m5max-local-agent-fixed-budget-recovery-review-fig-03.png)

旧27B方案的上下文、输出预算、推理模式和权重不同，因此不是受控的Qwen3.8与Qwen4速度或质量对比。技术报告也没有把证据不足的峰值当作已测结果。本文不据这些数字推荐购买某款硬件。

作者技术报告：https://github.com/t64c6d7mc5-debug/Qwen4-M5Max-Local-Agent/blob/cf335c765cabcd1f3d57ed5d850af28b28617ab9/docs/TECHNICAL_REPORT.md

## 本机验证覆盖到哪里？

Mycelium Protocol在隔离克隆中运行了原始 `tests/test_profile.py`，检查配置、回环端点、审批默认值、脚本语法和补丁指纹，结果通过。另用Python 3.12.15、Node.js 26.10.0完成十项隔离组件检查，均通过：

- 从锁定的上游oMLX提交下载两个源码文件，分别核对原始哈希；以零模糊匹配应用补丁，再分别核对产物哈希，四项一致。
- 在临时目录生成默认与显式代码执行授权配置，两种模式都保持回环地址、私有密钥与文件权限；默认不信任模型代码，启用后才改变该项设置。
- 已有暂存目录被拒绝且原文件不变；缺少模型目录时拒绝继续，未生成新的暂存目录。
- 错误Qwen Code核心版本被拒绝，未写出补丁产物；原生启动入口对非回环地址直接拒绝，尚未导入推理引擎。

这里的十项是我们自写脚本对原实现的隔离检查，不是十项模型能力测试。上游配置检查也只是一个独立脚本，不能包装成完整端到端测试套件。

本次没有安装oMLX应用、下载模型权重、生成回答、执行真实客户端恢复fixture、操作原生监控UI，或复现作者的M5 Max吞吐与长时稳定性。补丁哈希一致说明版本与变更可复核，不能代替推理质量或生产可靠性证明。

## 部署时还要准备什么？

这不是一个包含权重和二进制文件的整包。安装指南要求独立取得指定oMLX Mac应用、匹配的Qwen Code macOS包和固定Hugging Face模型版本。不同分发渠道的客户端核心哈希可能不同，不能绕过检查直接套补丁。

暂存脚本复制私有运行时与配置，链接既有模型目录，为本地服务生成私有密钥，并固定到 `127.0.0.1:18085`。模型的12个配置与代码文件会核对指纹，其中包括四个Python入口；这不等于重新验证全部模型分片。代码执行授权是显式选项，具体处理器可能需要它，使用者仍应先审阅来源。

官方应用原来的会话与文件不会被该流程自动接管。停止现有实例、切到私有配置、验证后切回原配置，均由操作者控制；不要把作者曾做过的原生监控与恢复实验，理解成这个公开启动器已全自动处理所有进程。

还需准备缓存磁盘空间，指南说明SSD缓存可增长到55 GiB。作者报告的49.89 GiB进程峰值与1.18 GiB系统Swap增量，是参考运行中的观察，不是本机实测或所有设备的最低配置保证。

安装与回滚说明：https://github.com/t64c6d7mc5-debug/Qwen4-M5Max-Local-Agent/blob/cf335c765cabcd1f3d57ed5d850af28b28617ab9/docs/INSTALL.md

## 常见问题

### 下载这个仓库就能运行完整Qwen4模型吗？

不能。仓库包含配置、补丁和暂存工具；指定模型权重、官方应用及匹配客户端包需要单独取得。完整运行还取决于模型代码授权、内存和缓存空间。

### 续写会自动提高16,384-token预算吗？

该专用路径保持每次请求16,384的固定输出预算，使用有次数限制的接续机制；预算耗尽或恢复失败时仍可能需要人工处理。

### 工具去重能保证所有任务只执行一次吗？

不能。保护依赖同一次恢复交互中可识别的动作参数与已有回执；跨进程、改参数或语义相同的不同命令仍可能产生重复效果。

---

> © 2026 作者：Mycelium Protocol。本文原创分析采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 许可，允许署名分享与改编。转载须保留作者与原文链接，不得移除署名后冒充原创。第三方代码、模型与资料保留各自许可。

<!--EN-->

> **TL;DR**: Qwen4 M5 Max Local Agent is a pinned deployment preview for native video, bounded fixed-budget continuation and receipt-based replay checks. It bundles neither weights nor official applications, and its replay guard is scoped to one recovery interaction.

## What is this repository?

A space in the supplied name split `Local-Agent`, leaving a partial URL that returned 404. The complete repository was successfully read through Jina Reader and GitHub:

https://github.com/t64c6d7mc5-debug/Qwen4-M5Max-Local-Agent

This review pins `cf335c765cabcd1f3d57ed5d850af28b28617ab9`, checked on December 8, 2026. The root license is Apache-2.0; third-party components retain their own terms. The project labels itself v0.1.0-alpha with a PARTIAL production evaluation.

It combines deployment configuration and narrow patches for oMLX 0.8.5, Qwen Code 0.29.4 and a pinned `Qwen4-35B-A3B-oQ8e-mtp` checkpoint. Upstream provides the model implementation and quantization. This repository does not present a newly trained model.

The author's designated reference machine is an M5 Max with 40 GPU cores and 64 GB unified memory. All throughput, cache and long-run figures below are author-reported, not reproduced on that machine in this review.

## Why continue after a fixed output budget?

The dedicated profile uses a 16,384-token per-request output budget with `xhigh` and `preserve_thinking`. Complex work can consume much of that budget before a visible answer, resulting in `finish_reason=length`.

The patch reuses continuation while preserving that fixed budget and the relevant reasoning content. It can continue around tool execution or compaction, but automatic attempts are bounded. Exhaustion still reports an error with partial progress retained. This is not an unlimited output window.

The declared input limit is 189,440 tokens. Qwen Code may compact earlier. Neither number guarantees that the complete original conversation remains available throughout an arbitrarily long task.

![Little M uses equal-sized cups to continue unfinished work without enlarging the per-request budget](../../assets/images/qwen4-m5max-local-agent-fixed-budget-recovery-review-fig-01.png)

## What if a repeated tool call has a new ID?

A tool may have successfully appended a file before generation is interrupted. A continuation can request the same append under a different provider ID. ID-only deduplication would miss that repeated effect.

Within the interaction that entered recovery, the patch compares recognizable action fingerprints with retained receipts. A matching side-effecting action is paused before dispatch and receives an explicit response that it was not executed and actual state should be checked read-only. Normal approvals remain in place.

Changed arguments, different commands with equivalent effects, missing receipts and cross-process new IDs remain outside an exactly-once guarantee. A deliberate repeat requires checking its necessity and current state.

![Little M pauses a second parcel with a new label and checks the receipt for its matching contents](../../assets/images/qwen4-m5max-local-agent-fixed-budget-recovery-review-fig-02.png)

The public `tests/recovery_fixture.py` uses an actual staged client against a deterministic loopback endpoint. It simulates a tool call, a length stop and a new-ID replay, and expects one actual append. We did not have the matching official client bundle and did not run that fixture. Its assertions are a reproduction entry point, not a passing result from this review.

## What changes in native video handling?

Two oMLX Python files register `qwen4_moe` for the native video path, retain reference sampling and source frame positions, and account for decoded/processed-frame memory before execution.

The author reports that original MP4 requests rejected with HTTP 400 worked after the patch, with a small set of semantic checks. We verified pinned patch application and output hashes, not video inference or temporal understanding. A single request mixing images and video remains unsupported and returns 400.

## How should the reported numbers be read?

| Author-reported figure | Meaning |
|---|---|
| 121.6 tok/s mean generation | An archived API baseline before local changes, not a patch speedup |
| 103.5 tok/s at 128K; 2,991 tok/s prefill at 256K | Separate historical workloads, not the current endpoint's input allowance |
| 99.9977% immediate 170K replay | Reuse of the actual serialized common token prefix immediately afterward |
| 74.9982% over eight mixed-workload reusable-prefix observations | A different aggregate after intervening work, not equivalent long-term behavior |
| 60.12 minutes of CLI work | Within 73.61 minutes elapsed, not one continuously generating request |
| 126/126 correct business results; 119/126 strict file contracts | Seven outputs omitted an outer dispatch field despite correct selection and sorting |

The author says long-term reuse remains below the 99% goal. Cache eviction is consistent with observations near quota, but the exact missing state was not identified. Immediate warm reuse does not establish the same result across later workloads.

![Little M can immediately retrieve a fresh scroll, while intervening work can displace its cached place](../../assets/images/qwen4-m5max-local-agent-fixed-budget-recovery-review-fig-03.png)

The earlier 27B setup differs in weights, context, output and reasoning settings. It is not a controlled Qwen3.8-versus-Qwen4 speed or quality ranking. We derive no hardware purchase recommendation from these figures.

Technical report: https://github.com/t64c6d7mc5-debug/Qwen4-M5Max-Local-Agent/blob/cf335c765cabcd1f3d57ed5d850af28b28617ab9/docs/TECHNICAL_REPORT.md

## What did we verify locally?

The unmodified upstream `tests/test_profile.py` passed, checking configuration, loopback endpoint, approval defaults, syntax and patch fingerprints. Ten additional isolated component checks passed with Python 3.12.15 and Node.js 26.10.0:

- Two actual pinned upstream oMLX files matched their input hashes; the patch applied with zero fuzz and both resulting hashes matched: four checks.
- Default and explicit code-opt-in configuration retained loopback, private credentials and file permissions: two checks.
- Existing stage contents remained untouched on rejection; a missing checkpoint prevented a new stage: two checks.
- A wrong Qwen Code core was rejected without output, and a non-loopback native entry was rejected before engine import: two checks.

These are our own component checks around unmodified implementation, not model ability tests or a complete upstream suite. No application install, weights, inference, actual-client recovery fixture, native UI, M5 Max throughput or long-run stability experiment was performed. Matching hashes establish reproducible source changes, not production reliability.

## What does deployment still require?

Install the specified oMLX Mac application, matching Qwen Code macOS bundle and pinned Hugging Face checkpoint separately. Other distributions may have different core hashes. The repository contains no weights, upstream application or credentials.

Staging makes private runtime/configuration copies, links the existing checkpoint, generates a private API key and uses `127.0.0.1:18085`. It checks twelve checkpoint configuration/code files, including four Python entry files; this is separate from verifying every weight shard. Checkpoint-code trust defaults off and requires explicit opt-in when needed by the processor.

The public launcher leaves stopping an existing app, changing its profile and returning to the original profile under operator control. It does not automatically take over running sessions. The guide reserves cache storage that can grow to 55 GiB. The author's 49.89 GiB process peak and 1.18 GiB system Swap increase are observations from its reference run, not measurements here or universal memory requirements.

Installation and rollback: https://github.com/t64c6d7mc5-debug/Qwen4-M5Max-Local-Agent/blob/cf335c765cabcd1f3d57ed5d850af28b28617ab9/docs/INSTALL.md

## FAQ

### Does downloading the repository provide a complete running model?

No. It supplies configuration, patches and staging tools. Weights, the official application and matching client bundle are separate prerequisites, as are suitable resources and any required code opt-in.

### Does continuation raise the 16,384-token output budget?

The dedicated recovery path keeps that per-request limit and has bounded continuation attempts. Exhaustion or failures can still require intervention.

### Does replay protection guarantee exactly-once execution everywhere?

No. It relies on recognizable arguments and receipts within one recovery interaction. Changed arguments, equivalent commands and cross-process retries can still repeat effects.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted. Third-party code, models and materials retain their own licenses.
