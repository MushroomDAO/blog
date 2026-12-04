import assert from 'node:assert/strict';
import { test } from 'node:test';
import { escapeHtml, renderBriefingHtml, renderBriefingTitle } from './briefing-render.js';

function item(overrides) {
	return {
		id: 'id1',
		domain: 'world',
		title: '标题',
		one_liner: '一句话',
		detail: '',
		source_url: 'https://example.com/a',
		published_at: '2026-12-03T21:10:00+08:00',
		tags: [],
		confidence: 'verified',
		...overrides,
	};
}

function briefing(overrides) {
	return {
		date: '2026-12-04',
		window: { from: '2026-12-03T08:00:00+08:00', to: '2026-12-04T08:00:00+08:00' },
		general: [],
		items: [],
		missing: [],
		dropped: [],
		stats: { general_chars: 0 },
		...overrides,
	};
}

function sliceBetween(html, start, end) {
	const from = html.indexOf(start);
	assert.notEqual(from, -1, `missing ${start}`);
	const to = html.indexOf(end, from + start.length);
	assert.notEqual(to, -1, `missing ${end} after ${start}`);
	return html.slice(from, to + end.length);
}

test('escapeHtml 转义 & < > " \'', () => {
	assert.equal(escapeHtml(`&<>"'`), '&amp;&lt;&gt;&quot;&#39;');
	assert.equal(escapeHtml(null), '');
});

test('renderBriefingTitle 用日期拼中英标题', () => {
	assert.equal(renderBriefingTitle(briefing()), '每日播报 2026-12-04 · Daily Briefing');
});

test('title 和 one_liner 里的 script 与引号被转义', () => {
	const payload = `<script>alert("x's")</script>`;
	const html = renderBriefingHtml(
		briefing({
			date: '2026-12-04"><script>',
			general: ['x'],
			items: [item({ id: 'x', domain: 'agent', title: payload, one_liner: payload, detail: payload })],
			missing: [{ domain: 'world', reason: payload }],
			stats: { general_chars: 1 },
		}),
	);
	assert.equal(/<script/i.test(html), false);
	assert.equal(html.includes('</style><'), false);
	const escaped = '&lt;script&gt;alert(&quot;x&#39;s&quot;)&lt;/script&gt;';
	assert.equal(html.split(escaped).length - 1 >= 4, true);
	assert.match(html, /每日播报 · 2026-12-04&quot;&gt;&lt;script&gt;/);
	assert.match(html, /<h1>每日播报 · 2026-12-04/);
});

test('非 https 的 source_url 不输出链接，https 保留原文链接', () => {
	const html = renderBriefingHtml(
		briefing({
			general: ['ok', 'http', 'js'],
			items: [
				item({ id: 'ok', source_url: 'https://example.com/ok', one_liner: '安全链接' }),
				item({ id: 'http', domain: 'agent', source_url: 'http://example.com/no', one_liner: '明文链接' }),
				item({ id: 'js', domain: 'local-llm', source_url: 'javascript:alert(1)', one_liner: '脚本链接' }),
			],
		}),
	);
	assert.match(
		html,
		/<a class="briefing-source" href="https:\/\/example\.com\/ok" rel="noopener nofollow" target="_blank" title="Original article" aria-label="Original article">原文<\/a>/,
	);
	assert.equal(html.includes('http://example.com'), false);
	assert.equal(html.includes('javascript:'), false);
	assert.match(html, /明文链接/);
	assert.match(html, /脚本链接/);
});

test('通用播报按 general 的顺序，不按 items 数组顺序', () => {
	const html = renderBriefingHtml(
		briefing({
			general: ['b', 'a'],
			items: [
				item({ id: 'a', domain: 'agent', title: '甲', one_liner: '甲条目' }),
				item({ id: 'b', domain: 'ethereum', title: '乙', one_liner: '乙条目' }),
				item({ id: 'c', domain: 'local-llm', title: '丙', one_liner: '丙不进通用' }),
			],
			stats: { general_chars: 600 },
		}),
	);
	const ol = sliceBetween(html, '<ol class="briefing-general-list">', '</ol>');
	const ia = ol.indexOf('甲条目');
	const ib = ol.indexOf('乙条目');
	assert.ok(ib !== -1 && ia !== -1);
	assert.ok(ib < ia);
	assert.equal(ol.includes('丙不进通用'), false);
	assert.match(html, /北京时间 12-03 08:00 – 12-04 08:00 · 共 3 条 · 约 600 字 \/ 约 2 分钟/);
	assert.equal(html.includes('T08:00:00'), false);
});

test('世界要闻单独成节，领域节展示标题、细节和发布时间到分钟', () => {
	const html = renderBriefingHtml(
		briefing({
			general: ['e'],
			items: [
				item({
					id: 'w',
					domain: 'world',
					title: '世界标题甲',
					one_liner: '世界一句',
					detail: '世界细节',
				}),
				item({
					id: 'e',
					domain: 'ethereum',
					title: '以太坊标题乙',
					one_liner: '以太一句',
					detail: '',
					published_at: '2026-12-03T21:10:30+08:00',
				}),
			],
		}),
	);
	const world = sliceBetween(html, '<section class="briefing-section briefing-section-world">', '</section>');
	assert.match(world, /<h2>世界要闻<\/h2>/);
	assert.match(world, /<strong>世界标题甲<\/strong>/);
	assert.match(world, /<p class="briefing-detail">世界细节<\/p>/);
	assert.match(world, /2026-12-03 21:10 \+08:00/);
	assert.equal(world.includes('以太坊标题乙'), false);
	assert.equal(world.includes('21:10:30'), false);

	const eth = sliceBetween(html, '<section class="briefing-section briefing-section-ethereum">', '</section>');
	assert.match(eth, /<h2>以太坊<\/h2>/);
	assert.match(eth, /<strong>以太坊标题乙<\/strong>/);
	assert.equal(eth.includes('briefing-detail'), false);
	assert.match(eth, /<time class="briefing-published">2026-12-03 21:10 \+08:00<\/time>/);

	const ol = sliceBetween(html, '<ol class="briefing-general-list">', '</ol>');
	assert.match(ol, /以太一句/);
	assert.equal(ol.includes('世界一句'), false);
});

test('confidence 为 reported 的条目有转述标记，verified 没有', () => {
	const html = renderBriefingHtml(
		briefing({
			general: ['r', 'v'],
			items: [
				item({ id: 'r', domain: 'agent', confidence: 'reported', one_liner: '这条待核' }),
				item({ id: 'v', domain: 'agent', confidence: 'verified', one_liner: '这条已核' }),
			],
		}),
	);
	const ol = sliceBetween(html, '<ol class="briefing-general-list">', '</ol>');
	const lis = [...ol.matchAll(/<li class="briefing-general-item">([\s\S]*?)<\/li>/g)].map((m) => m[1]);
	const reported = lis.find((li) => li.includes('这条待核'));
	const verified = lis.find((li) => li.includes('这条已核'));
	assert.match(reported, /<span class="briefing-reported">转述<\/span>/);
	assert.match(reported, /<span class="briefing-domain">Agent<\/span>/);
	assert.equal(verified.includes('briefing-reported'), false);
});

test('missing 非空时列出缺席领域和原因，空数组不出说明框', () => {
	const html = renderBriefingHtml(
		briefing({
			items: [item({ id: 'w' })],
			missing: [
				{ domain: 'local-llm', reason: '接口超时 <script>' },
				{ domain: 'ethereum', reason: 'no data' },
			],
		}),
	);
	const box = sliceBetween(html, '<aside class="briefing-missing">', '</aside>');
	assert.match(box, /<h2>以下领域今日缺席<\/h2>/);
	assert.match(box, /本地大模型/);
	assert.match(box, /接口超时 &lt;script&gt;/);
	assert.match(box, /以太坊/);
	assert.match(box, /no data/);
	assert.equal(/<script/i.test(box), false);

	const empty = renderBriefingHtml(briefing({ items: [item({ id: 'w' })], missing: [] }));
	assert.equal(empty.includes('以下领域今日缺席'), false);
	assert.equal(empty.includes('<aside class="briefing-missing">'), false);
});

test('没有条目的领域不出节', () => {
	const html = renderBriefingHtml(
		briefing({
			general: ['w'],
			items: [item({ id: 'w', domain: 'world', one_liner: '只有世界' })],
		}),
	);
	assert.match(html, /briefing-section-world/);
	assert.equal(html.includes('briefing-section-ai-coding-agents'), false);
	assert.equal(html.includes('briefing-section-local-llm'), false);
	assert.equal(html.includes('briefing-section-agent'), false);
	assert.equal(html.includes('briefing-section-ethereum'), false);
	assert.equal(html.includes('<h2>AI 编程 Agent</h2>'), false);
	assert.equal(html.includes('<h2>本地大模型</h2>'), false);
	assert.equal(html.includes('<h2>Agent</h2>'), false);
	assert.equal(html.includes('<h2>以太坊</h2>'), false);
});

test('prevDate 和 nextDate 给出翻页链接，缺省时只留最新一期', () => {
	const html = renderBriefingHtml(briefing({ items: [item()] }), {
		prevDate: '2026-12-03',
		nextDate: '2026-12-05',
	});
	assert.match(
		html,
		/<a class="briefing-pager-prev" href="\/briefing\/2026-12-03\/" title="Previous briefing" aria-label="Previous briefing">上一期<\/a>/,
	);
	assert.match(
		html,
		/<a class="briefing-pager-next" href="\/briefing\/2026-12-05\/" title="Next briefing" aria-label="Next briefing">下一期<\/a>/,
	);
	assert.match(
		html,
		/<a class="briefing-pager-latest" href="\/briefing\/" title="Latest briefing" aria-label="Latest briefing">最新一期<\/a>/,
	);

	const latestOnly = renderBriefingHtml(briefing());
	assert.equal(latestOnly.includes('briefing-pager-prev'), false);
	assert.equal(latestOnly.includes('briefing-pager-next'), false);
	assert.match(latestOnly, /href="\/briefing\/"/);
	assert.equal(latestOnly.includes('<html'), false);
	assert.equal(latestOnly.includes('<body'), false);
	assert.equal(/<script/i.test(latestOnly), false);
});
