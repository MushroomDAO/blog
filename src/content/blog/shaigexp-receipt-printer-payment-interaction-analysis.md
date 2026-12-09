---
title: "Shaig 的小票机付款控件：多一步，为什么更好玩？"
titleEn: "Shaig's Receipt Printer: Delight After Payment"
description: "Shaig 把付款卡片做成了会出纸、可撕下的小票机。我们核验了原帖与视频，分析这段交互的情绪价值、可参考的状态设计，以及真实付款与动画必须分开的工程边界；作者源码尚未找到。"
descriptionEn: "We found Shaig's receipt-printer payment demo. Explore its tactile feedback, a proposed state model, and payment boundaries; original source remains unverified."
wechatTitle: "Shaig的小票机：付款之后的情绪价值"
wechatDigest: "原帖已找到：拆解出纸与撕纸交互，并说明它接入真实付款时的工程边界。"
pubDate: "2026-12-09"
updatedDate: "2026-12-09"
category: "Tech-News"
tags: ["交互设计", "前端开发", "claude", "ai编程", "拟物设计", "Shaig"]
heroImage: "../../assets/images/shaigexp-receipt-printer-payment-interaction-analysis-banner.jpg"
lastPublishedAt: "2026-12-09T10:23:08Z"
---

> **一句话结论**：Shaig 的小票机把付款后的确认变成一件可观看、可拿走的数字物品。原帖和演示已核验；下面的实现方案是我们的工程建议，作者的源码、许可证与真实支付接入情况仍未核实。

## 原帖找到了，源码还没有

这是一个小票机形态的付款界面演示。Shaig（X：@shaigexp）在 2026 年 12 月 8 日 12:11 UTC 发出原帖，配文是“You just need a taste and Claude to get this.”。在回复中，他说明先用 Paper 起草界面，再交给 Claude。

原帖：https://x.com/shaigexp/status/2130274085947215929

我们取得了公开帖子的媒体信息，并查看了约 29.5 秒的视频：Marlow Coffee 的付款卡片显示 $24.80；纸张向上送出，带黑白咖啡照片、商品明细和条码；随后纸张脱离、倾斜移动。它与读者提供的出纸和撕纸描述吻合。

但原帖及本次可读取的回复没有附 GitHub 链接。检查作者公开入口后，我们仍未建立“作者—仓库”的对应关系。因此，这篇是基于演示的交互分析，不是对作者源代码的开盒，也不能把这件作品称为已确认开源或 MIT 授权。

## 多出来的步骤，究竟给了什么？

普通付款确认是一个状态：成功。小票机给这个状态增加了可感知的过程和物件。用户看到纸从狭窄的出纸口逐步出现，再通过取走动作结束这一段体验，完成感有了一个具体载体。

这里的关键不是把纸做得足够像，而是把注意力安排在三个时刻：开始出纸时知道事情在推进；纸张完整时知道可以拿；撕下来时知道交互结束。照片与印字颗粒让结果像一张有来处的小票，而不是系统通用的成功图标。

![小M把完成的数字事件变成可取走的小票，表达反馈与完成感](../../assets/images/shaigexp-receipt-printer-payment-interaction-analysis-fig-01.png)

我们认为，这种设计适合低频、值得记住的完成时刻，例如购买纪念品、活动报名或咖啡订单确认。高频后台报销、赶时间的结账、弱网失败重试则更需要直白的反馈。情绪价值要建立在任务已经顺利完成的基础上。

不能仅凭这段演示推导出转化率更高、用户更愿意付钱或移动端表现更好。本次没有这些实验数据，也没有测试作者的可交互应用。

## 如果实现它，应该怎样拆状态？

下面是建议的实现结构，不是作者实际采用的技术栈。先把交易状态与小票动画分开：交易关心是否提交、是否确认、是否需要查询；表现层关心等待、出纸、可取走和已经取走。

| 交易状态 | 小票表现 | 允许用户做什么 |
| --- | --- | --- |
| 尚未提交 | 空闲卡片 | 发起一次付款 |
| 正在处理或结果未知 | 明确显示处理中 | 查询结果，避免重复提交 |
| 服务端确认成功 | 出纸或直接显示小票 | 查看明细、下载、取走 |
| 明确失败 | 错误信息 | 按实际原因重试 |

不要用“动画播完了”触发支付成功，更不要把刷新页面后的空白界面当作交易不存在。界面应根据订单查询结果恢复；重复点击也应由支付服务端的幂等机制处理。小票的表演可以失败，真实交易状态不能跟着丢失。

视觉上可拆成三层：最底部的卡片、固定出纸口，以及被窗口裁切的纸张。出纸时改变纸张的位置或可见高度，撕下后再转入独立的浮层。这样，纸张能够从受约束的送纸运动，切换为可自由移动的物件。

![小M在出纸口与自由飘动的小票之间切换，表达受约束运动和取走状态](../../assets/images/shaigexp-receipt-printer-payment-interaction-analysis-fig-02.png)

如果希望呈现打印机的机械节奏，可以把平滑位移量化成小步进，并控制每一段的停顿。纸边、出纸口阴影与颗粒纹理可分别实现，先保证层级与运动成立，再添加材质。堆叠很多噪点，弥补不了错误的遮挡关系。

照片方面，灰度化只会去色；想表达热敏打印的颗粒，通常还需要调整明暗与抖动。可以预处理图片，或通过 Canvas 操作像素。是否用了误差扩散、着色器或某个字体，单看视频无法确定；我们不据此猜测作者源码。

## 撕纸好玩，但不能成为拿到收据的门槛

拖拽可以用 Pointer Events 实现，按下后捕获指针，避免移出纸张边缘就失去拖动；抬起或收到取消事件时结束该次手势。位移阈值与回弹力度应通过实际设备调试，不把随手写出的数值称为最佳参数。

同时保留一个普通按钮，让键盘、触屏和不方便精细拖拽的人都能完成取走。为按钮提供明确名称，焦点不要随着纸张飞出而丢失；交易成功应有独立、可被辅助技术读到的文本反馈。

MDN 指针捕获说明：https://developer.mozilla.org/en-US/docs/Web/API/Element/setPointerCapture

系统偏好减少动态效果时，可直接展示已生成的小票，取消长时间出纸与大幅旋转。不要只缩短动画，仍要求用户执行同样的精细拖动。关闭动画之后，查看订单和下载收据也应完整可用。

MDN 减少动态效果说明：https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion

![小M给同一张收据提供拖拽和直接领取两个入口，表达可选的仪式感](../../assets/images/shaigexp-receipt-printer-payment-interaction-analysis-fig-03.png)

## 想看源码，可以从哪里继续？

作者这件作品的仓库仍未找到。已有一个独立的相似项目 aqkprogrammer/receipt-printer，可作为后续源码阅读线索，但本次没有证据说明它属于 Shaig、获得 Shaig 授权或复现了视频中的完整效果。它不能代替原作的源码与许可证。

独立相似项目：https://github.com/aqkprogrammer/receipt-printer

对准备做类似组件的人，我们建议先用虚构订单验证四件事：正常完成、处理结果未知、刷新后恢复，以及不开动画也能拿到收据。再逐步打磨声音、纸张质感和撕纸手感。本文没有执行这些应用测试，它们是上线前需要补齐的验证清单。

Mycelium Protocol 的判断是：这件作品值得学的是完成反馈的编排。把复杂性用在用户愿意停留的时刻，让仪式感成为可选的奖励，付款本身仍然清晰、快速、可恢复。

相关工程阅读：https://blog.mushroom.cv/blog/anthropic-always-on-agents-durable-inbox-outbox-guide/

## 常见问题

### Shaig 的小票机付款控件在哪里看？

已核验的原帖是 https://x.com/shaigexp/status/2130274085947215929 ，发布时间为 2026 年 12 月 8 日。演示包含出纸、照片小票和取走动作。

### 它的开源仓库和许可证是什么？

本次尚未找到与作者建立明确关联的源码仓库，也未核实许可证。文中列出的相似仓库由另一账号维护，不能当作原作。

### 这段演示能证明接入了真实支付吗？

不能。界面出现付款金额和收据，不等于支付链路已经实现。本文只核验了公开视频，没有执行支付、手机或辅助技术测试。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Shaig turns payment confirmation into a receipt that emerges from a slot and can be taken away. We verified the original post and video. The implementation below is our proposed design; the original source, license and live payment integration remain unverified.

## The original post is found; the source is not

This is a receipt-printer-shaped payment interface demo. Shaig, @shaigexp on X, published it on December 8, 2026 at 12:11 UTC. In the thread, he explains that he drafted the UI in Paper and then used Claude.

Original post: https://x.com/shaigexp/status/2130274085947215929

We retrieved the public media metadata and inspected the approximately 29.5-second video. It shows a Marlow Coffee card with a $24.80 total, a receipt emerging upward, a monochrome coffee photograph, item rows and a barcode, followed by a detached receipt that tilts and moves. Those details match the submitted description.

Neither the inspected post nor its accessible replies supplied a GitHub repository. We have not established an author-to-repository connection through the public entry points checked. This article analyzes an observed interaction; it does not inspect Shaig's implementation or establish an open-source license.

## What does the extra step give the user?

A standard success message reports a state. A printer supplies a process and an object: something begins moving, becomes ready to take, and finally leaves the machine. The end of the task gains a physical metaphor.

The useful design choice is the sequence of attention. Emerging paper signals progress. A complete receipt suggests the next action. Taking it away closes the interaction. Texture and imagery make the result feel particular to this purchase instead of a generic system response.

![Little M turns a completed digital event into a receipt that can be taken away](../../assets/images/shaigexp-receipt-printer-payment-interaction-analysis-fig-01.png)

We see a plausible fit for occasional, memorable completion moments: an event booking, a keepsake purchase or a coffee order. Repetitive administration and urgent checkout benefit more from immediate, direct feedback. Delight should follow a successful task rather than delay access to its outcome.

The video does not establish higher conversion, greater willingness to pay or good mobile behavior. We have no such experiment and did not test an interactive application from the author.

## How would we structure an implementation?

The following is an engineering proposal, not a claim about Shaig's stack. Separate transaction state from animation state. The transaction records submission, confirmation and unresolved outcomes. The receipt presentation records waiting, printing, ready to take and taken.

| Transaction state | Receipt presentation | Available action |
| --- | --- | --- |
| Not submitted | Idle card | Initiate one payment |
| Processing or unknown | Explicit pending message | Query the outcome; avoid duplicate submission |
| Server-confirmed success | Print or reveal receipt directly | Inspect, download or take it |
| Confirmed failure | Clear error | Retry according to the actual failure |

Animation completion must not establish payment success. A blank screen after reload must not imply that an order does not exist. Restore the interface from an order query and handle duplicate submissions through server-side idempotency. Losing a decorative animation must not lose the transaction result.

For the visual construction, consider three layers: the card, a fixed output slot and a clipped paper surface. Move the paper or reveal more of it while it prints. Once taken, place it in an independent layer so that constrained feeding can become free movement.

![Little M changes a receipt from constrained feeding to an independently moving object](../../assets/images/shaigexp-receipt-printer-payment-interaction-analysis-fig-02.png)

Quantized motion and short pauses can suggest mechanical feeding. Build the clipping and occlusion first, then add edge detail, shadows and grain. More noise cannot repair an incorrect layering model.

For photographs, grayscale removes color; thermal texture usually needs tonal treatment and dithering as well. That can be prepared in advance or implemented with Canvas pixel operations. The video alone does not reveal whether the author used error diffusion, a shader or a particular font. We do not present those guesses as source findings.

## Make the ritual optional

Pointer Events can support dragging. Capture the pointer after pressing so movement remains tracked outside the paper, then finish the gesture on release or cancellation. Tune distance thresholds and spring behavior on actual devices; an arbitrary constant is not an established optimum.

Provide an ordinary, clearly named button for keyboard, touch and users who cannot perform precise dragging. Do not lose focus when the receipt leaves the screen. Announce the transaction outcome through persistent accessible text independently of the animation.

MDN pointer capture: https://developer.mozilla.org/en-US/docs/Web/API/Element/setPointerCapture

When the system requests reduced motion, reveal the receipt directly and remove long feeding sequences and large rotations. Merely making the animation faster while retaining a mandatory drag does not solve the interaction problem. Order details and receipt download should remain available with animation disabled.

MDN reduced motion: https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion

![Little M offers both a playful drag and a direct action for collecting the same receipt](../../assets/images/shaigexp-receipt-printer-payment-interaction-analysis-fig-03.png)

## Where can a developer look next?

The author's repository remains unfound. An independently maintained similar project, aqkprogrammer/receipt-printer, is a possible source-reading lead. We have no evidence that it belongs to Shaig, is authorized by him or implements the full demonstrated effect. It cannot establish the original work's code or license.

Independent similar project: https://github.com/aqkprogrammer/receipt-printer

For a new component, we would first use fictional orders to verify normal completion, an unknown processing result, reload recovery and access to the receipt without animation. Then refine sound, texture and tearing. We did not execute those application tests; they are proposed checks before shipping.

Mycelium Protocol's conclusion is that the transferable idea is the choreography of completion. Spend complexity on a moment users choose to enjoy, while keeping payment understandable, fast and recoverable.

Related engineering reading: https://blog.mushroom.cv/blog/anthropic-always-on-agents-durable-inbox-outbox-guide/

## FAQ

### Where is Shaig's receipt-printer payment demo?

The verified original is https://x.com/shaigexp/status/2130274085947215929 , published on December 8, 2026. It shows paper feeding, a photographic receipt and a take-away interaction.

### Where are the original source and license?

We have not found a source repository with an established connection to the author, or verified its license. The similar repository linked above is maintained by a different account and is not established as the original.

### Does the video prove that real payment works?

No. A payment amount and receipt on screen do not prove a working payment integration. We inspected the public video without performing payment, mobile or assistive-technology tests.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
