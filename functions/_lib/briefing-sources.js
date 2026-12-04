/**
 * 每日通用播报（#320）的取数层：从各领域 Grok bot 的 Cloudflare Pages 源站读
 * `/briefing/YYYY-MM-DD.json` 或 `/briefing/latest.json`，交给 briefing.js 校验、组装。
 *
 * - 源站清单可配置：照 subsite-proxy 的 envKey 做法，环境变量覆盖默认源站。
 *   agent / ethereum 复用边缘代理已有的同一个变量，保证播报和 /agent/、/ethereum/
 *   读的是同一个源站。ai-coding-agents / local-llm 目前没有 bot，默认不配置。
 * - 某个源站取不到 / 不是 JSON / 校验整份不过：只让那个领域进 `missing`，不整份失败。
 * - 只读 JSON，不解析 HTML（页面排版一改就会静默坏掉）。
 * - 缓存：按日期的 JSON 发布后不会变，长缓存；latest 和「今天」用短缓存；404 只缓存 60s，
 *   不把「bot 还没发布」长期缓存住；超时、5xx、读取失败等临时故障不缓存。
 *   源站在别的 Cloudflare zone，fetch 的 `cf` 缓存参数对它们不保证生效，所以用博客自己的
 *   Cache API（caches.default）按源站 URL 缓存已经取到并解析成功的响应（Codex review #7）。
 */
import { DOMAINS, buildBriefing, isUsableDoc, isValidDate } from './briefing.js';

export const BRIEFING_SOURCES = [
	// world 默认不配置：world-news-bot.pages.dev 还没建，谁先注册这个子域名，谁的内容就会被当成
	// verified 头条播出去（Codex review #5）。jason 建好站后设 WORLD_NEWS_BOT_URL 启用。
	{ domain: 'world', envKey: 'WORLD_NEWS_BOT_URL', defaultTarget: null },
	{ domain: 'ai-coding-agents', envKey: 'BRIEFING_AI_CODING_AGENTS_URL', defaultTarget: null },
	{ domain: 'local-llm', envKey: 'BRIEFING_LOCAL_LLM_URL', defaultTarget: null },
	{ domain: 'agent', envKey: 'AGENT_RESEARCH_BOT_URL', defaultTarget: 'https://agent-research-bot.pages.dev' },
	{ domain: 'ethereum', envKey: 'ETHEREUM_RESEARCH_BOT_URL', defaultTarget: 'https://ethereum-research-bot.pages.dev' },
];

export const CACHE_TTL = { dated: 86400, recent: 300, notFound: 60 };
const FETCH_TIMEOUT_MS = 8000;
const MAX_BYTES = 512 * 1024;

/** 北京时间的今天 YYYY-MM-DD */
export function todayInBeijing(now = Date.now()) {
	return new Date(now + 8 * 3600 * 1000).toISOString().slice(0, 10);
}

export function shiftDate(date, days) {
	const d = new Date(`${date}T00:00:00Z`);
	d.setUTCDate(d.getUTCDate() + days);
	return d.toISOString().slice(0, 10);
}

/**
 * domain → 源站 origin（无尾斜杠）或 null。只接受 https 源站。
 * 本地端到端测试（wrangler pages dev + 本地假数据服务器）时设 BRIEFING_DEV_ALLOW_HTTP=1，
 * 额外允许 http://localhost / http://127.0.0.1；生产环境不设这个变量。
 */
export function resolveSources(env = {}) {
	const allowLocalHttp = env.BRIEFING_DEV_ALLOW_HTTP === '1';
	const out = {};
	for (const { domain, envKey, defaultTarget } of BRIEFING_SOURCES) {
		const raw = (env[envKey] || defaultTarget || '').trim().replace(/\/+$/, '');
		const ok =
			/^https:\/\/[^/]+$/.test(raw) || (allowLocalHttp && /^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(raw));
		out[domain] = ok ? raw : null;
	}
	return out;
}

// 按字节计数读取，超过上限立即取消，不先把整个 body 读进内存（Codex review #2）
async function readLimited(res) {
	const reader = res.body?.getReader();
	if (!reader) return '';
	const chunks = [];
	let total = 0;
	for (;;) {
		const { done, value } = await reader.read();
		if (done) break;
		total += value.byteLength;
		if (total > MAX_BYTES) {
			await reader.cancel().catch(() => {});
			throw new RangeError('response too large');
		}
		chunks.push(value);
	}
	const buf = new Uint8Array(total);
	let off = 0;
	for (const c of chunks) {
		buf.set(c, off);
		off += c.byteLength;
	}
	return new TextDecoder('utf-8', { fatal: true }).decode(buf);
}

const defaultCache = () => (typeof caches !== 'undefined' && caches?.default ? caches.default : null);

/**
 * 取一份源站 JSON。返回 { doc } 或 { error, transient }：
 * transient=true 表示临时故障（超时、网络、5xx、读取中断），调用方据此不把结果长缓存、
 * 不把「全挂了」当成「这一期不存在」（Codex review #6）。任何异常都在这里收住，不往外抛（#1）。
 */
async function fetchDoc(url, ttl, fetchImpl, cache) {
	const key = new Request(url);
	if (cache) {
		const hit = await cache.match(key).catch(() => undefined);
		if (hit) {
			if (hit.status === 404) return { error: `HTTP 404 from ${new URL(url).host}${new URL(url).pathname}`, transient: false };
			try {
				return { doc: JSON.parse(await hit.text()) };
			} catch {
				/* 缓存内容坏了就当没命中 */
			}
		}
	}
	let res;
	try {
		res = await fetchImpl(url, {
			headers: { Accept: 'application/json' },
			signal: AbortSignal.timeout(FETCH_TIMEOUT_MS),
			cf: { cacheEverything: true, cacheTtlByStatus: { '200-299': ttl, 404: CACHE_TTL.notFound, '500-599': 0 } },
		});
	} catch (err) {
		return { error: err?.name === 'TimeoutError' ? 'fetch timeout' : `fetch failed: ${err?.message || err}`, transient: true };
	}
	const where = `${new URL(url).host}${new URL(url).pathname}`;
	if (!res.ok) {
		res.body?.cancel?.().catch(() => {});
		if (res.status === 404 && cache) {
			await cache
				.put(key, new Response('', { status: 404, headers: { 'Cache-Control': `max-age=${CACHE_TTL.notFound}` } }))
				.catch(() => {});
		}
		return { error: `HTTP ${res.status} from ${where}`, transient: res.status >= 500 || res.status === 429 };
	}
	let text;
	try {
		text = await readLimited(res);
	} catch (err) {
		if (err instanceof RangeError) return { error: 'response too large', transient: false };
		return { error: `read failed: ${err?.name === 'TimeoutError' ? 'timeout' : err?.message || err}`, transient: true };
	}
	let doc;
	try {
		doc = JSON.parse(text);
	} catch {
		// Pages 站点对不存在的路径可能回 200 + index.html（SPA 回退），这里会落到解析失败
		const ct = res.headers.get('Content-Type') || 'unknown';
		return { error: `not JSON (Content-Type: ${ct.split(';')[0]})`, transient: false };
	}
	if (cache) {
		await cache
			.put(key, new Response(text, { headers: { 'Content-Type': 'application/json', 'Cache-Control': `max-age=${ttl}` } }))
			.catch(() => {});
	}
	return { doc };
}

/** 这一期的窗口是否已经结束（date 的窗口终点 = 当天 08:00 北京时间 = 当天 00:00 UTC） */
const windowClosed = (date, now) => Date.parse(`${date}T00:00:00Z`) <= now;

const ttlForDate = (date, now) => (date < todayInBeijing(now) ? CACHE_TTL.dated : CACHE_TTL.recent);

/**
 * 读取并组装一期播报。date 缺省 → 最新一期：
 * 先取各源站 latest.json，在**外层结构合格、且窗口已经结束**的文档里取最新的 date
 * （坏文档或未来日期不能把所有领域带到一个不存在的期号，Codex review #3）；
 * latest 落后的源站再按那个日期取一次。
 *
 * 返回 buildBriefing 的结果，外加 `degraded`：有源站临时故障（超时、5xx、读取中断）时为 true，
 * 调用方据此缩短缓存、全部故障时返回 503 而不是「这一期不存在」（Codex review #6）。
 * 所有源站都没有可用数据时 date 为 null。
 */
export async function loadBriefing(env, date, { fetchImpl = fetch, now = Date.now(), cache = defaultCache() } = {}) {
	if (date !== undefined && date !== null && !isValidDate(date)) {
		throw new RangeError(`invalid date: ${JSON.stringify(date)}, expected YYYY-MM-DD`);
	}
	const sources = resolveSources(env);
	const docs = {};
	let degraded = false;
	const configured = DOMAINS.filter((d) => sources[d]);
	for (const d of DOMAINS) if (!sources[d]) docs[d] = { error: 'no source configured' };
	const take = (d, r) => {
		if (r.transient) degraded = true;
		docs[d] = r.doc ?? { error: r.error };
	};
	const getDated = (d, day) => fetchDoc(`${sources[d]}/briefing/${day}.json`, ttlForDate(day, now), fetchImpl, cache);

	let target = date;
	if (!target) {
		const latest = await Promise.all(
			configured.map((d) => fetchDoc(`${sources[d]}/briefing/latest.json`, CACHE_TTL.recent, fetchImpl, cache)),
		);
		const candidates = configured
			.map((d, i) => latest[i].doc)
			.filter((doc, i) => isUsableDoc(doc, configured[i]) && windowClosed(doc.date, now))
			.map((doc) => doc.date);
		target = candidates.sort().at(-1) ?? null;
		if (!target) {
			configured.forEach((d, i) => {
				const r = latest[i];
				if (r.transient) degraded = true;
				docs[d] = { error: r.error || 'latest.json has no usable issue (bad structure or window not closed yet)' };
			});
			return { ...(await buildBriefing(todayInBeijing(now), docs)), date: null, window: null, general: [], degraded };
		}
		const lagging = [];
		configured.forEach((d, i) => {
			if (latest[i].doc?.date === target && isUsableDoc(latest[i].doc, d)) docs[d] = latest[i].doc;
			else lagging.push(d);
		});
		const retry = await Promise.all(lagging.map((d) => getDated(d, target)));
		lagging.forEach((d, i) => take(d, retry[i]));
	} else {
		const res = await Promise.all(configured.map((d) => getDated(d, target)));
		configured.forEach((d, i) => take(d, res[i]));
	}
	return { ...(await buildBriefing(target, docs)), degraded };
}
