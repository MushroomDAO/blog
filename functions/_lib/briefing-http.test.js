import assert from 'node:assert/strict';
import { test } from 'node:test';
import { briefingHttpPolicy } from './briefing-http.js';

const b = (o) => ({ date: '2026-12-03', items: [{}], degraded: false, ...o });

test('全部临时故障且无数据 → 503 不缓存', () => {
	assert.deepEqual(briefingHttpPolicy(b({ degraded: true, items: [] }), 60), { status: 503, cacheControl: 'no-store' });
	assert.deepEqual(briefingHttpPolicy(b({ degraded: true, date: null, items: [] }), 0), { status: 503, cacheControl: 'no-store' });
});

test('其余按取数层给的 ttl 缓存；ttl 0 → no-store', () => {
	assert.deepEqual(briefingHttpPolicy(b(), 3600), { status: 200, cacheControl: 'public, max-age=3600' });
	assert.equal(briefingHttpPolicy(b({ degraded: true }), 60).cacheControl, 'public, max-age=60');
	assert.equal(briefingHttpPolicy(b({ date: null, items: [] }), 60).cacheControl, 'public, max-age=60');
	assert.equal(briefingHttpPolicy(b(), 0).cacheControl, 'no-store');
});
