import test from 'node:test';
import assert from 'node:assert/strict';
import { enforceNewPostRules, lintPost, parseFrontmatter } from './geo-lint.mjs';

// 构造一篇"全合格"的文章，再按需删改
function validPost(overrides = {}) {
  const fm = {
    title: '一篇合格的测试文章标题',
    titleEn: 'A Valid Test Post Title',
    description: '这是一段足够长的中文描述，用来满足四十到一百五十个字符之间的长度要求，确保检查通过。',
    descriptionEn: 'A valid English description that is long enough to pass the existence check.',
    tags: ['ai', 'test', 'geo'],
    heroImage: '../../assets/images/test.jpg',
    ...overrides,
  };
  const fmLines = Object.entries(fm).map(([k, v]) =>
    Array.isArray(v) ? `${k}: [${v.map((t) => `"${t}"`).join(', ')}]` : `${k}: "${v}"`
  );
  const zh = overrides.__zh ?? [
    '## 一句话结论',
    '这篇文章先说结论。',
    '正文内容。',
    '## 常见问题',
    '### 问题一？',
    '答一。',
    '### 问题二？',
    '答二。',
    '### 问题三？',
    '答三。',
    '一手源：https://github.com/example/repo',
  ].join('\n');
  const en = overrides.__en ?? [
    '## TL;DR',
    'Conclusion first.',
    'Body text.',
    '## FAQ',
    '**Q: Question one?**',
    'A1.',
    '**Q: Question two?**',
    'A2.',
    '**Q：Question three?**',
    'A3.',
  ].join('\n');
  const sep = overrides.__noEn ? '' : '<!--EN-->';
  return `---\n${fmLines.join('\n')}\n---\n\n${zh}\n${sep}\n${en}\n`;
}

const codes = (r) => r.issues.map((i) => i.code);

test('全合格的文章 score 为 100，无 issues', () => {
  const r = lintPost(validPost(), 'valid-post.md');
  assert.equal(r.slug, 'valid-post');
  assert.deepEqual(r.issues, []);
  assert.equal(r.score, 100);
});

test('FAQ 两种写法都计数：### 小标题 与 **Q:** 加粗行', () => {
  // 中文侧用 ### 三问，英文侧用 **Q:** 三问 -> 都不报 faq
  const r = lintPost(validPost(), 'faq-both-styles.md');
  assert.ok(!codes(r).includes('faq-zh'));
  assert.ok(!codes(r).includes('faq-en'));

  // 中文 FAQ 只有 2 个 ### -> faq-zh warn
  const zh2 = ['## 核心结论', 'x', '## 常见问题', '### Q1?', '### Q2?'].join('\n');
  const r2 = lintPost(validPost({ __zh: zh2 }), 'faq-two.md');
  const faqZh = r2.issues.find((i) => i.code === 'faq-zh');
  assert.equal(faqZh?.level, 'warn');
  assert.match(faqZh.msg, /2 个问题/);

  // 完全没有 FAQ h2 -> faq-zh warn（不是 error）
  const zhNoFaq = ['## 一句话结论', '没有 FAQ 段落。'].join('\n');
  const r3 = lintPost(validPost({ __zh: zhNoFaq }), 'faq-none.md');
  const none = r3.issues.find((i) => i.code === 'faq-zh');
  assert.equal(none?.level, 'warn');
  assert.match(none.msg, /没有/);
});

test('TL;DR 识别：一句话结论 / TL;DR / 核心结论', () => {
  // 中文用「核心结论」也算通过 tldr-zh
  const zh = ['## 核心结论', '先说结论。', '## 常见问题', '### a?', '### b?', '### c?'].join('\n');
  const r = lintPost(validPost({ __zh: zh }), 'tldr-core.md');
  assert.ok(!codes(r).includes('tldr-zh'));

  // 中文前 1500 字符内没有结论 -> tldr-zh warn
  const zhLong = '正'.repeat(1600) + '\n## 一句话结论\n' + '## 常见问题\n### a?\n### b?\n### c?';
  const r2 = lintPost(validPost({ __zh: zhLong }), 'tldr-late.md');
  assert.ok(codes(r2).includes('tldr-zh'));

  // 英文部分没有 TL;DR -> tldr-en warn
  const en = ['Some intro with no summary line.', '## FAQ', '**Q: a?**', '**Q: b?**', '**Q: c?**'].join('\n');
  const r3 = lintPost(validPost({ __en: en }), 'tldr-en-missing.md');
  assert.ok(codes(r3).includes('tldr-en'));
});

test('缺 titleEn 报 error，且计入 score', () => {
  const post = validPost();
  const noEn = post.replace(/^titleEn: .*\n/m, '');
  const r = lintPost(noEn, 'no-title-en.md');
  const issue = r.issues.find((i) => i.code === 'titleEn');
  assert.equal(issue?.level, 'error');
  assert.equal(r.score, 100 - 15);
});

test('frontmatter 数组解析：行内数组（混合引号）与 - 列表', () => {
  const text = [
    '---',
    'title: "t"',
    'tags: ["ai", \'agent\', open-source, "with, comma"]',
    'category: Tech-News',
    '---',
    'body',
  ].join('\n');
  const { fm } = parseFrontmatter(text);
  assert.deepEqual(fm.tags, ['ai', 'agent', 'open-source', 'with, comma']);
  assert.equal(fm.category, 'Tech-News');

  const text2 = ['---', 'title: "t"', 'tags:', '  - ai', "  - 'agent'", '  - "geo"', '---', 'body'].join('\n');
  const { fm: fm2 } = parseFrontmatter(text2);
  assert.deepEqual(fm2.tags, ['ai', 'agent', 'geo']);

  // tags 少于 3 个 -> warn
  const r = lintPost(validPost({ tags: ['only', 'two'] }), 'few-tags.md');
  assert.ok(codes(r).includes('tags'));
});

test('无 <!--EN--> 的文章报 en-separator warn，英文侧检查也告警', () => {
  const r = lintPost(validPost({ __noEn: true }), 'no-en.md');
  const sep = r.issues.find((i) => i.code === 'en-separator');
  assert.equal(sep?.level, 'warn');
  assert.ok(codes(r).includes('tldr-en'));
  assert.ok(codes(r).includes('faq-en'));
});

test('外部链接排除 blog.mushroom.cv', () => {
  const zh = ['## 一句话结论', 'x', '见 https://blog.mushroom.cv/blog/some-post', '## 常见问题', '### a?', '### b?', '### c?'].join('\n');
  const r = lintPost(validPost({ __zh: zh }), 'self-link-only.md');
  assert.ok(codes(r).includes('source-link'));

  const zh2 = zh + '\n 官网：https://example.com/docs';
  const r2 = lintPost(validPost({ __zh: zh2 }), 'has-ext-link.md');
  assert.ok(!codes(r2).includes('source-link'));
});

test('新文章（pubDate >= GEO_RULES_SINCE）缺结论/FAQ 升为 error，老文章不变', () => {
  const mk = (date) => `---\ntitle: "测试"\ntitleEn: "Test"\ndescription: "${'描述'.repeat(25)}"\ndescriptionEn: "desc"\npubDate: ${date}\ntags: [a, b, c]\nheroImage: "x.png"\n---\n正文\n\n<!--EN-->\n\nBody\n`;
  const oldText = mk('2026-10-01');
  const newText = mk('2026-12-01');
  const oldR = enforceNewPostRules(lintPost(oldText, 'old.md'), oldText);
  const newR = enforceNewPostRules(lintPost(newText, 'new.md'), newText);
  assert.equal(oldR.issues.find((i) => i.code === 'tldr-zh').level, 'warn');
  for (const code of ['tldr-zh', 'tldr-en', 'faq-zh', 'faq-en']) {
    assert.equal(newR.issues.find((i) => i.code === code).level, 'error', code);
  }
});
