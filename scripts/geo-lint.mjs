#!/usr/bin/env node
// geo-lint.mjs — GEO 体检脚本：扫描 src/content/blog 下的文章，检查 frontmatter 与正文结构。
// 零依赖，Node 22+。用法：
//   node scripts/geo-lint.mjs                 扫全部文章，打印汇总 + 分数最低 20 篇
//   node scripts/geo-lint.mjs --file <path>   只查一篇，逐项打印
//   node scripts/geo-lint.mjs --json          输出 JSON 数组
//   node scripts/geo-lint.mjs --strict        存在 error 时 exit 1

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const BLOG_DIR = new URL('../src/content/blog/', import.meta.url);

// ---------- 简易 frontmatter 解析（key: value、引号字符串、[a, b] 行内数组、- 列表） ----------

function splitInlineArray(raw) {
  // raw 不含外层方括号；按逗号切分，跳过引号内的逗号
  const items = [];
  let cur = '';
  let quote = null;
  for (const ch of raw) {
    if (quote) {
      cur += ch;
      if (ch === quote) quote = null;
    } else if (ch === '"' || ch === "'") {
      quote = ch;
      cur += ch;
    } else if (ch === ',') {
      items.push(cur);
      cur = '';
    } else {
      cur += ch;
    }
  }
  if (cur.trim() !== '') items.push(cur);
  return items.map(unquote).filter((v) => v !== '');
}

function unquote(v) {
  v = v.trim();
  if (v.length >= 2) {
    const a = v[0];
    const b = v[v.length - 1];
    if ((a === '"' && b === '"') || (a === "'" && b === "'")) {
      return v.slice(1, -1);
    }
  }
  return v;
}

export function parseFrontmatter(text) {
  const lines = text.split(/\r?\n/);
  const fm = {};
  if (lines[0] !== '---') return { fm, body: text };
  let end = -1;
  for (let i = 1; i < lines.length; i++) {
    if (lines[i] === '---') { end = i; break; }
  }
  if (end === -1) return { fm, body: text };

  let curKey = null;
  for (let j = 1; j < end; j++) {
    const line = lines[j];
    if (line.trim() === '' || line.trim().startsWith('#')) continue;
    const listMatch = line.match(/^(\s*)-\s+(.*)$/);
    if (listMatch && curKey) {
      if (!Array.isArray(fm[curKey])) fm[curKey] = [];
      fm[curKey].push(unquote(listMatch[2]));
      continue;
    }
    const kv = line.match(/^([A-Za-z0-9_-]+):\s*(.*)$/);
    if (!kv) continue;
    curKey = kv[1];
    let raw = kv[2];
    // 行内数组可能跨行：以 [ 开头但本行没有闭合 ]
    if (raw.trimStart().startsWith('[') && !/\]\s*$/.test(raw)) {
      while (j + 1 < end && !/\]\s*$/.test(raw)) {
        j++;
        raw += ' ' + lines[j];
      }
    }
    const t = raw.trim();
    if (t.startsWith('[') && t.endsWith(']')) {
      fm[curKey] = splitInlineArray(t.slice(1, -1));
    } else if (t === '') {
      fm[curKey] = ''; // 可能是列表，由后续 - 行填充
    } else {
      fm[curKey] = unquote(t);
    }
  }
  return { fm, body: lines.slice(end + 1).join('\n') };
}

// ---------- 工具 ----------

const cps = (s) => [...s]; // 按 code point 计字符
const EN_RE = /^<!--EN-->[ \t]*$/m;

function splitLang(body) {
  const m = body.match(EN_RE);
  if (!m) return { zh: body, en: '' };
  return { zh: body.slice(0, m.index), en: body.slice(m.index + m[0].length) };
}

function firstChars(s, n) {
  return cps(s).slice(0, n).join('');
}

// 在某语言部分里找 FAQ h2（中文侧：含 常见问题 或 FAQ；英文侧：含 FAQ），并统计其下的问题数
// 问题写法：`### 问题` 小标题，或 `**Q: ...**` / `**Q：...**` 加粗行
function countFaq(part, zhMode) {
  const lines = part.split(/\r?\n/);
  let inFaq = false;
  let count = 0;
  let found = false;
  for (const line of lines) {
    const h2 = line.match(/^##\s+(.*)$/);
    if (h2) {
      const t = h2[1];
      const isFaq = zhMode ? /常见问题|FAQ/i.test(t) : /FAQ/i.test(t);
      inFaq = isFaq;
      if (isFaq) found = true;
      continue;
    }
    if (/^#{1,2}\s/.test(line)) { inFaq = false; continue; }
    if (!inFaq) continue;
    if (/^###\s+/.test(line)) count++;
    else if (/^\s*\*\*\s*Q\d*\s*[:：]/i.test(line)) count++;
  }
  return { found, count };
}

function externalLinks(body) {
  const urls = body.match(/https?:\/\/[^\s<>"'')\]》]+/g) || [];
  return urls.filter((u) => !u.includes('blog.mushroom.cv'));
}

// ---------- 单篇检查 ----------

export function lintPost(text, filename) {
  const issues = [];
  const add = (code, level, msg) => issues.push({ code, level, msg });

  const { fm, body } = parseFrontmatter(text);
  const { zh, en } = splitLang(body);

  // --- frontmatter ---
  const title = fm.title ?? '';
  if (!title) add('title', 'error', '缺少 title');
  else if (cps(title).length > 36) add('title-length', 'warn', `title 中文长度 ${cps(title).length} > 36`);

  const titleEn = fm.titleEn ?? '';
  if (!titleEn) add('titleEn', 'error', '缺少 titleEn');
  else if (cps(titleEn).length > 70) add('titleEn-length', 'warn', `titleEn 长度 ${cps(titleEn).length} > 70`);

  const description = fm.description ?? '';
  if (!description) add('description', 'error', '缺少 description');
  else {
    const len = cps(description).length;
    if (len < 40 || len > 150) add('description-length', 'warn', `description 长度 ${len}，应在 40–150 之间`);
  }

  const descriptionEn = fm.descriptionEn ?? '';
  if (!descriptionEn) add('descriptionEn', 'error', '缺少 descriptionEn');
  else if (cps(descriptionEn).length > 200) add('descriptionEn-length', 'warn', `descriptionEn 长度 ${cps(descriptionEn).length} > 200`);

  const tags = Array.isArray(fm.tags) ? fm.tags : fm.tags ? [fm.tags] : [];
  if (tags.length < 3) add('tags', 'warn', `tags 只有 ${tags.length} 个，应 ≥ 3`);

  if (!fm.heroImage) add('heroImage', 'error', '缺少 heroImage');

  // --- 双语分隔 ---
  if (!EN_RE.test(body)) add('en-separator', 'warn', '正文缺少独占一行的 <!--EN--> 分隔符');

  // --- TL;DR / 一句话结论 ---
  const zhHead = firstChars(zh, 1500);
  if (!/一句话结论|TL;?DR|核心结论/i.test(zhHead)) add('tldr-zh', 'warn', '中文正文前 1500 字符内没有「一句话结论 / TL;DR / 核心结论」');
  const enHead = firstChars(en, 1500);
  if (!/TL;?DR/i.test(enHead)) add('tldr-en', 'warn', '英文部分前 1500 字符内没有 TL;DR');

  // --- FAQ ---
  const faqZh = countFaq(zh, true);
  if (!faqZh.found) add('faq-zh', 'warn', '中文部分没有「## 常见问题」或含 FAQ 的 h2');
  else if (faqZh.count < 3) add('faq-zh', 'warn', `中文 FAQ 下只有 ${faqZh.count} 个问题，应 ≥ 3`);

  const faqEn = countFaq(en, false);
  if (!faqEn.found) add('faq-en', 'warn', '英文部分没有含 FAQ 的 h2');
  else if (faqEn.count < 3) add('faq-en', 'warn', `英文 FAQ 下只有 ${faqEn.count} 个问题，应 ≥ 3`);

  // --- 外部一手源链接 ---
  const ext = externalLinks(body);
  if (ext.length === 0) add('source-link', 'warn', '没有外部一手源链接（github.com / huggingface.co / arxiv.org / 官网，排除 blog.mushroom.cv）');

  const errors = issues.filter((i) => i.level === 'error').length;
  const warns = issues.filter((i) => i.level === 'warn').length;
  const score = 100 - 15 * errors - 5 * warns;

  const slug = path.basename(filename).replace(/\.mdx?$/, '');
  return { file: filename, slug, score, errors, warns, issues };
}

// ---------- 新文章硬门槛 ----------
// 2026-12-01 起发布的文章：一句话结论和 FAQ 从 warn 升为 error（结构化 FAQ 会被模板自动
// 转成 FAQPage schema；开头的结论段是 AI 引擎最常引用的位置）。老文章仍只提示，不拦发布。
export const GEO_RULES_SINCE = '2026-12-01';
const ENFORCED_ON_NEW = new Set(['tldr-zh', 'tldr-en', 'faq-zh', 'faq-en']);

export function enforceNewPostRules(result, text) {
  const { fm } = parseFrontmatter(text);
  const pub = String(fm.pubDate ?? '').slice(0, 10);
  if (!pub || pub < GEO_RULES_SINCE) return result;
  const issues = result.issues.map((i) => (ENFORCED_ON_NEW.has(i.code) ? { ...i, level: 'error' } : i));
  const errors = issues.filter((i) => i.level === 'error').length;
  const warns = issues.filter((i) => i.level === 'warn').length;
  return { ...result, issues, errors, warns, score: 100 - 15 * errors - 5 * warns };
}

// ---------- CLI ----------

function scanAll() {
  const dir = fileURLToPath(BLOG_DIR);
  const files = fs.readdirSync(dir).filter((f) => /\.mdx?$/.test(f)).sort();
  const results = [];
  for (const f of files) {
    const full = path.join(dir, f);
    const rel = path.relative(process.cwd(), full);
    results.push(lintPost(fs.readFileSync(full, 'utf8'), rel));
  }
  return results;
}

const CHECK_ORDER = [
  'title', 'title-length', 'titleEn', 'titleEn-length',
  'description', 'description-length', 'descriptionEn', 'descriptionEn-length',
  'tags', 'heroImage', 'en-separator', 'tldr-zh', 'tldr-en', 'faq-zh', 'faq-en', 'source-link',
];

function printSummary(results) {
  console.log(`GEO lint: 扫描 ${results.length} 篇文章\n`);
  console.log('各检查项不合格篇数：');
  for (const code of CHECK_ORDER) {
    const hits = results.flatMap((r) => r.issues.filter((i) => i.code === code));
    const tag = hits.some((i) => i.level === 'error') ? 'error' : 'warn';
    console.log(`  ${code.padEnd(20)} ${String(hits.length).padStart(4)}  (${tag})`);
  }
  const bottom = [...results].sort((a, b) => a.score - b.score || a.slug.localeCompare(b.slug)).slice(0, 20);
  console.log('\n分数最低的 20 篇（score = 100 - 15*error - 5*warn）：');
  for (const r of bottom) {
    console.log(`  ${String(r.score).padStart(4)}  err=${r.errors} warn=${r.warns}  ${r.slug}`);
  }
}

function printSingle(r) {
  console.log(`${r.file}  (slug: ${r.slug})\n`);
  for (const code of CHECK_ORDER) {
    const issue = r.issues.find((i) => i.code === code);
    if (!issue) console.log(`  [PASS] ${code}`);
    else console.log(`  [${issue.level.toUpperCase().padEnd(5)}] ${code}: ${issue.msg}`);
  }
  console.log(`\nscore: ${r.score} (${r.errors} errors, ${r.warns} warns)`);
}

function main() {
  const args = process.argv.slice(2);
  const json = args.includes('--json');
  const strict = args.includes('--strict');
  const fileIdx = args.indexOf('--file');
  const fileArg = fileIdx !== -1 ? args[fileIdx + 1] : null;

  let results;
  if (fileArg) {
    const text = fs.readFileSync(fileArg, 'utf8');
    const r = lintPost(text, fileArg);
    results = [args.includes('--new-post') ? enforceNewPostRules(r, text) : r];
  } else {
    results = scanAll();
  }

  if (json) {
    console.log(JSON.stringify(results.map(({ file, slug, score, issues }) => ({ file, slug, score, issues })), null, 2));
  } else if (fileArg) {
    printSingle(results[0]);
  } else {
    printSummary(results);
  }

  if (strict && results.some((r) => r.issues.some((i) => i.level === 'error'))) {
    process.exit(1);
  }
}

const isMain = process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href;
if (isMain) main();
