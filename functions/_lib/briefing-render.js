/**
 * 每日通用播报的 HTML 片段。纯函数，不碰网络。
 * 注入外壳页 #briefing-root，不含 html/head/body。
 * 时间窗口和发布时间从原文字符串截取，不用 Date，避免机器本地时区把北京时间换算错。
 * confidence === 'reported' 的条目标「转述」（与 briefing.js 的置信度取值一致）。
 */

const DOMAIN_LABELS = {
	world: '世界要闻',
	'ai-coding-agents': 'AI 编程 Agent',
	'local-llm': '本地大模型',
	agent: 'Agent',
	ethereum: '以太坊',
};

const SECTION_DOMAINS = ['world', 'ai-coding-agents', 'local-llm', 'agent', 'ethereum'];
const DATE_RE = /^\d{4}-\d{2}-\d{2}$/;
const CHARS_PER_MINUTE = 300;

const STYLE = `<style>
.briefing { color: rgb(var(--gray-dark)); max-width: 100%; overflow-wrap: anywhere; }
.briefing h1 { font-size: 1.8rem; line-height: 1.25; margin: 0 0 0.4rem; }
.briefing h2 { font-size: 1.25rem; line-height: 1.3; margin: 1.6rem 0 0.6rem; }
.briefing h3 { font-size: 1.05rem; line-height: 1.35; margin: 0 0 0.35rem; }
.briefing-meta { color: rgb(var(--gray)); font-size: 0.9rem; line-height: 1.5; margin: 0 0 1.2rem; }
.briefing-oneliner, .briefing-detail { margin: 0 0 0.4rem; }
.briefing-general-list { margin: 0; padding-left: 1.25rem; }
.briefing-general-item { margin: 0 0 0.9rem; }
.briefing-general-meta, .briefing-item-meta { display: flex; flex-wrap: wrap; gap: 0.4rem 0.6rem; align-items: center; margin: 0; font-size: 0.85rem; }
.briefing a { color: var(--accent); }
.briefing-domain, .briefing-reported { display: inline-block; padding: 0.05rem 0.45rem; border-radius: 999px; background: rgb(var(--gray-light)); color: rgb(var(--gray-dark)); font-size: 0.75rem; line-height: 1.5; }
.briefing-reported { color: var(--accent); }
.briefing-item { padding: 0.85rem 0; border-top: 1px solid rgb(var(--gray-light)); }
.briefing-published { color: rgb(var(--gray)); }
.briefing-missing { margin-top: 1.6rem; padding: 0.8rem 1rem; background: rgb(var(--surface)); border: 1px solid rgb(var(--gray-light)); border-radius: 8px; }
.briefing-missing h2 { margin-top: 0; }
.briefing-missing ul { margin: 0; padding-left: 1.2rem; }
.briefing-pager { display: flex; flex-wrap: wrap; gap: 0.75rem 1rem; margin-top: 1.8rem; padding-top: 0.8rem; border-top: 1px solid rgb(var(--gray-light)); }
@media (max-width: 640px) {
	.briefing h1 { font-size: 1.45rem; }
	.briefing h2 { font-size: 1.1rem; }
	.briefing-meta, .briefing-general-meta, .briefing-item-meta { font-size: 0.8rem; }
	.briefing-pager { flex-direction: column; align-items: flex-start; }
}
</style>`;

export function escapeHtml(s) {
	return String(s ?? '')
		.replaceAll('&', '&amp;')
		.replaceAll('<', '&lt;')
		.replaceAll('>', '&gt;')
		.replaceAll('"', '&quot;')
		.replaceAll("'", '&#39;');
}

export function renderBriefingTitle(briefing) {
	const date = typeof briefing?.date === 'string' ? briefing.date : '';
	return `每日播报 ${date} · Daily Briefing`;
}

function text(value) {
	return typeof value === 'string' ? value : '';
}

function generalCharCount(briefing) {
	const n = briefing?.stats?.general_chars;
	if (typeof n !== 'number' || !Number.isFinite(n) || n < 0) return 0;
	return Math.round(n);
}

function readingMinutes(chars) {
	if (chars <= 0) return 0;
	return Math.ceil(chars / CHARS_PER_MINUTE);
}

// '2026-12-03T08:00:00+08:00' → '12-03 08:00'。只切片，不构造 Date。
function formatWindowPoint(iso) {
	if (typeof iso !== 'string') return '';
	const m = iso.match(/^\d{4}-(\d{2}-\d{2})T(\d{2}:\d{2})/);
	return m ? `${m[1]} ${m[2]}` : iso;
}

// '2026-12-03T21:10:00+08:00' → '2026-12-03 21:10 +08:00'。保留原偏移，去掉秒。
function formatPublishedAt(iso) {
	if (typeof iso !== 'string') return '';
	const m = iso.match(/^(\d{4}-\d{2}-\d{2})T(\d{2}:\d{2})(?::\d{2}(?:\.\d{1,9})?)?(Z|[+-]\d{2}:\d{2})$/);
	return m ? `${m[1]} ${m[2]} ${m[3]}` : iso;
}

function httpsHref(url) {
	if (typeof url !== 'string' || !url.startsWith('https://')) return null;
	if (url.length > 2000 || /[\u0000-\u001F\u007F\s]/.test(url)) return null;
	try {
		const parsed = new URL(url);
		if (parsed.protocol !== 'https:') return null;
	} catch {
		return null;
	}
	return url;
}

function sourceLink(url) {
	const href = httpsHref(url);
	if (!href) return '';
	return `<a class="briefing-source" href="${escapeHtml(href)}" rel="noopener nofollow" target="_blank" title="Original article" aria-label="Original article">原文</a>`;
}

function domainLabel(domain) {
	if (typeof domain === 'string' && Object.prototype.hasOwnProperty.call(DOMAIN_LABELS, domain)) {
		return DOMAIN_LABELS[domain];
	}
	return text(domain);
}

function reportedMark(item) {
	return item?.confidence === 'reported' ? '<span class="briefing-reported">转述</span>' : '';
}

function renderGeneralItem(item) {
	return (
		'<li class="briefing-general-item">' +
		`<p class="briefing-oneliner">${escapeHtml(text(item.one_liner))}</p>` +
		'<p class="briefing-general-meta">' +
		sourceLink(item.source_url) +
		`<span class="briefing-domain">${escapeHtml(domainLabel(item.domain))}</span>` +
		reportedMark(item) +
		'</p></li>'
	);
}

function renderDomainArticle(item) {
	const detail = text(item.detail);
	const detailHtml = detail ? `<p class="briefing-detail">${escapeHtml(detail)}</p>` : '';
	const published = formatPublishedAt(text(item.published_at));
	const timeHtml = published ? `<time class="briefing-published">${escapeHtml(published)}</time>` : '';
	return (
		'<article class="briefing-item">' +
		`<h3 class="briefing-item-title"><strong>${escapeHtml(text(item.title))}</strong></h3>` +
		`<p class="briefing-oneliner">${escapeHtml(text(item.one_liner))}</p>` +
		detailHtml +
		'<p class="briefing-item-meta">' +
		sourceLink(item.source_url) +
		timeHtml +
		reportedMark(item) +
		'</p></article>'
	);
}

function renderDomainSection(domain, items) {
	const rows = items.filter((item) => item.domain === domain);
	if (rows.length === 0) return '';
	return (
		`<section class="briefing-section briefing-section-${domain}">` +
		`<h2>${escapeHtml(DOMAIN_LABELS[domain])}</h2>` +
		rows.map(renderDomainArticle).join('') +
		'</section>'
	);
}

function renderMissing(missing) {
	if (!Array.isArray(missing) || missing.length === 0) return '';
	const lis = missing
		.map((entry) => {
			const label = domainLabel(entry?.domain);
			const reason = text(entry?.reason);
			return `<li><span class="briefing-domain">${escapeHtml(label)}</span> <span class="briefing-missing-reason">${escapeHtml(reason)}</span></li>`;
		})
		.join('');
	return `<aside class="briefing-missing"><h2>以下领域今日缺席</h2><ul>${lis}</ul></aside>`;
}

function renderPager(prevDate, nextDate) {
	const links = [];
	if (typeof prevDate === 'string' && DATE_RE.test(prevDate)) {
		links.push(
			`<a class="briefing-pager-prev" href="/briefing/${prevDate}/" title="Previous briefing" aria-label="Previous briefing">上一期</a>`,
		);
	}
	links.push(
		'<a class="briefing-pager-latest" href="/briefing/" title="Latest briefing" aria-label="Latest briefing">最新一期</a>',
	);
	if (typeof nextDate === 'string' && DATE_RE.test(nextDate)) {
		links.push(
			`<a class="briefing-pager-next" href="/briefing/${nextDate}/" title="Next briefing" aria-label="Next briefing">下一期</a>`,
		);
	}
	return `<nav class="briefing-pager" aria-label="Briefing pages">${links.join('')}</nav>`;
}

export function renderBriefingHtml(briefing, options = {}) {
	const { prevDate, nextDate } = options ?? {};
	const data = briefing ?? {};
	const items = Array.isArray(data.items) ? data.items.filter((item) => item && typeof item === 'object') : [];
	const generalIds = Array.isArray(data.general) ? data.general : [];
	const byId = new Map();
	for (const item of items) {
		if (item.id != null && !byId.has(item.id)) byId.set(item.id, item);
	}
	const generalItems = [];
	for (const id of generalIds) {
		const item = byId.get(id);
		if (item) generalItems.push(item);
	}

	const chars = generalCharCount(data);
	const minutes = readingMinutes(chars);
	const from = formatWindowPoint(data.window?.from);
	const to = formatWindowPoint(data.window?.to);

	const parts = [
		STYLE,
		'<article class="briefing">',
		'<header class="briefing-header">',
		`<h1>每日播报 · ${escapeHtml(text(data.date))}</h1>`,
		`<p class="briefing-meta">北京时间 ${escapeHtml(from)} – ${escapeHtml(to)} · 共 ${items.length} 条 · 约 ${chars} 字 / 约 ${minutes} 分钟</p>`,
		'</header>',
		'<section class="briefing-general">',
		'<h2>今日通用播报</h2>',
		`<ol class="briefing-general-list">${generalItems.map(renderGeneralItem).join('')}</ol>`,
		'</section>',
		...SECTION_DOMAINS.map((domain) => renderDomainSection(domain, items)),
		renderMissing(data.missing),
		renderPager(prevDate, nextDate),
		'</article>',
	];
	return parts.filter((part) => part !== '').join('\n');
}
