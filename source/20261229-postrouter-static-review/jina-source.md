Title: GitHub - bruceunx/PostRouter: Personal Post Manage Dashboard

URL Source: https://github.com/bruceunx/PostRouter

Markdown Content:
[![Image 1: PostRouter Logo](https://github.com/bruceunx/PostRouter/raw/main/public/favicon.svg)](https://github.com/bruceunx/PostRouter/blob/main/public/favicon.svg)

**Auto-fill safely. Never auto-publish.**  
Manage posts, scored trends, and leads across 10 platforms while protecting your accounts.

[![Image 2: MIT License](https://camo.githubusercontent.com/618786f9896bb8b6e84f9a4906eba92f163c4204802f2ae00e9aa274d555a334/68747470733a2f2f696d672e736869656c64732e696f2f62616467652f4c6963656e73652d4d49542d3136413334413f7374796c653d666f722d7468652d6261646765)](https://github.com/bruceunx/PostRouter/blob/main/LICENSE)[![Image 3: 10 Platforms](https://camo.githubusercontent.com/29ff5e6704d97703d9328dc7c0bb9eda17c89da065821b85d775037da21ddb79/68747470733a2f2f696d672e736869656c64732e696f2f62616467652f506c6174666f726d732d31302d3144344544383f7374796c653d666f722d7468652d6261646765)](https://camo.githubusercontent.com/29ff5e6704d97703d9328dc7c0bb9eda17c89da065821b85d775037da21ddb79/68747470733a2f2f696d672e736869656c64732e696f2f62616467652f506c6174666f726d732d31302d3144344544383f7374796c653d666f722d7468652d6261646765)[![Image 4: Never Auto-Publish](https://camo.githubusercontent.com/adf7d411dd26160c86681c6b5412d1e8d22e7804e90069c12e8cb9ad6e9c54c1/68747470733a2f2f696d672e736869656c64732e696f2f62616467652f4175746f2d2d5075626c6973682d4e657665722d4443323632363f7374796c653d666f722d7468652d6261646765)](https://camo.githubusercontent.com/adf7d411dd26160c86681c6b5412d1e8d22e7804e90069c12e8cb9ad6e9c54c1/68747470733a2f2f696d672e736869656c64732e696f2f62616467652f4175746f2d2d5075626c6973682d4e657665722d4443323632363f7374796c653d666f722d7468652d6261646765)[![Image 5: Cloudflare Free Tier](https://camo.githubusercontent.com/5ca0a686e2b78987b9af31ab35ab433517ead68f9122238b001ca144fa584754/68747470733a2f2f696d672e736869656c64732e696f2f62616467652f436c6f7564666c6172652d467265655f546965722d4633383032303f7374796c653d666f722d7468652d6261646765266c6f676f3d636c6f7564666c617265266c6f676f436f6c6f723d7768697465)](https://camo.githubusercontent.com/5ca0a686e2b78987b9af31ab35ab433517ead68f9122238b001ca144fa584754/68747470733a2f2f696d672e736869656c64732e696f2f62616467652f436c6f7564666c6172652d467265655f546965722d4633383032303f7374796c653d666f722d7468652d6261646765266c6f676f3d636c6f7564666c617265266c6f676f436f6c6f723d7768697465)

[**English**](https://github.com/bruceunx/PostRouter#english) · [**简体中文**](https://github.com/bruceunx/PostRouter#%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87) · [Cloudflare Setup](https://github.com/bruceunx/PostRouter#free-cloudflare-self-hosting) · [MIT License](https://github.com/bruceunx/PostRouter/blob/main/LICENSE)

## Screenshots

[](https://github.com/bruceunx/PostRouter#screenshots)
**Post Management & Account Safety**

[![Image 6: PostRouter Overview Dashboard](https://github.com/bruceunx/PostRouter/raw/main/docs/assets/overview.svg)](https://github.com/bruceunx/PostRouter/blob/main/docs/assets/overview.svg)**Scored News, Trends & Materials**

[![Image 7: PostRouter Feeds and Trend Scoring](https://github.com/bruceunx/PostRouter/raw/main/docs/assets/feeds.svg)](https://github.com/bruceunx/PostRouter/blob/main/docs/assets/feeds.svg)

* * *

## English

[](https://github.com/bruceunx/PostRouter#english)
**PostRouter** is a **safe, platform-compliant post management center**. Unlike auto-posting bots, **PostRouter never auto-publishes**—it only **auto-fills prepared drafts** so you always review and click **Publish** yourself.

### Why PostRouter

[](https://github.com/bruceunx/PostRouter#why-postrouter)
*   **Account Safety First:** Follows platform rules. No cookie scraping, no bots, no auto-publish.
*   **10 Platforms in One Place:** Manage drafts, calendar schedules, tasks, media, and history for X, LinkedIn, Facebook, Instagram, TikTok, Reddit, Xiaohongshu, Douyin, Bilibili, and WeChat MP.
*   **Auto-Fill Extension:** Fills drafts into platform composers, clips web inspiration, and syncs published history (read-only).
*   **Scored News & Trends:** Pulls feeds (including Horizon), deduplicates, and scores topics to spark popular posts.
*   **Materials for Leads:** Collect, tag, translate, and convert leads or ideas straight into drafts.
*   **Privacy & Control:** EN/ZH UI, optional BYO AI, backup export, safety confirmations, and admin toggles (Demo Account & Public Registration).

### Free Cloudflare Self-Hosting

[](https://github.com/bruceunx/PostRouter#free-cloudflare-self-hosting)
**Needs:** Free [Cloudflare](https://www.cloudflare.com/) account, [Bun](https://bun.sh/), Git. _(R2 may ask for payment verification even on the free tier.)_

# 1. Clone, install & log in
git clone <your-repo-url> && cd postrouter
bun install
bunx wrangler@4 login

# 2. Create free resources (save printed D1 database_id and KV id)
bunx wrangler@4 d1 create postrouter-db
bunx wrangler@4 r2 bucket create postrouter-media
bunx wrangler@4 kv namespace create SELECTORS_KV

1.   **Update `wrangler.jsonc`:** Replace `d1_databases[0].database_id` and `kv_namespaces[0].id` with your IDs _(rename `name` / `bucket\_name` if needed)_.

# 4. Initialize database
bun run db:migrate:remote

# 5. Set secrets (generate a key with: openssl rand -hex 32)
bunx wrangler@4 secret put BETTER_AUTH_SECRET
bunx wrangler@4 secret put APP_URL             # e.g. https://postrouter.<subdomain>.workers.dev

# Optional:
bunx wrangler@4 secret put ADMIN_EMAILS        # comma-separated admin emails
bunx wrangler@4 secret put DEMO_LOGIN_ENABLED  # true/false (default: false)
bunx wrangler@4 secret put DISABLE_SIGNUP      # true/false

# 6. Deploy
bun run cf:deploy

*   **First run:** Verify `APP_URL` matches your deployed URL (no trailing slash). Sign in with an `ADMIN_EMAILS` email to adjust Settings, admin toggles, and optional AI keys.
*   **Extension (optional):**`chrome://extensions` or `edge://extensions` → **Developer Mode** → **Load unpacked** → select `extension/`.
*   **Update:**`bun install && bun run db:migrate:remote && bun run cf:deploy`
*   **Local dev:**`cp .env.example .env && bun run dev:bun`

* * *

## 简体中文

[](https://github.com/bruceunx/PostRouter#%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87)
**PostRouter** 是一个**安全、合规的多平台发帖管理中心**。与自动发帖机器人不同，**PostRouter 绝不自动发帖**——我们仅提供**草稿自动填充**，最终**「发布」**始终由你亲自确认，全力守护账号安全。

### 核心亮点

[](https://github.com/bruceunx/PostRouter#%E6%A0%B8%E5%BF%83%E4%BA%AE%E7%82%B9)
*   **账号安全优先：** 严格遵守平台规则。不抓 Cookie、无机器人、不自动发帖。
*   **统一管理 10 大平台：** 在一处管理 X、LinkedIn、Facebook、Instagram、TikTok、Reddit、小红书、抖音、Bilibili、微信公众号的草稿、日历、任务、媒体与历史。
*   **自动填充浏览器扩展：** 一键填充草稿到发布页、收藏灵感，并只读同步已发布历史。
*   **热点提取与评分：** 汇聚新闻、趋势与订阅源（含 Horizon），去重评分，发掘热门选题。
*   **素材库管理线索：** 收藏、标签、翻译线索与灵感，一键转为帖子草稿。
*   **隐私与管理：** 中英双语、可选自有 AI、备份导出、危险操作确认、管理员开关（演示账号 / 公开注册）。

### 免费 Cloudflare 自部署

[](https://github.com/bruceunx/PostRouter#%E5%85%8D%E8%B4%B9-cloudflare-%E8%87%AA%E9%83%A8%E7%BD%B2)
**准备：** 免费 [Cloudflare](https://www.cloudflare.com/) 账号、[Bun](https://bun.sh/)、Git。_（R2 免费额度内部分账号也需验证支付方式。）_

# 1. 克隆、安装并登录
git clone <你的仓库地址> && cd postrouter
bun install
bunx wrangler@4 login

# 2. 创建免费资源（记下返回的 D1 database_id 与 KV id）
bunx wrangler@4 d1 create postrouter-db
bunx wrangler@4 r2 bucket create postrouter-media
bunx wrangler@4 kv namespace create SELECTORS_KV

1.   **修改 `wrangler.jsonc`：** 将 `d1_databases[0].database_id` 和 `kv_namespaces[0].id` 替换为你的 ID*（按需修改 `name` / `bucket_name`）*。

# 4. 初始化数据库
bun run db:migrate:remote

# 5. 设置密钥（可用 openssl rand -hex 32 生成随机密钥）
bunx wrangler@4 secret put BETTER_AUTH_SECRET
bunx wrangler@4 secret put APP_URL             # 例：https://postrouter.<子域名>.workers.dev

# 可选：
bunx wrangler@4 secret put ADMIN_EMAILS        # 管理员邮箱，逗号分隔
bunx wrangler@4 secret put DEMO_LOGIN_ENABLED  # true/false（默认关闭）
bunx wrangler@4 secret put DISABLE_SIGNUP      # true/false

# 6. 部署
bun run cf:deploy

*   **首次使用：** 核对 `APP_URL` 与部署地址一致（无末尾斜杠），用 `ADMIN_EMAILS` 邮箱登录，在**设置**中管理开关与可选 AI 密钥。
*   **浏览器扩展（可选）：**`chrome://extensions` 或 `edge://extensions` → **开发者模式** → **加载已解压的扩展程序** → 选择 `extension/`。
*   **更新：**`bun install && bun run db:migrate:remote && bun run cf:deploy`
*   **本地开发：**`cp .env.example .env && bun run dev:bun`

* * *

Licensed under the [MIT License](https://github.com/bruceunx/PostRouter/blob/main/LICENSE).
