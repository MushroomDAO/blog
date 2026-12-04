import assert from 'node:assert/strict';
import { test } from 'node:test';
import {
	DOMAINS,
	TECH_DOMAINS,
	LIMITS,
	isValidDate,
	briefingWindow,
	charLen,
	itemId,
	validateDomainDoc,
	buildBriefing,
	isUsableDoc,
} from './briefing.js';

const DATE = '2026-12-04';

let urlSeq = 0;
function makeItem(overrides = {}) {
	urlSeq += 1;
	return {
		title: `标题${urlSeq}`,
		one_liner: `一句话${urlSeq}`,
		detail: `详情${urlSeq}`,
		source_url: `https://example.com/news/${urlSeq}`,
		published_at: '2026-12-03T21:10:00+08:00',
		tags: [],
		confidence: 'verified',
		...overrides,
	};
}

function makeDoc(domain, items, overrides = {}) {
	return { date: DATE, domain, items, ...overrides };
}

test('isValidDate 接受真实日期，拒绝 2026-02-30 和非法格式', () => {
	assert.equal(isValidDate('2026-12-04'), true);
	assert.equal(isValidDate('2024-02-29'), true); // 闰年
	assert.equal(isValidDate('2026-02-30'), false);
	assert.equal(isValidDate('2026-13-01'), false);
	assert.equal(isValidDate('2026-12-4'), false);
	assert.equal(isValidDate('not-a-date'), false);
	assert.equal(isValidDate(undefined), false);
});

test('briefingWindow 北京时间前一天 08:00 到当天 08:00', () => {
	assert.deepEqual(briefingWindow('2026-12-04'), {
		from: '2026-12-03T08:00:00+08:00',
		to: '2026-12-04T08:00:00+08:00',
	});
});

test('briefingWindow 跨月', () => {
	assert.deepEqual(briefingWindow('2026-12-01'), {
		from: '2026-11-30T08:00:00+08:00',
		to: '2026-12-01T08:00:00+08:00',
	});
});

test('briefingWindow 跨年', () => {
	assert.deepEqual(briefingWindow('2026-01-01'), {
		from: '2025-12-31T08:00:00+08:00',
		to: '2026-01-01T08:00:00+08:00',
	});
});

test('charLen 按 Unicode 码点计数', () => {
	assert.equal(charLen('abc'), 3);
	assert.equal(charLen('中文标题'), 4);
	assert.equal(charLen('a🎉b'), 3);
});

test('itemId 稳定：同 url 同 id，hash 不影响 id', async () => {
	const a = await itemId('https://example.com/a?x=1#frag');
	const b = await itemId('https://example.com/a?x=1');
	const c = await itemId('https://example.com/a?x=1#other');
	assert.equal(a, b);
	assert.equal(a, c);
	assert.match(a, /^[0-9a-f]{16}$/);
	assert.notEqual(a, await itemId('https://example.com/b'));
});

test('validateDomainDoc 整份拒收：doc 不是对象', async () => {
	const res = await validateDomainDoc('nope', { domain: 'world', date: DATE });
	assert.equal(res.ok, false);
	assert.match(res.reason, /not an object/);
});

test('validateDomainDoc 整份拒收：domain 不匹配', async () => {
	const res = await validateDomainDoc(makeDoc('agent', []), { domain: 'world', date: DATE });
	assert.equal(res.ok, false);
	assert.equal(res.reason, 'domain mismatch: expected world, got "agent"');
});

test('validateDomainDoc 整份拒收：date 不匹配', async () => {
	const res = await validateDomainDoc(makeDoc('world', [], { date: '2026-12-03' }), { domain: 'world', date: DATE });
	assert.equal(res.ok, false);
	assert.match(res.reason, /date mismatch/);
});

test('validateDomainDoc 整份拒收：items 不是数组', async () => {
	const res = await validateDomainDoc(makeDoc('world', 'nope'), { domain: 'world', date: DATE });
	assert.equal(res.ok, false);
	assert.equal(res.reason, 'items is not an array');
});

test('validateDomainDoc 逐条丢弃：每条规则各一个坏条目', async () => {
	const bad = [
		makeItem({ title: '' }),
		makeItem({ one_liner: '' }),
		makeItem({ one_liner: 'x'.repeat(51) }),
		makeItem({ detail: 42 }),
		makeItem({ source_url: 'not a url' }),
		makeItem({ source_url: 'http://example.com/insecure' }),
		makeItem({ published_at: '2026-12-03 21:10:00' }),
		makeItem({ published_at: '2026-12-03T21:10:00' }), // 缺时区
		makeItem({ published_at: '2026-13-40T99:99:00Z' }),
		makeItem({ tags: 'mcp' }),
		makeItem({ tags: ['foo'] }),
		makeItem({ confidence: 'rumored' }),
		makeItem({ title: null }),
	];
	const good = makeItem();
	const res = await validateDomainDoc(makeDoc('ai-coding-agents', [...bad, good]), { domain: 'ai-coding-agents', date: DATE });
	assert.equal(res.ok, true);
	assert.equal(res.items.length, 1);
	assert.equal(res.dropped.length, bad.length);
	assert.deepEqual(res.dropped.map((d) => d.index), bad.map((_, i) => i));
	assert.match(res.dropped[2].reason, /one_liner too long \(51 > 50\)/);
	assert.match(res.dropped[6].reason, /published_at/);
	assert.match(res.dropped[10].reason, /tag not in vocabulary: "foo"/);
	// 合格条目带规范化后的 source_url 和 id
	assert.equal(res.items[0].item.source_url, good.source_url);
	assert.match(res.items[0].item.id, /^[0-9a-f]{16}$/);
});

test('validateDomainDoc：world one_liner 31 字丢、30 字留；detail 缺失视为空串', async () => {
	const len31 = makeItem({ one_liner: '汉'.repeat(31) });
	const len30 = makeItem({ one_liner: '汉'.repeat(30), detail: undefined });
	const res = await validateDomainDoc(makeDoc('world', [len31, len30]), { domain: 'world', date: DATE });
	assert.equal(res.ok, true);
	assert.equal(res.items.length, 1);
	assert.equal(res.dropped.length, 1);
	assert.match(res.dropped[0].reason, /one_liner too long \(31 > 30\)/);
	assert.equal(res.items[0].item.detail, '');
});

test('validateDomainDoc：tags 必须在词表内，空数组允许', async () => {
	const ok = makeItem({ tags: ['claude-code', 'mcp'] });
	const res = await validateDomainDoc(makeDoc('ai-coding-agents', [ok, makeItem({ tags: ['ollama'] })]), {
		domain: 'ai-coding-agents',
		date: DATE,
	});
	assert.equal(res.items.length, 1);
	assert.equal(res.dropped[0].reason, 'tag not in vocabulary: "ollama"');
});

test('buildBriefing：缺领域进 missing（no data / error / 校验拒收）', async () => {
	const res = await buildBriefing(
		DATE,
		{
			'ai-coding-agents': makeDoc('agent', []), // domain mismatch
			'local-llm': makeDoc('local-llm', [makeItem()]),
			// agent、ethereum 没给
		},
		{ world: 'grok timeout' },
	);
	assert.deepEqual(res.missing, [
		{ domain: 'world', reason: 'grok timeout' },
		{ domain: 'ai-coding-agents', reason: 'domain mismatch: expected ai-coding-agents, got "agent"' },
		{ domain: 'agent', reason: 'no data' },
		{ domain: 'ethereum', reason: 'no data' },
	]);
	assert.equal(res.items.length, 1);
});

test('buildBriefing：去重——跨领域同 url 只留第一条，不同 #hash 也算同一条', async () => {
	const shared = 'https://example.com/shared';
	const res = await buildBriefing(DATE, {
		world: makeDoc('world', [makeItem({ source_url: `${shared}#a` })]),
		'ai-coding-agents': makeDoc('ai-coding-agents', [
			makeItem({ source_url: `${shared}#b` }),
			makeItem({ source_url: 'https://example.com/unique' }),
		]),
	});
	assert.equal(res.items.length, 2);
	assert.equal(res.items[0].domain, 'world'); // DOMAINS 顺序，world 先出现
	assert.deepEqual(res.dropped, [{ domain: 'ai-coding-agents', index: 0, reason: 'duplicate source_url' }]);
});

test('buildBriefing：general 世界 verified 在前，world reported 不进 general', async () => {
	const worldVerified = makeItem({ confidence: 'verified' });
	const worldReported = makeItem({ confidence: 'reported' });
	const tech = makeItem({ source_url: 'https://example.com/tech' });
	const res = await buildBriefing(DATE, {
		world: makeDoc('world', [worldReported, worldVerified]),
		'ai-coding-agents': makeDoc('ai-coding-agents', [tech]),
	});
	// world verified 排最前；reported 条目仍在 items 里但不在 general
	const idOf = (url) => res.items.find((i) => i.source_url === url).id;
	assert.deepEqual(res.general, [idOf(worldVerified.source_url), idOf(tech.source_url)]);
	assert.ok(res.items.some((i) => i.confidence === 'reported'));
	assert.ok(!res.general.includes(res.items.find((i) => i.confidence === 'reported').id));
});

test('buildBriefing：科技 round-robin 顺序 + verified 优先', async () => {
	const mk = (domain, tag, conf, n) => makeItem({ tags: [tag], confidence: conf, title: `${domain}-${conf}-${n}` });
	const docs = {
		'ai-coding-agents': makeDoc('ai-coding-agents', [mk('ai-coding-agents', 'mcp', 'reported', 1), mk('ai-coding-agents', 'mcp', 'verified', 1)]),
		'local-llm': makeDoc('local-llm', [mk('local-llm', 'mlx', 'verified', 1), mk('local-llm', 'mlx', 'reported', 1)]),
	};
	const res = await buildBriefing(DATE, docs);
	const byTitle = Object.fromEntries(res.items.map((i) => [i.title, i.id]));
	// 每个领域内部 verified 先；round-robin：ai 第1条 → llm 第1条 → ai 第2条 → llm 第2条
	assert.deepEqual(res.general, [
		byTitle['ai-coding-agents-verified-1'],
		byTitle['local-llm-verified-1'],
		byTitle['ai-coding-agents-reported-1'],
		byTitle['local-llm-reported-1'],
	]);
});

test('buildBriefing：世界 general 上限 10 条', async () => {
	const items = Array.from({ length: 15 }, () => makeItem({ confidence: 'verified' }));
	const res = await buildBriefing(DATE, { world: makeDoc('world', items) });
	assert.equal(res.general.length, LIMITS.worldGeneralMax);
	assert.equal(res.items.length, 15);
});

test('buildBriefing：科技 general 上限 10 条（round-robin 均匀摊开）', async () => {
	const docs = {};
	for (const domain of TECH_DOMAINS) {
		const tag = { 'ai-coding-agents': 'mcp', 'local-llm': 'mlx', agent: 'multi-agent', ethereum: 'eip' }[domain];
		docs[domain] = makeDoc(domain, Array.from({ length: 5 }, () => makeItem({ tags: [tag] })));
	}
	const res = await buildBriefing(DATE, docs);
	assert.equal(res.general.length, LIMITS.techGeneralMax);
	// 10 条摊在 4 个领域：前 3 轮每领域各取，第 4 轮取前 2 个领域
	const counts = {};
	for (const id of res.general) {
		const domain = res.items.find((i) => i.id === id).domain;
		counts[domain] = (counts[domain] ?? 0) + 1;
	}
	assert.deepEqual(counts, { 'ai-coding-agents': 3, 'local-llm': 3, agent: 2, ethereum: 2 });
});

test('buildBriefing：general 满载时的字数统计（10 world×30 + 10 科技×50 = 800 ≤ 900 预算）', async () => {
	// 注意：world one_liner 上限 30、科技上限 50，general 上限各 10 条，
	// 所以合法输入的 general 字数和最高 800，永远不会触发 900 预算的裁剪分支——
	// 裁剪逻辑按规格实现（先砍科技末尾、再砍世界末尾），但对合法输入不可达。
	const worldItems = Array.from({ length: 12 }, () => makeItem({ one_liner: '世'.repeat(30), confidence: 'verified' }));
	const techItems = Array.from({ length: 12 }, () => makeItem({ one_liner: '科'.repeat(50) }));
	const res = await buildBriefing(DATE, {
		world: makeDoc('world', worldItems),
		'ai-coding-agents': makeDoc('ai-coding-agents', techItems),
	});
	assert.equal(res.general.length, LIMITS.worldGeneralMax + LIMITS.techGeneralMax);
	assert.equal(res.stats.general_chars, 10 * 30 + 10 * 50);
	assert.ok(res.stats.general_chars <= LIMITS.generalCharBudget);
	// 世界 10 条全部在前，科技 10 条在后
	const worldIds = res.items.filter((i) => i.domain === 'world').map((i) => i.id);
	assert.deepEqual(res.general.slice(0, 10), worldIds.slice(0, 10));
});

test('buildBriefing：输出确定——同样输入两次跑结果完全一致', async () => {
	const docs = {
		world: makeDoc('world', [makeItem({ confidence: 'verified' }), makeItem({ confidence: 'reported' })]),
		agent: makeDoc('agent', [makeItem({ tags: ['agent-memory'] })]),
	};
	const a = await buildBriefing(DATE, docs);
	const b = await buildBriefing(DATE, docs);
	assert.deepEqual(a, b);
	assert.deepEqual(Object.keys(a), ['date', 'window', 'general', 'items', 'missing', 'dropped', 'stats']);
	assert.deepEqual(DOMAINS, ['world', 'ai-coding-agents', 'local-llm', 'agent', 'ethereum']);
	assert.deepEqual(TECH_DOMAINS, ['ai-coding-agents', 'local-llm', 'agent', 'ethereum']);
});

// 审查补充：同一领域内两条 source_url 相同（只差 #hash）时，第二条进 dropped，
// 且 general 里这个 id 只能出现一次。
test('review: 同领域重复 source_url 不会在 general 里出现两次', async () => {
	const mk = (url, n) => ({ title: `t${n}`, one_liner: `一句${n}`, detail: '', source_url: url, published_at: '2026-12-03T21:10:00+08:00', tags: [], confidence: 'verified' });
	const b = await buildBriefing('2026-12-04', {
		world: { date: '2026-12-04', domain: 'world', items: [mk('https://e.com/a', 1), mk('https://e.com/b', 2), mk('https://e.com/a#x', 3)] },
	});
	assert.equal(b.items.length, 2);
	assert.equal(new Set(b.general).size, b.general.length);
	assert.equal(b.general.length, 2);
	assert.ok(b.dropped.some((d) => d.domain === 'world' && d.index === 2 && d.reason === 'duplicate source_url'));
});

test('review: 空白标题被丢；单领域超过 50 条时多出的被丢', async () => {
	const mk = (n, title = `t${n}`) => ({ title, one_liner: `一句${n}`, detail: '', source_url: `https://e.com/${n}`, published_at: '2026-12-03T21:10:00+08:00', tags: [], confidence: 'verified' });
	const items = Array.from({ length: 55 }, (_, i) => mk(i));
	items[0] = mk(0, '   ');
	const r = await validateDomainDoc({ date: '2026-12-04', domain: 'agent', items }, { domain: 'agent', date: '2026-12-04' });
	assert.equal(r.items.length, 49);
	assert.ok(r.dropped.some((d) => d.index === 0 && /title/.test(d.reason)));
	// 超出上限的只记一条汇总
	const over = r.dropped.filter((d) => /too many items/.test(d.reason));
	assert.equal(over.length, 1);
	assert.match(over[0].reason, /5 beyond the first 50/);
});

// ---- Codex review 补充 ----
const okItem = (o = {}) => ({ title: 't', one_liner: '一句', detail: '', source_url: 'https://e.com/x', published_at: '2026-12-03T21:10:00+08:00', tags: [], confidence: 'verified', ...o });
const vdoc = (items, domain = 'agent') => validateDomainDoc({ date: '2026-12-04', domain, items }, { domain, date: '2026-12-04' });

test('codex#4: 畸形 tag / confidence（含 {"toString":1}）不会让校验抛异常', async () => {
	const r = await vdoc([okItem({ tags: [{ toString: 1 }] }), okItem({ tags: [123] }), okItem({ confidence: { toString: 1 } }), okItem({ tags: ['x'.repeat(500)] })]);
	assert.equal(r.items.length, 0);
	assert.equal(r.dropped.length, 4);
	assert.ok(r.dropped.every((d) => d.reason.length < 140), 'reason length bounded');
	const doc = await validateDomainDoc({ date: '2026-12-04', domain: { toString: 1 }, items: [] }, { domain: 'agent', date: '2026-12-04' });
	assert.equal(doc.ok, false);
});

test('codex#2: 上万条目只处理前 50 条，丢弃只记一条汇总', async () => {
	const r = await vdoc(Array.from({ length: 20000 }, (_, i) => okItem({ source_url: `https://e.com/${i}` })));
	assert.equal(r.items.length, 50);
	assert.equal(r.dropped.length, 1);
});

test('codex#8: published_at 拒绝不存在的日历日期和窗口外的时间；窗口左闭右开', async () => {
	const r = await vdoc([
		okItem({ published_at: '2026-02-30T10:00:00Z', source_url: 'https://e.com/1' }),
		okItem({ published_at: '2026-12-04T00:00:00Z', source_url: 'https://e.com/2' }), // = 窗口终点 12-04 08:00+08，开区间排除
		okItem({ published_at: '2026-12-03T07:59:59+08:00', source_url: 'https://e.com/3' }), // 窗口起点前 1 秒
		okItem({ published_at: '2026-12-03T08:00:00+08:00', source_url: 'https://e.com/4' }), // = 起点，包含
		okItem({ published_at: '2026-12-03T25:00:00+08:00', source_url: 'https://e.com/5' }),
	]);
	assert.deepEqual(r.items.map((x) => x.item.source_url), ['https://e.com/4']);
	assert.match(r.dropped[0].reason, /real calendar date/);
	assert.match(r.dropped[1].reason, /outside the briefing window/);
	assert.match(r.dropped[2].reason, /outside the briefing window/);
	assert.match(r.dropped[3].reason, /time of day/);
});

test('isUsableDoc：只认结构完整、领域匹配、日期合法的文档', () => {
	assert.equal(isUsableDoc({ date: '2026-12-04', domain: 'agent', items: [] }, 'agent'), true);
	assert.equal(isUsableDoc({ date: '2026-12-05', domain: 'agent' }, 'agent'), false);
	assert.equal(isUsableDoc({ date: '2026-12-05', domain: 'world', items: [] }, 'agent'), false);
	assert.equal(isUsableDoc({ date: '2026-02-30', domain: 'agent', items: [] }, 'agent'), false);
});

test('codex2#6: 文档自带 error 字段不会被当成取数失败，按文档正常校验', async () => {
	const doc = { ...makeDoc('world', [makeItem({ one_liner: '短句' })]), error: 'upstream says hi' };
	const res = await buildBriefing(DATE, { world: doc });
	assert.equal(res.items.length, 1);
	assert.ok(!res.missing.some((m) => m.domain === 'world'));
	const long = await buildBriefing(DATE, {}, { world: 'x'.repeat(5000) });
	assert.equal(long.missing[0].reason.length, 200);
});

test('codex2#8: 年份限制在 2000–2999', () => {
	assert.equal(isValidDate('0999-12-03'), false);
	assert.equal(isValidDate('1999-12-31'), false);
	assert.equal(isValidDate('2026-12-03'), true);
});
