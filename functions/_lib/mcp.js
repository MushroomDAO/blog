/**
 * MCP（Model Context Protocol）server 的纯逻辑部分——不碰 request/env，只接受
 *已解析好的 JSON-RPC 请求对象和一个"按需加载文章"的回调，方便单测直接注入
 * fixture。HTTP 层（Content-Type 校验、限速、SSE）在 functions/api/mcp.js。
 *
 * 协议版本：声明 2025-11-25（不是最新的 2026-07-28）——这是刻意的版本选择，
 * 不是没跟上：2026-07-28 把 initialize/initialized 握手整个去掉了，改成
 * 无状态的逐请求 `_meta` 协议协商 + `server/discover` + `subscriptions/listen`
 * 取代 `resources/subscribe`（见 https://modelcontextprotocol.io/specification/
 * 2026-07-28/changelog）。本 server 实现的是 initialize 握手 + resources/
 * subscribe 这一套，如果同时对外声明 2026-07-28，就是自己承认的版本号和自己
 * 实际实现的方法集对不上——那才是真正的协议错误（round 1 review 抓到的问题）。
 * 2025-11-25 是这套方法集最后一个仍然有效的版本号，声明它是诚实的。
 *
 * 第一版本来加了一个 `server/discover` 方法想给 2026-07-28 感知的新客户端一个
 * 更友好的探测结果，第二轮 review 指出这个方法本身的返回形状（`resultType`
 * 包装、`supportedVersions` 字段名等）跟真正的 2026-07-28 discovery schema
 * 对不上——等于用一个"看起来支持新协议但形状是错的"方法替换掉了一个诚实的
 * -32601。2026-07-28 changelog 原文本来就写了 `server/discover` 是给客户端
 * "MAY... use it as a backward-compatibility probe"，也就是说客户端本来就该
 * 处理探测失败、回退到 initialize——-32601 是这条回退路径预期会遇到的信号，
 * 不是要修的问题。于是把这个方法整个去掉，只诚实实现 2025-11-25 这一套。
 */

const PROTOCOL_VERSION = '2025-11-25';
const RESOURCE_URI = 'posts://latest';
const MAX_SEARCH_RESULTS = 20;
const DEFAULT_LIST_LIMIT = 10;
const MAX_LIST_LIMIT = 50;

const TOOL_DEFS = [
	{
		name: 'search_posts',
		description: '按关键词/标签/分类搜索博客文章，关键词匹配标题、摘要、标签和正文',
		inputSchema: {
			type: 'object',
			properties: {
				query: { type: 'string', description: '关键词，可选' },
				tag: { type: 'string', description: '按标签精确过滤，可选' },
				category: { type: 'string', description: '按分类精确过滤，可选' },
				limit: { type: 'number', description: `默认 ${MAX_SEARCH_RESULTS}` },
			},
		},
	},
	{
		name: 'get_post',
		description: '按文章 id 获取完整内容（标题、摘要、正文 markdown）',
		inputSchema: {
			type: 'object',
			properties: { id: { type: 'string' } },
			required: ['id'],
		},
	},
	{
		name: 'list_recent',
		description: '按发布时间倒序列出最近的文章；传 since 时只返回该时刻及之后上线的文章（按 publishedAt）',
		inputSchema: {
			type: 'object',
			properties: {
				limit: { type: 'number', description: `默认 ${DEFAULT_LIST_LIMIT}，上限 ${MAX_LIST_LIMIT}` },
				since: {
					type: 'string',
					description: 'ISO 8601 日期时间，必须带时区 Z 或 ±HH:MM（如 2026-12-04T00:00:00Z 或 2026-12-04T08:00:00+08:00），可选。按 publishedAt >= since 过滤，结果按 publishedAt 倒序',
				},
			},
		},
	},
	{
		name: 'get_daily_briefing',
		description:
			'每日通用播报（#320）：返回某一期的通用播报顺序 general（条目 id，世界要闻在前）和当天全部条目 items（偏好筛选用的池子）。' +
			'条目来自各领域 Grok bot，经确定性校验和组装，博客侧不调用模型。某领域缺席时写在 missing 里。',
		inputSchema: {
			type: 'object',
			properties: {
				date: { type: 'string', description: 'YYYY-MM-DD（北京时间切日：前一天 08:00 到当天 08:00），可选，缺省为最新一期' },
			},
		},
	},
];

const TOOL_NAMES = new Set(TOOL_DEFS.map((t) => t.name));
const DATE_RE = /^\d{4}-\d{2}-\d{2}$/;

function jsonRpcError(id, code, message) {
	return { jsonrpc: '2.0', id: id ?? null, error: { code, message } };
}

function jsonRpcResult(id, result) {
	return { jsonrpc: '2.0', id: id ?? null, result };
}

function clampLimit(value, fallback, max) {
	const n = Number.isFinite(value) ? Math.floor(value) : fallback;
	return Math.max(1, Math.min(n, max));
}

function toolResultText(payload) {
	return { content: [{ type: 'text', text: JSON.stringify(payload) }] };
}

// round 1 review 指出 listRecent 不排序、依赖调用方传入已经按发布时间排好序的
// 数组——测试恰好用了一个"看起来排好了"的 fixture 顺序，掩盖了这个隐藏假设
// （见 mcp.test.js 的修正）。改成每次都显式按 pubDate 倒序排一次，不管调用方
// 传入的数组是不是已经排好，这个函数自己的输出永远是对的。
function sortByPubDateDesc(posts) {
	return [...posts].sort((a, b) => new Date(b.pubDate).valueOf() - new Date(a.pubDate).valueOf());
}

function searchPosts(posts, { query, tag, category, limit } = {}) {
	const normalizedQuery = typeof query === 'string' ? query.trim().toLowerCase() : '';
	const max = clampLimit(limit, MAX_SEARCH_RESULTS, MAX_SEARCH_RESULTS);

	// 按空白切成词，每个词都要出现（AND），不要求连续。
	// 以前是整串 includes()，于是「长任务 Agent 状态内核」这种自然查询必然
	// 返回 0 条——正文里不会有这个连续子串——调用方会误判成索引里没有这篇。
	// 单词查询的行为不变。中文不分词，一个中文短语仍按整体匹配，这是有意的：
	// 这里是关键词兜底，真正的语义检索在 /api/search。
	const terms = normalizedQuery.split(/\s+/).filter(Boolean);

	const matches = sortByPubDateDesc(posts).filter((post) => {
		if (tag && !post.tags.includes(tag)) return false;
		if (category && post.category !== category) return false;
		if (!terms.length) return true;
		const haystack = [post.title, post.titleEn, post.description, post.descriptionEn, ...post.tags, post.bodyMarkdown]
			.filter(Boolean)
			.join('\n')
			.toLowerCase();
		return terms.every((t) => haystack.includes(t));
	});

	return matches.slice(0, max).map(({ bodyMarkdown, ...summary }) => summary);
}

function getPost(posts, { id } = {}) {
	if (typeof id !== 'string' || !id) return null;
	return posts.find((post) => post.id === id) ?? null;
}

// since（#318，Sin90「耳机里的日报」）：只返回 since 及之后上线的文章。按 publishedAt
// （真实上线时间，缺省退回 pubDate）比较，而不是 pubDate——pubDate 只有日期（T00:00Z），
// 当天上午和晚上发的文章分不开。不传 since 时行为与之前完全一致（按 pubDate 倒序）。
const publishedMs = (post) => new Date(post.publishedAt ?? post.pubDate).valueOf();

// 只接受带时区的 ISO 8601 日期时间（Z 或 ±HH:MM）。Date.parse 本身太宽松：
// "Thu Dec 04 2026"、"2026-12-04"（按 UTC 算）、"2026-12-04T08:00"（按运行环境的本地时区算）
// 都能解析，客户端写错时会被静默放过、窗口错位（#319 验收指出）。
const SINCE_RE = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2}(?:\.\d{1,9})?)?(?:Z|[+-]\d{2}:\d{2})$/;

function parseSince(since) {
	if (since === undefined) return { ok: true, ms: null };
	if (typeof since !== 'string' || !SINCE_RE.test(since)) return { ok: false };
	const ms = Date.parse(since);
	return Number.isNaN(ms) ? { ok: false } : { ok: true, ms };
}

function listRecent(posts, { limit, since } = {}) {
	const max = clampLimit(limit, DEFAULT_LIST_LIMIT, MAX_LIST_LIMIT);
	const { ms } = parseSince(since);
	const list =
		ms === null
			? sortByPubDateDesc(posts)
			: posts.filter((p) => publishedMs(p) >= ms).sort((a, b) => publishedMs(b) - publishedMs(a));
	return list.slice(0, max).map(({ bodyMarkdown, ...summary }) => summary);
}

// 参数名写错时不能装作没事。搜索的 query 缺失会让 searchPosts 放行全部文章、
// 返回最近 20 篇，调用方看到「有 20 条结果但没有我要的那篇」，会误判成索引没
// 覆盖那篇文章——2026-09-09 就是这么被误判的（调用方传了 q 而不是 query）。
// 未知参数一律报错，并在错误里点名最可能想写的那个。
const TOOL_ARG_NAMES = {
	search_posts: ['query', 'tag', 'category', 'limit'],
	get_post: ['id'],
	list_recent: ['limit', 'since'],
	get_daily_briefing: ['date'],
};

function unknownArgError(name, args) {
	const allowed = TOOL_ARG_NAMES[name];
	if (!allowed || !args || typeof args !== 'object') return null;
	const unknown = Object.keys(args).filter((k) => !allowed.includes(k));
	if (!unknown.length) return null;
	// q → query 这种最常见的缩写，直接把正确的名字给出来
	const hint = unknown
		.map((k) => {
			const guess = allowed.find((a) => a.startsWith(k) || k.startsWith(a));
			return guess ? `${k} (did you mean "${guess}"?)` : k;
		})
		.join(', ');
	return `unknown argument(s) for ${name}: ${hint}. allowed: ${allowed.join(', ')}`;
}

function callTool(posts, name, args) {
	const argError = unknownArgError(name, args);
	if (argError) return { ...toolResultText({ error: argError }), isError: true };

	switch (name) {
		case 'search_posts':
			return toolResultText({ results: searchPosts(posts, args) });
		case 'get_post': {
			const post = getPost(posts, args);
			if (!post) return { ...toolResultText({ error: 'not found' }), isError: true };
			return toolResultText(post);
		}
		case 'list_recent': {
			if (!parseSince(args?.since).ok) {
				return {
					...toolResultText({ error: `invalid since: ${JSON.stringify(args.since)}. expected ISO 8601 date-time with timezone (Z or ±HH:MM), e.g. 2026-12-04T00:00:00Z or 2026-12-04T08:00:00+08:00` }),
					isError: true,
				};
			}
			return toolResultText({ results: listRecent(posts, args) });
		}
		default:
			return null;
	}
}

/**
 * 处理一个已解析的 JSON-RPC 请求对象，返回 JSON-RPC 响应对象（不序列化）。
 *
 * `loadPosts` 是一个 `() => Promise<Post[]>`，只有 `tools/call`/`resources/read`
 * 这类真正需要文章内容的方法才会调用它——`initialize`/`server/discover`/
 * `tools/list`/`resources/list`/`resources/subscribe`/`resources/unsubscribe`
 * 都不碰内容，不该白白拉一次几 MB 的索引（round 1 review Medium #6）。
 */
async function handleJsonRpc(request, loadPosts, loadBriefing) {
	const { id = null, method, params } = request ?? {};
	const safeParams = params && typeof params === 'object' ? params : {};

	try {
		switch (method) {
			case 'initialize':
				return jsonRpcResult(id, {
					protocolVersion: PROTOCOL_VERSION,
					capabilities: { tools: {}, resources: { subscribe: true } },
					serverInfo: { name: 'mycelium-blog-agent-feed', version: '0.1.0' },
				});

			case 'tools/list':
				return jsonRpcResult(id, { tools: TOOL_DEFS });

			case 'tools/call': {
				if (typeof safeParams.name !== 'string' || !safeParams.name) {
					return jsonRpcError(id, -32602, 'missing tool name');
				}
				if (!TOOL_NAMES.has(safeParams.name)) {
					return jsonRpcError(id, -32602, `unknown tool: ${safeParams.name}`);
				}
				const args = safeParams.arguments && typeof safeParams.arguments === 'object' ? safeParams.arguments : {};
				// round 2 review Medium：未知工具/缺必填参数这类"不用看内容就能判定
				// 无效"的请求，不该先拉一次 ~7.7MB 的索引再拒绝——那是白白花一次
				// fetch+parse 去驳回一个本来静态就能驳回的请求，也是廉价的资源放大
				// 攻击面。get_post 的 id 是唯一一个必填静态参数，这里先查完。
				if (safeParams.name === 'get_post' && (typeof args.id !== 'string' || !args.id)) {
					return jsonRpcResult(id, { ...toolResultText({ error: 'not found' }), isError: true });
				}
				// 播报不读文章索引，单独分支，避免白拉一次几 MB 的 agent-feed-index.json
				if (safeParams.name === 'get_daily_briefing') {
					const argError = unknownArgError('get_daily_briefing', args);
					if (argError) return jsonRpcResult(id, { ...toolResultText({ error: argError }), isError: true });
					if (args.date !== undefined && (typeof args.date !== 'string' || !DATE_RE.test(args.date))) {
						return jsonRpcResult(id, {
							...toolResultText({ error: `invalid date: ${JSON.stringify(args.date)}, expected YYYY-MM-DD` }),
							isError: true,
						});
					}
					if (typeof loadBriefing !== 'function') return jsonRpcError(id, -32603, 'briefing not available');
					try {
						return jsonRpcResult(id, toolResultText(await loadBriefing(args.date)));
					} catch (err) {
						if (err instanceof RangeError) {
							return jsonRpcResult(id, { ...toolResultText({ error: err.message }), isError: true });
						}
						throw err;
					}
				}
				const posts = await loadPosts();
				const result = callTool(posts, safeParams.name, args);
				return jsonRpcResult(id, result);
			}

			case 'resources/list':
				return jsonRpcResult(id, {
					resources: [
						{
							uri: RESOURCE_URI,
							name: 'Latest posts',
							description: '最近发布的文章列表，支持 resources/subscribe 订阅更新',
							mimeType: 'application/json',
						},
					],
				});

			case 'resources/read': {
				if (safeParams.uri !== RESOURCE_URI) return jsonRpcError(id, -32602, `unknown resource: ${safeParams.uri}`);
				const posts = await loadPosts();
				return jsonRpcResult(id, {
					contents: [
						{
							uri: RESOURCE_URI,
							mimeType: 'application/json',
							text: JSON.stringify({ results: listRecent(posts, {}) }),
						},
					],
				});
			}

			case 'resources/subscribe':
				if (safeParams.uri !== RESOURCE_URI) return jsonRpcError(id, -32602, `unknown resource: ${safeParams.uri}`);
				// 只确认订阅的 uri 有效，不建立任何会话状态——这个 server 是无状态的，
				// 这次调用和后面 functions/api/mcp.js 的 GET SSE 流之间没有真正的
				// session 绑定（round 2 review High：一个严格遵循 MCP 传输规范的
				// 客户端会期待"调用 resources/subscribe 之后，在自己已有的连接上
				// 收到通知"，本 server 不是这么接的，见 agent-feed/PLAN.md 的
				// "已知边界"）。诚实地说，这个方法目前只是一个"资源确实存在"的
				// 确认，真正的推送要靠单独去开那个带 query 参数的 GET SSE 连接。
				return jsonRpcResult(id, {});

			case 'resources/unsubscribe':
				return jsonRpcResult(id, {});

			default:
				return jsonRpcError(id, -32601, `method not found: ${method}`);
		}
	} catch {
		// round 1 review Medium #8：畸形参数（比如 params.arguments 是字符串而不是
		// 对象）不该让整个 Worker 请求裸炸成 500——统一兜底成标准 JSON-RPC 内部错误。
		return jsonRpcError(id, -32603, 'internal error');
	}
}

function buildResourceUpdatedNotification() {
	return { jsonrpc: '2.0', method: 'notifications/resources/updated', params: { uri: RESOURCE_URI } };
}

export {
	RESOURCE_URI,
	PROTOCOL_VERSION,
	handleJsonRpc,
	buildResourceUpdatedNotification,
	searchPosts,
	getPost,
	listRecent,
};
