import assert from 'node:assert/strict';
import { test } from 'node:test';
import { buildResourceUpdatedNotification, handleJsonRpc, PROTOCOL_VERSION, RESOURCE_URI } from './mcp.js';

// round 1 review Low #9：这个 fixture 顺序刻意不按发布时间排（post-a 更早却排
// 第一），用来验证 listRecent/searchPosts 自己会排序，而不是依赖调用方传入的
// 数组恰好已经排好——之前的 fixture 顺序凑巧看起来对，掩盖了 listRecent 本身
// 不排序这件事。
const FIXTURE_POSTS = [
	{
		id: 'post-a',
		title: 'A 篇',
		description: '关于 mycelium 的文章',
		pubDate: '2026-08-20T00:00:00.000Z',
		tags: ['mycelium', 'agent'],
		category: 'Research',
		url: '/blog/post-a/',
		bodyMarkdown: '正文提到 MCP 协议',
	},
	{
		id: 'post-b',
		title: 'B 篇',
		description: '跟 agent 无关的文章',
		pubDate: '2026-08-25T00:00:00.000Z',
		tags: ['other'],
		category: 'Tech-News',
		url: '/blog/post-b/',
		bodyMarkdown: '正文什么都没提',
	},
];

const loadFixturePosts = async () => FIXTURE_POSTS;

function callsLoadPosts(recorder) {
	return async () => {
		recorder.called = true;
		return FIXTURE_POSTS;
	};
}

test('initialize 返回声明的协议版本和 capabilities，不需要加载文章', async () => {
	const recorder = { called: false };
	const res = await handleJsonRpc({ jsonrpc: '2.0', id: 1, method: 'initialize' }, callsLoadPosts(recorder));
	assert.equal(res.id, 1);
	assert.equal(res.result.protocolVersion, PROTOCOL_VERSION);
	assert.ok(res.result.capabilities.resources.subscribe);
	assert.equal(recorder.called, false);
});

test('tools/list 包含三个工具，不需要加载文章', async () => {
	const recorder = { called: false };
	const res = await handleJsonRpc({ jsonrpc: '2.0', id: 3, method: 'tools/list' }, callsLoadPosts(recorder));
	const names = res.result.tools.map((t) => t.name);
	assert.deepEqual(names, ['search_posts', 'get_post', 'list_recent', 'get_daily_briefing']);
	assert.equal(recorder.called, false);
});

test('resources/list 不需要加载文章', async () => {
	const recorder = { called: false };
	await handleJsonRpc({ jsonrpc: '2.0', id: 4, method: 'resources/list' }, callsLoadPosts(recorder));
	assert.equal(recorder.called, false);
});

test('resources/subscribe 确认已知 uri，不需要加载文章', async () => {
	const recorder = { called: false };
	const res = await handleJsonRpc(
		{ jsonrpc: '2.0', id: 5, method: 'resources/subscribe', params: { uri: RESOURCE_URI } },
		callsLoadPosts(recorder),
	);
	assert.deepEqual(res.result, {});
	assert.equal(recorder.called, false);
});

test('tools/call search_posts 按关键词匹配正文，且不泄露 bodyMarkdown', async () => {
	const res = await handleJsonRpc(
		{ jsonrpc: '2.0', id: 6, method: 'tools/call', params: { name: 'search_posts', arguments: { query: 'MCP 协议' } } },
		loadFixturePosts,
	);
	const payload = JSON.parse(res.result.content[0].text);
	assert.equal(payload.results.length, 1);
	assert.equal(payload.results[0].id, 'post-a');
	assert.equal(payload.results[0].bodyMarkdown, undefined);
});

test('tools/call search_posts 多词查询按 AND 匹配，不要求连续出现', async () => {
	// 回归测试：以前是整串 haystack.includes(query)，「长任务 Agent 状态内核」
	// 这种自然查询必然 0 条（正文里没有这个连续子串），调用方会误判成索引缺失。
	// 现在切词后每个词都要出现即可，顺序和相邻性都不要求。
	const res = await handleJsonRpc(
		{ jsonrpc: '2.0', id: 62, method: 'tools/call', params: { name: 'search_posts', arguments: { query: '协议 MCP' } } },
		loadFixturePosts,
	);
	const payload = JSON.parse(res.result.content[0].text);
	assert.equal(payload.results.length, 1);
	assert.equal(payload.results[0].id, 'post-a');
});

test('tools/call search_posts 参数名写错时报错，不能静默返回全部文章', async () => {
	// 回归测试：以前传 q 而不是 query，query 会是 undefined，searchPosts 放行
	// 全部文章并返回最近 20 篇。调用方看到「有结果但没有我要的那篇」，会误判
	// 成索引没覆盖那篇文章。必须明确报错。
	const res = await handleJsonRpc(
		{ jsonrpc: '2.0', id: 60, method: 'tools/call', params: { name: 'search_posts', arguments: { q: 'MCP 协议' } } },
		loadFixturePosts,
	);
	assert.equal(res.result.isError, true);
	const payload = JSON.parse(res.result.content[0].text);
	assert.match(payload.error, /unknown argument/);
	// 错误信息要直接给出正确的参数名，别让调用方自己猜
	assert.match(payload.error, /did you mean "query"/);
	assert.equal(payload.results, undefined);
});

test('tools/call search_posts 无参数仍是合法调用（列出最近的）', async () => {
	const res = await handleJsonRpc(
		{ jsonrpc: '2.0', id: 61, method: 'tools/call', params: { name: 'search_posts', arguments: {} } },
		loadFixturePosts,
	);
	assert.equal(res.result.isError, undefined);
	const payload = JSON.parse(res.result.content[0].text);
	assert.ok(payload.results.length > 0);
});

test('tools/call search_posts 按 tag 过滤', async () => {
	const res = await handleJsonRpc(
		{ jsonrpc: '2.0', id: 7, method: 'tools/call', params: { name: 'search_posts', arguments: { tag: 'other' } } },
		loadFixturePosts,
	);
	const payload = JSON.parse(res.result.content[0].text);
	assert.deepEqual(
		payload.results.map((p) => p.id),
		['post-b'],
	);
});

test('tools/call search_posts 结果按发布时间倒序，不依赖输入顺序', async () => {
	const res = await handleJsonRpc(
		{ jsonrpc: '2.0', id: 8, method: 'tools/call', params: { name: 'search_posts', arguments: {} } },
		loadFixturePosts,
	);
	const payload = JSON.parse(res.result.content[0].text);
	assert.deepEqual(
		payload.results.map((p) => p.id),
		['post-b', 'post-a'],
	);
});

test('tools/call get_post 找不到时返回 isError', async () => {
	const res = await handleJsonRpc(
		{ jsonrpc: '2.0', id: 9, method: 'tools/call', params: { name: 'get_post', arguments: { id: 'nope' } } },
		loadFixturePosts,
	);
	assert.equal(res.result.isError, true);
});

test('tools/call get_post 命中时返回完整正文', async () => {
	const res = await handleJsonRpc(
		{ jsonrpc: '2.0', id: 10, method: 'tools/call', params: { name: 'get_post', arguments: { id: 'post-a' } } },
		loadFixturePosts,
	);
	const payload = JSON.parse(res.result.content[0].text);
	assert.equal(payload.bodyMarkdown, '正文提到 MCP 协议');
});

test('tools/call list_recent 按发布时间倒序，不依赖输入顺序', async () => {
	const res = await handleJsonRpc(
		{ jsonrpc: '2.0', id: 11, method: 'tools/call', params: { name: 'list_recent', arguments: {} } },
		loadFixturePosts,
	);
	const payload = JSON.parse(res.result.content[0].text);
	assert.deepEqual(
		payload.results.map((p) => p.id),
		['post-b', 'post-a'],
	);
});

test('tools/call 未知工具返回 JSON-RPC -32602，不加载文章（round 2 review Medium）', async () => {
	const recorder = { called: false };
	const res = await handleJsonRpc(
		{ jsonrpc: '2.0', id: 12, method: 'tools/call', params: { name: 'delete_everything', arguments: {} } },
		callsLoadPosts(recorder),
	);
	assert.equal(res.error.code, -32602);
	assert.equal(recorder.called, false);
});

test('tools/call get_post 缺少 id 时不加载文章就直接返回 isError（round 2 review Medium）', async () => {
	const recorder = { called: false };
	const res = await handleJsonRpc(
		{ jsonrpc: '2.0', id: 121, method: 'tools/call', params: { name: 'get_post', arguments: {} } },
		callsLoadPosts(recorder),
	);
	assert.equal(res.result.isError, true);
	assert.equal(recorder.called, false);
});

test('tools/call 缺少 name 返回 -32602，不炸异常', async () => {
	const res = await handleJsonRpc({ jsonrpc: '2.0', id: 13, method: 'tools/call', params: {} }, loadFixturePosts);
	assert.equal(res.error.code, -32602);
});

test('tools/call params 是 null 时不炸异常（round 1 review Medium #8）', async () => {
	const res = await handleJsonRpc({ jsonrpc: '2.0', id: 14, method: 'tools/call', params: null }, loadFixturePosts);
	assert.equal(res.error.code, -32602);
});

test('tools/call arguments 是非对象值时不炸异常，当作空参数处理', async () => {
	const res = await handleJsonRpc(
		{ jsonrpc: '2.0', id: 15, method: 'tools/call', params: { name: 'list_recent', arguments: 'not an object' } },
		loadFixturePosts,
	);
	assert.equal(res.result.content[0].type, 'text');
});

test('resources/read 返回 posts://latest 的 JSON contents', async () => {
	const res = await handleJsonRpc({ jsonrpc: '2.0', id: 16, method: 'resources/read', params: { uri: RESOURCE_URI } }, loadFixturePosts);
	const parsed = JSON.parse(res.result.contents[0].text);
	assert.equal(parsed.results.length, 2);
});

test('resources/read 未知 uri 报错，不加载文章', async () => {
	const recorder = { called: false };
	const res = await handleJsonRpc(
		{ jsonrpc: '2.0', id: 17, method: 'resources/read', params: { uri: 'posts://nope' } },
		callsLoadPosts(recorder),
	);
	assert.equal(res.error.code, -32602);
	assert.equal(recorder.called, false);
});

test('resources/subscribe 未知 uri 报错', async () => {
	const res = await handleJsonRpc({ jsonrpc: '2.0', id: 18, method: 'resources/subscribe', params: { uri: 'posts://nope' } }, loadFixturePosts);
	assert.equal(res.error.code, -32602);
});

test('未知 method 返回 -32601', async () => {
	const res = await handleJsonRpc({ jsonrpc: '2.0', id: 19, method: 'nope/nope' }, loadFixturePosts);
	assert.equal(res.error.code, -32601);
});

test('loadPosts 抛异常时返回 -32603，不让请求裸炸', async () => {
	const throwingLoader = async () => {
		throw new Error('index fetch failed');
	};
	const res = await handleJsonRpc(
		{ jsonrpc: '2.0', id: 20, method: 'tools/call', params: { name: 'list_recent', arguments: {} } },
		throwingLoader,
	);
	assert.equal(res.error.code, -32603);
});

test('buildResourceUpdatedNotification 是没有 id 的 JSON-RPC 通知', () => {
	const notification = buildResourceUpdatedNotification();
	assert.equal(notification.method, 'notifications/resources/updated');
	assert.equal(notification.params.uri, RESOURCE_URI);
	assert.equal('id' in notification, false);
});

// #318：list_recent 的 since 参数。publishedAt 是真实上线时间（lastPublishedAt），
// 同一天的两篇文章 pubDate 相同，只能靠 publishedAt 区分。
const SINCE_POSTS = [
	{ id: 'old', title: '旧', description: '', pubDate: '2026-12-02T00:00:00.000Z', publishedAt: '2026-12-02T03:00:00.000Z', tags: [], category: 'Tech-News', url: '/blog/old/', bodyMarkdown: '' },
	{ id: 'morning', title: '早', description: '', pubDate: '2026-12-04T00:00:00.000Z', publishedAt: '2026-12-04T01:30:00.000Z', tags: [], category: 'Tech-News', url: '/blog/morning/', bodyMarkdown: '' },
	{ id: 'evening', title: '晚', description: '', pubDate: '2026-12-04T00:00:00.000Z', publishedAt: '2026-12-04T13:00:00.000Z', tags: [], category: 'Tech-News', url: '/blog/evening/', bodyMarkdown: '' },
	// 没有 publishedAt 的老索引条目：退回 pubDate
	{ id: 'legacy', title: '老', description: '', pubDate: '2026-12-03T00:00:00.000Z', tags: [], category: 'Tech-News', url: '/blog/legacy/', bodyMarkdown: '' },
];
const callList = async (args) => {
	const res = await handleJsonRpc(
		{ jsonrpc: '2.0', id: 30, method: 'tools/call', params: { name: 'list_recent', arguments: args } },
		async () => SINCE_POSTS,
	);
	return { res, payload: JSON.parse(res.result.content[0].text) };
};

test('list_recent since：按 publishedAt 过滤并倒序，同一天按真实时间区分', async () => {
	const { payload } = await callList({ since: '2026-12-04T08:00:00+08:00' }); // = 2026-12-04T00:00Z
	assert.deepEqual(payload.results.map((p) => p.id), ['evening', 'morning']);
	const { payload: p2 } = await callList({ since: '2026-12-04T10:00:00Z' });
	assert.deepEqual(p2.results.map((p) => p.id), ['evening']);
});

test('list_recent since：边界相等时包含；无 publishedAt 退回 pubDate', async () => {
	const { payload } = await callList({ since: '2026-12-04T13:00:00Z' });
	assert.deepEqual(payload.results.map((p) => p.id), ['evening']);
	const { payload: p2 } = await callList({ since: '2026-12-03T00:00:00Z' });
	assert.deepEqual(p2.results.map((p) => p.id), ['evening', 'morning', 'legacy']);
});

test('list_recent since 与 limit 组合：先过滤再截断', async () => {
	const { payload } = await callList({ since: '2026-12-01T00:00:00Z', limit: 2 });
	assert.deepEqual(payload.results.map((p) => p.id), ['evening', 'morning']);
});

test('list_recent since 非法时报错，不静默返回全部', async () => {
	for (const bad of ['yesterday', '', 12345, null]) {
		const { res, payload } = await callList({ since: bad });
		assert.equal(res.result.isError, true, String(bad));
		assert.match(payload.error, /invalid since/);
	}
});

test('list_recent 不传 since：行为不变（按 pubDate 倒序，不看 publishedAt）', async () => {
	const { payload } = await callList({});
	const dates = payload.results.map((p) => p.pubDate);
	assert.equal(dates.length, 4);
	assert.deepEqual(dates, [...dates].sort().reverse());
	assert.equal(payload.results.at(-1).id, 'old');
});

test('list_recent since 必须带时区：Date.parse 能吃但不合规的写法一律报错', async () => {
	// 这三种 Date.parse 都能解析，但分别是非 ISO、无时间（按 UTC）、无时区（按运行环境本地时间）
	for (const bad of ['Thu Dec 04 2026', '2026-12-04', '2026-12-04T08:00', '2026-12-04T08:00:00']) {
		const { res, payload } = await callList({ since: bad });
		assert.equal(res.result.isError, true, bad);
		assert.match(payload.error, /with timezone/);
	}
	// 格式对但日期不存在
	const { res } = await callList({ since: '2026-13-40T00:00:00Z' });
	assert.equal(res.result.isError, true);
	// 合规写法：Z、±HH:MM、带毫秒、不带秒
	for (const good of ['2026-12-04T00:00:00Z', '2026-12-04T08:00:00+08:00', '2026-12-04T00:00:00.000Z', '2026-12-04T08:00+08:00', '2026-12-03T19:00:00-05:00']) {
		const { res: r } = await callList({ since: good });
		assert.notEqual(r.result.isError, true, good);
	}
});

// #320：get_daily_briefing。取数和组装由 briefing-sources.js / briefing.js 负责，这里只测分发。
const callBriefing = async (args, loadBriefing, loadPosts = async () => { throw new Error('should not load posts'); }) =>
	handleJsonRpc({ jsonrpc: '2.0', id: 40, method: 'tools/call', params: { name: 'get_daily_briefing', arguments: args } }, loadPosts, loadBriefing);

test('get_daily_briefing：缺省 date 取最新一期，不读文章索引', async () => {
	const seen = [];
	const res = await callBriefing({}, async (date) => (seen.push(date), { date: '2026-12-04', general: ['a'], items: [], missing: [] }));
	assert.deepEqual(seen, [undefined]);
	assert.equal(JSON.parse(res.result.content[0].text).date, '2026-12-04');
});

test('get_daily_briefing：指定 date 透传；格式错误、未知参数报错且不取数', async () => {
	const seen = [];
	const loader = async (date) => (seen.push(date), { date });
	await callBriefing({ date: '2026-12-03' }, loader);
	assert.deepEqual(seen, ['2026-12-03']);
	for (const args of [{ date: '2026/12/03' }, { date: 20261203 }, { day: '2026-12-03' }]) {
		const res = await callBriefing(args, loader);
		assert.equal(res.result.isError, true, JSON.stringify(args));
	}
	assert.equal(seen.length, 1);
});

test('get_daily_briefing：loader 抛 RangeError（如不存在的日期）返回 isError', async () => {
	const res = await callBriefing({ date: '2026-02-30' }, async () => { throw new RangeError('invalid date'); });
	assert.equal(res.result.isError, true);
});
