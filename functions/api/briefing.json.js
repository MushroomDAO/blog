/**
 * GET /api/briefing.json[?date=YYYY-MM-DD] — 每日通用播报（#320）的 JSON 输出，
 * 内容与 MCP 工具 get_daily_briefing 相同。缺省为最新一期。
 * 专题页的「今日播报相关」也从这里取。
 */
import { loadBriefingWithMeta, secondsUntilCutoff } from '../_lib/briefing-sources.js';
import { briefingHttpPolicy } from '../_lib/briefing-http.js';

const json = (body, status, cacheControl) =>
	new Response(JSON.stringify(body), {
		status,
		headers: {
			'Content-Type': 'application/json; charset=utf-8',
			'Cache-Control': cacheControl,
			'Access-Control-Allow-Origin': '*',
		},
	});

export async function onRequestGet({ request, env }) {
	// ?date= 显式给了空值也要交给校验报 400，不能静默变成「最新一期」（Codex review #12）
	const params = new URL(request.url).searchParams;
	const date = params.has('date') ? params.get('date') : undefined;
	try {
		const { briefing, ttl } = await loadBriefingWithMeta(env, date);
		const { status, cacheControl } = briefingHttpPolicy(briefing, ttl);
		return json(briefing, status, cacheControl);
	} catch (err) {
		if (err instanceof RangeError) return json({ error: err.message }, 400, `public, max-age=${Math.min(60, secondsUntilCutoff())}`);
		return json({ error: 'briefing unavailable' }, 500, 'no-store');
	}
}
