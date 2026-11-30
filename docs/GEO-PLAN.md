# GEO 改进规划（2026-11-30 起）

目标：让文章既能被搜索引擎排上，又能被 ChatGPT / Perplexity / Claude / Gemini / Kimi 引用；
同时提高每次访问的浏览页数，减少「停更就掉流量」。

## 基线（2026-11-30，Cloudflare Web Analytics，近 30 天）

| 指标 | 数值 |
|---|---|
| 浏览量 / 访问 | 18,740 / 17,490（每次访问 1.07 页） |
| 来源 | 直接 69%、搜索 23%（4,350）、生态 7%、**AI 0** |
| 最近 7 天环比 | -18.8%（看板含当天不完整数据；按完整 7 天算约 -14%） |
| 每周新文章 | 8–10 月 40–60 篇 → 11-23 那周 13 篇 |

全站体检（`node scripts/geo-lint.mjs`，1057 篇）：

| 检查项 | 不合格篇数 |
|---|---|
| 中文开头无一句话结论 | 1002 |
| 中文无 FAQ（或 <3 问） | 742 |
| description 长度超标 | 774 |
| 中文标题 >36 字 | 698 |
| 缺 titleEn / descriptionEn | 12 / 32 |

页面层：部署前 0 篇输出 FAQPage schema，正文写了 FAQ 的有 324 篇。

## 第一阶段（2026-11-30）

**模板层，所有老文章自动受益**
- FAQPage JSON-LD：从正文 FAQ 区块自动抽取（`src/lib/faq-schema.ts`），兼容 `### 问题` 和 `**Q:/A:**` 两种写法。
- BreadcrumbList JSON-LD：首页 › 专题 › 文章。
- 相关文章算法重写（`src/lib/related-posts.ts`）：标签归一 + IDF 加权 + slug 关键词，分类只做平局加成。
- 文末「所属专题」入口。

**专题页**（`/topics/`，数据在 `src/data/topics.ts`）
- 三个常青专题：AI 编程 Agent、本地大模型、AI 视频生成（按历史流量和标签热度选出）。
- 四个日更栏目统一入口：以太坊研究日报、Agent 开发日报、AI 羊毛与鸡蛋、专题研究。
- 每个专题页：一句话结论 + 必读 + 全部文章（按月）+ 中英 FAQ；CollectionPage + ItemList + FAQPage + BreadcrumbList schema。
- 首页最上方专题条、页头 🧭、页脚链接、sitemap、llms.txt 都已接入。

**发文流程**
- `docs/TEMPLATE.md` 重写：标题公式、描述写法、专题标签、结论段、FAQ 固定格式。
- `scripts/publish-blog.sh` 调 `geo-lint --strict --new-post`：2026-12-01 起的新文章缺结论段或中英 FAQ（≥3 问）直接拦下。
- blog-publisher / seo-geo skill 同步更新。

**老文章**
- 历史流量最高的 40 篇补一句话结论和中英 FAQ（只插入、不改原文，答案只用文中已有事实，不改 `updatedDate`）。单独一个 PR，和本 PR 的代码改动分开审。

## 第二阶段：老文章批量补齐（持续）

按「流量 × 缺口」排序，每批 20–40 篇，由子 agent 补，人工抽查后合并：

1. 先补「有 FAQ 但无结论段」的文章（只加一行，风险最低）。
2. 再补「既无结论也无 FAQ」、且属于三个专题的文章（专题页会把流量导过去）。
3. 最后处理 description / 标题超长：**会改变搜索结果里的展示文本，需要作者确认后再批量做。**

拿下一批候选：`node scripts/geo-lint.mjs --json`，按 `tldr-zh` / `faq-zh` 筛选，再和 `/api/analytics.json` 的 `pages` 交叉排序。

硬规则（沿用第一阶段 brief）：只插入不改写；答案不得超出原文事实；不改 frontmatter；每批一个 PR，PR 要小。

## 第三阶段：观测与迭代

- 每周看一次：搜索来源占比、AI 来源（`referers.ai`）、每次访问页数、专题页浏览量。
- 专题页浏览量起来后，按流量再增设专题（候选：Agent 记忆与上下文、语音/TTS、Web3 账户抽象）。
- 看板 7 天环比改为两个完整 7 天对比（需改 `functions/api/analytics.json.js`，待作者确认）。
- AI 来源长期为 0 时，检查 `referers` 的 AI 归类规则是否覆盖 chatgpt.com / perplexity.ai / kimi.com / doubao.com 等来源。
