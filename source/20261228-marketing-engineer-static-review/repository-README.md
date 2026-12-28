# Marketing Engineer：营销工程师 13 步课程

一个中文 Agent Skill，给 Claude Code、Codex、Cursor 这类 AI agent 用。它带你一步一步成为营销工程师：懂营销，又能用 AI agent 把营销搭成一个系统的人。全程围绕你自己的一个真实产品，边学边做。

## 安装

在你自己的项目目录里运行：

```bash
npx skills add appsail/marketing-skills
```

也可以手动装：把 `skills/marketing-engineer/` 整个文件夹复制到你的 agent 读取 skill 的目录，例如 Claude Code 是项目里的 `.claude/skills/`。

## 怎么用

装好后对 agent 说：

> 我想成为营销工程师

之后常用的几句：“下一步”“我做完了”“进度到哪了”。

它会这样带你：

- 一次只讲一步，每步说清楚要拿到什么、今天做什么、它能替你做什么、怎样算过关。
- 交付物真的存在，才进下一步。你可以明确说跳过，它会记下原因。
- 不编数字，不编客户原话；不替你发布、回复或花钱。

| 步 | 内容 | 步 | 内容 |
|---|---|---|---|
| 0 | 选一个产品当练习场 | 7 | 搜索与 AI 回答 |
| 1 | 认清这个岗位 | 8 | 把网站当产品 |
| 2 | 画出自己的五层 | 9 | 广告与创意引擎 |
| 3 | 大脑和数据 | 10 | 主动外联与合作伙伴 |
| 4 | 调研与定位 | 11 | 邮件、新手引导与留存 |
| 5 | 一个想法，铺所有渠道 | 12 | 先衡量，再让它自己跑 |
| 6 | 内容与社交 | 13 | 你的前 90 天 |

## 你的数据放在哪

都在你自己的项目里，不会写进这个仓库：

- `.agents/marketing/progress.md`：学习进度
- `.agents/marketing/<产品>/`：产品资料、客户原话、想法记录

如果你的项目是公开仓库，记得把 `.agents/marketing/` 加进 `.gitignore`。

## 来源

课程改编自 Greg Isenberg 的免费教科书 [How to Become a Marketing Engineer（2027 版）](https://x.com/gregisenberg/status/2135741839420596348)，内容是转述，不是原文。第 12、13 步不是原书内容，是按章节标题和前 11 章的逻辑补写的。

## 参与开发

规则和约定见 [AGENTS.md](AGENTS.md)。提交前运行：

```bash
python3 scripts/validate.py
```

## 许可

[MIT](LICENSE)
