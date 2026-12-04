/**
 * /api/briefing.json 和 /briefing/ 页面共用的 HTTP 决策：状态码和缓存时长（Codex review #6）。
 * - 有源站临时故障且一条数据都没有 → 503，不缓存（不是「这一期不存在」）。
 * - 有源站临时故障但有数据 → 200，短缓存 60s，源站恢复后很快补齐。
 * - 无临时故障：过去的日期 1 小时，今天和最新一期 5 分钟。
 */
import { todayInBeijing } from './briefing-sources.js';

export function briefingHttpPolicy(briefing, requestedDate, now = Date.now()) {
	const empty = !briefing.date || briefing.items.length === 0;
	if (briefing.degraded && empty) return { status: 503, cacheControl: 'no-store' };
	if (briefing.degraded) return { status: 200, cacheControl: 'public, max-age=60' };
	const past = requestedDate && requestedDate < todayInBeijing(now);
	return { status: 200, cacheControl: `public, max-age=${past ? 3600 : 300}` };
}
