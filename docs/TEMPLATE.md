---
# ==================== 文章模板（SEO + GEO，2026-11-30 版） ====================
# 发布前由 scripts/publish-blog.sh 调 scripts/geo-lint.mjs 检查；
# 2026-12-01 起的新文章缺「一句话结论 / TL;DR」或中英文 FAQ 会被直接拦下。
# 全站体检：node scripts/geo-lint.mjs（单篇：--file <path>）

# 中文标题（必填，≤36 字）
# 公式：<项目/模型名>：<它解决什么问题 / 关键结论>，<一个具体数字或限制>
# 好：「FramePack：6GB 显存生成 60 秒视频，靠逐帧打包上下文」
# 差：「重磅！这个开源项目太强了」（没有实体名、没有可检索的问题、没有事实）
title: ''

# 英文标题（必填，≤70 字符；og:/twitter: 用它）
titleEn: ''

# 中文描述（必填，40–150 字）：第一句就给结论，含核心关键词，不要「本文介绍了」
description: ''

# 英文描述（必填，≤200 字符）
descriptionEn: ''

# 公众号专用（必填）：wechatTitle ≤30 字，wechatDigest ≤54 字，见 docs/WECHAT-SOUSOU-RULES.md
wechatTitle: ''
wechatDigest: ''

pubDate: '2026-11-30'
updatedDate: '2026-11-30'

# Tech-Experiment | Progress-Report | Research | Tech-News | DN
category: 'Tech-News'

# 3–6 个标签。先用已有标签（会自动归入专题页 /topics/，规则见 src/data/topics.ts）：
#   AI 编程 Agent：claude code, codex, cursor, mcp, agent skills, ai编程, coding agent
#   本地大模型：apple silicon, mlx, gguf, llama.cpp, ollama, 本地推理, 量化
#   AI 视频生成：视频生成, ai视频, video generation, 文生视频
# 再加 1–2 个项目专属标签（项目名、机构名），相关文章推荐靠稀有标签匹配。
tags: []

heroImage: '../../assets/images/<slug>.jpg'
---

> **一句话结论**：<60–110 字：这是什么、解决什么问题、适合谁、关键限制>

<!-- 结论段必须在正文最前面：AI 引擎约 44% 的引用来自文章前 30%。 -->

## 它是什么

<实体名 + 出处（机构/作者/仓库）+ 发布时间 + 许可证。一手源链接写在这里：GitHub / HuggingFace / arXiv / 官网。>

## 关键数据

| 指标 | 数值 | 来源 |
|------|------|------|
| ... | ... | 官方 README / 论文表 X / 本文实测 |

<!-- 区分「官方宣称」和「可复现/实测」，AI 引擎偏好可核验的原创数据。 -->

## 怎么用 / 实测

...

## 限制与适用场景

...

## 常见问题

### <读者在搜索框或 AI 里会怎么问？问题 1>

<1–3 句答案，只用正文里已有的事实。>

### <问题 2>

<答案>

### <问题 3>

<答案>

<!-- FAQ 格式固定为「## 常见问题」+「### 问题」：模板会自动生成 FAQPage 结构化数据（src/lib/faq-schema.ts）。
     至少 3 问。好问题：能不能本地跑 / 要什么硬件 / 能否商用 / 和 X 比怎么样 / 怎么安装。 -->

<!--EN-->

> **TL;DR**: <one or two sentences, same content as 一句话结论>

## What it is

...

## FAQ

### <Question 1?>

<Answer>

### <Question 2?>

<Answer>

### <Question 3?>

<Answer>
