/**
 * 每日通用播报（#320）的取数层：从各领域 Grok bot 的 Cloudflare Pages 源站读
 * `<播报目录>/YYYY-MM-DD.json` 或 `<播报目录>/latest.json`，交给 briefing.js 校验、组装。
 * 源站配成纯 origin 时播报目录是 `/briefing`；配成带路径的 URL 时，那个路径本身就是播报目录
 * （topic-research 一个站点发三个领域，目录是 `/briefing/<domain>`）。
 *
 * - 源站清单可配置：照 subsite-proxy 的 envKey 做法，环境变量覆盖默认源站。
 *   agent / ethereum 复用边缘代理已有的同一个变量，保证播报和 /agent/、/ethereum/
 *   读的是同一个源站。world、ai-coding-agents、local-llm 默认读 topic-research.pages.dev
 *   （jhfnetboy/topic-research，和博客同一个 Cloudflare 账号）。
 * - 某个源站取不到 / 不是 JSON / 校验整份不过 / 配置写错：只让那个领域进 `missing`，不整份失败。
 *   每个源站的全部工作（拼 URL、请求、读 body、解析、读写缓存）都在它自己的错误边界里。
 * - 只读 JSON，不解析 HTML（页面排版一改就会静默坏掉）。
 * - 缓存：源站在别的 Cloudflare zone，fetch 的 `cf` 缓存参数对它们不保证生效，所以用博客自己的
 *   专用缓存（caches.open('briefing-sources')，不和普通 fetch 共用 caches.default 的命名空间）。
 *   **只缓存校验过外层结构、且日期与请求一致的文档**（错期内容不能被缓存一整天）；命中时同样
 *   检查状态、字节上限和结构。按日期的 1 天，latest / 今天 5 分钟，404 60 秒，临时故障不缓存。
 */
import { DOMAINS, buildBriefing, isUsableDoc, isValidDate } from './briefing.js';

export const BRIEFING_SOURCES = [
	// world / ai-coding-agents / local-llm 由 topic-research 仓库每天发布（2026-12-16 接入）。
	// topic-research.pages.dev 是我们自己账号下的 Pages 项目，不存在被他人抢注后冒充头条的问题。
	{ domain: 'world', envKey: 'WORLD_NEWS_BOT_URL', defaultTarget: 'https://topic-research.pages.dev/briefing/world' },
	{
		domain: 'ai-coding-agents',
		envKey: 'BRIEFING_AI_CODING_AGENTS_URL',
		defaultTarget: 'https://topic-research.pages.dev/briefing/ai-coding-agents',
	},
	{ domain: 'local-llm', envKey: 'BRIEFING_LOCAL_LLM_URL', defaultTarget: 'https://topic-research.pages.dev/briefing/local-llm' },
	{ domain: 'agent', envKey: 'AGENT_RESEARCH_BOT_URL', defaultTarget: 'https://agent-research-bot.pages.dev' },
	{ domain: 'ethereum', envKey: 'ETHEREUM_RESEARCH_BOT_URL', defaultTarget: 'https://ethereum-research-bot.pages.dev' },
];

export const CACHE_TTL = { dated: 86400, recent: 300, notFound: 60 };
/** 组装结果对外的缓存上限：不长于任何组成部分的新鲜期 */
const RESULT_TTL = { past: 3600, recent: 300 };
const FETCH_TIMEOUT_MS = 8000;
const MAX_BYTES = 512 * 1024;
const CACHE_NAME = 'briefing-sources';

/** 北京时间的今天 YYYY-MM-DD */
export function todayInBeijing(now = Date.now()) {
	return new Date(now + 8 * 3600 * 1000).toISOString().slice(0, 10);
}

export function shiftDate(date, days) {
	const d = new Date(`${date}T00:00:00Z`);
	d.setUTCDate(d.getUTCDate() + days);
	return d.toISOString().slice(0, 10);
}

/** 距离下一次切日（北京时间 08:00 = UTC 00:00）还有多少秒；与时间有关的响应缓存不能跨过它 */
export function secondsUntilCutoff(now = Date.now()) {
	const next = new Date(now);
	next.setUTCHours(24, 0, 0, 0);
	return Math.max(1, Math.ceil((next.valueOf() - now) / 1000));
}

/** 这一期的窗口是否已经结束（date 的窗口终点 = 当天 08:00 北京时间 = 当天 00:00 UTC） */
export function windowClosed(date, now = Date.now()) {
	return Date.parse(`${date}T00:00:00Z`) <= now;
}

/**
 * domain → 源站或 null。逐项用 URL 解析，只接受 https 地址，不带查询、片段、账号：
 * - 纯 origin（`https://x.pages.dev`）→ 返回 origin，播报目录是 `/briefing`；
 * - 带路径（`https://x.pages.dev/briefing/world/`）→ 返回去掉尾斜杠的 origin+路径，这个路径就是播报目录。
 * 端口非法等解析失败的配置视为未配置，不让它在请求时抛异常。
 * 本地端到端测试时设 BRIEFING_DEV_ALLOW_HTTP=1，额外允许 http://localhost / http://127.0.0.1。
 */
export function resolveSources(env = {}) {
	const allowLocalHttp = env.BRIEFING_DEV_ALLOW_HTTP === '1';
	const out = {};
	for (const { domain, envKey, defaultTarget } of BRIEFING_SOURCES) {
		out[domain] = null;
		const raw = String(env[envKey] || defaultTarget || '').trim();
		if (!raw) continue;
		let u;
		try {
			u = new URL(raw);
		} catch {
			continue;
		}
		const clean = !u.search && !u.hash && !u.username && !u.password;
		const httpsOk = u.protocol === 'https:';
		const devOk = allowLocalHttp && u.protocol === 'http:' && (u.hostname === 'localhost' || u.hostname === '127.0.0.1');
		if (!clean || !(httpsOk || devOk)) continue;
		const dir = u.pathname.replace(/\/+$/, '');
		out[domain] = dir ? u.origin + dir : u.origin;
	}
	return out;
}

// 按字节计数读取，超过上限立即取消，不先把整个 body 读进内存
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
			// 不 await：取消一个 tee 分支的 promise 要等所有分支都取消才完成，等它可能永远挂住
			reader.cancel().catch(() => {});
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

async function defaultCache() {
	try {
		return typeof caches !== 'undefined' && caches?.open ? await caches.open(CACHE_NAME) : null;
	} catch {
		return null;
	}
}

/** 源站 + 文件名（latest.json / YYYY-MM-DD.json）→ 完整 URL */
export function briefingFileUrl(source, file) {
	const u = new URL(source);
	const dir = u.pathname === '/' || u.pathname === '' ? '/briefing' : u.pathname.replace(/\/+$/, '');
	return new URL(`${dir}/${file}`, u.origin).href;
}

const isTransientStatus = (s) => s === 408 || s === 429 || s >= 500;

/**
 * 取一份源站 JSON 并检查外层结构。返回：
 *   { doc }                       可用文档（domain 匹配、日期合法；expectDate 给了时日期也要一致）
 *   { error, transient, notFound } 失败；transient=临时故障（超时/网络/408/429/5xx/读取中断），
 *                                  notFound=源站确认没有（404）
 * 任何异常都在这里收住，不往外抛。
 */
async function fetchDoc({ source, file, domain, expectDate, ttl, fetchImpl, cache }) {
	let url;
	let key;
	let where = `${domain}/${file}`;
	try {
		url = briefingFileUrl(source, file);
		key = new Request(url);
		const parsed = new URL(url);
		where = `${parsed.host}${parsed.pathname}`;
	} catch (err) {
		return { error: `bad source URL: ${err?.message || err}`, transient: false };
	}
	const usable = (doc) => isUsableDoc(doc, domain) && (!expectDate || doc.date === expectDate);
	const shapeError = (doc) =>
		!isUsableDoc(doc, domain)
			? `unusable document (needs object with domain=${domain}, real date, items array)`
			: `date mismatch: expected ${expectDate}`;

	try {
		if (cache) {
			const hit = await cache.match(key).catch(() => undefined);
			if (hit && hit.status === 404) return { error: `HTTP 404 from ${where}`, transient: false, notFound: true };
			if (hit && hit.status === 200) {
				try {
					const doc = JSON.parse(await readLimited(hit));
					if (usable(doc)) return { doc };
				} catch {
					/* 缓存内容不合格就当没命中，去源站重取 */
				}
			}
		}

		let res;
		try {
			res = await fetchImpl(url, { headers: { Accept: 'application/json' }, signal: AbortSignal.timeout(FETCH_TIMEOUT_MS) });
		} catch (err) {
			return { error: err?.name === 'TimeoutError' ? 'fetch timeout' : `fetch failed: ${err?.message || err}`, transient: true };
		}
		if (!res.ok) {
			res.body?.cancel?.().catch(() => {});
			if (res.status === 404 && cache) {
				await cache
					.put(key, new Response(null, { status: 404, headers: { 'Cache-Control': `max-age=${CACHE_TTL.notFound}` } }))
					.catch(() => {});
			}
			return { error: `HTTP ${res.status} from ${where}`, transient: isTransientStatus(res.status), notFound: res.status === 404 };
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
		if (!usable(doc)) return { error: shapeError(doc), transient: false };
		if (cache) {
			await cache
				.put(key, new Response(text, { headers: { 'Content-Type': 'application/json', 'Cache-Control': `max-age=${ttl}` } }))
				.catch(() => {});
		}
		return { doc };
	} catch (err) {
		return { error: `source error: ${err?.message || err}`, transient: true };
	}
}

const ttlForDate = (date, now) => (date < todayInBeijing(now) ? CACHE_TTL.dated : CACHE_TTL.recent);

/**
 * 读取并组装一期播报，返回 { briefing, ttl }：
 * - briefing：buildBriefing 的结果，外加 `degraded`（有源站临时故障）；没有任何可用文档时 date 为 null。
 * - ttl：对外结果建议的缓存秒数，不长于任何组成部分的新鲜期（有 404 的领域 → 60 秒，
 *   降级 → 60 秒，今天/最新 → 300 秒，过去日期 → 3600 秒）。
 *
 * date 缺省 → 最新一期：在各源站 latest.json 里只看外层结构合格、且窗口已经结束的文档，取最新的 date；
 * latest 落后的源站再按那个日期取一次。发现阶段有源站临时故障时，即使补取拿到 404 也算降级
 * （那个源站可能有更新的期号，只是暂时取不到）。
 * date 指定但窗口还没结束（北京时间当天 08:00 之前）→ RangeError，和「最新一期」的规则一致。
 */
export async function loadBriefingWithMeta(env, date, { fetchImpl = fetch, now = Date.now(), cache } = {}) {
	if (date !== undefined && date !== null && !isValidDate(date)) {
		throw new RangeError(`invalid date: ${JSON.stringify(date)}, expected YYYY-MM-DD`);
	}
	if (date && !windowClosed(date, now)) {
		throw new RangeError(`briefing ${date} is not closed yet (window ends ${date} 08:00 Asia/Shanghai)`);
	}
	if (cache === undefined) cache = await defaultCache();
	const sources = resolveSources(env);
	const docs = {};
	const failures = {};
	let degraded = false;
	let sawNotFound = false;
	const configured = DOMAINS.filter((d) => sources[d]);
	for (const d of DOMAINS) if (!sources[d]) failures[d] = 'no source configured';
	const take = (d, r) => {
		if (r.doc) docs[d] = r.doc;
		else {
			failures[d] = r.error;
			if (r.transient) degraded = true;
			if (r.notFound) sawNotFound = true;
		}
	};
	const get = (d, file, expectDate, ttl) =>
		fetchDoc({ source: sources[d], file, domain: d, expectDate, ttl, fetchImpl, cache });

	let target = date;
	if (!target) {
		const latest = await Promise.all(configured.map((d) => get(d, 'latest.json', undefined, CACHE_TTL.recent)));
		const candidates = latest.map((r) => r.doc?.date).filter((x) => x && windowClosed(x, now));
		target = candidates.sort().at(-1) ?? null;
		if (!target) {
			configured.forEach((d, i) => {
				const r = latest[i];
				take(d, r.doc ? { error: `latest issue ${r.doc.date} is not closed yet`, transient: false } : r);
			});
			const briefing = await buildBriefing(todayInBeijing(now), {}, failures);
			return {
				briefing: { ...briefing, date: null, window: null, general: [], items: [], degraded },
				ttl: degraded ? 0 : Math.min(CACHE_TTL.notFound, secondsUntilCutoff(now)),
			};
		}
		const lagging = [];
		configured.forEach((d, i) => {
			if (latest[i].doc?.date === target) docs[d] = latest[i].doc;
			else {
				// 发现阶段的不确定性不因补取结果而消失：临时故障保持降级，404 保持短缓存（Codex review 3）
				if (latest[i].transient) degraded = true;
				if (latest[i].notFound) sawNotFound = true;
				lagging.push(d);
			}
		});
		const retry = await Promise.all(lagging.map((d) => get(d, `${target}.json`, target, ttlForDate(target, now))));
		lagging.forEach((d, i) => take(d, retry[i]));
	} else {
		const res = await Promise.all(configured.map((d) => get(d, `${target}.json`, target, ttlForDate(target, now))));
		configured.forEach((d, i) => take(d, res[i]));
	}

	const built = await buildBriefing(target, docs, failures);
	const anyDoc = Object.keys(docs).length > 0;
	const briefing = anyDoc
		? { ...built, degraded }
		: { ...built, date: null, window: null, general: [], items: [], degraded };
	let ttl = date && date < todayInBeijing(now) ? RESULT_TTL.past : RESULT_TTL.recent;
	// 任何**已配置**的源站没交出可用文档（404、HTML 回退、错期、坏结构……）都只短缓存，源站修正后很快可见；
	// 有意不配置的领域不参与这个判断（Codex review 3）
	const configuredFailed = configured.some((d) => !docs[d]);
	if (sawNotFound || !anyDoc || configuredFailed) ttl = Math.min(ttl, CACHE_TTL.notFound);
	if (degraded) ttl = Math.min(ttl, 60);
	// 不跨过下一次 08:00 切日（翻页链接、最新一期都会在那一刻变化）
	ttl = Math.min(ttl, secondsUntilCutoff(now));
	return { briefing, ttl };
}

/** 只要播报本身（MCP 工具用） */
export async function loadBriefing(env, date, opts) {
	return (await loadBriefingWithMeta(env, date, opts)).briefing;
}
