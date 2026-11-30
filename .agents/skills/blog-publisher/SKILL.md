---
name: blog-publisher
description: |
  Publish bilingual Astro blog posts for blog.mushroom.cv and create WeChat Official Account drafts.

  Trigger when the user says: 发布, 发布文章, 发布blog, 发布公众号, publish blog, create WeChat draft.

  Use for:
  - turning user-provided notes, links, README summaries, or markdown into a blog post
  - generating or processing a 1200x630 banner
  - publishing to Cloudflare Pages
  - creating a WeChat draft from the final markdown

  Critical rules:
  - read this skill before publishing
  - filenames must be English slugs, never Chinese
  - default category is Tech-News
  - run SEO/GEO checks before deploy
  - finalize the slug before Blog deploy and before WeChat draft creation
  - sync with main (git pull --rebase origin main) before build & deploy to prevent wiping Cloudflare Functions
---

# Blog Publisher Skill

## Mission

Publish one complete bilingual article to the Astro blog and, when requested, create a WeChat Official Account draft from the same final markdown.

Primary site:
- Blog: `https://blog.mushroom.cv/blog/SLUG/`
- WeChat backend: `https://mp.weixin.qq.com`

Project paths:
- Blog articles: `src/content/blog/`
- Images: `src/assets/images/`
- M1 Blog publisher: `pipeline/m1/publisher.py`
- M2 WeChat publisher: `pipeline/m2/index.js`
- M3 references, if needed: `pipeline/m3/`
- Blog deploy: `scripts/publish-blog.sh` (deploy-only: `pnpm build && scripts/deploy-site.sh`). **Never run `wrangler pages deploy` directly** — see `docs/PUBLISHING-RULES.md`
- WeChat draft output: `pipeline/m2/output/`

## Trigger Words

Use this skill immediately when the user says any of:
- `发布`
- `发布文章`
- `发布blog`
- `发布公众号`
- `发布：文件路径.md`
- `publish blog`
- `create WeChat draft`

## Required Output（强制汇报，不可省略）

每次三件套完成后，**必须**以如下格式汇报结果，不得用其他废话替代：

```
✅ Blog：https://blog.mushroom.cv/blog/SLUG/
✅ 公众号草稿：已创建（media_id: XXXX）
✅ 记忆：project_SLUG.md 已写入
```

如果任何一步失败：

```
❌ Blog：部署失败，原因：XXX
❌ 公众号草稿：创建失败，原因：XXX
```

**规则**：
- Blog URL 必须是完整的 https:// 地址
- 不写 markdown 路径、banner 路径、build 输出等中间信息
- 不写"三件套汇报"等标题，直接上结果
- 不写废话段落，三行结果之外只写真正需要用户知道的异常

## Non-Negotiable Rules

1. Article filenames must be English slugs only.
2. Do not use Chinese characters in markdown or image filenames.
3. Every article frontmatter must include `category`.
4. Dates use ISO format: `YYYY-MM-DD`.
5. Default category: `Tech-News`.
6. New articles should appear at the top of `/blog/`.
7. Add the required copyright block to both Chinese and English sections.
8. Run SEO/GEO checks before deploy.
9. Create the WeChat draft only after the final slug and Blog URL are confirmed.
10. Do not create duplicate routes for the same article.
11. **Run the duplicate check BEFORE writing a single word.** See "Step 0" below. A topic
    that already exists on any of the three ledgers is not a new article.
12. **After publishing, write the topic into MemPalace.** The ledger is only useful if it
    is kept current; skipping this step is what made the 2026-09-09 duplicate possible.

Allowed categories:
- `Tech-News` default
- `Tech-Experiment`
- `Progress-Report`
- `Research`
- `DN`

## Standard Frontmatter

```yaml
---
title: "中文标题"
titleEn: "English Title"
description: "中文描述"
descriptionEn: "English description"
wechatTitle: "公众号标题，≤30字"
wechatDigest: "公众号摘要，≤54字，一句完整的话"
pubDate: "YYYY-MM-DD"
updatedDate: "YYYY-MM-DD"
category: "Tech-News"
tags: ["tag1", "tag2", "tag3"]
heroImage: "../../assets/images/SLUG-banner.jpg"
---
```

## WeChat 搜一搜 Rules (Critical)

Source: WeChat's official 搜一搜 tutorials, summarized in `docs/WECHAT-SOUSOU-RULES.md`.
`scripts/publish-blog.sh` runs `node pipeline/m2/wechat-lint.js` and **fails** when
`wechatTitle`/`wechatDigest` is missing or too long (articles dated 2026-09-25+;
older articles are not backfilled and only get warnings).

- **`wechatTitle` ≤30 字**: 实体名 + 一句核心结论. The blog `title` stays as-is for
  SEO; WeChat search truncates long titles and penalizes keyword stacking.
  - Good: `AgentJev-0.6B：小模型决策准确率超过 Laya`
  - Bad: `AgentJev-0.6B：Qwen3 底座的 System-1 决策核，Typed Decisions 79.25% 超 Laya，KV Cache 砍 92%`
  - No clickbait (震惊/炸裂/王炸/看完…), no title unrelated to the opening.
- **`wechatDigest` ≤54 字**, one complete sentence (shown under the title in search/share cards).
- **First sentence = plain-language "what is it / what problem does it solve"**.
  Put `owner/repo`, license, and star count in the second sentence, not the first.
- **Bold sparingly**: at most 1 bold per H2 section, only on the conclusion sentence
  (bold renders in the theme color in WeChat; lint warns above 3/千字 or 12 total).
- **Originality**: every teardown needs at least one paragraph of our own verification
  or independent conclusion. WeChat ranks declared-original articles first for identical
  content, and 原创 only holds if the content really is ours.

## WeChat Link Rule (Critical)

WeChat Official Account drafts strip all hyperlinks — `[text](url)` becomes just `text`, with the URL lost entirely.

**Rule**: Never use Markdown link syntax `[text](url)` for external URLs in article body text. Always write URLs as plain text so they survive WeChat rendering.

Do this:
```markdown
> 📌 原文论文：Agent AI: Surveying the Horizons of Multimodal Interaction
> arXiv:2401.03568 全文地址：https://arxiv.org/pdf/2401.03568
```

Not this:
```markdown
> 📌 原文论文：[Agent AI](https://arxiv.org/pdf/2401.03568)
```

This applies to:
- Source/reference links at the top of articles
- GitHub repo links
- arXiv / paper links
- Any external URL readers need to actually visit

Exception: The CC BY 4.0 copyright block links are acceptable as Markdown links since they are supplementary footnotes, not primary references readers must follow.

## Required Copyright Blocks

Chinese section, before `<!--EN-->`:

```markdown
---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。
```

English section, at the end:

```markdown
---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
```

## Step 0 (MANDATORY): Duplicate Check Before Writing

```bash
set -a; source .env; set +a
node .agents/skills/blog-publisher/check-duplicate.cjs "<一手源 URL>" "<实体名>"
```

Exit code 0 = clear to write. Exit code 1 = stop and read the findings.

**Three ledgers, all of them, every time:**

| Ledger | What it is | Why it alone is not enough |
|---|---|---|
| `src/content/blog/` | Published articles | The blog step can fail after WeChat succeeded — then this ledger is silently missing an entry |
| WeChat draft box | Live via `draft/batchget` | **Only shows what has NOT been sent yet** — see below |
| `pipeline/m2/output/*.json` | One record per draft successfully created | gitignored, so it only covers drafts made on *this* machine |
| MemPalace | `~/.mempalace/palace/chroma.sqlite3` | Only useful if rule 12 is actually followed |

**The draft box is not a record of what was published.** Two things remove entries from it:

1. The account has no `freepublish/batchget` permission (`48001 api unauthorized`), so
   mass-sent articles cannot be listed at all.
2. **The user deletes drafts by hand after publishing them.** This is the normal workflow,
   not an accident — so the draft count is expected to be small and to fluctuate
   (11 → 6 within one day was observed on 2026-09-09).

### Cross-machine setup (run once per clone)

The ledgers only stay consistent across machines if these are in place:

```bash
git config core.hooksPath .githooks   # auto-exports MemPalace into the repo ledger on commit
cp /path/to/.env .                    # NOT in git — WeChat and Cloudflare credentials
```

Without the hook, `published-ledger.jsonl` goes stale and the other machine's dedup
silently misses whatever this machine published. Without `.env`, the WeChat ledger
cannot be queried at all.

`pipeline/m2/output/*.json` and `published-ledger.jsonl` both ride along in git, so a
fresh clone can run the duplicate check immediately — even before MemPalace exists on
that machine.

Therefore: **"not in the draft box" NEVER means "not published."** The two ledgers that
remember what actually went out are `pipeline/m2/output/*.json` (local, survives the
manual deletion) and MemPalace (cross-machine, semantic). This is exactly why rule 12
(write the topic into MemPalace after publishing) is not optional — MemPalace is the only
ledger that survives both a machine change and the manual draft cleanup.

**Query with BOTH forms**, because they catch different failures:

- **the primary source URL** — catches "same repo, different title"
- **the salient entity name** (e.g. `MiniCPM5-2B`, `goinfer`) — catches "same subject, different URL"

The 2026-09-09 incident needed the second form: the earlier article cited
`github.com/OpenBMB/MiniCPM` while the new one cited
`huggingface.co/openbmb/MiniCPM5-2B`. Different URLs, same model. Title similarity alone
also missed it — "MiniCPM5 + Meshy：…双开" scores under the threshold against
"2B 打赢 4B：…". Only scanning body text for the entity name caught it.

**Reading the result:**

- Hit on all three ledgers → already published, do not write it again
- Hit on WeChat but NOT blog → **the blog step failed last time**; backfill that article,
  do not write a fresh one
- Hit on blog but NOT MemPalace → the article exists, only the ledger entry is missing;
  add the MemPalace drawer
- No hit anywhere → proceed

## Fast Path: Existing Topic Or Short Article

Use this path when the user provides the topic, source link, README/project info, or a short post draft.

Target time: 3-5 minutes, excluding external API/network delays.

### 0. Save To Memory Palace First (三件套第一步，不可跳过)

**Before writing a single line of the article**, save the source information to memory palace.

What to save depends on what the user provided:
- Source article / paper / GitHub repo → save as a `project_` memory: key findings, why it matters, the slug you'll use
- User context or preferences revealed in this session → save as `user_` or `feedback_` memory

```bash
# Memory files live at:
# /Users/jason/.claude/projects/-Users-jason-Dev-mycelium-blog/memory/
# MEMORY.md is the index — always update it when adding a new memory file
```

Minimum memory entry for each publish session:
- File: `project_SLUG.md` (type: project)
- Content: source, key points, publish date, both platform statuses

**三件套检查**：每次发布必须同时完成三件：
1. ✅ Memory Palace 已存
2. ✅ Blog 部署并验证 200
3. ✅ 公众号草稿已创建

如果用户只说"发公众号"，默认也要确认 blog 是否同步发布，除非用户明确说只发一个平台。

### 1. Decide The Final Slug First

Choose a short English slug before writing files.

Good:
- `ai-ppt-master-native-powerpoint.md`
- `moss-tts-nano-local-tts.md`

Bad:
- Chinese filenames
- long title-derived filenames
- truncated filenames generated by tools

If another article already has today’s `pubDate`, choose a slug that will sort early enough to place the new post near the top. Current blog list sorting is primarily by `pubDate`; same-day ordering can depend on collection/file order.

### 2. Prepare Banner

**Default: generate a photorealistic per-article banner with the `banner-creator` skill.**
Read `.agents/skills/banner-creator/SKILL.md`, distill an English scene prompt from the
article's title/tags/description, then:

```bash
bash .agents/skills/banner-creator/generate-banner.sh "SLUG" "<english scene prompt>"
# → writes src/assets/images/SLUG-banner.jpg (1200x630, <99KB, photorealistic)
# → prints the exact heroImage: frontmatter line to use
```

Only fall back to the **default pool** (`src/assets/banner-*.jpg`, photorealistic-only list
below) if FLUX is unavailable or the user opts out. If the user supplies their own image:

```bash
magick INPUT.png -resize 1200x630^ -gravity center -extent 1200x630 -strip -define jpeg:extent=98KB src/assets/images/SLUG-banner.jpg
```

Never use the deprecated illustration banners for new articles.

Preferred constraints:
- size: `1200x630`
- file size: under `120KB` when practical
- filename: English only

Default banner pool (photorealistic only — prefer these):
- `banner-deep-research-agent.jpg` — research/data/AI agents
- `banner-agent-self-evolution.jpg` — neural networks, learning, abstract AI
- `banner-ai-infrastructure.jpg` — infra, servers, harness, systems
- `banner-startup-brand.jpg` — teams, startups, collaboration, brand
- `banner-mycelium-realistic.jpg` — Mycelium / digital public goods / nature
- `banner-human-ai-coexistence.jpg`
- `banner-digital-public-goods.jpg`
- `banner-ai-smart-city-collab.jpg`
- `banner-personal-growth-ai-skills.jpg`

Fallback placeholders (generic, use only if nothing above fits):
- `blog-placeholder-1.jpg` … `blog-placeholder-5.jpg`

Deprecated — DO NOT use for new articles (non-photorealistic illustrations; still referenced by legacy posts, so files are kept):
- `banner-cypherpunk-revolution.jpg`
- `banner-mycelial-network.jpg`
- `banner-future-is-now.jpg`
- `banner-ai-new-intelligence.jpg`
- `banner-org-ai-transformation.jpg`
- `banner-ai-city-ecosystem.jpg`
- `banner-ai-personal-assistant.jpg`

Default banner frontmatter format:

```yaml
heroImage: "../../assets/banner-digital-public-goods.jpg"
```

Custom banner frontmatter format:

```yaml
heroImage: "../../assets/images/SLUG-banner.jpg"
```

### 3. Create Final Markdown Directly

For fast publishing, write the final file directly:

```bash
src/content/blog/SLUG.md
```

Do not use `pipeline/m1/publisher.py` to save the article when the final slug matters. It derives a filename from `titleEn`, truncates long names, and can create duplicate or undesirable routes.

### 3.5 Body Illustrations — auto IP-matched (正文配图，新)

目的：在文章的关键认知节点插入手绘 IP 配图，把关键段落 / 观点概括成「核心流程 · 逻辑骨架」的形象化图，让整篇文章更友好、易读、易理解。

**Banner 不变**：hero banner 仍用第 2 步的 `banner-creator` 照片级 banner。本步骤**只做正文内插图**，不碰 banner。

正文 IP 按文章类别 / 主题**自动匹配**（这是给三个 IP 界定的工作范围）：

| 文章主题 / 类别 | 用哪个 skill | IP 形象 |
|---|---|---|
| 科技（工具 / AI / 代码 / 工程 / 协议；`Tech-News`、`Tech-Experiment`）| `mycelium-mushroom-illustrations` | 小M（黑色蘑菇 + 橙色菌丝）|
| 社会 / 创作思考（意义经济 / 反思 / 创作者视角 / 战略；偏思想的 `Research`、`Progress-Report`、`Thought`、`Lessons`）| `mycelium-avatar-illustrations` | 小J（作者卡通小人：刘海+山羊胡+红背带）|
| 科普（向大众讲清原理 / 现象）| `mycelium-baobao-cat-illustrations` | Baobao（白色德文卷毛猫）|
| 不明确 / 不好匹配 | **随机选一个** | 三选一 |

步骤：
1. **判定 IP**：按上表，用 `category` + 正文主题判断；拿不准就随机选一个，不要卡住。
2. **选锚点**：挑 3-6 个关键认知节点（核心判断、流程骨架、关键观点、前后对比、承接路径），不要平均配图、不要把正文做成画册。
3. **生成（Codex image_gen，无人值守）**：
   ```bash
   codex exec -C "$(pwd)" -s workspace-write \
     "Use \$<matched-skill> 读取 src/content/blog/SLUG.md，挑 3-6 个关键认知锚点，逐张生成 16:9 纯白底手绘正文配图（主角承担核心动作，把该段的核心流程/逻辑骨架画出来）。用完 image_generation 工具后，每张图默认落在 ~/.codex/generated_images/<session-id>/exec-*.png（不是 src/assets/images/！），生成完必须在同一个回合里用 shell cp 把它们复制/重命名到 src/assets/images/SLUG-fig-01.png、SLUG-fig-02.png … ——这是硬性最后一步，没做完这步就不算完成。不要生成 banner，不要把多张拼成一张。"
   ```
   **超时要给够**：3-6 张图实测每张约 40-60 秒，Bash 调用这条命令时 `timeout` 至少给 480000（8 分钟），不要用默认 120s——上一次踩坑就是超时判定过早，图其实生成成功了（在 `~/.codex/generated_images/` 里），只是流程没等到 codex 把它们 cp 进仓库那一步。
4. **就算判定"超时/失败"也要先捞一遍**：在标记这步失败之前，检查有没有真的生成出来但没来得及复制的孤儿文件——
   ```bash
   find ~/.codex/generated_images -mindepth 1 -maxdepth 1 -newermt "5 minutes ago"
   ```
   如果有新目录，进去看是不是这次生成的（16:9、手绘线稿风格），有就手动 `cp` 进 `src/assets/images/` 按 `SLUG-fig-NN.png` 命名再继续第 5 步，不要因为流程判超时就把已经花钱生成的图扔掉。
5. **压到 < 90KB（硬性要求）**：生成后逐张压缩，确保每张正文插图小于 90KB。手绘线稿调色板色彩少，降色即可大幅瘦身：
   ```bash
   for f in src/assets/images/SLUG-fig-*.png; do
     magick "$f" -strip -colors 64 "$f"
     # 仍 >90KB 就再降一档分辨率
     [ "$(stat -f%z "$f")" -gt 92160 ] && magick "$f" -resize 1280x -strip -colors 48 "$f"
   done
   ```
6. **插入**：在对应关键节点用 `![alt](../../assets/images/SLUG-fig-NN.png)` 插入；**中文与英文两侧都插**（双语对齐，和现有 minicpmo 等文章一致）。
7. **兜底**：只有在第 4 步确认 `~/.codex/generated_images/` 里也确实没有新产出（不是流程判超时，是真的没生成）时，才记录并**跳过本步、不要阻塞发布**，提示用户稍后在 Codex 手动补图。

注意：图是位图 PNG；图上中文要少；生成后扫一眼错别字；每张 < 90KB（Astro 构建时还会再转 webp，体积更小）。skill 本身不用复制进项目仓库——它已经镜像在 `~/.codex/skills/` 全局路径下，Codex 天然能读到，不存在"项目内才能调用"的限制；真正的坑是上面这条复制步骤缺失，不是 skill 的可见性问题。

### 4. Run SEO/GEO Check

Read and apply `.agents/skills/seo-geo/SKILL.md`. Article skeleton: `docs/TEMPLATE.md`.

**Hard gate (from 2026-12-01)**: `scripts/publish-blog.sh` runs `node scripts/geo-lint.mjs --file <md> --strict --new-post`.
New posts fail to publish unless they have:
- `> **一句话结论**：…` as the first thing in the Chinese body, and `> **TL;DR**: …` first in the English body
- `## 常见问题` with ≥3 `### 问题` in Chinese, and `## FAQ` with ≥3 `### Question` in English
  (this exact format is what the layout turns into FAQPage JSON-LD — don't use other FAQ formats)
- at least one tag from a topic hub (`src/data/topics.ts`) when the article fits one, so it shows up on `/topics/<hub>/`

Run `node scripts/geo-lint.mjs --file <md>` while writing to see all items.

Minimum checks:
- `description` and `descriptionEn` exist
- `tags` has at least 3 items
- `updatedDate` is set
- slug is English and keyword-bearing
- opening has BLUF
- at least one H2/H3 is a question
- article includes concrete numbers or source facts
- at least one authoritative external link is present when source-based
- copyright blocks include `Mycelium Protocol`

### 5. Build Once

**必须在 main 分支**，且必须先同步远程最新代码以包含全量历史文章与 Cloudflare Pages Functions (`functions/ethereum`, `functions/agent`, `functions/jidan`, `functions/topic`)：

```bash
git checkout main
git pull --rebase origin main
pnpm build
```

Check:

```bash
ls dist/blog | grep SLUG
```

### 6. Commit + push to main, THEN deploy (docs/PUBLISHING-RULES.md)

Two machines publish to the same site (MacBook + Mac mini WeChat bot), and every deploy
**replaces the whole site**. So the article must be on `origin/main` before it goes live,
and production is deployed only from a `main` that equals `origin/main`.

`scripts/publish-blog.sh` does all of this. If you must do it by hand:

```bash
git pull --rebase origin main
git add src/content/blog/SLUG.md src/assets/images/SLUG*   # + source/DIR, ledger
git commit -m "feat(blog): publish SLUG"
git push origin main            # publish commits go straight to main (author-authorized admin bypass); no PR
pnpm build
scripts/deploy-site.sh          # refuses if not synced with origin/main, dirty, stale dist, or would drop a live route
```

Never deploy from a `publish/*` or any other branch. Never run `wrangler pages deploy` directly.

### 7. Validate Blog

```bash
curl -I https://blog.mushroom.cv/blog/SLUG/
curl -Ls --compressed https://blog.mushroom.cv/blog/ | rg -o '/blog/[a-z0-9-]+/' | head -5
```

Expected:
- article URL returns `200`
- new article appears at or near the top
- no duplicate route exists for the old slug

### 7.5. Commit & Push Published Article (硬性要求：必须推送到远程 main)

Already done in step 6 (before deploy). This section only applies to the source marker below.
Historical form, kept for reference:

```bash
git add src/content/blog/SLUG.md
git add src/assets/images/SLUG-banner.jpg 2>/dev/null || true
git commit -m "$(cat <<'EOF'
feat(blog): publish SLUG
EOF
)"
git push origin main
```

If the source came from a `source/DIRNAME/` directory, also commit the `.published` marker:

```bash
git add source/DIRNAME/.published
git commit --amend --no-edit 2>/dev/null || git commit -m "feat(blog): publish SLUG [source: DIRNAME]"
git push origin main
```

Skip the commit if nothing is staged (no error). **严禁只 commit 不 push，否则会导致分支断裂和文章丢失！**

### 7.6. Update Semantic Search Index (不可跳过)

部署成功后把这篇文章写进语义搜索索引（Vectorize），否则 `/api/search` 和 mushroom
skill 的语义检索搜不到它。`scripts/publish-blog.sh` 的 [4.7] 会自动做这一步，
**但走 Fast Path 手动 build/deploy 时必须手动跑**——2026-09-27 发现连续 8 篇文章
都走了 Fast Path、全漏了索引。

```bash
set -a; source .env; set +a
python3 semantic-search/scripts/incremental-index.py --slug SLUG --upsert
```

- 只 embed 这一篇内容变了的语言版本（zh/en），没变就跳过，不花钱
- 输出里要看到 `upserted ...: True` 和 `updated manifest for 1 article(s)`
- 失败不影响已上线的文章，但要在汇报里说明「语义索引未更新」，事后补跑
- 刚写入后几十秒内可能还搜不到（Vectorize 最终一致 + 查询缓存），不算失败

不确定之前有没有漏的，去掉 `--slug` 先 dry-run 全库对账（只读，免费）：
`python3 semantic-search/scripts/incremental-index.py`，有差异再加 `--upsert`。

MCP 关键词索引（`/api/mcp` 的 `search_posts`）是构建时生成的，deploy 之后自动就是最新的，
不需要额外操作。

### 8. Create WeChat Draft Last

Only run this after the final Blog slug and URL are confirmed.

```bash
cd pipeline/m2
node index.js "../../src/content/blog/SLUG.md" --theme blue
```

Themes:
- `claude`
- `chengyun`
- `blue`
- `sticker`
- `mint`
- `purple`
- `cyber`
- `rose`

Return the media ID from `pipeline/m2/output/SLUG.json`.

## Standard Path: Preexisting Markdown Or M1 Required

Use M1 only when the user explicitly gives a markdown file and accepts M1’s save/copy behavior, or when the workflow requires its automatic handling.

```bash
python3 pipeline/m1/publisher.py PATH/TO/ARTICLE.md --images PATH/TO/IMAGE.jpg
```

Important:
- M1 saves a new article file under `src/content/blog/`.
- If a same-slug file already exists, M1 appends a timestamp.
- M1 also runs Blog build and Cloudflare deploy unless skip flags are used.
- Avoid creating a same-slug article manually before M1.
- After M1, inspect the generated path before running M2.

Use M1 when:
- the user provides a markdown file and accepts automatic naming
- the existing pipeline should handle image copying and full Blog deployment
- preserving the historical P1/M1 publication flow matters more than exact slug control

## WeChat-Only Path

Use when the Blog article already exists and the user only asks for a WeChat draft:

```bash
cd pipeline/m2
node index.js "../../src/content/blog/SLUG.md" --theme blue
```

If the command fails with proxy or network errors, rerun with appropriate network permission. If it fails with WeChat IP whitelist error `40164`, the user must add the reported IP in the WeChat platform allowlist.

## Available Repo Scripts

Use these only when they fit the current task:

| Script | Purpose |
|---|---|
| `scripts/publish-blog.sh <article.md> [--wechat] [--theme NAME]` | **CANONICAL** — validate frontmatter+SEO → build → deploy → validate live → optional WeChat draft. Use this. |
| `scripts/publish-blog.sh <article.md> --no-deploy` | build + validate only (dry run) |
| `./deploy.sh` | deploy only (legacy; canonical script deploys with the correct TLS + `--commit-dirty` flags) |
| `./publish.sh` / `./publish-fast.sh` / `scripts/auto-publish.sh` | ⚠️ DEPRECATED — divergent slug/frontmatter logic; do not use |

## SEO/GEO Integration

When publishing, run a practical SEO/GEO pass rather than a long report unless the user asks for one.

Required article traits:
- bilingual content separated by `<!--EN-->`
- BLUF at the start of Chinese and English sections
- one question-style heading
- FAQ (`## 常见问题` / `## FAQ`, ≥3 `###` questions each) — required for every new post since 2026-12-01
- original/source data when available
- source link at the end for GitHub/project/news posts
- Mycelium Protocol copyright block

### Bilingual Meta Tag Split (SEO Rule)

The blog uses a **Chinese/English split** across meta tags:

| Tag | Value | Purpose |
|-----|-------|---------|
| `<html lang>` | `zh-CN` | Page is Chinese-primary |
| `<title>` + `<meta description>` | Chinese (`title` / `description`) | Google Chinese search ranking |
| `og:title` + `og:description` | English (`titleEn` / `descriptionEn`) | International social sharing (Twitter, LinkedIn, Slack) |
| `og:locale` | `en_US` (alternate: `zh_CN`) | Social platforms treat sharing preview as English |

**Required**: every article must have `titleEn` **and** `descriptionEn` in frontmatter — they flow automatically to og:/twitter: tags via BaseHead.astro. No extra steps needed at publish time.

## Validation Checklist

三件套（必须全部完成，缺任何一项都是未完成）:
- [ ] **Memory Palace 已存** — `/memory/project_SLUG.md` 文件存在，MEMORY.md 已更新
- [ ] **Blog 已部署** — `wrangler pages deploy` 命令已执行（不只是 git commit）
- [ ] **公众号草稿已创建** — pipeline/m2/output/SLUG.json 存在且有 media_id

Before deploy:
- [ ] markdown filename is English only
- [ ] image filename is English only
- [ ] `titleEn` exists
- [ ] `descriptionEn` exists
- [ ] `wechatTitle` ≤30 字、`wechatDigest` ≤54 字 (`node pipeline/m2/wechat-lint.js <md>` passes)
- [ ] first sentence says what it is in plain language; ≤1 bold per H2 section
- [ ] `pubDate` is today for a new article
- [ ] `updatedDate` is set
- [ ] `category` is set
- [ ] `tags` has at least 3 items
- [ ] `heroImage` points to an existing file
- [ ] copyright blocks exist in both languages
- [ ] `pnpm build` succeeds

After deploy:
- [ ] **`curl -I https://blog.mushroom.cv/blog/SLUG/` 返回 200** (deploy 是否成功的唯一标准，commit 不算)
- [ ] `/blog/` list shows the new article at or near the top
- [ ] no old slug remains as an independent article
- [ ] **语义索引已更新** — `incremental-index.py --slug SLUG --upsert` 输出 `upserted ...: True`（publish-blog.sh 的 [4.7] 自动做；Fast Path 必须手动跑）
- [ ] WeChat draft is created from the final slug
- [ ] git commit includes the article file and banner

## Cleanup Rules

If a slug changes before final release:
- delete old local markdown, if any
- delete old M2 outputs: `pipeline/m2/output/OLD-SLUG.html` and `.json`
- rebuild and redeploy
- if the old production URL still returns `200`, add a redirect:

```text
/blog/OLD-SLUG/ /blog/NEW-SLUG/ 301
```

Place redirects in:

```bash
public/_redirects
```

Then rerun:

```bash
git add public/_redirects && git commit -m "fix(blog): redirect old slug" && git push origin main
pnpm build && scripts/deploy-site.sh
```

## Known Failure Cases

### Duplicate routes from M1

Cause:
- manually creating `src/content/blog/SLUG.md`
- then running M1, which creates another timestamped file

Prevention:
- use the fast path and do not call M1, or
- let M1 create the file and inspect the generated filename before continuing

### M1-generated slug is truncated

Cause:
- M1 derives filename from `titleEn` and truncates long titles

Prevention:
- fast path: create `src/content/blog/FINAL-SLUG.md` directly
- run `pnpm build` and deploy manually

### WeChat draft created before final slug

Cause:
- M2 was run before the Blog slug was finalized

Prevention:
- run M2 only after final Blog URL is validated

Cleanup:
- ignore or delete old local M2 output
- create a new draft from the final markdown

### Article not first on list

Cause:
- same-day posts share the same `pubDate`
- list sorting uses `pubDate`, so same-day ordering may depend on collection/file order

Prevention:
- choose a final slug before deploy
- verify list order before M2
- avoid post-deploy slug changes

### WeChat IP whitelist error

Error:

```text
invalid ip x.x.x.x, not in whitelist
```

Fix:
- user logs into WeChat Official Account platform
- add the reported IP to the API whitelist
- retry M2 after about 1 minute

### Homepage missing after CI/CD rebuild

Symptom:
- individual article URLs return 200
- article does NOT appear in homepage carousel or list
- other recently committed articles do appear

Cause:
- article was deployed via `wrangler pages deploy --commit-dirty=true` but **never committed to git**
- a subsequent `git push` by anyone triggered Cloudflare Pages CI/CD to rebuild from git
- the git-based build doesn't include untracked files → article is absent from the rebuilt homepage

Fix:
```bash
git add src/content/blog/SLUG.md src/assets/images/SLUG-banner.jpg
git commit -m "feat(blog): publish SLUG (missed commit)"
git push origin main
pnpm build && scripts/deploy-site.sh
```

Prevention:
- `scripts/publish-blog.sh` now auto-runs `git add + git commit` at step [4.5] after each successful deploy
- step 7.5 (manual commit reminder) is a fallback; prefer the canonical script

### Protected Git branch (rule changed 2026-11-30)

`main` has branch protection, but **publish commits (article, images, source/ archive, ledger)
go straight to `main`** — the author authorized the admin bypass for them. Do NOT open
`publish/*` or `record/*` PRs and deploy from those branches: the article is then live but
not on main, and the next deploy from main by the other machine erases it (happened 2026-11-30).

Code changes (templates, scripts, layout) still go through a PR, and are deployed to
production only after merging. Use `PREVIEW_BRANCH=<name> scripts/deploy-site.sh` for a preview.
Full rules: `docs/PUBLISHING-RULES.md`.
