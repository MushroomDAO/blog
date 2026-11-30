#!/usr/bin/env bash
# ============================================================================
# deploy-site.sh — 整站部署到 Cloudflare Pages 生产环境的唯一入口
# ----------------------------------------------------------------------------
# 每次部署都会用 dist/ **整体替换**线上站点。谁从一份不完整的代码部署，就会抹掉
# 别人已经上线的东西。2026-11-30 实际发生了两次：
#   · MacBook 从「main + 未合并的 #312」部署专题页 → Mac mini 随后从它自己的 main
#     发布 Typeflux 等文章，专题页、FAQ schema 全部被覆盖；
#   · 反过来，mini 从 publish/* 分支部署的文章还没进 main 时，任何从 main 部署的
#     一方都会把它抹掉（Exo、Unkernel 都差点被抹）。
#
# 规则（两台机器、所有发布入口都一样，见 docs/PUBLISHING-RULES.md）：
#   1. 只从 main 部署；本地 HEAD 必须与 origin/main 完全一致（先 pull、先 push）。
#   2. 网站源码（src/ public/ functions/ 配置）不得有未提交改动。
#   3. dist/ 必须包含 main 上的每一篇文章（是基于当前代码的构建）。
#   4. 线上 sitemap 里有、本次构建里没有的路由 → 拒绝（防抹除）。
#   5. 调 wrangler 前再 fetch 一次，origin/main 在构建期间被推进了 → 拒绝，重来。
#
# 用法：
#   scripts/deploy-site.sh            # 已 build 好 dist/，检查后部署
#   ALLOW_ROUTE_REMOVAL=1 scripts/deploy-site.sh   # 有意删除/改名文章时
#   PREVIEW_BRANCH=feat-x scripts/deploy-site.sh   # 预览部署（不碰生产，跳过 1–5）
# 退出码：0 成功；2 被规则拦下（调用方应 pull/push/rebuild 后重试）；1 其他失败
# ============================================================================
set -euo pipefail
cd "$(dirname "$0")/.."
REPO_ROOT="$(pwd)"
PROJECT="${CF_PAGES_PROJECT:-blog-mushroom}"
SITE="${SITE_URL:-https://blog.mushroom.cv}"

die() { echo "❌ [deploy-guard] $*" >&2; exit 2; }

# .env 里的 Cloudflare 凭证（cron/headless 不会 source profile）
if [ -z "${CLOUDFLARE_API_TOKEN:-}" ] && [ -f .env ]; then
  _tok="$(grep '^CLOUDFLARE_API_TOKEN=' .env | tail -1 | cut -d= -f2- | tr -d '\r"'"'" || true)"
  [ -n "$_tok" ] && [ "$_tok" != "your_token_here" ] && export CLOUDFLARE_API_TOKEN="$_tok"
fi
if [ -z "${CLOUDFLARE_ACCOUNT_ID:-}" ] && [ -f .env ]; then
  _acc="$(grep '^CLOUDFLARE_ACCOUNT_ID=' .env | tail -1 | cut -d= -f2- | tr -d '\r"'"'" || true)"
  [ -n "$_acc" ] && export CLOUDFLARE_ACCOUNT_ID="$_acc"
fi

[ -f dist/index.html ] || die "dist/ 不存在，先 pnpm build"

wrangler_deploy() {
  local branch="$1" sha="$2"
  local CA="${NODE_EXTRA_CA_CERTS:-${CF_CA_CERT:-}}"
  local args=(pages deploy dist --project-name="$PROJECT" --branch="$branch" --commit-hash="$sha" --commit-dirty=true)
  if [ -n "$CA" ] && [ -f "$CA" ]; then
    NODE_EXTRA_CA_CERTS="$CA" npx wrangler "${args[@]}" 2>&1 | tail -4
  else
    NODE_TLS_REJECT_UNAUTHORIZED=0 npx wrangler "${args[@]}" 2>&1 | tail -4
  fi
  return "${PIPESTATUS[0]}"
}

HEAD_SHA="$(git rev-parse HEAD)"

# ---- 预览部署：不进生产，不需要守卫 ----
if [ -n "${PREVIEW_BRANCH:-}" ]; then
  [ "$PREVIEW_BRANCH" = "main" ] && die "PREVIEW_BRANCH 不能是 main"
  echo "🔎 预览部署（不影响生产）：branch=$PREVIEW_BRANCH"
  wrangler_deploy "$PREVIEW_BRANCH" "$HEAD_SHA"
  exit $?
fi

# ---- 1. main 且与 origin/main 完全一致 ----
BRANCH="$(git branch --show-current 2>/dev/null || true)"
[ "$BRANCH" = "main" ] || die "只能从 main 部署生产（当前: '${BRANCH:-detached}'）。功能分支先合并进 main；只想看效果用 PREVIEW_BRANCH=<名字>。"
git fetch -q origin main || die "git fetch origin main 失败，无法确认与远端一致"
ORIGIN_SHA="$(git rev-parse origin/main)"
if [ "$HEAD_SHA" != "$ORIGIN_SHA" ]; then
  behind="$(git rev-list --count HEAD..origin/main)"; ahead="$(git rev-list --count origin/main..HEAD)"
  die "本地 main 与 origin/main 不一致（落后 ${behind} 个、领先 ${ahead} 个提交）。先 git pull --rebase origin main && git push origin main，再重新 build。"
fi

# ---- 2. 网站源码无未提交改动 ----
dirty="$(git status --porcelain -- src public functions astro.config.mjs package.json pnpm-lock.yaml 2>/dev/null || true)"
[ -z "$dirty" ] || die "网站源码有未提交改动，部署出去的内容将不在 git 里、下次部署就会丢：
$dirty"

# ---- 3. dist 必须包含 main 上的每一篇文章（防「pull 了别人的新文章却没重新 build」）----
# 按内容判断而不是 mtime：update-analytics.sh 是先 build 后 commit 数据快照，mtime 会误拦。
# Astro glob loader 的 id 经 github-slugger 处理（…-agentOS-… → …-agentos-…，0.6b → 06b）。
missing_built=""
while IFS= read -r f; do
  # 与 Astro 的 github-slugger 一致：小写、去掉字母数字/下划线/连字符/空格以外的字符、空格变连字符
  id="$(basename "$f" | sed -E 's/\.mdx?$//' | tr '[:upper:]' '[:lower:]' | sed -E 's/[^a-z0-9_ -]//g; s/ /-/g')"
  [ -f "dist/blog/$id/index.html" ] || missing_built="$missing_built
  /blog/$id/"
done < <(git ls-files 'src/content/blog/*.md' 'src/content/blog/*.mdx')
[ -z "$missing_built" ] || die "dist/ 是旧构建，缺少 main 上已有的文章（先 pnpm build）：$missing_built"

# ---- 4. 线上路由保护 ----
if [ "${ALLOW_ROUTE_REMOVAL:-0}" != "1" ]; then
  live="$(curl -fsS --max-time 30 "$SITE/sitemap.xml?guard=$HEAD_SHA" | grep -o '<loc>[^<]*' | sed 's/<loc>//' | sort -u || true)"
  [ -n "$live" ] || die "取不到线上 sitemap，无法确认不会抹掉已上线页面（确认无误可加 ALLOW_ROUTE_REMOVAL=1）"
  [ -f dist/sitemap.xml ] || die "dist/sitemap.xml 不存在"
  built="$(grep -o '<loc>[^<]*' dist/sitemap.xml | sed 's/<loc>//' | sort -u)"
  missing="$(comm -23 <(echo "$live") <(echo "$built"))"
  if [ -n "$missing" ]; then
    die "以下页面线上存在、本次构建里没有——部署会把它们抹掉：
$missing
→ 通常是另一台机器发布了文章但还没进 main（或本地没 pull）。先让它进 main、pull、重新 build。
  确实要删除/改名时才加 ALLOW_ROUTE_REMOVAL=1。"
  fi
  echo "  ✓ 线上 $(echo "$live" | wc -l | tr -d ' ') 条路由全部包含在本次构建中"
fi

# ---- 5. 部署前最后确认 origin/main 未被推进 ----
git fetch -q origin main || die "git fetch 失败"
[ "$(git rev-parse origin/main)" = "$HEAD_SHA" ] || die "构建期间 origin/main 被推进了（另一台机器刚发布）。pull、重新 build 后再部署。"

echo "🚀 部署生产：$PROJECT @ ${HEAD_SHA:0:8}"
wrangler_deploy main "$HEAD_SHA" || { echo "❌ wrangler deploy 失败" >&2; exit 1; }
echo "✅ 部署完成 @ ${HEAD_SHA:0:8}"
