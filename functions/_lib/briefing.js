/**
 * 每日通用播报（briefing）的纯逻辑部分——不碰网络、不碰 env，只做校验、去重和
 * 确定性的播报编排，方便单测直接注入 fixture。HTTP 层（聚合各领域 Grok 机器人的
 * JSON、调 buildBriefing）在别处。
 *
 * 约定（agent-feed/PLAN.md，#318 的 08:00 切日）：一天的播报窗口是北京时间前一天 08:00
 * 到当天 08:00，例如 date=2026-12-04 的窗口是 2026-12-03T08:00:00+08:00 →
 * 2026-12-04T08:00:00+08:00。
 */

export const DOMAINS = ['world', 'ai-coding-agents', 'local-llm', 'agent', 'ethereum'];
export const TECH_DOMAINS = ['ai-coding-agents', 'local-llm', 'agent', 'ethereum'];

export const TAG_VOCAB = {
	'ai-coding-agents': ['claude-code', 'codex', 'cursor', 'mcp', 'agent-skills', 'harness', 'coding-agent'],
	'local-llm': ['mlx', 'apple-silicon', 'gguf', 'llama-cpp', 'ollama', 'quantization', 'lm-studio'],
	agent: ['agent-framework', 'agent-memory', 'multi-agent', 'agent-eval', 'agent-protocol'],
	ethereum: ['eip', 'client-release', 'ethresear-ch', 'acd', 'layer2', 'account-abstraction'],
	world: ['politics', 'economy', 'markets', 'central-bank', 'conflict', 'disaster', 'obituary', 'science', 'tech-industry'],
};

// maxItemsPerDomain：一份坏掉或恶意的 JSON 塞上万条时，不为每条都算一次 SHA-256
export const LIMITS = { worldOneLiner: 30, oneLiner: 50, worldGeneralMax: 10, techGeneralMax: 10, generalCharBudget: 900, maxItemsPerDomain: 50 };

const BEIJING_OFFSET_MS = 8 * 60 * 60 * 1000;
const DAY_MS = 24 * 60 * 60 * 1000;
const ISO_DATE_RE = /^\d{4}-\d{2}-\d{2}$/;
const PUBLISHED_AT_RE = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2}(?:\.\d{1,9})?)?(?:Z|[+-]\d{2}:\d{2})$/;
const CONFIDENCES = new Set(['verified', 'reported']);

export function isValidDate(s) {
	if (typeof s !== 'string' || !ISO_DATE_RE.test(s)) return false;
	const [y, m, d] = s.split('-').map(Number);
	// 只接受合理年份：0999 这类年份的窗口会被格式化成 3 位年份、解析成 NaN，绕过窗口校验（Codex review 2 #8）
	if (y < 2000 || y > 2999) return false;
	const utc = Date.UTC(y, m - 1, d);
	const dt = new Date(utc);
	return dt.getUTCFullYear() === y && dt.getUTCMonth() === m - 1 && dt.getUTCDate() === d;
}

// 把 UTC 毫秒格式化成北京时间（+08:00 固定偏移）的 ISO 字符串
function formatBeijing(utcMs) {
	const dt = new Date(utcMs + BEIJING_OFFSET_MS);
	const p = (n, w = 2) => String(n).padStart(w, '0');
	return (
		`${dt.getUTCFullYear()}-${p(dt.getUTCMonth() + 1)}-${p(dt.getUTCDate())}` +
		`T${p(dt.getUTCHours())}:${p(dt.getUTCMinutes())}:${p(dt.getUTCSeconds())}+08:00`
	);
}

export function briefingWindow(date) {
	const [y, m, d] = date.split('-').map(Number);
	// 北京时间当天 08:00 == 当天 00:00 UTC；窗口起点是前一天 00:00 UTC（跨月跨年由 Date 自动处理）
	const toUtc = Date.UTC(y, m - 1, d);
	return { from: formatBeijing(toUtc - DAY_MS), to: formatBeijing(toUtc) };
}

export function charLen(s) {
	return [...s].length;
}

// 规范化 source_url：去掉 hash 后取 href，再做 SHA-256 的 hex 前 16 位作为条目 id
export function normalizeSourceUrl(u) {
	const url = new URL(u);
	url.hash = '';
	return url.href;
}

export async function itemId(sourceUrl) {
	const normalized = normalizeSourceUrl(sourceUrl);
	const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(normalized));
	return [...new Uint8Array(digest)].map((b) => b.toString(16).padStart(2, '0')).join('').slice(0, 16);
}

// 把不可信的值放进丢弃原因：只认原始类型，截断长度。不能用模板字符串直接拼——
// {"toString":1} 这种 JSON 对象在拼接时会抛 TypeError，拖垮整份播报（Codex review #4）。
function describe(v) {
	if (typeof v === 'string') return JSON.stringify(v.length > 60 ? `${v.slice(0, 60)}…` : v);
	if (typeof v === 'number' || typeof v === 'boolean' || v === null) return String(v);
	return Array.isArray(v) ? 'an array' : `a ${typeof v}`;
}

// published_at：除了格式，日历日期也要真实存在（Date.parse 会把 02-30 归一化成 03-02），
// 而且要落在这一期的窗口 [from, to) 里（Codex review #8）。
function checkPublishedAt(s, window) {
	if (typeof s !== 'string' || !PUBLISHED_AT_RE.test(s) || !isValidDate(s.slice(0, 10))) {
		return 'published_at must be ISO 8601 with timezone and a real calendar date';
	}
	const [, hh, mm, ss = '00'] = s.match(/T(\d{2}):(\d{2})(?::(\d{2}))?/);
	if (Number(hh) > 23 || Number(mm) > 59 || Number(ss) > 59) return 'published_at has an invalid time of day';
	const t = Date.parse(s);
	if (Number.isNaN(t)) return 'published_at is not parseable';
	if (window && (t < Date.parse(window.from) || t >= Date.parse(window.to))) {
		return `published_at outside the briefing window [${window.from}, ${window.to})`;
	}
	return null;
}

function validateItem(raw, domain, window) {
	if (typeof raw !== 'object' || raw === null || Array.isArray(raw)) {
		return { reason: `item is not an object` };
	}
	const oneLinerMax = domain === 'world' ? LIMITS.worldOneLiner : LIMITS.oneLiner;
	if (typeof raw.title !== 'string' || raw.title.trim().length === 0) {
		return { reason: 'title must be a non-empty string' };
	}
	if (typeof raw.one_liner !== 'string' || raw.one_liner.trim().length === 0) {
		return { reason: 'one_liner must be a non-empty string' };
	}
	const oneLinerLen = charLen(raw.one_liner);
	if (oneLinerLen > oneLinerMax) {
		return { reason: `one_liner too long (${oneLinerLen} > ${oneLinerMax})` };
	}
	const detail = raw.detail === undefined ? '' : raw.detail;
	if (typeof detail !== 'string') {
		return { reason: 'detail must be a string' };
	}
	let normalizedUrl;
	try {
		const url = new URL(raw.source_url);
		if (url.protocol !== 'https:') {
			return { reason: `source_url protocol must be https: got ${url.protocol}//` };
		}
		normalizedUrl = normalizeSourceUrl(raw.source_url);
	} catch {
		return { reason: 'source_url is not a parseable URL' };
	}
	const publishedError = checkPublishedAt(raw.published_at, window);
	if (publishedError) return { reason: publishedError };
	if (!Array.isArray(raw.tags)) {
		return { reason: 'tags must be an array' };
	}
	const vocab = new Set(TAG_VOCAB[domain] ?? []);
	for (const tag of raw.tags) {
		if (typeof tag !== 'string' || !vocab.has(tag)) {
			return { reason: `tag not in vocabulary: ${describe(tag)}` };
		}
	}
	if (!CONFIDENCES.has(raw.confidence)) {
		return { reason: `confidence must be 'verified' or 'reported', got ${describe(raw.confidence)}` };
	}
	return {
		item: {
			id: null, // 由调用方用 itemId 填充
			domain,
			title: raw.title,
			one_liner: raw.one_liner,
			detail,
			source_url: normalizedUrl,
			published_at: raw.published_at,
			tags: [...raw.tags],
			confidence: raw.confidence,
		},
	};
}

/** 外层结构是否可用（不看条目内容）：供「最新一期」选日期时排除坏文档（Codex review #3） */
export function isUsableDoc(doc, domain) {
	return (
		typeof doc === 'object' && doc !== null && !Array.isArray(doc) &&
		doc.domain === domain && isValidDate(doc.date) && Array.isArray(doc.items)
	);
}

export async function validateDomainDoc(doc, { domain, date }) {
	if (typeof doc !== 'object' || doc === null || Array.isArray(doc)) {
		return { ok: false, reason: 'doc is not an object' };
	}
	if (doc.domain !== domain) {
		return { ok: false, reason: `domain mismatch: expected ${domain}, got ${describe(doc.domain)}` };
	}
	if (doc.date !== date) {
		return { ok: false, reason: `date mismatch: expected ${date}, got ${describe(doc.date)}` };
	}
	if (!Array.isArray(doc.items)) {
		return { ok: false, reason: 'items is not an array' };
	}
	const items = [];
	const dropped = [];
	const window = briefingWindow(date);
	const n = Math.min(doc.items.length, LIMITS.maxItemsPerDomain);
	for (let index = 0; index < n; index++) {
		const result = validateItem(doc.items[index], domain, window);
		if (result.reason !== undefined) {
			dropped.push({ index, reason: result.reason });
			continue;
		}
		const item = result.item;
		item.id = await itemId(item.source_url);
		items.push({ item, index });
	}
	// 超出上限的条目只记一条汇总，不逐条生成丢弃记录（Codex review #2：几万个小条目会撑爆输出）
	if (doc.items.length > n) {
		dropped.push({ index: n, reason: `too many items: ${doc.items.length - n} beyond the first ${n} ignored` });
	}
	return { ok: true, items, dropped };
}

// 科技领域内部排序：verified 在前、reported 在后，各自保持输入顺序（稳定排序）
function verifiedFirst(records) {
	return [...records].sort((a, b) => (a.item.confidence === b.item.confidence ? 0 : a.item.confidence === 'verified' ? -1 : 1));
}

function pickGeneral(worldRecords, techRecordsByDomain) {
	const world = worldRecords.filter((r) => r.item.confidence === 'verified').slice(0, LIMITS.worldGeneralMax);
	// round-robin：第一轮每个科技领域各取第 1 条，第二轮各取第 2 条……
	const queues = TECH_DOMAINS.map((d) => verifiedFirst(techRecordsByDomain[d] ?? []));
	const tech = [];
	for (let round = 0; tech.length < LIMITS.techGeneralMax; round++) {
		let tookAny = false;
		for (let i = 0; i < queues.length && tech.length < LIMITS.techGeneralMax; i++) {
			if (round < queues[i].length) {
				tech.push(queues[i][round]);
				tookAny = true;
			}
		}
		if (!tookAny) break;
	}
	let general = [...world, ...tech];
	// 字数预算：超出时从末尾逐条砍——科技排在世界之后，所以先砍到科技，再砍到世界
	const overBudget = () => general.reduce((sum, r) => sum + charLen(r.item.one_liner), 0) > LIMITS.generalCharBudget;
	while (general.length > 0 && overBudget()) {
		general = general.slice(0, general.length - 1);
	}
	return general;
}

/**
 * failuresByDomain：取数层的失败原因（与文档内容分开传入）。以前用文档上的 `error` 字段表示失败，
 * 源站 JSON 自带一个 error 字段就会被误判成取数失败，而选最新日期时又把它当正常文档——两个阶段
 * 规则不一致（Codex review 2 #6）。现在文档里的任何字段都只按文档校验。
 */
export async function buildBriefing(date, docsByDomain, failuresByDomain = {}) {
	const recordsByDomain = {};
	const missing = [];
	const dropped = [];
	for (const domain of DOMAINS) {
		const failure = failuresByDomain?.[domain];
		if (typeof failure === 'string') {
			missing.push({ domain, reason: failure.length > 200 ? `${failure.slice(0, 200)}…` : failure });
			continue;
		}
		const doc = docsByDomain?.[domain];
		if (doc === undefined || doc === null) {
			missing.push({ domain, reason: 'no data' });
			continue;
		}
		const result = await validateDomainDoc(doc, { domain, date });
		if (!result.ok) {
			missing.push({ domain, reason: result.reason });
			continue;
		}
		for (const d of result.dropped) dropped.push({ domain, index: d.index, reason: d.reason });
		recordsByDomain[domain] = result.items;
	}
	// 去重：同一规范化 source_url 当天只留第一次出现的那条（按 DOMAINS 顺序遍历）
	const seen = new Set();
	const items = [];
	for (const domain of DOMAINS) {
		for (const record of recordsByDomain[domain] ?? []) {
			if (seen.has(record.item.source_url)) {
				dropped.push({ domain, index: record.index, reason: 'duplicate source_url' });
				continue;
			}
			seen.add(record.item.source_url);
			items.push(record.item);
		}
	}
	// 只把没被去重丢弃的 record 用于 general 编排
	const keptRecordsByDomain = {};
	{
		// 按记录对象本身过滤，不能按 id：同一领域里两条同 url 的记录 id 相同，按 id 过滤会把
		// 已被去重丢弃的那条也放回 general，导致同一条播两遍（审查发现）。
		const keptItems = new Set(items);
		for (const domain of DOMAINS) {
			keptRecordsByDomain[domain] = (recordsByDomain[domain] ?? []).filter((r) => keptItems.has(r.item));
		}
	}
	const generalRecords = pickGeneral(keptRecordsByDomain.world ?? [], keptRecordsByDomain);
	const general = generalRecords.map((r) => r.item.id);
	const generalChars = generalRecords.reduce((sum, r) => sum + charLen(r.item.one_liner), 0);
	return {
		date,
		window: briefingWindow(date),
		general,
		items,
		missing,
		dropped,
		stats: { general_chars: generalChars },
	};
}
