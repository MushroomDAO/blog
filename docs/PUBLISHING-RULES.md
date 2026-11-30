# 发布规则：MacBook 与 Mac mini 不互相覆盖

> 适用于这个仓库的所有发布入口：MacBook 上的手动会话、Mac mini 上的 Heinu1 微信机器人
> （`claude --print`）、mini 的 cron（`update-analytics.sh`、`newsletter/local-fallback.sh`）、
> `scan-sources.sh`。2026-11-30 作者定。

## 为什么需要

Cloudflare Pages 每次部署都会用 `dist/` **整体替换**线上站点，不会做合并。
所以谁从一份不完整的代码部署，就会把别人已经上线的东西抹掉。

2026-11-30 两个方向各发生过一次：

- MacBook 用「main + 未合并的 PR #312」部署了专题页。随后 mini 从它自己的 main 发布
  Typeflux 等文章，专题页和 FAQ schema 全部被覆盖。
- mini 按旧版 skill 的写法（「不需要推 main，用功能分支 + PR」）从 `publish/*` 分支部署文章，
  PR 卡在评审没进 main。这时任何一方从 main 部署，都会把这些文章抹掉（Exo、Unkernel 都差点被抹）。

## 规则

1. **main 是唯一的发布来源。** 只从 `main` 部署生产，并且本地 `main` 必须和 `origin/main`
   完全一致：先 `git pull --rebase origin main`，再构建；先 `git push origin main`，再部署。
2. **先进 main，再上线。** 文章发布提交（文章 md、配图、`source/` 归档、发布账本）**直接推到
   main**，不开 PR 等评审。main 开着分支保护，但管理员可以绕过，这是作者授权的。
   不允许出现「线上已有、main 还没有」的内容。
3. **代码改动走 PR，合并之后才能部署生产。** 合并前想看效果，用预览部署：
   `PREVIEW_BRANCH=<名字> scripts/deploy-site.sh`，会得到一个 `*.blog-mushroom.pages.dev`
   预览地址，不影响生产。
4. **只能通过脚本部署。** 发文章用 `scripts/publish-blog.sh`；只部署（例如合并代码之后）用
   `pnpm build && scripts/deploy-site.sh`。禁止直接运行 `wrangler pages deploy`。
   `scripts/publish.sh`、`scripts/auto-publish.sh` 已停用。
5. **另一台机器刚发布过，就重来一遍。** push 被拒，或者部署脚本提示「origin/main 被推进了」，
   就 `pull --rebase` → 重新构建 → 重新推送/部署。`publish-blog.sh` 会自动重试一次。

## 脚本强制执行的检查（`scripts/deploy-site.sh`）

| 检查 | 不通过时 |
|---|---|
| 当前在 `main`，且 HEAD 等于 `origin/main` | 拒绝，提示先 pull/push |
| `src/ public/ functions/` 和配置文件没有未提交的改动 | 拒绝（部署出去的内容不在 git 里，下次部署就会丢） |
| main 上的每一篇文章在 `dist/` 里都有页面 | 拒绝（说明是旧构建，要先 `pnpm build`） |
| 线上 sitemap 里的每个路由在本次构建里都存在 | 拒绝，列出会被抹掉的页面。确实要删除或改名文章时，才加 `ALLOW_ROUTE_REMOVAL=1` |
| 调用 wrangler 之前 `origin/main` 没有被推进 | 拒绝，提示 pull 后重新构建 |

被规则拦下时退出码是 2，其他失败是 1。

## 发布流程（`scripts/publish-blog.sh`）

```
pull --rebase origin main → 校验 frontmatter / GEO → pnpm build
  → commit 文章和配图 → push origin main（被拒就 pull、重新构建、再推一次）
  → scripts/deploy-site.sh（上面的检查）→ 线上验证 → 搜索索引 → 公众号草稿
```

## 出了问题怎么办

- **部署被「线上路由保护」拦下**：列出来的页面在线上，但不在你的 main 里。
  先找到它们在哪个分支或哪台机器上，把它们合进 main（或者在那台机器上 push），然后 pull、重新构建、再部署。
- **发现线上内容被覆盖了**：不要从功能分支「补发」。把缺的内容合进 main，然后从 main 重新部署。
