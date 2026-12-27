---
title: "GSC MCP 将撤下：正式 API 怎么接"
titleEn: "Search Console MCP Is Being Withdrawn: Use the API"
description: "Google Search Console 的未公开 MCP 已被确认将撤下。核对最新表态、AI 数据缺失指标、generativeAi 参数和 OAuth 边界，并给出正式 API 的报表设计。"
descriptionEn: "Google's unannounced Search Console MCP is set for removal. Review the primary statement, AI reporting limits, REST parameters, OAuth choices and a reproducible reporting design."
pubDate: "2026-12-27"
updatedDate: "2026-12-27"
category: "Tech-News"
tags: ["Google Search Console", "MCP", "SEO", "OAuth", "AI Overviews"]
heroImage: "../../assets/images/google-search-trends-mcp-guide-banner.jpg"
wechatTitle: "GSC MCP 将撤下，正式 API 怎么接"
wechatDigest: "别再照搬五分钟接入：核对撤下表态、AI数据边界，以及正式API和OAuth的正确关系。"
lastPublishedAt: "2026-12-27T13:57:56Z"
---

> **一句话结论**：这条消息已有重要后续：John Mueller 表示 Search Console 的未公开 MCP 会被撤下；长期集成应围绕正式 API，而不是把它当作刚发布的稳定入口。

“Google 悄悄开放 GSC MCP，五分钟就能让 AI 查数据”很容易让人立刻去配凭据。但截至 2026-12-27，这份接入建议需要先更新。真正值得保留的是读取搜索表现的需求，而不是某个尚未获得正式支持的连接地址。

本文仅核对公开文档、报道及当事人的公开记录，**未连接 MCP、未读取任何站点数据、未创建 OAuth 应用或修改账号配置，也未调用模型验证**。封面为既有搜索数据分析主题示意图，并非真实 GSC 界面或本次账户数据；正文为原创静态工程图。

## 先更新事件时间线

12 月 9 日，Google Search Central 正式宣布将生成式 AI 表现数据加入 Search Console API。12 月 22 日的行业报道则记录了位于 `https://searchconsole.googleapis.com/mcp` 的未公开接口，称当时可见 `sites_list`、`query` 两个只读工具。后者属于媒体和社区的历史观察，不是本文重新扫描工具列表的结果。

12 月 24 日，John Mueller 在回应相关讨论时明确写道：

> Yes, it will be taken down.

原帖与父帖上下文均可公开核对：
https://bsky.app/profile/johnmu.com/post/3n5h2iv7pk22u

本文读取到的原始记录时间为 `2026-12-24T21:44:46.272Z`。**“会被撤下”不等于本文已证明它现在离线**；具体停用时间和未来是否正式发布，都不应自行补全。Google 当前支持产品列表中也未列出 Search Console，但列表缺席只是旁证，Mueller 的直接表态才是关键更新。

![正式API、社区发现与撤下表态的时间线](../../assets/images/google-search-console-mcp-withdrawal-api-guide-fig-01.jpg)

因此，不宜继续把这条消息包装为“官方刚上线、建议立刻接入”的教程。下面讨论的是可以保留的正式数据路径与工程设计。

## 三种 scope，不要混成一个参数

| 层次 | 写法 | 含义 |
| --- | --- | --- |
| OAuth 授权 | `https://www.googleapis.com/auth/webmasters.readonly` | 允许应用在账户已有权限内执行相应只读操作 |
| 报道中的 MCP 工具参数 | `GENERATIVE_AI` | 未公开 MCP 的历史参数写法，不能当作 REST 契约 |
| 正式 Search Analytics REST 参数 | `"scope": "generativeAi"` | 选择生成式 AI 表现数据 |

Google 正式 API 文档使用小写开头的 `generativeAi`，不是全大写常量。OAuth 权限解决“应用可以读什么”，表现范围参数解决“这次要哪类数据”；两者不会相互替代。只读授权也不会自动给账户增加某个站点的访问权。

![OAuth授权、MCP历史参数与REST表现范围的区别](../../assets/images/google-search-console-mcp-withdrawal-api-guide-fig-02.jpg)

## AI 数据并没有“排名四件套”

Google 12 月 9 日公告明确列出 AI 范围内的点击、曝光和 CTR，**不包含平均排名及搜索词级拆分**。可以按页面、日期、国家或设备分析，但不要把普通搜索报表的字段原封不动套进 AI 报表。

正式 API 的 AI 范围支持 `web`、`webMultimodal` 和 `discover`，历史数据从 2026-05-18 起可用。分析时应记录所选类型；也不要仅凭一个 AI 汇总结果，就假定能把 AI Overviews 和 AI Mode 各自独立拆出。

一个根据正式文档编写的请求体示意如下，**仅展示参数，没有在本文执行**：

```json
{
  "startDate": "2026-11-01",
  "endDate": "2026-11-30",
  "type": "web",
  "scope": "generativeAi",
  "dimensions": ["page"],
  "rowLimit": 1000
}
```

它对应有文档的 `searchAnalytics.query`，站点标识应使用账户获准访问的 property。接收端应允许 AI 响应缺少 `position`；缺失不是排名为零。

“MCP 没有 URL 检查或站点地图工具”也只是该接口当时的工具覆盖情况。正式 Search Console API 另有 URL Inspection 与 Sitemaps 资源，不能由一个 MCP 的工具清单推断整个 API 的功能。

## OAuth：不要照抄 External、发布、Desktop 三连

Google 的 OAuth 文档要求客户端类型与应用形态匹配。Desktop app 对应本机应用或 CLI；使用远程回调的应用需要按其实际授权流程配置。不是所有 AI 工具都能接受同一套自定义凭据。

External 是受众设置，Desktop 是客户端类型，发布状态又是第三个决定。Google 文档说明，External 且处于 Testing 状态时，涉及此类非基础个人资料 scope 的刷新令牌通常七天过期。但把应用转为发布状态，不等于完成所有验证，更不代表令牌永不过期或可以忽略组织策略。

如果以后要做正式集成，先按以下顺序确定方案：

1. 选定应用和部署位置，确认其支持的 OAuth 流程与回调方式。
2. 启用 Search Console API，按应用形态建立客户端，声明最小只读权限。
3. 由拥有相应 property 权限的账户授权，用成熟 Google 授权库管理令牌。
4. 将凭据留在客户端的凭据存储中，不粘贴进提示词、文章或公开配置。

这是一份配置设计顺序，本文未替用户执行。也不把“约五分钟”当成完成授权、验证、组织审批和稳定报表的时间承诺；接口接入本身亦不说明 AI 客户端、托管和维护都零成本。

## 工程上先做好报表，再加自然语言

可考虑把正式 API 放在一个窄的只读适配层后面，供固定报表或经授权的工具调用。核心不是对话界面，而是每个结论能否追溯到一次明确的数据请求。

建议每份报表保留 property、日期区间、`type`、表现 `scope`、维度、筛选、抓取时间与原始响应，并明确覆盖范围。这个设计无需依赖未公开的 Google MCP，也不要求先引入模型。

![限定请求、正式API、证据记录与报表解释的建议流程](../../assets/images/google-search-console-mcp-withdrawal-api-guide-fig-03.jpg)

最容易失真的地方有四个：

- **把部分行求和当总数。** API 文档明确不保证返回全部数据行。分页有助于读取可返回的行，但不能解除底层覆盖限制；总量应另用匹配口径的汇总请求核对，并记录差异。
- **直接平均 CTR。** 汇总 CTR 应由汇总点击除以汇总曝光计算，曝光为零时单独处理，不能平均每一行的百分比。
- **把 overall 与 AI 相加。** 默认 `overall` 已包含 AI。两个范围不是互斥分组；若口径、覆盖和可加性没有对齐，也不要机械相减后声称得到了完整“非 AI 流量”。
- **用空值编造解释。** 没有返回行可能有多种原因，缺少查询词和平均排名也不是模型可以补出来的数据。

Google 对 API 的负载和请求频率有配额。缓存已抓取的区间、限制重复查询、记录失败及等待重试，比让助手无边界反复拉取数据更适合长期维护。采集与解释分开后，即使未来换工具或 Google 正式推出 MCP，已有报表口径也能保留。

## 常见问题

### 这个 MCP 已经正式发布了吗？

不能这么说。社区观察到了 Google 域名下的接口，但 John Mueller 随后表示它会被撤下。本文没有验证当前在线状态，也没有未来发布时间。

### AI 搜索数据还有正式渠道吗？

有。Google 已在正式 Search Console API 中提供 `scope: "generativeAi"`。它不提供 AI 范围的搜索词级拆分和平均排名。

### 现在必须创建 Desktop OAuth 客户端吗？

不必把某种客户端当作所有工具的统一要求。应根据本机、Web 或服务端应用形态及所用工具的支持情况设计授权，本文没有创建任何客户端。

## 资料与核对入口

- Mueller 原帖：https://bsky.app/profile/johnmu.com/post/3n5h2iv7pk22u
- Google 正式 AI API 公告：https://developers.google.com/search/blog/2026/12/search-console-api-ai-platforms
- Search Analytics 请求参考：https://developers.google.com/webmaster-tools/v1/searchanalytics/query
- Google MCP 支持产品：https://docs.cloud.google.com/mcp/supported-products
- Google OAuth 与令牌生命周期：https://developers.google.com/identity/protocols/oauth2
- API 资源目录：https://developers.google.com/webmaster-tools/v1/api_reference_index
- API 配额：https://developers.google.com/webmaster-tools/limits
- 早期报道及后续更新：https://www.seroundtable.com/google-search-console-mcp-42834.html
- 12 月 22 日工具观察：https://www.searchenginejournal.com/google-server-lets-ai-assistants-query-search-console-data/602670/

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: John Mueller has said the unannounced Search Console MCP will be taken down. Build lasting integrations around the documented API rather than treating this endpoint as a supported launch.

The circulating five-minute setup advice needs an update. On December 24, 2026, Mueller directly confirmed the intended removal. We checked his public post and its parent context; this does not establish that the endpoint is already offline or give a shutdown date.

Primary statement: https://bsky.app/profile/johnmu.com/post/3n5h2iv7pk22u

**Scope:** This is a static review of public statements and documentation as of December 27, 2026. We did not connect to the MCP, query a property, create OAuth credentials, change an account or call a model for validation. The existing search-analysis cover and original diagrams are illustrations, not real account data.

## Separate the launch stories

Google announced generative AI performance data in its documented API on December 9. Industry coverage on December 22 described two read-only tools, `sites_list` and `query`, at `https://searchconsole.googleapis.com/mcp`. Those are historical third-party observations, not our current tool scan. Search Console is absent from the supported MCP products page we reviewed; the direct removal statement is the stronger evidence.

![Official API announcement, community reports and intended removal](../../assets/images/google-search-console-mcp-withdrawal-api-guide-fig-01.jpg)

## Keep three meanings of scope apart

| Layer | Value | Purpose |
| --- | --- | --- |
| OAuth | `https://www.googleapis.com/auth/webmasters.readonly` | Authorize appropriate reads within existing property access |
| Historically reported MCP schema | `GENERATIVE_AI` | Undocumented tool parameter spelling |
| Documented REST request | `"scope": "generativeAi"` | Select AI performance data |

These values are not interchangeable. Permission does not grant access to an otherwise inaccessible property, and a performance filter is not an OAuth grant.

![OAuth permission versus MCP and REST reporting parameters](../../assets/images/google-search-console-mcp-withdrawal-api-guide-fig-02.jpg)

Google's official announcement specifies AI clicks, impressions and CTR, without average position or query-level breakdowns. Page, date, country and device analysis are supported. The scope works with `web`, `webMultimodal` and `discover`, with history from May 18, 2026. Do not assume this aggregate independently separates AI Overviews from AI Mode.

The Chinese section shows an unexecuted request-body illustration for the documented `searchAnalytics.query` method. Consumers must tolerate an absent AI `position` field rather than converting it into a zero ranking. Missing URL inspection or sitemap tools in the reported MCP likewise do not remove those separate resources from the official API.

## OAuth choices depend on the application

Desktop is a client type; External is an audience setting; publishing status is a separate choice. Select the client and redirect flow required by the application. Google's OAuth documentation says External applications in Testing receive seven-day refresh tokens for non-basic-profile scopes. Publishing is not synonymous with verification or permanently valid authorization.

For a future integration, first choose the application and deployment location. Enable the API, select an appropriate client, request minimum read-only access and use established Google authorization libraries. Keep credentials in the application's credential store. No configuration was performed here, and five minutes is not a reliable promise for approval and stable reporting.

## Design an auditable report first

An owned read-only adapter over the documented API can serve reports or authorized tools without depending on this unannounced endpoint. Keep collection separate from optional natural-language interpretation.

Record property, dates, type, performance scope, dimensions, filters, retrieval time and original responses. That evidence survives a change of assistant or connector.

![Bounded request, documented collection, evidence and explanation](../../assets/images/google-search-console-mcp-withdrawal-api-guide-fig-03.jpg)

Four reporting rules matter:

- Returned rows are not guaranteed to cover the entire population. Pagination does not remove that limitation; reconcile against a separate aggregate request with matching semantics.
- Calculate aggregate CTR from aggregate clicks and impressions, with explicit zero-denominator handling.
- Default `overall` already includes AI. Do not add them together or casually subtract incompatible aggregates.
- Preserve missing values as unknown. Neither absent rows nor unavailable queries justify invented explanations.

Google imposes load and request quotas. Cache repeated intervals, bound collection and record retry behavior. The value is a reproducible reporting contract, not unlimited retrieval or a promise that every client and hosting component is free.

## FAQ

### Has Google officially launched this MCP?

The observed endpoint was unannounced, and Mueller subsequently confirmed intended removal. We have not tested its current availability or established a future launch date.

### Is there a documented route to AI performance data?

Yes. The official API accepts `scope: "generativeAi"`, with the documented exclusions for average position and query-level AI data.

### Does every tool require a Desktop OAuth client?

No universal configuration follows from the story. Match authorization to the application's actual platform, redirect flow and supported credential handling.

## Sources

- Direct clarification: https://bsky.app/profile/johnmu.com/post/3n5h2iv7pk22u
- Official AI API announcement: https://developers.google.com/search/blog/2026/12/search-console-api-ai-platforms
- Request reference: https://developers.google.com/webmaster-tools/v1/searchanalytics/query
- Supported MCP products: https://docs.cloud.google.com/mcp/supported-products
- OAuth and token lifecycle: https://developers.google.com/identity/protocols/oauth2
- API resource directory: https://developers.google.com/webmaster-tools/v1/api_reference_index
- API quotas: https://developers.google.com/webmaster-tools/limits
- Historical reporting and update: https://www.seroundtable.com/google-search-console-mcp-42834.html
- December 22 tool observations: https://www.searchenginejournal.com/google-server-lets-ai-assistants-query-search-console-data/602670/

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
