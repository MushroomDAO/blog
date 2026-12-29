# Pinned static source excerpts

Commit81bfb1152cae6960b701bb1a069cf49157cef6c0. Read only; no installation, browser/extension/model/API execution. Not a security audit.

## extension/background.js

```text
18: const POSTROUTER_TAB_PATTERNS = [
19:   'https://postrouter.simplecoder.dev/*',
20:   'https://*.run.app/*',
21:   'http://localhost:3000/*',
22:   'http://127.0.0.1:3000/*',
23: ];
24: 
25: function prunePendingJobs() {
26:   const cutoff = Date.now() - PENDING_JOB_TTL_MS;
27:   for (const [tabId, job] of pendingJobs.entries()) {
28:     if (!job || typeof job.createdAt !== 'number' || job.createdAt < cutoff) {
29:       pendingJobs.delete(tabId);
30:     }
31:   }
32: }
33: 
34: function isTrustedPostRouterOrigin(rawUrl) {
35:   if (typeof rawUrl !== 'string' || !rawUrl) return false;
36:   try {
37:     const parsed = new URL(rawUrl);
38:     const host = parsed.hostname.toLowerCase();
39:     if (parsed.protocol === 'https:') {
40:       return host === 'postrouter.simplecoder.dev' || host.endsWith('.run.app');
41:     }
42:     if (parsed.protocol === 'http:') {
43:       return (host === 'localhost' || host === '127.0.0.1') && parsed.port === '3000';
44:     }
45:     return false;
46:   } catch {
```

```text
479: async function executeHandoff({ apiOrigin, token }) {
480:   prunePendingJobs();
481:   const cleanOrigin = String(apiOrigin || '').trim().replace(/\/+$/, '');
482:   if (!isAllowedOrigin(cleanOrigin)) {
483:     throw new Error('Invalid PostRouter server origin.');
484:   }
485:   const cleanToken = String(token || '').trim();
486:   if (!cleanToken.startsWith('pr_ho_') || cleanToken.length < 12 || cleanToken.length > 200) {
487:     throw new Error('Invalid handoff token format.');
488:   }
489: 
490:   // 1. Exchange single-use token atomically for FillPayload + 2-min scoped mediaToken
491:   const exchangeRes = await fetchWithTimeout(
492:     `${cleanOrigin}/api/extension/handoffs/exchange`,
493:     {
494:       method: 'POST',
495:       headers: { 'Content-Type': 'application/json' },
496:       body: JSON.stringify({ token: cleanToken }),
497:       cache: 'no-store',
498:     },
499:     15000
500:   );
501:   const exchangeData = await exchangeRes.json().catch(() => ({}));
502:   if (!exchangeRes.ok || !exchangeData.payload) {
503:     throw new Error(exchangeData.error || `Token exchange failed (HTTP ${exchangeRes.status})`);
504:   }
505: 
506:   const { handoffId, payload, mediaToken, selectors } = exchangeData;
507:   if (typeof handoffId !== 'string' || typeof mediaToken !== 'string' || !mediaToken) {
508:     throw new Error('Invalid handoff response from server.');
509:   }
510: 
511:   // Persist server URL only after a valid token exchange succeeds
512:   void chrome.storage.local.set({ postrouterOrigin: cleanOrigin });
513: 
514:   // 2. Download real attached image/video bytes before opening the composer tab
515:   const { files, warnings } = await fetchAttachedMediaFiles(cleanOrigin, payload, mediaToken);
516: 
517:   // 3. Validate composer URL scheme (https only)
518:   let composerUrl = '';
519:   try {
520:     const parsed = new URL(payload.composerUrl);
521:     if (parsed.protocol !== 'https:') {
522:       throw new Error('Composer URL must use HTTPS.');
523:     }
524:     composerUrl = parsed.toString();
525:   } catch {
```

```text
1087: // ONLY after the user manually clicked Publish/Post in that tab (publishClickedAt within 2 min).
1088: chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
1089:   const candidateUrl = changeInfo?.url || (changeInfo?.status === 'complete' ? tab?.url : '');
1090:   if (!candidateUrl) return;
1091:   void (async () => {
1092:     const job = await getCaptureJob(tabId);
1093:     if (!job || job.captured || !job.publishClickedAt) return;
1094:     if (Date.now() - job.publishClickedAt > 2 * 60 * 1000) return;
1095:     const platform = job.platform || job.payload?.platform;
1096:     const resolved = resolveCapturedPostUrl(platform, candidateUrl);
1097:     if (resolved) {
1098:       await finalizePublishCapture(
1099:         tabId,
1100:         job,
1101:         resolved,
1102:         `Auto-captured after posting on ${platform}.`
```

## extension/content-filler.js

```text
3080:   function isPublishButtonTarget(target) {
3081:     if (!target || typeof target.closest !== 'function') return false;
3082:     if (target.closest('#postrouter-fill-banner')) return false;
3083:     const btn = target.closest('button, input[type="submit"], div[role="button"], a[role="button"], [data-testid="tweetButton"], [data-testid="tweetButtonInline"]');
3084:     if (!btn) return false;
3085:     const label = (
3086:       btn.getAttribute('aria-label') ||
3087:       btn.textContent ||
3088:       btn.value ||
3089:       ''
3090:     )
3091:       .replace(/\s+/g, ' ')
3092:       .trim();
3093:     if (!label || label.length > 36) return false;
3094:     if (/cancel|draft|save|discard|back|next|close|preview|delete|取消|草稿|暂存|保存|返回|下一步|关闭|预览|删除/i.test(label)) {
3095:       return false;
3096:     }
3097:     return /^(post|publish|share|submit|tweet|post now|publish now|立即发布|发布|发表|投稿|发帖|發佈|發表|發布筆記|发布笔记|发布图文|发布视频|立即投稿)$/i.test(
3098:       label
3099:     );
3100:   }
3101: 
```

## worker/index.ts

```text
1836:     // Create a real single-use 5-minute extension handoff token storing only its SHA-256 hash
1837:     if (url.pathname === '/api/extension/handoffs' && request.method === 'POST') {
1838:       if (!isSameHostOrigin(request, url)) {
1839:         return jsonResponse({ error: 'Invalid request origin.' }, 403);
1840:       }
1841:       if (!env.DB || !env.BETTER_AUTH_SECRET) {
1842:         return jsonResponse({ error: 'DB/Auth bindings are not configured.' }, 503);
1843:       }
1844:       const ctx = await getWorkerAuthedContext(request, env, url);
1845:       if (!ctx) {
1846:         return jsonResponse({ error: 'Unauthorized' }, 401);
1847:       }
1848:       let body: Record<string, unknown> = {};
1849:       try {
1850:         body = (await request.json()) as Record<string, unknown>;
```

```text
1985:       const now = new Date();
1986:       const createdAt = now.toISOString();
1987:       const expiresAt = new Date(now.getTime() + 5 * 60 * 1000).toISOString();
1988:       const handoffId = `ho_${crypto.randomUUID().replace(/-/g, '').slice(0, 16)}`;
1989: 
1990:       const fillPayload = {
```

```text
2091:       const nowIso = now.toISOString();
2092:       const mediaExpiresAt = new Date(now.getTime() + 2 * 60 * 1000).toISOString();
2093: 
2094:       await ensureWorkerHandoffSchema(env.DB);
2095:       await env.DB.prepare(
2096:         `UPDATE handoff_sessions
2097:          SET consumed_at = ?1, media_token_hash = ?2, media_expires_at = ?3
2098:          WHERE token_hash = ?4 AND consumed_at IS NULL AND expires_at > ?1`
2099:       )
2100:         .bind(nowIso, mediaTokenHash, mediaExpiresAt, tokenHash)
2101:         .run();
2102: 
2103:       const row = await env.DB.prepare(
2104:         `SELECT id, workspace_id, platform, payload_json
2105:          FROM handoff_sessions
2106:          WHERE token_hash = ?1 AND media_token_hash = ?2`
2107:       )
2108:         .bind(tokenHash, mediaTokenHash)
2109:         .first<{ id: string; workspace_id: string; platform: string | null; payload_json: string }>();
2110: 
2111:       if (!row) {
```

```text
2707:     // Horizon-inspired slim 2-pass feed curation (scoring, event deduplication, creator angles & daily briefing)
2708:     if (url.pathname === '/api/feeds/curate' && request.method === 'POST') {
2709:       if (!isSameHostOrigin(request, url)) {
2710:         return jsonResponse({ error: 'Invalid request origin.' }, 403);
2711:       }
2712:       if (!env.DB || !env.BETTER_AUTH_SECRET) {
2713:         return jsonResponse({ error: 'DB/Auth bindings are not configured.' }, 503);
2714:       }
2715:       const ctx = await getWorkerAuthedContext(request, env, url);
2716:       if (!ctx) {
2717:         return jsonResponse({ error: 'Unauthorized' }, 401);
2718:       }
```

```text
2742:       const decryptedKey = settingsRow?.api_key_encrypted
2743:         ? await decryptAiSecret(settingsRow.api_key_encrypted, env.BETTER_AUTH_SECRET)
2744:         : null;
2745:       const out = await runFeedCurationPipeline({
2746:         apiKey: decryptedKey ?? undefined,
2747:         provider,
2748:         baseUrl: settingsRow?.base_url,
2749:         model: settingsRow?.model,
2750:         input: parsed.data,
2751:       });
2752:       if (!out.ok) {
2753:         return jsonResponse({ error: out.error }, out.status, { 'cache-control': 'no-store' });
2754:       }
2755:       return jsonResponse({ ok: true, ...out.result }, 200, { 'cache-control': 'no-store' });
2756:     }
```

```text
2766:   async scheduled(controller: ScheduledController, env: Env): Promise<void> {
2767:     if (!env.DB) return;
2768: 
2769:     // Daily 03:00 UTC — Delete soft-deleted media assets past 24h grace period from R2
2770:     if (controller.cron === '0 3 * * *') {
2771:       if (!env.MEDIA_BUCKET) return;
2772:       const cutoff = new Date(Date.now() - 24 * 60 * 60 * 1000).toISOString();
2773:       const stale = await env.DB.prepare(
2774:         `SELECT id, object_key FROM media_assets
2775:          WHERE deleted_at IS NOT NULL
2776:            AND storage_deleted_at IS NULL
2777:            AND deleted_at <= ?1
2778:          LIMIT 50`
2779:       )
2780:         .bind(cutoff)
2781:         .all<{ id: string; object_key: string }>();
2782: 
2783:       const now = new Date().toISOString();
2784:       for (const item of stale.results) {
2785:         await env.MEDIA_BUCKET.delete(item.object_key);
2786:         await env.DB.prepare(
2787:           `UPDATE media_assets SET storage_deleted_at = ?1 WHERE id = ?2`
2788:         )
2789:           .bind(now, item.id)
2790:           .run();
2791:       }
2792:       return;
2793:     }
2794:   },
2795: };
2796: 
```

## src/lib/schemas.ts

```text
201:   body: string;
202:   hashtags: string[];
203:   targetUrl: string;
204:   subreddit: string;
205:   useOldReddit?: boolean;
206:   platformMeta: Record<string, string>;
207:   mediaAssetIds: string[];
208:   coverAssetId: string | null;
209:   aiDisclosureRequired: boolean;
210:   aiDisclosureConfirmed: boolean;
211:   status: VariantStatus;
212:   scheduledAt: string | null;
213:   openedAt: string | null;
214:   filledAt: string | null;
215:   publishedAt: string | null;
216:   publishedUrl: string | null;
217:   lastError: string | null;
218:   updatedAt: string;
219: }
220: 
221: export interface MasterPost {
222:   id: string;
```

```text
242:   platform: Platform;
243:   externalKey: string;
244:   externalId?: string;
245:   externalUrl?: string;
246:   title: string;
247:   excerpt: string;
248:   thumbnailUrl?: string;
249:   mediaType: MediaType | 'text';
250:   platformStatus: 'published' | 'under_review' | 'private' | 'draft';
251:   metrics: {
252:     views: number;
253:     likes: number;
254:     comments: number;
255:     shares: number;
256:   };
257:   source: ExternalPostSource;
258:   linkedVariantId: string | null;
259:   publishedAt: string;
```

## extension/manifest.json

```text
1: {
2:   "manifest_version": 3,
3:   "name": "PostRouter Open & Fill",
4:   "version": "1.0.55",
5:   "description": "Draft-only social composer helper & quick web clipper for PostRouter. Fills drafts without auto-publishing.",
6:   "icons": {
7:     "16": "icons/icon-16.png",
8:     "32": "icons/icon-32.png",
9:     "48": "icons/icon-48.png",
10:     "128": "icons/icon-128.png"
11:   },
12:   "permissions": [
13:     "storage",
14:     "activeTab",
15:     "scripting",
16:     "clipboardWrite",
17:     "contextMenus"
18:   ],
19:   "host_permissions": [
20:     "https://postrouter.simplecoder.dev/*",
21:     "https://*.run.app/*",
22:     "http://localhost:3000/*",
23:     "http://127.0.0.1:3000/*",
24:     "https://www.linkedin.com/*",
25:     "https://linkedin.com/*",
26:     "https://x.com/*",
27:     "https://twitter.com/*",
28:     "https://www.facebook.com/*",
29:     "https://facebook.com/*",
30:     "https://www.instagram.com/*",
31:     "https://instagram.com/*",
32:     "https://www.tiktok.com/*",
33:     "https://tiktok.com/*",
34:     "https://www.reddit.com/*",
35:     "https://old.reddit.com/*",
36:     "https://creator.xiaohongshu.com/*",
37:     "https://creator.rednote.com/*",
38:     "https://creator.douyin.com/*",
39:     "https://member.bilibili.com/*",
40:     "https://mp.weixin.qq.com/*"
41:   ],
42:   "optional_host_permissions": [
43:     "https://*/*"
44:   ],
45:   "background": {
46:     "service_worker": "background.js",
47:     "type": "module"
48:   },
49:   "action": {
50:     "default_title": "PostRouter Open & Fill",
51:     "default_popup": "popup.html",
52:     "default_icon": {
53:       "16": "icons/icon-16.png",
54:       "32": "icons/icon-32.png",
55:       "48": "icons/icon-48.png",
56:       "128": "icons/icon-128.png"
57:     }
58:   },
59:   "content_scripts": [
60:     {
61:       "matches": [
62:         "https://postrouter.simplecoder.dev/*",
63:         "https://*.run.app/*",
64:         "http://localhost:3000/*",
65:         "http://127.0.0.1:3000/*"
66:       ],
67:       "js": [
68:         "postrouter-bridge.js"
69:       ],
70:       "run_at": "document_idle"
71:     }
72:   ],
73:   "content_security_policy": {
74:     "extension_pages": "script-src 'self'; object-src 'self';"
75:   }
76: }
77: 
```

## wrangler.jsonc

```text
1: {
2:   "$schema": "node_modules/wrangler/config-schema.json",
3:   "name": "postrouter",
4:   "main": "worker/index.ts",
5:   "compatibility_date": "2026-12-01",
6:   "compatibility_flags": [
7:     "nodejs_compat"
8:   ],
9:   "assets": {
10:     "directory": "./dist",
11:     "binding": "ASSETS",
12:     "not_found_handling": "single-page-application",
13:     "run_worker_first": true
14:   },
15:   "d1_databases": [
16:     {
17:       "binding": "DB",
18:       "database_name": "postrouter-db",
19:       "database_id": "cf9d148d-f63a-4515-a899-92b7181e1831"
20:     }
21:   ],
22:   "r2_buckets": [
23:     {
24:       "binding": "MEDIA_BUCKET",
25:       "bucket_name": "postrouter-media"
26:     }
27:   ],
28:   "kv_namespaces": [
29:     {
30:       "binding": "SELECTORS_KV",
31:       "id": "b1dd689f79dc46858cca7f8e4ea4cf3e"
32:     }
33:   ],
34:   "triggers": {
35:     "crons": [
36:       "0 3 * * *"
37:     ]
38:   },
39:   "vars": {
40:     "APP_NAME": "PostRouter"
41:   }
42: }
43: 
```

## shared/feedCuration.ts

```text
383:   const targetLangDesc =
384:     language === 'zh'
385:       ? 'Simplified Chinese (简体中文) for "reason" and "summary"; concise tags in English or Chinese'
386:       : 'English for "reason", "summary", and "tags"';
387: 
388:   const focusBlock = focusKeywords
389:     ? `\n# Creator Focus Priorities\nPrioritize items related to: ${focusKeywords}\n`
390:     : '';
391: 
392:   const system = [
393:     `You are an editorial curator evaluating news items under the "${profile.nameEn}" profile.`,
394:     `- ${UNTRUSTED_INPUT_RULE}`,
395:     '- Base scores strictly on the supplied facts, evidence quality, and profile rubric.',
396:     `- Output language: ${targetLangDesc}.`,
397:     '',
398:     '# Evaluation Goal',
399:     profile.evaluationGoal,
400:     '',
401:     '# Scoring Rubric (0 to 10)',
402:     profile.rubric,
403:     '',
404:     '# Guidance',
405:     profile.guidance,
406:     focusBlock,
407:     '# Output Contract',
408:     'Return valid JSON only with key "items" containing one object per input index:',
409:     '{"items":[{"idx":0,"score":7.5,"reason":"<1 concise sentence>","summary":"<1 factual sentence>","tags":["tag1","tag2"]}]}',
410:   ]
411:     .filter(Boolean)
```

```text
552:   const system = [
553:     `You are a senior news editor & creator strategist preparing a concise daily briefing under the "${profile.nameEn}" lens.`,
554:     `- ${UNTRUSTED_INPUT_RULE}`,
555:     '- Distinguish confirmed facts, product launches, and data from vendor claims or speculation.',
556:     `- Write ALL output text (overview, headline, takeaway, whyNow, contentAngle) in ${targetLangDesc}.`,
557:     focusKeywords ? `- Keep the creator's focus in mind: ${focusKeywords}` : '',
558:     '',
559:     '# Task 1: Event Deduplication',
560:     'Items are ordered by score descending. Identify any groups of 2+ indices that cover the EXACT SAME real-world event, release, or announcement.',
561:     'Rules: Same company/product with different events are NOT duplicates (e.g. "Model X released" != "Model X security flaw"). When unsure, keep separate. The first index in each group is the primary item to keep.',
562:     '',
563:     '# Task 2: Top-Pick Enrichment & Daily Briefing',
564:     `Select up to ${Math.min(PASS2_MAX_HIGHLIGHTS, shortlist.length)} strongest unique stories (skipping dropped duplicate indices). For each, write:`,
565:     '- headline: crisp, non-clickbait title <= 18 words (or concise Chinese equivalent)',
```
