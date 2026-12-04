/**
 * /api/briefing.json 和 /briefing/ 页面共用的 HTTP 决策：状态码和缓存头。
 * - 有源站临时故障且一条数据都没有 → 503，不缓存（不是「这一期不存在」）。
 * - 其余 → 200，缓存时长用取数层给的 ttl（不长于任何组成部分的新鲜期：有 404 或降级时只有 60 秒，
 *   源站补发后很快可见）。ttl 为 0 → no-store。
 */
export function briefingHttpPolicy(briefing, ttl) {
	const empty = !briefing.date || briefing.items.length === 0;
	if (briefing.degraded && empty) return { status: 503, cacheControl: 'no-store' };
	return { status: 200, cacheControl: ttl > 0 ? `public, max-age=${ttl}` : 'no-store' };
}
