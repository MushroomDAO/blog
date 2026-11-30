#!/bin/bash

# 2026-11-30 停用：这个脚本绕过 scripts/deploy-site.sh 直接部署生产，会抹掉另一台机器
# 已上线但本地没有的文章。发布一律走 scripts/publish-blog.sh（docs/PUBLISHING-RULES.md）。
echo "❌ $(basename "$0") 已停用：请用 scripts/publish-blog.sh <article.md> [--wechat]（规则见 docs/PUBLISHING-RULES.md）" >&2
exit 1
# 自动发布脚本 - 最小化交互
# Usage: ./scripts/auto-publish.sh /path/to/content.txt [optional-image-path]
# ⚠️ DEPRECATED: superseded by scripts/publish-blog.sh.
#    Known issues this had: tags=["tech","ai"], titleEn=slug, description=first
#    lines (low quality), deploy without TLS workaround / --commit-dirty.
echo "⚠️  auto-publish.sh is deprecated → use scripts/publish-blog.sh." >&2
#
# 环境变量:
#   BLOG_USER - 用户配置名 (默认: mushroom)
#   或从 .env 文件读取

set -eo pipefail
cd "$(dirname "$0")/.."

# 加载 .env 文件
if [ -f .env ]; then
  export $(grep -v '^#' .env | xargs)
fi

# FU-24：.env.example 的 CLOUDFLARE_API_TOKEN/CLOUDFLARE_ACCOUNT_ID 是字面占位符
# （your_token_here/your_account_id_here）；忘替换时上面这行会原样导出，下面的
# `npx wrangler pages deploy` 会拿假 token 去请求 Cloudflare API，报一个看不懂的
# 鉴权错误而不是"没配置"。精确匹配未替换的占位符时按未设置处理。
# round 2 review：比较前先去掉 CRLF/引号，跟 update-analytics.sh 已有的同款处理一致——
# Windows 编辑过的 .env 残留的尾随 \r，或手滑加的引号，会让下面的精确匹配失效，占位符
# 原样当成"已配置"导出。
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
# round 3 review：光 unset 不够——放任 wrangler 自己处理缺失 token，要么弹浏览器走
# OAuth 登录卡最多 2 分钟（实测 wrangler 4.90.0 源码 isNonInteractiveOrCI()/
# loginOrRefreshIfRequired() 的判断逻辑），要么本机恰好有缓存登录态时用一个跟 .env
# 里配的完全不是同一个的账号悄悄部署成功，都不是"清楚报没配置"。真正的硬停放在
# 下面真正调用 wrangler 之前。

CONTENT_FILE="$1"
IMAGE_PATH="$2"  # 可选
TIMESTAMP=$(date +%Y%m%d-%H%M%S)
BLOG_USER=${BLOG_USER:-mushroom}

# 颜色
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${GREEN}🚀 自动发布流程${NC}"
echo -e "${BLUE}👤 当前用户: $BLOG_USER${NC}"
echo "===================="

# ========== Step 1: 提取内容 ==========
echo "[1/5] 处理内容..."

if [ ! -f "$CONTENT_FILE" ]; then
    echo -e "${RED}❌ 内容文件不存在: $CONTENT_FILE${NC}"
    exit 1
fi

# 提取第一行作为标题
TITLE=$(head -1 "$CONTENT_FILE" | sed 's/^#* *//' | cut -c1-40)
# 生成英文 slug
SLUG=$(echo "$TITLE" | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9]/-/g' | sed 's/--*/-/g' | sed 's/^-//;s/-$//' | cut -c1-50)
SLUG="${SLUG:-article}-${TIMESTAMP}"

echo "   标题: $TITLE"
echo "   Slug: $SLUG"

# ========== Step 2: 处理图片 ==========
echo "[2/5] 处理图片..."

if [ -n "$IMAGE_PATH" ] && [ -f "$IMAGE_PATH" ]; then
    echo "   使用提供的图片"
    
    # 生成封面（1200x630，可裁剪）
    magick convert "$IMAGE_PATH" \
        -resize 1200x630^ -gravity North -extent 1200x630 -quality 85 \
        "src/assets/images/cover-${SLUG}.jpg" 2>/dev/null || \
    convert "$IMAGE_PATH" \
        -resize 1200x630^ -gravity North -extent 1200x630 -quality 85 \
        "src/assets/images/cover-${SLUG}.jpg"
    
    # 生成文章内图片（1200宽，不裁剪）
    magick convert "$IMAGE_PATH" \
        -resize 1200x -quality 85 \
        "src/assets/images/content-${SLUG}.jpg" 2>/dev/null || \
    convert "$IMAGE_PATH" \
        -resize 1200x -quality 85 \
        "src/assets/images/content-${SLUG}.jpg"
    
    COVER_IMAGE="../../assets/images/cover-${SLUG}.jpg"
    CONTENT_IMAGE="../../assets/images/content-${SLUG}.jpg"
    HAS_IMAGE=true
    echo -e "   ${GREEN}✅ 图片处理完成${NC}"
else
    echo "   未提供图片，使用默认封面"
    COVER_NUM=$((RANDOM % 5 + 1))
    COVER_IMAGE="../../assets/blog-placeholder-${COVER_NUM}.jpg"
    CONTENT_IMAGE=""
    HAS_IMAGE=false
fi

# ========== Step 3: 创建 Markdown ==========
echo "[3/5] 创建文章..."

MD_FILE="src/content/blog/${SLUG}.md"

# 生成 frontmatter
cat > "$MD_FILE" << EOF
---
title: "$TITLE"
titleEn: "$SLUG"
description: "$(head -5 "$CONTENT_FILE" | tail -4 | tr '\n' ' ' | cut -c1-100)"
descriptionEn: "$(head -5 "$CONTENT_FILE" | tail -4 | tr '\n' ' ' | cut -c1-100)"
pubDate: "$(date +%Y-%m-%d)"
category: "Tech-News"
tags: ["tech", "ai"]
heroImage: "$COVER_IMAGE"
---

EOF

# 如果提供了图片，在开头插入
if [ "$HAS_IMAGE" = true ]; then
    echo "![$TITLE]($CONTENT_IMAGE)" >> "$MD_FILE"
    echo "" >> "$MD_FILE"
fi

# 添加内容
cat "$CONTENT_FILE" >> "$MD_FILE"

echo -e "   ${GREEN}✅ 文章创建: $MD_FILE${NC}"

# ========== Step 4: 构建部署 ==========
echo "[4/5] 构建并部署..."

pnpm build 2>&1 | tail -3

# FU-24（round 3 review）：检测到占位符时在这里硬停，不让它走到 wrangler——理由见
# 文件前面 _cf_placeholder_detected 设置处的说明。
if [ "$_cf_placeholder_detected" = true ]; then
  echo -e "${RED}❌ .env 里的 CLOUDFLARE_API_TOKEN/CLOUDFLARE_ACCOUNT_ID 还是 .env.example 的占位符，拒绝部署。${NC}" >&2
  exit 1
fi

# 部署到 Production
npx wrangler pages deploy dist --project-name=blog-mushroom --branch=main 2>&1 | tail -5

echo -e "   ${GREEN}✅ 部署完成${NC}"

# ========== Step 5: 验证 ==========
echo "[5/5] 验证发布..."

sleep 2

# 验证文章URL
if curl -s "https://blog.mushroom.cv/blog/${SLUG}/" 2>/dev/null | grep -q "$TITLE" 2>/dev/null; then
    echo -e "   ${GREEN}✅ Blog 文章可访问${NC}"
else
    echo -e "   ${YELLOW}⚠️ Blog 验证可能需要等待...${NC}"
fi

# ========== Step 6: WeChat ==========
echo ""
echo "📱 发布到微信公众号..."
cd pipeline/m2
node index.js "../../$MD_FILE" 2>&1 | tail -10

echo ""
echo -e "${GREEN}✅ 完成！${NC}"
echo "===================="
echo "Blog: https://blog.mushroom.cv/blog/${SLUG}/"
echo "WeChat: https://mp.weixin.qq.com"
