import assert from 'node:assert/strict';
import { test } from 'node:test';
import { briefingHttpPolicy } from './briefing-http.js';

const NOW = Date.parse('2026-12-04T02:00:00Z');
const b = (o) => ({ date: '2026-12-03', items: [{}], degraded: false, ...o });

test('全部临时故障且无数据 → 503 不缓存；有数据但降级 → 短缓存', () => {
	assert.deepEqual(briefingHttpPolicy(b({ degraded: true, items: [] }), '2026-12-03', NOW), { status: 503, cacheControl: 'no-store' });
	assert.deepEqual(briefingHttpPolicy(b({ degraded: true, date: null, items: [] }), undefined, NOW), { status: 503, cacheControl: 'no-store' });
	assert.equal(briefingHttpPolicy(b({ degraded: true }), '2026-12-03', NOW).cacheControl, 'public, max-age=60');
});

test('无故障：过去日期 1 小时，今天和最新 5 分钟', () => {
	assert.equal(briefingHttpPolicy(b(), '2026-12-03', NOW).cacheControl, 'public, max-age=3600');
	assert.equal(briefingHttpPolicy(b({ date: '2026-12-04' }), '2026-12-04', NOW).cacheControl, 'public, max-age=300');
	assert.equal(briefingHttpPolicy(b(), undefined, NOW).cacheControl, 'public, max-age=300');
});
