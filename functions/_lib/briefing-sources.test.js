import assert from 'node:assert/strict';
import { test } from 'node:test';
import { CACHE_TTL, briefingFileUrl, loadBriefing, loadBriefingWithMeta, resolveSources, secondsUntilCutoff, shiftDate, todayInBeijing, windowClosed } from './briefing-sources.js';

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

// 解析不了的值 = 未配置；这两个领域有默认源站（topic-research），测试里显式关掉，只测 world/agent/ethereum
const OFF = { BRIEFING_AI_CODING_AGENTS_URL: 'off', BRIEFING_LOCAL_LLM_URL: 'off' };
const ENV = {
	...OFF,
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
	// world / ai-coding-agents / local-llm 默认读 topic-research 的分领域目录
	const d = resolveSources({});
	assert.equal(d.world, 'https://topic-research.pages.dev/briefing/world');
	assert.equal(d['ai-coding-agents'], 'https://topic-research.pages.dev/briefing/ai-coding-agents');
	assert.equal(d['local-llm'], 'https://topic-research.pages.dev/briefing/local-llm');
});

test('briefingFileUrl：纯 origin 读 /briefing/，带路径的源站把路径当播报目录（尾斜杠无所谓）', () => {
	assert.equal(briefingFileUrl('https://agent.test', 'latest.json'), 'https://agent.test/briefing/latest.json');
	assert.equal(briefingFileUrl('https://t.test/briefing/world', '2026-12-16.json'), 'https://t.test/briefing/world/2026-12-16.json');
	assert.equal(resolveSources({ WORLD_NEWS_BOT_URL: 'https://t.test/briefing/world/' }).world, 'https://t.test/briefing/world');
	assert.equal(resolveSources({ WORLD_NEWS_BOT_URL: 'https://t.test/briefing/world?x=1' }).world, null);
});

test('带路径的源站：latest 和按日期补取都落在它自己的目录下', async () => {
	const env = { ...ENV, WORLD_NEWS_BOT_URL: 'https://t.test/briefing/world' };
	const { impl, calls } = fakeFetch({
		'https://t.test/briefing/world/latest.json': doc('world', '2026-12-03', [item(1)]),
		'https://t.test/briefing/world/2026-12-04.json': doc('world', '2026-12-04', [item(5)]),
		'https://agent.test/briefing/latest.json': doc('agent', '2026-12-04', [item(2)]),
		'https://eth.test/briefing/latest.json': doc('ethereum', '2026-12-04', [item(3)]),
	});
	const b = await loadBriefing(env, undefined, { fetchImpl: impl, now: NOW, cache: null });
	assert.equal(b.date, '2026-12-04');
	assert.ok(calls.some((c) => c.url === 'https://t.test/briefing/world/2026-12-04.json'));
	assert.ok(b.items.some((it) => it.domain === 'world'));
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

test('对外 ttl：过去日期 3600、有 404 的领域或无数据时 60、降级时 60', async () => {
	const ok = (domain, date) => doc(domain, date, [item(domain)]);
	const { impl } = fakeFetch({
		'https://world.test/briefing/2026-12-01.json': ok('world', '2026-12-01'),
		'https://agent.test/briefing/2026-12-01.json': ok('agent', '2026-12-01'),
		'https://eth.test/briefing/2026-12-01.json': ok('ethereum', '2026-12-01'),
	});
	assert.equal((await loadBriefingWithMeta(ENV, '2026-12-01', { fetchImpl: impl, now: NOW, cache: null })).ttl, 3600);
	const { impl: some404 } = fakeFetch({
		'https://world.test/briefing/2026-12-01.json': ok('world', '2026-12-01'),
		'https://agent.test/briefing/2026-12-01.json': 404,
		'https://eth.test/briefing/2026-12-01.json': ok('ethereum', '2026-12-01'),
	});
	assert.equal((await loadBriefingWithMeta(ENV, '2026-12-01', { fetchImpl: some404, now: NOW, cache: null })).ttl, 60);
	const { impl: all404 } = fakeFetch({
		'https://world.test/briefing/2026-12-01.json': 404,
		'https://agent.test/briefing/2026-12-01.json': 404,
		'https://eth.test/briefing/2026-12-01.json': 404,
	});
	const none = await loadBriefingWithMeta(ENV, '2026-12-01', { fetchImpl: all404, now: NOW, cache: null });
	assert.equal(none.ttl, 60);
	assert.equal(none.briefing.date, null, '没有任何可用文档时 date 为 null（codex2#5）');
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

// ---- Codex review 第二轮 ----
// 模拟 Cache API：和真实实现一样，每次 match 返回全新的 Response（不用 clone，clone 会 tee 数据流）
function memCache() {
	const raw = new Map();
	const store = {
		has: (k) => raw.has(k),
		set: async (k, res) => raw.set(k, { status: res.status, headers: [...res.headers], body: await res.text() }),
	};
	return {
		store,
		match: async (req) => {
			const e = raw.get(req.url);
			return e && new Response(e.status === 404 ? null : e.body, { status: e.status, headers: e.headers });
		},
		put: async (req, res) => void (await store.set(req.url, res)),
	};
}

test('codex2#1: 只缓存日期与请求一致、结构合格的文档；错期内容不缓存，源站修正后立即可见', async () => {
	const cache = memCache();
	let served = doc('world', '2026-12-02', [item(1)]); // 请求 12-01 却返回 12-02 的内容
	const impl = async (url) =>
		url === 'https://world.test/briefing/2026-12-01.json' ? new Response(JSON.stringify(served)) : new Response('x', { status: 404 });
	const b1 = await loadBriefing(ENV, '2026-12-01', { fetchImpl: impl, now: NOW, cache });
	assert.match(b1.missing.find((m) => m.domain === 'world').reason, /date mismatch/);
	assert.equal(cache.store.has('https://world.test/briefing/2026-12-01.json'), false);
	served = doc('world', '2026-12-01', [item(1)]);
	const b2 = await loadBriefing(ENV, '2026-12-01', { fetchImpl: impl, now: NOW, cache });
	assert.equal(b2.items.length, 1);
});

test('codex2#2: 缓存命中也检查状态、字节上限和结构；不合格的命中当作未命中', async () => {
	const cache = memCache();
	const url = 'https://world.test/briefing/2026-12-01.json';
	await cache.store.set(url, new Response('中'.repeat(300000), { status: 200 })); // 超大
	const calls = [];
	const impl = async (u) => (calls.push(u), u === url ? new Response(JSON.stringify(doc('world', '2026-12-01', [item(1)]))) : new Response('x', { status: 404 }));
	const b = await loadBriefing(ENV, '2026-12-01', { fetchImpl: impl, now: NOW, cache });
	assert.ok(calls.includes(url), '超大的缓存条目不被采用，回源重取');
	assert.equal(b.items.length, 1);
	await cache.store.set(url, new Response(JSON.stringify({ error: 'x' }), { status: 500 }));
	const b2 = await loadBriefing(ENV, '2026-12-01', { fetchImpl: impl, now: NOW, cache });
	assert.equal(b2.items.length, 1);
});

test('codex2#3: 畸形源站配置只让该领域缺席，不抛异常', async () => {
	const env = { ...ENV, WORLD_NEWS_BOT_URL: 'https://bad.test:99999', ETHEREUM_RESEARCH_BOT_URL: 'https://eth.test/some/path?x=1' };
	const s = resolveSources(env);
	assert.equal(s.world, null);
	assert.equal(s.ethereum, null);
	assert.equal(resolveSources({ AGENT_RESEARCH_BOT_URL: 'https://user:pw@agent.test' }).agent, null);
	const { impl } = fakeFetch({ 'https://agent.test/briefing/2026-12-01.json': doc('agent', '2026-12-01', [item(1)]) });
	const b = await loadBriefing(env, '2026-12-01', { fetchImpl: impl, now: NOW, cache: null });
	assert.equal(b.items.length, 1);
	assert.equal(b.missing.find((m) => m.domain === 'world').reason, 'no source configured');
});

test('codex2#4: 408 算临时故障；发现阶段临时故障即使补取 404 也保持降级', async () => {
	const { impl } = fakeFetch({
		'https://world.test/briefing/2026-12-01.json': 408,
		'https://agent.test/briefing/2026-12-01.json': doc('agent', '2026-12-01', [item(1)]),
		'https://eth.test/briefing/2026-12-01.json': doc('ethereum', '2026-12-01', [item(2)]),
	});
	const r = await loadBriefingWithMeta(ENV, '2026-12-01', { fetchImpl: impl, now: NOW, cache: null });
	assert.equal(r.briefing.degraded, true);
	assert.equal(r.ttl, 60);
	const { impl: impl2 } = fakeFetch({
		'https://world.test/briefing/latest.json': 503,
		'https://world.test/briefing/2026-12-04.json': 404,
		'https://agent.test/briefing/latest.json': doc('agent', '2026-12-04', [item(1)]),
		'https://eth.test/briefing/latest.json': doc('ethereum', '2026-12-04', [item(2)]),
	});
	const r2 = await loadBriefingWithMeta(ENV, undefined, { fetchImpl: impl2, now: NOW, cache: null });
	assert.equal(r2.briefing.degraded, true);
});

test('codex2#7: 指定日期但窗口未结束 → RangeError；windowClosed 以北京时间 08:00 为界', async () => {
	await assert.rejects(loadBriefing(ENV, '2026-12-05', { fetchImpl: async () => new Response('x'), now: NOW, cache: null }), /not closed/);
	assert.equal(windowClosed('2026-12-04', Date.parse('2026-12-03T23:59:59Z')), false);
	assert.equal(windowClosed('2026-12-04', Date.parse('2026-12-04T00:00:00Z')), true);
});

// ---- Codex review 第三轮 ----
test('codex3: 发现阶段 404、补取成功 → 仍短缓存', async () => {
	const { impl } = fakeFetch({
		'https://world.test/briefing/latest.json': 404,
		'https://world.test/briefing/2026-12-04.json': doc('world', '2026-12-04', [item(1)]),
		'https://agent.test/briefing/latest.json': doc('agent', '2026-12-04', [item(2)]),
		'https://eth.test/briefing/latest.json': doc('ethereum', '2026-12-04', [item(3)]),
	});
	const r = await loadBriefingWithMeta(ENV, undefined, { fetchImpl: impl, now: NOW, cache: null });
	assert.equal(r.briefing.items.length, 3);
	assert.equal(r.ttl, 60);
});

test('codex3: 已配置源站返回 HTML 回退页 → 过去日期也只短缓存；未配置的领域不影响', async () => {
	const { impl } = fakeFetch({
		'https://world.test/briefing/2026-12-01.json': doc('world', '2026-12-01', [item(1)]),
		'https://agent.test/briefing/2026-12-01.json': doc('agent', '2026-12-01', [item(2)]),
		// eth 未登记 → 200 + HTML
	});
	assert.equal((await loadBriefingWithMeta(ENV, '2026-12-01', { fetchImpl: impl, now: NOW, cache: null })).ttl, 60);
	const onlyTwo = { ...OFF, WORLD_NEWS_BOT_URL: ENV.WORLD_NEWS_BOT_URL, AGENT_RESEARCH_BOT_URL: ENV.AGENT_RESEARCH_BOT_URL, ETHEREUM_RESEARCH_BOT_URL: 'off' };
	assert.equal((await loadBriefingWithMeta(onlyTwo, '2026-12-01', { fetchImpl: impl, now: NOW, cache: null })).ttl, 3600);
});

test('codex3: 缓存不跨过北京时间 08:00 切日', async () => {
	const justBefore = Date.parse('2026-12-04T23:59:30Z'); // 北京时间 12-05 07:59:30
	assert.equal(secondsUntilCutoff(justBefore), 30);
	assert.equal(secondsUntilCutoff(Date.parse('2026-12-04T00:00:00Z')), 86400);
	const { impl } = fakeFetch({
		'https://world.test/briefing/2026-12-03.json': doc('world', '2026-12-03', [item(1)]),
		'https://agent.test/briefing/2026-12-03.json': doc('agent', '2026-12-03', [item(2)]),
		'https://eth.test/briefing/2026-12-03.json': doc('ethereum', '2026-12-03', [item(3)]),
	});
	assert.equal((await loadBriefingWithMeta(ENV, '2026-12-03', { fetchImpl: impl, now: justBefore, cache: null })).ttl, 30);
});
