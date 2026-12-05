---
title: "PerPay：支付宝静态码收款，自动对账仍有门槛"
titleEn: "PerPay: Static Alipay QR Codes, Reconciliation Boundaries"
description: "PerPay把个人支付宝静态收款码、金额分配、服务端查账和签名回调串成自部署流程，无需手机端挂机监听。我们固定源码版本，在隔离数据库中运行订单、流水、对账与通知测试，核查实际能力。它仍需要已上线且有账务明细查询权限的应用，金额异常、履约去重和退款处理需要业务方接手；多网站管理也不等于管理员权限隔离。"
descriptionEn: "PerPay links static Alipay QR codes to orders with amount matching and signed callbacks. We test 95 local cases and explain permissions and payment limits."
wechatTitle: "PerPay：静态码收款，自动对账有门槛"
wechatDigest: "不用手机挂机，但仍需查账权限；95项本地测试核查订单、对账和通知边界。"
pubDate: "2026-12-05"
updatedDate: "2026-12-05"
category: "Tech-News"
tags: ["PerPay", "支付宝", "开源", "自托管", "支付系统"]
heroImage: "../../assets/images/perpay-alipay-static-code-reconciliation-boundaries-banner.jpg"
lastPublishedAt: "2026-12-05T16:19:08Z"
---

> **一句话结论**：PerPay让个人开发者用支付宝静态收款码接入自动对账与签名回调，省掉手机挂机监听；仍须取得账务查询权限，并由业务端负责验签、幂等履约和异常退款处理。

## PerPay怎样知道是哪一笔订单？

PerPay是可自部署的支付宝个人收款系统。我们核对的是 Mashiro0619/PerPay，MIT许可证，固定提交 `0580b8642ea2cb872269b90acfdbb925550e4d78`，package版本1.1.0；核查日期为2026年12月5日。

一手仓库：https://github.com/Mashiro0619/PerPay

它把订单与静态收款码连接起来的方法，是为订单分配不同的应付金额。例如商品原价10.00元，收银台可能要求付10.03元；这只是README举例，不代表每单固定加三分钱。付款人必须按照完整应付金额支付。

服务器定时调用支付宝账务明细接口，再按收款账号、金额与付款时间匹配订单。匹配确认后，PerPay通知业务网站。这里的“免挂机”是免手机端监听程序，服务器仍要持续运行查账任务。

![小M把不同金额的付款硬币放入对应订单凹槽，匹配结果送回业务网站](../../assets/images/perpay-alipay-static-code-reconciliation-boundaries-fig-01.png)

金额相等还不足以成为完整支付证明。不同账号、时间窗口、金额槽位重用和重复流水都可能影响判断。项目保留候选证据、异常与争议处理，表明它把自动匹配当作一条有条件的业务规则，而非扫描二维码后就无条件发货。

## 免商户签约，是否意味着没有接入门槛？

仍有门槛。仓库要求准备收款码或经营码，以及一个已上线、开通“账务明细查询”权限的支付宝开放平台应用。对应接口是 `alipay.data.bill.accountlog.query`；应用处于开发中，或接口权限不足，不能按部署说明正常查账。

配置指南：https://github.com/Mashiro0619/PerPay/blob/0580b8642ea2cb872269b90acfdbb925550e4d78/docs/alipay-setup.md

“免商户签约”应按项目的静态码路径理解，不能推导为任何个人账户都必然获得该接口权限，也不是支付宝官方产品或平台认可的承诺。能否接入自己的账号，应以支付宝控制台当前审核和权限结果为准。

| 环节 | 项目提供什么 | 仍需自己完成什么 |
|---|---|---|
| 收款入口 | 静态码收银台、应付金额分配 | 配置收款账号，确认应用上线和查账权限 |
| 订单确认 | 查账、匹配、异常集中处理 | 核对金额不符、超时和重复付款 |
| 业务通知 | 签名回调、退避重试、手动重发 | 验签、事件去重、订单版本检查与唯一履约 |
| 退款处理 | 外部退款后的状态登记 | 实际退款转账、客户沟通与争议处理 |

## 95项本地测试能证明什么？

Mycelium Protocol在克隆目录安装锁定依赖，运行6个原仓库测试文件：流水规范化、API签名、订单存储、对账存储、通知模型及通知存储。结果为95项通过、0失败、0跳过。测试使用临时数据库及合成付款数据，没有配置真实支付宝凭据或发起真实付款。

命令为 `node --experimental-strip-types --test --test-isolation=process --test-concurrency=2`，后接上述6个测试路径。实际环境是macOS ARM64、Node.js 26.10.0；项目声明的生产运行范围为Node.js 24.15以上、低于25，因此这次通过不能替代其推荐版本与Docker部署验证。

原测试覆盖了金额字符串转整数分、非法时间拒绝、请求内容篡改拒绝、相同订单请求重放、重复扫描不重复结算，以及持久通知事件的重试与确认等行为。我们没有自行重写匹配算法来制造一个容易通过的演示，而是执行仓库已有实现及其断言。

这些结果支持“所选本地账务逻辑能按测试预期工作”，不证明真实接口持续可用、付款匹配没有遗漏，或系统已经通过完整安全审计。未执行完整测试套件、前端端到端、真实收款、平台风控或业务发货联调。

## 为什么回调成功还需要业务端去重？

到账确认、通知送达、发货成功是三个不同状态。PerPay提供原生HMAC API及易支付V1/V2兼容接口；接入哪种协议，就应遵循相应的签名与回执规则，不能把它们混为一套。

原生接入指南：https://github.com/Mashiro0619/PerPay/blob/0580b8642ea2cb872269b90acfdbb925550e4d78/docs/integration-quickstart.md

原生通知要求对原始请求体进行验签，在业务事务提交后返回指定的JSON回执；简单返回文本 `success` 或HTTP 204不算有效确认。请求签名时间戳以秒计，Webhook时间戳以毫秒计，实现时也要分清。

![小M让签名信封通过验签孔，再把重复事件挡在唯一发货盒外](../../assets/images/perpay-alipay-static-code-reconciliation-boundaries-fig-02.png)

业务端应按事件ID去重、检查订单金额与币种，并防止较旧订单版本覆盖新状态。浏览器返回商家页面仅用于展示，不能凭同步跳转参数发货。通知可能重试，而“第一次没有收到响应”不等于第一次没有执行成功。

同样，“标记已退款”是登记外部退款结果，PerPay不直接发起退款转账。把这个按钮理解成钱已经退回，会让后台状态与真实资金发生分离。

## 自部署的数据边界在哪里？

一个实例可管理多个业务网站和多个支付宝账号，按固定、随机或权重分配；技术栈为Node.js、TypeScript、Hono、SQLite与React。Docker部署面向amd64/arm64，正式使用还需要HTTPS域名和反向代理。

但多网站不等于多管理员隔离。隐私文档说明，后台切换网站是数据筛选，同一个管理员会话能够访问实例全部数据。项目主密钥保护数据库里的凭据，并不加密整个SQLite文件。

隐私说明：https://github.com/Mashiro0619/PerPay/blob/0580b8642ea2cb872269b90acfdbb925550e4d78/docs/privacy.md

![小M把数据库账本和主密钥分别装进备份盒，旁边保留人工异常处理台](../../assets/images/perpay-alipay-static-code-reconciliation-boundaries-fig-03.png)

查账可能带回该账户相应时段全部收支，包括与PerPay无关的交易、对方信息和备注。专用收款账号、备份与主密钥分别保存，因而属于这个架构的实际使用条件。我们会把它看作个人站点的收款与对账工作台，而不是已经替业务承担了资金、售后和权限管理的支付平台。

想理解通知类工具的另一种依赖链，可对照本站的短信转发分析：https://blog.mushroom.cv/blog/sms-forwarding-esp32-ml307-local-notification-guide/

## 常见问题

### PerPay需要手机一直挂机吗？

不需要手机端监听程序，但服务器仍要运行定时查账与通知任务。还需具备已上线应用及账务明细查询权限，不能只上传一个收款码就完成自动确认。

### 能自动退款，也能免去业务端验签吗？

不能。项目不直接执行退款转账；原生回调仍要求业务端验签、校验订单，并实现去重与幂等履约。退款登记和真实退钱是不同动作。

### 95项测试通过，是否意味着可以直接生产收款？

不意味着。此次仅运行6个原测试文件，使用临时数据库与合成数据，未验证真实支付宝权限、真实付款、推荐Node版本、Docker或完整安全与业务联调。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。第三方源码及文档保留原MIT许可证。

<!--EN-->

> **TL;DR**: PerPay connects static Alipay QR payments to orders through amount allocation, server-side reconciliation and signed callbacks. It removes phone-side monitoring, while application permissions, verified fulfillment and actual refunds remain separate responsibilities.

## How does PerPay identify a payment?

PerPay is a self-hosted personal Alipay collection system from Mashiro0619/PerPay. This review pins commit `0580b8642ea2cb872269b90acfdbb925550e4d78`, package version 1.1.0, under MIT, checked on December 5, 2026.

Primary repository: https://github.com/Mashiro0619/PerPay

The service assigns a small addition to an order's base price to distinguish payable amounts. The README illustrates a 10.00-yuan item requiring 10.03 yuan; it does not promise a fixed three-cent addition for every order. Customers must pay the exact displayed amount.

A server periodically queries Alipay account transactions, matching account, amount and payment time before notifying the business website. Removing phone monitoring does not remove the continuously running server. Amount equality alone also does not establish an unconditional right to fulfill an order: account identity, timing, reused slots and duplicate transactions matter.

![Little M places payments into distinct order slots before reporting a match](../../assets/images/perpay-alipay-static-code-reconciliation-boundaries-fig-01.png)

## Does avoiding merchant signing remove prerequisites?

No. The pinned setup guide requires a collection QR code and an online Alipay Open Platform application with account-detail query permission, specifically `alipay.data.bill.accountlog.query`. An application still in development or lacking permission cannot follow this workflow successfully.

Setup guide: https://github.com/Mashiro0619/PerPay/blob/0580b8642ea2cb872269b90acfdbb925550e4d78/docs/alipay-setup.md

The project's description of avoiding merchant signing refers to its static-code approach. It does not establish that every personal account will receive API access, or that Alipay endorses the software. Actual application approval and permissions must be checked in the platform console.

| Stage | Supplied by PerPay | Retained responsibility |
|---|---|---|
| Collection | Static-code checkout and payable amounts | Account setup and query permission |
| Confirmation | Transaction polling and conditional matching | Resolving wrong amounts, late and repeated payments |
| Notification | Signatures, retries and manual resending | Verification, deduplication and unique fulfillment |
| Refund | Recording an externally completed refund | Actual money transfer and customer support |

## What did our 95 local tests establish?

Mycelium Protocol installed locked dependencies inside a disposable clone and ran six original test files: `ledger-model`, `api-signature`, `order-store`, `reconciliation-store`, `notifications-model` and `notifications-store`. All 95 tests passed, with zero failures and skips. The fixtures use temporary databases and synthetic transactions, without real Alipay credentials or payments.

The runner was `node --experimental-strip-types --test --test-isolation=process --test-concurrency=2`, followed by those six file paths. Our environment was macOS ARM64 with Node.js 26.10.0. The project's declared production engine range is Node.js >=24.15.0 and <25, so this run does not validate its recommended Node release or container deployment.

Selected assertions cover integer-cent normalization, invalid timestamps, modified request rejection, exact order replay, repeated reconciliation and durable notification retry/acknowledgment. We ran the original implementation and assertions rather than replacing the matching logic with a simplified demonstration.

Passing these cases supports the tested local accounting behaviors. It does not establish live API reliability, zero missed payments or a completed security audit. We did not run the full suite, browser end-to-end tests, real payment reconciliation, platform account checks or actual delivery integration.

## Why must the receiving business still deduplicate?

Payment confirmation, notification delivery and successful fulfillment are separate events. PerPay supports a native HMAC API and compatible EPay V1/V2 endpoints. Each protocol has its own signature and acknowledgment requirements.

Native integration: https://github.com/Mashiro0619/PerPay/blob/0580b8642ea2cb872269b90acfdbb925550e4d78/docs/integration-quickstart.md

For native callbacks, verify the raw request bytes and commit the business transaction before returning the specified JSON acknowledgment. A text `success` response or HTTP204 is not a valid native acknowledgment. Request authentication timestamps use seconds, while webhook timestamps use milliseconds.

![Little M verifies a signed envelope and blocks duplicate events from the fulfillment box](../../assets/images/perpay-alipay-static-code-reconciliation-boundaries-fig-02.png)

The receiving website should check order identity, amount and currency, deduplicate event IDs and prevent older order versions from rolling state backward. A browser return URL is a display mechanism, not sufficient evidence to deliver goods. Retrying a notification does not prove the first attempt failed to perform its side effect.

Likewise, marking an order refunded only records an external refund. PerPay does not initiate the refund transfer. Treating that label as proof that money moved would confuse accounting state with actual funds.

## Where is the self-hosting boundary?

One instance manages multiple websites and Alipay accounts, using fixed, random or weighted allocation. The stack includes Node.js, TypeScript, Hono, SQLite and React. Docker supports amd64/arm64, while a production setup requires HTTPS and a reverse proxy.

Multiple websites do not create separate administrator tenants. The privacy documentation explicitly describes website switching as filtering under one administrator session. Its master key encrypts stored credentials, not the entire SQLite database.

Privacy documentation: https://github.com/Mashiro0619/PerPay/blob/0580b8642ea2cb872269b90acfdbb925550e4d78/docs/privacy.md

![Little M separates database and master-key backups while keeping an exception desk available](../../assets/images/perpay-alipay-static-code-reconciliation-boundaries-fig-03.png)

Polling may retrieve all income and spending during the queried interval, including unrelated transactions, counterparties and notes. A dedicated collection account and independently protected database/key backups follow from that design. PerPay is best understood as a collection and reconciliation workbench whose operator retains responsibility for fulfillment and exceptions.

Related notification infrastructure analysis: https://blog.mushroom.cv/blog/sms-forwarding-esp32-ml307-local-notification-guide/

## FAQ

### Does PerPay require an always-on phone?

No phone-side listener is required. A running server must still query transactions and deliver notifications, using an online application with the required account-query permission.

### Does PerPay transfer refunds or remove callback verification?

No. Refund labels record an externally completed transfer. Businesses must verify native callbacks, validate order details and deduplicate fulfillment.

### Do 95 passing tests establish production readiness?

No. Six selected original test files used synthetic fixtures and temporary databases. Live payments, platform approval, the recommended Node version, Docker and complete security or business integration were not tested.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted. Third-party code and documentation retain their MIT license.
