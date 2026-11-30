#!/bin/bash
# ============================================================================
# publish-blog.sh — Canonical blog publish flow (M1 + optional M2 WeChat)
# ----------------------------------------------------------------------------
# Codifies the proven, idempotent path used by the blog-publisher skill:
#   validate frontmatter → check banner → build → deploy → validate → [WeChat]
#
# This REPLACES the divergent legacy scripts (publish.sh, publish-fast.sh,
# scripts/auto-publish.sh). Those auto-generated low-quality frontmatter and
# used inconsistent deploy commands. Write the article markdown first (by hand
# or via the model), generate its banner with the banner-creator skill, then
# run this.
#
# Usage:
#   scripts/publish-blog.sh src/content/blog/<slug>.md [--wechat] [--theme blue]
#   scripts/publish-blog.sh src/content/blog/<slug>.md --no-deploy   # build+validate only
#
# Env: BLOG_USER (default mushroom), plus .env for secrets / CF token.
# ============================================================================
set -euo pipefail
cd "$(dirname "$0")/.."
REPO_ROOT="$(pwd)"

# ---- args ----
MD_FILE="${1:-}"
DO_WECHAT=false
DO_DEPLOY=true
THEME=""
BANNER_PROMPT=""
shift || true
while [ $# -gt 0 ]; do
  case "$1" in
    --wechat) DO_WECHAT=true ;;
    --no-deploy) DO_DEPLOY=false ;;
    --theme) shift; THEME="$1" ;;
    --gen-banner) shift; BANNER_PROMPT="$1" ;;
    *) echo "unknown arg: $1" >&2; exit 2 ;;
  esac
  shift
done

if [ -z "$MD_FILE" ] || [ ! -f "$MD_FILE" ]; then
  echo "❌ usage: scripts/publish-blog.sh <article.md> [--wechat] [--theme NAME] [--no-deploy]" >&2
  exit 1
fi

# ---- Git Branch & Sync Guard ----
CURRENT_BRANCH=$(git branch --show-current 2>/dev/null || echo "")
if [ "$CURRENT_BRANCH" != "main" ]; then
  echo "❌ 必须在 main 分支执行发布！当前处于分支: '$CURRENT_BRANCH'" >&2
  echo "   请先切换到 main 分支并拉取最新代码: git checkout main && git pull --rebase origin main" >&2
  exit 1
fi

if [ "$DO_DEPLOY" = true ]; then
  echo "🔄 检查并同步远程主干 (git pull --rebase origin main)..."
  if ! git pull --rebase origin main; then
    echo "❌ git pull 失败，可能存在未解决的冲突，已终止发布" >&2
    exit 1
  fi
fi

BLOG_USER="${BLOG_USER:-mushroom}"
[ -f .env ] && export $(grep -v '^#' .env | grep -E '^[A-Za-z_]+=' | xargs) || true

# FU-24: .env.example ships CLOUDFLARE_API_TOKEN/CLOUDFLARE_ACCOUNT_ID as literal
# placeholders (your_token_here / your_account_id_here). If someone copies it to
# .env and forgets to fill these in, the export above ships the placeholder text
# as if it were real, and wrangler/Cloudflare API calls fail with a confusing
# auth error instead of a clear "not configured" one. Treat an exact-match
# placeholder as unset.
# round 2 review: strip CRLF/quotes before comparing, same as the existing
# pattern in update-analytics.sh — a Windows-edited .env's trailing \r, or a
# hand-added quote around the value, would otherwise defeat the exact match
# below and silently ship the placeholder through as if it were real.
_strip_env_value() {
  local v; v="$(printf '%s' "$1" | tr -d '\r')"
  v="${v%\"}"; v="${v#\"}"; v="${v%\'}"; v="${v#\'}"
  printf '%s' "$v"
}
_cf_placeholder_detected=false
if [ "$(_strip_env_value "${CLOUDFLARE_API_TOKEN:-}")" = "your_token_here" ]; then
  echo "⚠️  CLOUDFLARE_API_TOKEN in .env is still the .env.example placeholder — treating as unset" >&2
  unset CLOUDFLARE_API_TOKEN
  _cf_placeholder_detected=true
fi
if [ "$(_strip_env_value "${CLOUDFLARE_ACCOUNT_ID:-}")" = "your_account_id_here" ]; then
  echo "⚠️  CLOUDFLARE_ACCOUNT_ID in .env is still the .env.example placeholder — treating as unset" >&2
  unset CLOUDFLARE_ACCOUNT_ID
  _cf_placeholder_detected=true
fi
# round 3 review: merely unsetting isn't enough — this repo's own convention
# (deploy.sh, per CLAUDE.md) is that a *missing* CLOUDFLARE_API_TOKEN legitimately
# means "use `wrangler login`'s cached OAuth session instead," so we must NOT
# treat "unset" as an error in general. But a *detected placeholder* is a
# different, unambiguous signal: the user clearly intended token-based auth (they
# have a CLOUDFLARE_API_TOKEN= line in .env) and it's simply unfilled — falling
# through to wrangler's OAuth fallback here is wrong either way: if no OAuth
# session is cached, wrangler pops a browser and hangs up to 2 minutes; if one
# IS cached (verified locally: `~/Library/Preferences/.wrangler/config` can hold
# a stale login from unrelated prior use), it deploys silently under that
# identity instead of failing — neither is the clear "not configured" message
# FU-24 is meant to produce. So a detected placeholder hard-stops deploy
# immediately, below at step 3, before any wrangler call — see `_cf_placeholder_detected`.

# Pull project + domain from the user config (single source of truth).
USER_CFG="config/users/${BLOG_USER}.js"; [ -f "$USER_CFG" ] || USER_CFG="config/users/default.js"
PROJECT=$(grep -m1 'projectName:' "$USER_CFG" | sed -E "s/.*projectName:[[:space:]]*'([^']+)'.*/\1/")
DOMAIN=$(grep -m1 'domain:' "$USER_CFG" | sed -E "s/.*domain:[[:space:]]*'([^']+)'.*/\1/")
PROJECT="${PROJECT:-blog-mushroom}"; DOMAIN="${DOMAIN:-blog.mushroom.cv}"
SLUG="$(basename "$MD_FILE" .md)"
echo "🍄 publish-blog | user=$BLOG_USER project=$PROJECT slug=$SLUG"

# ---- 0. optional: generate photorealistic banner end-to-end (--gen-banner) ----
if [ -n "$BANNER_PROMPT" ]; then
  echo "[0] generating photorealistic banner via banner-creator…"
  bash .agents/skills/banner-creator/generate-banner.sh "$SLUG" "$BANNER_PROMPT"
  NEW_HERO="../../assets/images/${SLUG}-banner.jpg"
  if grep -q '^heroImage:' "$MD_FILE"; then
    sed -i '' -E "s|^heroImage:.*|heroImage: \"$NEW_HERO\"|" "$MD_FILE"
  else
    sed -i '' -E "0,/^---$/!{ /^---$/i\\
heroImage: \"$NEW_HERO\"
}" "$MD_FILE" 2>/dev/null || true
  fi
  echo "  ✓ heroImage set → $NEW_HERO"
fi

# ---- 1. frontmatter + SEO sanity ----
echo "[1/5] validating frontmatter & SEO…"
fm_fail=0
require() { grep -q "^$1:" "$MD_FILE" || { echo "  ✗ missing frontmatter: $1"; fm_fail=1; }; }
for k in title titleEn description descriptionEn pubDate updatedDate category tags heroImage; do require "$k"; done
# tags >= 3
tagline=$(grep -m1 '^tags:' "$MD_FILE" || true)
tagcount=$(echo "$tagline" | grep -o ',' | wc -l | tr -d ' '); tagcount=$((tagcount + 1))
[ "$tagcount" -ge 3 ] || { echo "  ✗ tags has <3 items: $tagline"; fm_fail=1; }
# bilingual + copyright
grep -q '<!--EN-->' "$MD_FILE" || { echo "  ✗ missing <!--EN--> bilingual divider"; fm_fail=1; }
grep -q 'Mycelium Protocol' "$MD_FILE" || { echo "  ✗ missing Mycelium Protocol copyright block"; fm_fail=1; }
# banner file exists
hero=$(grep -m1 '^heroImage:' "$MD_FILE" | sed -E 's/^heroImage:[[:space:]]*"?([^"]+)"?.*/\1/')
hero_path="$REPO_ROOT/src/content/blog/$hero"
if [ ! -f "$(python3 -c "import os;print(os.path.normpath('$hero_path'))")" ]; then
  echo "  ✗ heroImage file not found: $hero"
  echo "    → run the banner-creator skill first:"
  echo "      bash .agents/skills/banner-creator/generate-banner.sh \"$SLUG\" \"<english scene prompt>\""
  fm_fail=1
fi
# GEO 结构（scripts/geo-lint.mjs）：2026-12-01 起的新文章缺「一句话结论 / TL;DR」或
# 中英文 FAQ（≥3 问）直接拦下；其余项（标题/描述长度、一手源链接）只提示。规则见 docs/TEMPLATE.md。
geo_rc=0
geo_out=$(node "$REPO_ROOT/scripts/geo-lint.mjs" --file "$MD_FILE" --strict --new-post 2>&1) || geo_rc=$?
echo "$geo_out" | grep -E '\[(ERROR|WARN)|^score' | sed 's/^/  /' || true
[ "$geo_rc" -eq 0 ] || { echo "  ✗ GEO lint failed (ERROR lines above; format in docs/TEMPLATE.md)"; fm_fail=1; }
# WeChat 搜一搜 rules (docs/WECHAT-SOUSOU-RULES.md): wechatTitle/wechatDigest
# are required for articles dated 2026-09-25+; older ones only get warnings.
node pipeline/m2/wechat-lint.js "$MD_FILE" || fm_fail=1
[ "$fm_fail" -eq 0 ] || { echo "❌ frontmatter/SEO checks failed — fix and rerun"; exit 1; }
echo "  ✓ frontmatter OK (tags=$tagcount, bilingual, banner present)"

if [ "$DO_DEPLOY" = true ]; then
  python3 scripts/stamp-blog-publication.py "$MD_FILE"
fi

# ---- 2. build ----
echo "[2/5] building…"
pnpm build 2>&1 | tail -3
ls "dist/blog/$SLUG" >/dev/null 2>&1 || { echo "❌ route dist/blog/$SLUG not built"; exit 1; }
echo "  ✓ route built: /blog/$SLUG/"

if [ "$DO_DEPLOY" = false ]; then echo "✅ build+validate done (--no-deploy)"; exit 0; fi

# FU-24 (round 3 review): a detected .env placeholder hard-stops here, before any
# wrangler call — see the explanation above where _cf_placeholder_detected is set.
if [ "$_cf_placeholder_detected" = true ]; then
  echo "❌ CLOUDFLARE_API_TOKEN/CLOUDFLARE_ACCOUNT_ID in .env is still the .env.example placeholder — refusing to deploy." >&2
  echo "   Fill in real values in .env, or run 'wrangler login' and remove those two lines to deploy via OAuth instead." >&2
  exit 1
fi

# Guard: ensure required Pages Functions routes exist before deployment so we never
# wipe out edge proxy routes (e.g. /ethereum, /agent, /jidan, /topic) when deploying from an un-synced branch.
for required_fn in ethereum agent jidan topic; do
  if [ ! -d "$REPO_ROOT/functions/$required_fn" ]; then
    echo "❌ 缺少关键 Functions 目录: functions/$required_fn" >&2
    echo "   部署已被中止以防止抹除生产代理！请先执行: git pull --rebase origin main" >&2
    exit 1
  fi
done

# ---- 3. deploy ----
# Prefer a real CA bundle over the insecure TLS bypass. Set CF_CA_CERT (or
# NODE_EXTRA_CA_CERTS) to your proxy's CA .pem to drop the workaround entirely.
echo "[3/5] deploying to Cloudflare Pages ($PROJECT)…"
CA="${NODE_EXTRA_CA_CERTS:-${CF_CA_CERT:-}}"
if [ -n "$CA" ] && [ -f "$CA" ]; then
  echo "  🔒 using CA bundle: $CA (secure TLS)"
  NODE_EXTRA_CA_CERTS="$CA" npx wrangler pages deploy dist \
    --project-name="$PROJECT" --branch=main --commit-dirty=true 2>&1 | tail -4
else
  echo "  ⚠️ no CA bundle set (CF_CA_CERT/NODE_EXTRA_CA_CERTS) — falling back to TLS bypass."
  echo "     To fix the root cause, point CF_CA_CERT at your proxy CA .pem."
  NODE_TLS_REJECT_UNAUTHORIZED=0 npx wrangler pages deploy dist \
    --project-name="$PROJECT" --branch=main --commit-dirty=true 2>&1 | tail -4
fi

# ---- 4. validate live ----
echo "[4/5] validating live URL…"
code=$(curl -s -o /dev/null -w '%{http_code}' "https://$DOMAIN/blog/$SLUG/" || echo 000)
echo "  https://$DOMAIN/blog/$SLUG/ → $code"
[ "$code" = "200" ] || echo "  ⚠️ not 200 yet (CDN may lag a few seconds)"

# ---- 4.5. git commit (critical: prevents CF CI/CD rebuild from stripping article from homepage) ----
echo "[4.5] committing article to git…"
git add "$MD_FILE" 2>/dev/null || true
# also add banner if it lives under assets/images/
BANNER_PATH="src/assets/images/${SLUG}-banner.jpg"
[ -f "$BANNER_PATH" ] && git add "$BANNER_PATH" 2>/dev/null || true
# figure-illustrations if any
for fig in src/assets/images/${SLUG}-fig-*.png; do
  [ -f "$fig" ] && git add "$fig" 2>/dev/null || true
done
if git diff --cached --quiet; then
  echo "  ✓ nothing new to commit (already tracked)"
else
  git commit -m "feat(blog): publish ${SLUG}" 2>&1
  echo "  ✓ committed"
fi

# ---- 4.6. git push (critical: push to origin main) ----
echo "  推送提交到远程 main 分支 (git push origin main)..."
if git push origin main 2>&1 | tail -3; then
  echo "  ✓ pushed — 远端与 Cloudflare CI/CD、newsletter 已同步"
else
  echo "❌ git push origin main 失败！必须保持主干同步！" >&2
  exit 1
fi

# ---- 4.7. incremental search index (T1.4.1) ----
# 只索引这次发的这一篇（--slug "$SLUG"），不重新扫全库——diff 阶段免费（只读 manifest KV），
# 真正花钱的 embed+upsert 只会发生在这篇文章内容确实变了的语言上。失败不影响发布本身
# （文章已经上线），只是暂时搜不到，可以事后手动补跑，见下面的提示。
echo "[4.7] updating semantic search index for ${SLUG}…"
if [ "${BLOG_SKIP_INDEX:-}" = "1" ]; then
  echo "  ⏭  skipped (BLOG_SKIP_INDEX=1)"
elif [ -n "${CLOUDFLARE_REGISTRAR_TOKEN:-}" ] && [ -n "${CLOUDFLARE_ACCOUNT_ID:-}" ]; then
  if python3 semantic-search/scripts/incremental-index.py --slug "$SLUG" --upsert; then
    echo "  ✓ search index updated"
  else
    echo "  ⚠️ search index update failed — article is live but not searchable yet."
    echo "     retry manually: python3 semantic-search/scripts/incremental-index.py --slug $SLUG --upsert"
  fi
else
  echo "  ⚠️ CLOUDFLARE_REGISTRAR_TOKEN/CLOUDFLARE_ACCOUNT_ID not set — skipping."
  echo "     article is live but won't be searchable until indexed; source .env first, or set"
  echo "     BLOG_SKIP_INDEX=1 to silence this warning."
fi

# ---- 5. optional WeChat draft ----
if [ "$DO_WECHAT" = true ]; then
  PRIOR_JSON="pipeline/m2/output/${SLUG}.json"
  # Idempotency (mapping-only, NO auto-delete): warn if a prior draft exists.
  if [ -f "$PRIOR_JSON" ]; then
    PRIOR_ID=$(grep -m1 '"mediaId"' "$PRIOR_JSON" | sed -E 's/.*"mediaId": ?"([^"]+)".*/\1/')
    echo "  ⚠️ a prior WeChat draft exists for this slug (media_id=${PRIOR_ID:-?})."
    echo "     A NEW draft will be created — delete the old one manually in the WeChat console if unwanted."
  fi
  # 40164 pre-check: WeChat rejects API calls from non-whitelisted egress IPs.
  EGRESS=$(curl -s -m 5 https://api.ipify.org || echo "?")
  echo "[5/5] creating WeChat draft… (egress IP: $EGRESS — must be in the WeChat IP allowlist; 40164 = not whitelisted)"
  ( cd pipeline/m2 && node index.js "../../$MD_FILE" ${THEME:+--theme "$THEME"} 2>&1 | grep -E 'Draft created|Title:|❌|Error|40164' )
  # Record/update the consolidated slug→media_id map (non-destructive index).
  if [ -f "$PRIOR_JSON" ]; then
    python3 - "$SLUG" "$PRIOR_JSON" <<'PY'
import json, sys, os
slug, src = sys.argv[1], sys.argv[2]
try:
    d = json.load(open(src))
except Exception:
    sys.exit(0)
p = "pipeline/m2/output/drafts-map.json"
m = json.load(open(p)) if os.path.exists(p) else {}
m[slug] = {"mediaId": d.get("mediaId"), "title": d.get("title"), "publishedAt": d.get("publishedAt")}
json.dump(m, open(p, "w"), ensure_ascii=False, indent=2)
mid = (d.get("mediaId") or "")[:16]
print(f"  ✓ recorded mapping: {slug} → {mid}…")
PY
  fi
else
  echo "[5/5] skipped WeChat (pass --wechat to enable)"
fi

# ---- 5.8. refresh local knowledge base (mycelium-kb + basic-memory) ----
# 让本地知识库(basic-memory MCP,给 blog/Heinu1 仓库用)跟着新文章更新。
# 失败不影响发布本身——文章已上线,只是知识库暂时没吃到这篇,可手动补跑。
echo "[5.8] refreshing local knowledge base…"
if [ -x "$HOME/mycelium-kb/kb-refresh.sh" ]; then
  "$HOME/mycelium-kb/kb-refresh.sh" 2>&1 | tail -8 || echo "  ⚠️ kb-refresh 失败,可手动执行: ~/mycelium-kb/kb-refresh.sh"
else
  echo "  ⏭  ~/mycelium-kb/kb-refresh.sh 不存在,跳过"
fi

echo "✅ done → https://$DOMAIN/blog/$SLUG/"
