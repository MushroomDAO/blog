import assert from 'node:assert/strict';
import { test } from 'node:test';
import { CACHE_TTL, loadBriefing, resolveSources, shiftDate, todayInBeijing } from './briefing-sources.js';

// 2026-12-04 10:00 北京时间
const NOW = Date.parse('2026-12-04T02:00:00Z');

const item = (n, extra = {}) => ({
	title: `标题${n}`,
	one_liner: `一句话${n}`,
	detail: '',
	source_url: `https://example.com/${n}`,
	published_at: '2026-12-03T21:10:00+08:00',
	tags: [],
	confidence: 'verified',
	...extra,
});
const inWindow = (date) => `${shiftDate(date, -1)}T21:10:00+08:00`;
const doc = (domain, date, items) => ({ date, domain, items: items.map((it) => ({ ...it, published_at: inWindow(date) })) });

/** 假 fetch：routes 是 url → Response | Error，记录每次调用的 url 和 cf 选项 */
function fakeFetch(routes) {
	const calls = [];
	const impl = async (url, init) => {
		calls.push({ url, cf: init?.cf });
		const r = routes[url];
		if (r instanceof Error) throw r;
		if (r === undefined) return new Response('<!doctype html><title>SPA</title>', { status: 200, headers: { 'Content-Type': 'text/html' } });
		if (typeof r === 'number') return new Response('nope', { status: r });
		return new Response(JSON.stringify(r), { status: 200, headers: { 'Content-Type': 'application/json' } });
	};
	return { impl, calls };
}

const ENV = {
	WORLD_NEWS_BOT_URL: 'https://world.test',
	AGENT_RESEARCH_BOT_URL: 'https://agent.test/',
	ETHEREUM_RESEARCH_BOT_URL: 'https://eth.test',
};

test('resolveSources：环境变量覆盖默认、去尾斜杠、非 https 视为未配置、无 bot 的领域为 null', () => {
	const s = resolveSources({ ...ENV, ETHEREUM_RESEARCH_BOT_URL: 'http://insecure.test' });
	assert.equal(s.world, 'https://world.test');
	assert.equal(s.agent, 'https://agent.test');
	assert.equal(s.ethereum, null);
	assert.equal(s['ai-coding-agents'], null);
	assert.equal(resolveSources({}).agent, 'https://agent-research-bot.pages.dev');
	// world 默认不配置（子域名还没人注册，防抢注投毒）
	assert.equal(resolveSources({}).world, null);
});

test('todayInBeijing / shiftDate', () => {
	assert.equal(todayInBeijing(Date.parse('2026-12-03T16:30:00Z')), '2026-12-04');
	assert.equal(shiftDate('2026-12-01', -1), '2026-11-30');
	assert.equal(shiftDate('2026-12-31', 1), '2027-01-01');
});

test('最新一期：取各源站 latest 里最新的日期；落后的源站按该日期补取', async () => {
	const { impl, calls } = fakeFetch({
		'https://world.test/briefing/latest.json': doc('world', '2026-12-04', [item(1)]),
		'https://agent.test/briefing/latest.json': doc('agent', '2026-12-03', [item(2)]),
		'https://agent.test/briefing/2026-12-04.json': doc('agent', '2026-12-04', [item(3)]),
		'https://eth.test/briefing/latest.json': doc('ethereum', '2026-12-04', [item(4)]),
	});
	const b = await loadBriefing(ENV, undefined, { fetchImpl: impl, now: NOW });
	assert.equal(b.date, '2026-12-04');
	assert.deepEqual(
		b.items.map((i) => i.source_url),
		['https://example.com/1', 'https://example.com/3', 'https://example.com/4'],
	);
	assert.ok(calls.some((c) => c.url === 'https://agent.test/briefing/2026-12-04.json'));
	const missing = Object.fromEntries(b.missing.map((m) => [m.domain, m.reason]));
	assert.equal(missing['ai-coding-agents'], 'no source configured');
	assert.equal(missing['local-llm'], 'no source configured');
	assert.equal(missing.world, undefined);
});

test('单个源站 404 / 返回 HTML / 超时 / 领域不符：只让该领域缺席，其他照常', async () => {
	const timeout = Object.assign(new Error('timed out'), { name: 'TimeoutError' });
	const { impl } = fakeFetch({
		'https://world.test/briefing/2026-12-03.json': doc('world', '2026-12-03', [item(1)]),
		'https://agent.test/briefing/2026-12-03.json': 404,
		// eth 未登记路由 → 200 + HTML（模拟 Pages 的 SPA 回退）
	});
	const b = await loadBriefing(ENV, '2026-12-03', { fetchImpl: impl, now: NOW });
	assert.equal(b.date, '2026-12-03');
	assert.equal(b.items.length, 1);
	const missing = Object.fromEntries(b.missing.map((m) => [m.domain, m.reason]));
	assert.match(missing.agent, /HTTP 404/);
	assert.match(missing.ethereum, /not JSON/);

	const { impl: impl2 } = fakeFetch({
		'https://world.test/briefing/2026-12-03.json': timeout,
		'https://agent.test/briefing/2026-12-03.json': doc('ethereum', '2026-12-03', [item(2)]),
		'https://eth.test/briefing/2026-12-03.json': doc('ethereum', '2026-12-03', [item(3)]),
	});
	const b2 = await loadBriefing(ENV, '2026-12-03', { fetchImpl: impl2, now: NOW });
	const m2 = Object.fromEntries(b2.missing.map((m) => [m.domain, m.reason]));
	assert.equal(m2.world, 'fetch timeout');
	assert.match(m2.agent, /domain/);
	assert.equal(b2.items.length, 1);
});

test('所有源站都没有数据：date 为 null，不抛错', async () => {
	const { impl } = fakeFetch({});
	const b = await loadBriefing(ENV, undefined, { fetchImpl: impl, now: NOW });
	assert.equal(b.date, null);
	assert.deepEqual(b.general, []);
	assert.equal(b.missing.length, 5);
});

test('缓存：过去日期长缓存，今天和 latest 短缓存，404 只缓存 60s，5xx 不缓存', async () => {
	const { impl, calls } = fakeFetch({});
	await loadBriefing(ENV, '2026-12-01', { fetchImpl: impl, now: NOW });
	assert.equal(calls[0].cf.cacheTtlByStatus['200-299'], CACHE_TTL.dated);
	assert.equal(calls[0].cf.cacheTtlByStatus['404'], 60);
	assert.equal(calls[0].cf.cacheTtlByStatus['500-599'], 0);
	calls.length = 0;
	await loadBriefing(ENV, '2026-12-04', { fetchImpl: impl, now: NOW });
	assert.equal(calls[0].cf.cacheTtlByStatus['200-299'], CACHE_TTL.recent);
	calls.length = 0;
	await loadBriefing(ENV, undefined, { fetchImpl: impl, now: NOW });
	assert.ok(calls.every((c) => c.url.endsWith('/latest.json')));
	assert.equal(calls[0].cf.cacheTtlByStatus['200-299'], CACHE_TTL.recent);
});

test('非法日期抛 RangeError（不发请求）', async () => {
	const { impl, calls } = fakeFetch({});
	for (const bad of ['2026-02-30', '2026/12/03', 'latest']) {
		await assert.rejects(loadBriefing(ENV, bad, { fetchImpl: impl, now: NOW }), RangeError);
	}
	assert.equal(calls.length, 0);
});

test('resolveSources：本地 http 只在 BRIEFING_DEV_ALLOW_HTTP=1 时允许，且只限 localhost', () => {
	assert.equal(resolveSources({ WORLD_NEWS_BOT_URL: 'http://localhost:8788' }).world, null);
	const dev = { BRIEFING_DEV_ALLOW_HTTP: '1' };
	assert.equal(resolveSources({ ...dev, WORLD_NEWS_BOT_URL: 'http://localhost:8788' }).world, 'http://localhost:8788');
	assert.equal(resolveSources({ ...dev, WORLD_NEWS_BOT_URL: 'http://evil.test' }).world, null);
});

// ---- Codex review 补充 ----
function bodyThatFails() {
	return new ReadableStream({ start(c) { c.enqueue(new TextEncoder().encode('{"date":')); c.error(new Error('connection reset')); } });
}

test('codex#1: 读 body 时连接中断只让该领域缺席，标记 degraded，不抛错', async () => {
	const impl = async (url) => {
		if (url.startsWith('https://world.test')) return new Response(bodyThatFails(), { status: 200 });
		if (url.startsWith('https://agent.test')) return new Response(JSON.stringify(doc('agent', '2026-12-03', [item(1)])), { status: 200 });
		return new Response('nope', { status: 404 });
	};
	const b = await loadBriefing(ENV, '2026-12-03', { fetchImpl: impl, now: NOW, cache: null });
	assert.equal(b.items.length, 1);
	assert.equal(b.degraded, true);
	assert.match(b.missing.find((m) => m.domain === 'world').reason, /read failed/);
});

test('codex#2: 超过 512KiB 的响应按字节截断拒收', async () => {
	const big = JSON.stringify({ date: '2026-12-03', domain: 'world', items: [], pad: '中'.repeat(200000) }); // ~600KB UTF-8
	const impl = async (url) => (url.startsWith('https://world.test') ? new Response(big) : new Response('x', { status: 404 }));
	const b = await loadBriefing(ENV, '2026-12-03', { fetchImpl: impl, now: NOW, cache: null });
	assert.equal(b.missing.find((m) => m.domain === 'world').reason, 'response too large');
});

test('codex#3: 最新一期只从结构合格、窗口已结束的文档里选日期', async () => {
	const { impl } = fakeFetch({
		'https://world.test/briefing/latest.json': doc('world', '2026-12-04', [item(1)]),
		'https://agent.test/briefing/latest.json': { date: '2026-12-09', domain: 'agent' }, // 畸形 + 未来
		'https://agent.test/briefing/2026-12-04.json': doc('agent', '2026-12-04', [item(2)]),
		'https://eth.test/briefing/latest.json': doc('ethereum', '2026-12-05', [item(3)]), // 窗口还没结束（12-05 08:00 才结束）
		'https://eth.test/briefing/2026-12-04.json': doc('ethereum', '2026-12-04', [item(4)]),
	});
	const b = await loadBriefing(ENV, undefined, { fetchImpl: impl, now: NOW, cache: null });
	assert.equal(b.date, '2026-12-04');
	assert.equal(b.items.length, 3);
});

test('codex#6: 临时故障标记 degraded；404 不算临时故障', async () => {
	const { impl } = fakeFetch({
		'https://world.test/briefing/2026-12-03.json': 503,
		'https://agent.test/briefing/2026-12-03.json': 404,
		'https://eth.test/briefing/2026-12-03.json': 404,
	});
	const b = await loadBriefing(ENV, '2026-12-03', { fetchImpl: impl, now: NOW, cache: null });
	assert.equal(b.degraded, true);
	const { impl: impl2 } = fakeFetch({
		'https://world.test/briefing/2026-12-03.json': 404,
		'https://agent.test/briefing/2026-12-03.json': 404,
		'https://eth.test/briefing/2026-12-03.json': 404,
	});
	const b2 = await loadBriefing(ENV, '2026-12-03', { fetchImpl: impl2, now: NOW, cache: null });
	assert.equal(b2.degraded, false);
});

test('codex#7: 用 Cache API 缓存成功响应和 404，命中时不再请求源站；临时故障不缓存', async () => {
	const store = new Map();
	const cache = {
		match: async (req) => store.get(req.url)?.clone(),
		put: async (req, res) => void store.set(req.url, res),
	};
	const { impl, calls } = fakeFetch({
		'https://world.test/briefing/2026-12-01.json': doc('world', '2026-12-01', [item(1)]),
		'https://agent.test/briefing/2026-12-01.json': 404,
		'https://eth.test/briefing/2026-12-01.json': 503,
	});
	await loadBriefing(ENV, '2026-12-01', { fetchImpl: impl, now: NOW, cache });
	assert.equal(calls.length, 3);
	assert.equal(store.get('https://world.test/briefing/2026-12-01.json').headers.get('Cache-Control'), `max-age=${CACHE_TTL.dated}`);
	assert.equal(store.get('https://agent.test/briefing/2026-12-01.json').headers.get('Cache-Control'), `max-age=${CACHE_TTL.notFound}`);
	assert.equal(store.has('https://eth.test/briefing/2026-12-01.json'), false);
	calls.length = 0;
	const b = await loadBriefing(ENV, '2026-12-01', { fetchImpl: impl, now: NOW, cache });
	assert.deepEqual(calls.map((c) => c.url), ['https://eth.test/briefing/2026-12-01.json']);
	assert.equal(b.items.length, 1);
});
