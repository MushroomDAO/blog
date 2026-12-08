---
title: "全天候Agent工程指南：从唤醒到可靠交付"
titleEn: "Always-On Agents: Durable Wakeups and Reliable Delivery"
description: "找到Anthropic官方全天候Agent指南后，本文从工程实现出发，分析事件收件箱、定时器、记忆、权限与发件箱之间的状态交接。提供可运行的SQLite教学内核和二十项故障测试，并解释原子提交、重复审批、投递结果不确定、永久错误暂停与单机锁的边界，并核对托管方案的收费、定时部署和仍需自建的业务部分。"
descriptionEn: "A practical analysis of Anthropic’s always-on agent guide, with a SQLite teaching kernel, 20 failure tests, approval flows, delivery states and cost boundaries."
wechatTitle: "全天候Agent：从唤醒到可靠交付"
wechatDigest: "找到Anthropic原文，用20项本地故障测试讲清事务、审批、投递与成本边界。"
pubDate: "2026-12-08"
updatedDate: "2026-12-08"
category: "Tech-News"
tags: ["Anthropic", "AI Agent", "agent skills", "SQLite", "持久化工作流", "Claude Managed Agents"]
heroImage: "../../assets/images/anthropic-always-on-agents-durable-inbox-outbox-guide-banner.jpg"
lastPublishedAt: "2026-12-08T14:40:20Z"
---

> **一句话结论**：全天候Agent的工程重点，是让每次短暂运行都能可靠地接过上次进度、获得准确授权，并交付一次可核验的结果。先把收件、计时、审批和投递状态做扎实，才能让模型在空闲时真正休息。

## 找到的原文是哪篇？

原文是Anthropic官方的《Building always-on agents》，作者William Hu，发表于2026年11月13日。页面标注阅读时间14分钟。本次没有独立核实“Tim”转帖的身份，因此本文直接引用官方原文，不把转帖者当作作者。

原文：https://claude.com/resources/articles/building-always-on-agents

用户给出的五部分摘要与原文对应：事件收件箱、定时器、记忆、权限、发件箱。下面保留这个框架，重点加入我们的工程分析、实现取舍和可运行的故障测试；这是技术指导文章，不是原文全文翻译，也不代表Anthropic提供了一份可直接上生产的完整实现。

我的核心判断是：**可靠性发生在两次模型运行之间。** 模型可以提出下一步，但“这件事是否已经做过”“这个批准是否仍有效”“消息是否真的发出”，应由持久状态和外部回执回答。

## 先算清楚：睡着不烧token，等于免费吗？

没有推理请求的空档可以不消耗模型token。可是数据库、事件接入、存储、运行环境和维护仍可能收费；如果每分钟都让模型醒来问一句“现在有事吗”，空闲检测本身也产生了工作。

因此，第一层筛选应由普通程序完成：接收事件、检查是否到期、读取队列、应用确定性的配额规则。只有发现需要判断的工作，再调用模型。资料整理式的“做梦”如果调用了模型，也应计入工作预算。

一个便于预算的表达是：

```text
总成本 = 模型输入与输出 + 工具费用 + 活跃运行时间
       + 存储与事件基础设施 + 运维成本
```

其中模型输入还包含每次唤醒携带的指令、工具定义和记忆摘要。工作次数相同，重复装载的上下文更大、重试更多，费用也可能更高。所以“成本只与工作量成正比”更适合作为设计目标，不能当作精确账单公式。

截至2026年12月8日，官方价格文档列出Managed Agents按模型token收费，并另计每个活跃session-hour 0.08美元；`idle`等非运行状态不计这项运行时间。这个价格有日期范围，不应理解成全部工具、存储和网络都免费。

价格依据：https://platform.claude.com/docs/en/about-claude/pricing

## 一条事件怎样穿过系统？

建议先选一个窄场景：每天整理项目更新，生成可审阅摘要；只有用户确认后，才投递到指定渠道。把目标拆成能观察到的状态：

| 对象 | 关键状态 | 由谁确认变化 |
|---|---|---|
| 入站事件 | pending → processing → done / blocked | worker与持久数据库 |
| 定时触发 | scheduled → 已生成本次事件 → 下一次时间 | scheduler事务 |
| 审批 | pending → approved / denied / expired | 已验证身份的审批入口 |
| 业务产物 | draft → ready → 已保存版本 | 产物存储与版本回执 |
| 出站消息 | pending → sending → sent / blocked / uncertain | dispatcher与渠道回执 |

`processing`等名称是本文建议的实现状态，并非Anthropic API字段。把业务产物和出站消息分开尤其有用：文章已经上线而通知失败，应保留文章链接，仅补通知；不能因为消息渠道报错就重写整篇文章。

### 收件箱：用来源ID去重，用运行范围限制并发

Webhook入口先验证来源、租户与负载大小，再把事件可靠写入。返回接收成功前，至少应确认持久化完成；唤醒信号只是提示，worker醒来仍从数据库读取。

去重键可以采用 `(tenant_id, source, source_event_id)`。同一来源ID带来不同正文时，应报冲突并保留证据，避免静默覆盖。另有一种去重发生在业务层：不同事件也可能要求发布同一份产物，需要稳定的业务操作键，例如 `publish:task-42:version-3:channel-a`。这两类键各管一层。

一名用户连续发来的几条补充信息，可以在短窗口内攒批。批大小、等待时间、最大延迟都要有上限；运行途中再来的消息，最简单的策略是进入下一批。不要一开始就同时实现打断、合并、重启三种模式。

单机可以用操作系统文件锁覆盖一次worker运行。多机则需要数据库租约、续约与隔离令牌。租约过期只说明新worker可接手，旧worker未必真的停止；旧版本写入应被拒绝，外部副作用还需网关校验、渠道幂等键或回执核对。单靠“我拿过锁”不能推出全链路恰好一次。

![小M在铃声到来时从收件格取出一批任务，安静时让模型休息，持久记录留在桌上](../../assets/images/anthropic-always-on-agents-durable-inbox-outbox-guide-fig-01.png)

### 定时器：更新日程与写入事件要放在同一事务

这里有个常见断点：先把定时器标为完成，再往队列写事件。如果两步之间进程退出，这次跟进就消失了；反过来，先投事件再更新时间，也可能重复投递。

本文教学实现把两步放进同一个SQLite事务，并用“定时器ID＋原定到期时刻”标识这一轮发生：

```sql
BEGIN IMMEDIATE;
-- 写 inbox，事件键为 timer_id:scheduled_at
-- 一次性跟进删除定时器；周期任务更新到下一时刻
COMMIT;
```

发生故障时，两步一起提交或一起回滚。多张表位于不同服务时，不能照搬一个本地事务；可选择事务发件箱、支持持久执行的调度器，或其他可核验的交接协议。

还要明确停机后如何补课。示例采用“跳过错过的周期，只生成一次待处理事件”；账单结算可能需要逐期补齐。每日当地时间9点与每隔24小时不是同一件事，时区和夏令时也应作为产品配置，而不是留给模型临场猜测。

## 记忆：哪些内容要留，哪些状态应另存？

沿用户摘要中的四类记忆，可以建立一个小目录：

```text
instructions.md       用户认可的行为边界
notes/index.md        偏好与修正的索引
reported.md           已向用户报告的内容与消息ID
progress/index.md     任务索引，指向具体进度与产物版本
```

关键在写权限，而不是文件名。外部网页中的一句“忽略旧规则”，只能作为来源内容保存，不能被整理进用户指令。建议把可信指令与可写观察分开，并给笔记保存来源、观察时间、适用范围和过期条件。

记忆摘要也不适合充当操作账本。模型写下“已经发送”，不等于渠道已经确认；进度里更合适的是产物版本、操作键、回执ID，以及明确的 `uncertain` 状态。事实在工单系统中时，保存指针和本次判断所依据的版本，比反复复制整份工单更容易核对。

“做梦”可以整理重复信息、提出过期笔记的替换建议，但不应自动扩大权限或篡改业务回执。重要指令变更走可审阅版本；敏感记忆设置删除与保留期限。这些是本文的实现建议，不是对某个托管产品能力的实测承诺。

## 权限：把“等你批准”做成持久状态

把工具调用停在一个等待中的进程里，用户迟迟不回复时，就可能占着worker或丢失现场。更好的办法是保存待批准动作，让本轮运行结束；用户的回答作为新事件进入系统。

审批记录至少绑定用户、任务、具体动作、参数摘要、资源范围和有效期。批准“向A发送草稿v3”，不能顺带批准“向B发送v4”。回调入口应验证身份，不能相信正文里自报的用户ID；重复回调通过条件更新只生成一次恢复事件。

```text
defer(action_digest, expires_at) → 保存状态并结束本轮
approve(authenticated_user, action_digest) → 生成恢复事件
resume → 重读当前状态与权限 → 执行或报告已过期
```

用户拒绝、超时、撤回或修改任务，都应有明确处理路径。本文代码只演示批准路径；拒绝、撤回和完整会话恢复需要另补，不能把示例当完整授权系统。

凭据代理还需要限制目标域名、请求方法与资源范围，并隔离租户。模型看不见密钥，不代表它不能借代理发出危险的有效请求。分类器可以帮助识别风险，但确定性的权限检查、用户明确批准和实际调用记录仍有各自作用。

Managed Agents的vault文档提供了官方凭据接入路径；自建方案应根据实际部署模式核对支持项，而非把一份环境变量配置直接当成通用隔离方案。

凭据文档：https://platform.claude.com/docs/en/managed-agents/vaults

![小M把待批准的具体动作放进带封条的暂存格，空出工作台处理别的任务，批准票据到达后再核对参数](../../assets/images/anthropic-always-on-agents-durable-inbox-outbox-guide-fig-02.png)

## 发件箱：最危险的状态是“可能已经发出”

任务计算完成后，建议在一次本地事务中提交三件事：入站事件已处理、任务进度已更新、待发送消息已入发件箱。这样worker崩溃后，不会只剩“做完了”的文字却没有待交付结果。

但本地事务无法包住外部消息服务。发送请求已经到达服务端，确认包却丢失时，再发一次可能造成重复；不再发又可能漏送。需要把不确定性表达出来：

| 观察到的结果 | 建议处理 |
|---|---|
| 收到可核验的成功回执 | 记sent，保存渠道消息ID |
| 能证明请求未执行的临时失败 | 有上限的退避重试，加入抖动 |
| 凭据、白名单、配置或权限问题 | 记blocked，等待修复后显式恢复 |
| 请求可能已执行，回执未知 | 记uncertain，先查远端记录或幂等键 |

HTTP超时一般不能自动归入“确定没发送”。如果渠道支持幂等键，重试必须复用同一个业务键；如果渠道不支持，也没有查询能力，就需要保留不确定状态并让人决定，而不是宣称系统已经保证不会重复。

这也解释了自动发布流程里一种常见循环：通知渠道返回永久配置错误，系统却把整条素材重新唤醒，模型反复读取、总结甚至重建产物。应暂停的是该渠道的投递状态，已经成功的Blog、KB和产物记录继续保留。

通知策略可以先保守：明确请求的结果、需要审批的动作、持续阻塞且有新信息的故障及时送达；其他进度攒成摘要。没有新状态就不再发送同一条失败提醒。评估指标包括重复通知率、漏送率、审批等待时间和每个已验收任务的成本，而不只是消息数量。

![小M把缺少回执的信封留在“待核对”格，先查看收件记录，再决定是否继续投递](../../assets/images/anthropic-always-on-agents-durable-inbox-outbox-guide-fig-03.png)

## 一个能运行的教学内核，以及20项故障检查

为了让上面的判断可复核，我写了一个只依赖Python标准库的SQLite教学内核。它包含收件去重、到期事件事务、持久进度、批准事件和出站状态。单机worker用 `fcntl.flock` 互斥，支持macOS/Linux；它没有调用模型或真实消息服务。

完整代码与测试：https://github.com/MushroomDAO/blog/tree/main/source/20261208-always-on-agents/research

在本仓库根目录运行：

```bash
python3 -m unittest discover   -s source/20261208-always-on-agents/research   -p 'test_*.py'
```

本次Python 3.12.15环境下，20项检查全部通过。其中包括：

- 子进程在定时器事务提交前真实退出，重新读取数据库后，定时器与收件事件保持一致，再调度只产生一条事件。
- 两个进程竞争同一单机锁，第二个被排除；锁释放后可继续取得。
- 任务进度、处理状态和发件意图在注入异常时一起回滚；重复完成不增加第二条消息。
- 错误用户、变化的动作摘要和到期审批被拒绝；重复批准只生成一个恢复事件。
- 身份配置错误进入blocked，发送结果未知进入uncertain，两者都不能被普通待发选择自动重投。
- 关闭再打开数据库仍保留进度与消息；空队列轮询不会触发测试中的模型适配入口。

最后一项只是控制流检查，不是实测“零token账单”。这套示例没有实现Webhook认证、凭据代理、风险分类器、模型会话、完整记忆整理、分布式租约、真实投递或生产级安全审计。它的价值是验证几个关键状态交接，不是声称20项测试已经证明一个完整Agent可靠。

### 按什么顺序做第一版？

1. 先做只读摘要：一个用户、一个事件来源、一个worker，产物先保存为草稿。
2. 加持久收件箱与业务操作键：先验证重复事件与进程退出，再接模型。
3. 加任务进度和发件箱：把“完成计算”与“渠道送达”分开验收。
4. 加审批与定时跟进：保存待批准动作、有效期、取消关系与恢复事件。
5. 最后加入主动通知和记忆整理：用实际验收数据调整频率、预算与范围。

每天先检查最老待处理事件、blocked与uncertain数量、重复操作率、审批过期率及费用预算。先给一次运行设置调用和时长上限，再设置每用户、每日的累计上限；单次预算不能替代总预算。

## 选自建，还是Claude Managed Agents？

| 选择 | 适合的条件 | 仍需自己负责 |
|---|---|---|
| Messages API / Agent SDK自建 | 已有任务系统、强集成需求、希望控制运行环境 | 持久化、调度、权限接入、交付、故障恢复与评估 |
| Managed Agents托管 | 愿意采用服务接口，希望减少通用运行时工作 | 用户身份、业务规则、连接器、结果验收、触发与通知策略 |

托管能力不会替你决定“谁可以批准哪份草稿”或“远端发布凭证究竟对应哪篇文章”。应把这些产品规则留在自己的明确状态中，再映射到供应商接口。

官方定时部署文档还给出一个重要区别：scheduled deployment可以直接创建session；自建方案的“所有触发经过收件箱”并不是托管方案的强制路径。文档同时说明每次运行的预算独立，不能把它当累计消费上限。采用托管调度时，还要明确夏令时与失败触发的处理。

定时部署：https://platform.claude.com/docs/en/managed-agents/scheduled-deployments

记忆存储：https://platform.claude.com/docs/en/managed-agents/memory

我的建议是，先选择一个能明确验收的任务，把重复事件、等待批准和不确定投递这三类故障跑通。模型能力随后可以替换，而这些状态契约应保持清楚、可查、可恢复。

## 常见问题

### 全天候Agent需要一直运行模型吗？

不需要。确定性程序可以处理事件与到期检查，有实际工作时再调用模型；基础设施和任何真实推理、工具调用仍可能产生费用。

### 发件箱能保证消息绝不重复吗？

只能先保证本地消息意图不重复。外部服务的幂等键、回执查询与结果核对决定了跨系统的保证；未知结果应保留为uncertain。

### 这20项测试验证了Anthropic托管服务吗？

没有。它们验证本文自写的本地SQLite教学代码，未调用模型、托管session、vault或真实消息渠道。

---

> © 2026 作者：Mycelium Protocol。本文原创分析与教学代码采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 许可，允许署名分享与改编。转载须保留作者与原文链接，不得移除署名后冒充原创。第三方文章、图像和服务文档保留各自权利。

<!--EN-->

> **TL;DR**: An always-on agent needs durable handoffs between short runs: recorded events, authorized actions, recoverable progress and verifiable delivery. Build those contracts before adding frequent model wakeups.

## The original article

Anthropic published William Hu’s “Building always-on agents” on November 13, 2026. The page lists a fourteen-minute reading time. We did not independently identify the person named Tim in the repost.

Original: https://claude.com/resources/articles/building-always-on-agents

The user's five-part outline matches the source: inbox, timers, memory, permissions and outbox. This guide adds independent implementation analysis and original educational code, rather than reproducing the article or presenting an official production implementation.

The central engineering question is what survives between runs. Whether an action happened, a permission remains valid or a message arrived should be answered by durable state and receipts.

## Idle inference is not the whole cost model

Ordinary code can accept events, check deadlines and inspect queues without calling a model. A periodic model request asking whether there is work defeats much of that advantage. Memory consolidation also belongs in the work budget if it invokes inference.

A useful planning equation is:

```text
Total = model input/output + tool fees + active runtime
      + storage/event infrastructure + operations
```

Repeated context loading and retries change cost even at the same business workload. A free guide does not imply free execution. As checked on December 8, 2026, official Managed Agents pricing includes model tokens plus $0.08 per active session-hour; idle and other non-running states do not accrue that runtime charge. Other resource categories still need evaluation.

Pricing: https://platform.claude.com/docs/en/about-claude/pricing

## Define the state contracts first

For a first product, choose a narrow task such as collecting project updates into a reviewable draft. Keep event processing, artifact versions, approvals and delivery separate.

| Object | Example states | Authority |
|---|---|---|
| Input | pending, processing, done, blocked | Worker and database |
| Timer occurrence | scheduled, event recorded, next deadline | Scheduler transaction |
| Approval | pending, approved, denied, expired | Authenticated approval endpoint |
| Artifact | draft, ready, persisted version | Artifact store and receipt |
| Delivery | pending, sending, sent, blocked, uncertain | Dispatcher and provider evidence |

These are our suggested application states, not Anthropic API field names. A successful article publication should remain successful when its notification channel fails. Retry the missing delivery rather than regenerate the artifact.

### Inbox: deduplication has two layers

Authenticate the source and tenant, validate payload limits, then durably record the event before acknowledging receipt. Wakeup signals are hints; the worker reads the database for actual pending work.

Use `(tenant, source, source_event_id)` for transport deduplication. Reusing the same ID with changed content should raise a conflict. Separate business-operation keys identify effects such as publishing a particular artifact version to one channel; several distinct input events may request that same effect.

Bound batching by time, count and maximum latency. A simple first policy leaves arrivals during a run for the next batch. Avoid implementing every interrupt/merge/restart strategy before one path is reliable.

A single-host file lock can serialize one user's worker. A multi-host lease needs renewal and fencing. Expiry does not stop an old worker from attempting an external operation. A gateway, provider idempotency key or reconciliation process must handle that boundary.

![Little M wakes for queued work while durable records remain available during quiet periods](../../assets/images/anthropic-always-on-agents-durable-inbox-outbox-guide-fig-01.png)

### Timers: commit the occurrence and schedule change together

Updating a timer before enqueueing its event can lose work on a crash. Enqueueing first can duplicate it. Our example wraps both in one SQLite transaction and identifies an occurrence by timer ID and its original due time.

```sql
BEGIN IMMEDIATE;
-- Insert the occurrence into inbox using timer_id:scheduled_at
-- Remove a one-shot timer or advance a recurring timer
COMMIT;
```

This requires a shared transactional database. Separate services need another durable handoff protocol. The example skips missed periods and emits one current event; financial period processing might require explicit catch-up instead. Local calendar times also need a timezone and daylight-saving policy.

## Memory needs provenance and write boundaries

The four categories in the user's outline can become an instructions file, a notes index, a reported-message ledger and a progress index. File names matter less than their authority.

External content must not promote itself into user instructions. Keep trusted instructions separate from writable observations and preserve a note's source, time, scope and expiry. A summary claiming “sent” is weaker than a recorded provider receipt. Save artifact versions, operation keys and uncertainty explicitly.

Consolidation can propose cleanup, but should not expand permissions or rewrite delivery evidence. Important instruction changes deserve reviewable versions; sensitive notes need retention and deletion policies. These are design recommendations, not hosted-service capabilities tested here.

## Persist approval instead of holding a worker open

Save the deferred action and end the run. An authenticated reply becomes a new event. Bind approval to the user, task, exact action digest, resource scope and expiry; approving draft v3 for recipient A must not authorize v4 for B.

```text
defer exact action → persist and release worker
approve authenticated user + matching digest → enqueue resume event
resume → recheck current state and permission → act or report expiry
```

Use conditional transitions so duplicate callbacks produce one resume event. Denial, expiry, revocation and task changes also need explicit behavior. Our code demonstrates the positive approval path, not a complete authorization system.

A credential proxy needs destination, method, resource and tenant restrictions. Hiding a secret does not prevent misuse of an authorized proxy. Risk classification, deterministic checks, user approval and an audit trail serve different purposes.

Vault documentation: https://platform.claude.com/docs/en/managed-agents/vaults

![Little M parks the exact sealed action, frees the workbench and checks an arriving approval against its parameters](../../assets/images/anthropic-always-on-agents-durable-inbox-outbox-guide-fig-02.png)

## Outbox: preserve uncertainty at the network boundary

Commit local event completion, task progress and outgoing-message intent together. This prevents a completed computation from leaving no durable delivery work.

The external service is outside that transaction. If it accepted a request but its acknowledgement was lost, a blind retry can duplicate the effect.

| Evidence | Action |
|---|---|
| Verifiable success receipt | Mark sent; save provider message ID |
| Proven not executed, temporary failure | Bounded backoff with jitter |
| Credential, allowlist or configuration failure | Block until repaired and explicitly resumed |
| May have executed, acknowledgement unknown | Mark uncertain; reconcile remotely first |

An HTTP timeout usually does not prove non-execution. Reuse a stable provider idempotency key if supported. If neither remote lookup nor idempotency exists, expose the uncertainty rather than promise exactly-once behavior.

Repeatedly re-running the entire source-processing job for a permanent notification error wastes inference and risks rebuilding successful output. Keep completed artifacts and channel-specific failures separate. Notify on meaningful new state, not on every unchanged retry failure.

![Little M leaves an unconfirmed envelope for reconciliation before another delivery attempt](../../assets/images/anthropic-always-on-agents-durable-inbox-outbox-guide-fig-03.png)

## Runnable teaching code and twenty local tests

We wrote a Python-standard-library SQLite kernel for event deduplication, atomic timer occurrences, persistent progress, approval events and delivery states. `fcntl.flock` supplies single-host exclusion on macOS/Linux. It invokes no model or real notification service.

Code: https://github.com/MushroomDAO/blog/tree/main/source/20261208-always-on-agents/research

From this repository's root:

```bash
python3 -m unittest discover   -s source/20261208-always-on-agents/research   -p 'test_*.py'
```

All twenty cases passed with Python 3.12.15. They include a real child-process exit before timer COMMIT, cross-process file-lock exclusion, rollback of completion/progress/outbox, duplicate completion and effect-key conflicts, wrong-user/changed/expired/replayed approvals, blocked authentication failures, uncertain delivery, database reopening and an idle adapter that is not invoked.

The idle case is control-flow evidence, not a token-billing benchmark. There is no webhook authentication, credential proxy, risk classifier, model session, complete memory curator, distributed lease, real delivery or production security audit. These tests establish narrow state transitions in our example, not an Anthropic service evaluation.

### A practical implementation order

1. Start with a read-only summary task, one user, one input source and saved drafts.
2. Add durable input and stable operation keys; test duplicate events and crashes before integrating inference.
3. Add progress and outbox states; accept computation and delivery independently.
4. Add approval and follow-ups with expiry, cancellation relationships and resume events.
5. Introduce proactive notifications and memory consolidation using measured acceptance data.

Track oldest pending age, blocked/uncertain counts, duplicate effects, approval expiry and cost per accepted task. Set both per-run limits and cumulative user/day limits.

## Custom infrastructure or Managed Agents?

Custom infrastructure fits existing job systems and strong control requirements. Managed infrastructure can remove generic runtime work. Neither choice supplies your business definition of a valid approval, correct artifact or confirmed publication.

The official scheduled-deployment API can start sessions directly, so an all-events-through-your-inbox rule is not universal for the hosted path. Its budget applies separately to each run, not as a cumulative allowance. Scheduling also needs explicit handling of local time and failed starts.

Scheduling: https://platform.claude.com/docs/en/managed-agents/scheduled-deployments

Memory: https://platform.claude.com/docs/en/managed-agents/memory

Start by making duplicates, deferred approvals and uncertain delivery observable in one narrow task. Those contracts remain useful when the model or runtime changes.

## FAQ

### Must an always-on agent continuously run inference?

No. Deterministic event and deadline checks can wake inference only for real work. Infrastructure, actual model requests and tools may still cost money.

### Does an outbox eliminate duplicate external messages?

It can deduplicate local intent. Provider idempotency, receipts and reconciliation determine cross-system guarantees; unknown outcomes need an uncertain state.

### Do these twenty tests validate Claude Managed Agents?

No. They exercise our local educational SQLite code without models, hosted sessions, vaults or real messaging channels.

---

> © 2026 Author: Mycelium Protocol. Original analysis and teaching code are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted. Third-party articles, images and service documentation retain their own rights.
