/**
 * /briefing/ 与 /briefing/YYYY-MM-DD/ — 每日通用播报页面（#320）。
 *
 * 播报数据是运行时从各 Grok bot 源站取的，没法静态构建。做法：取 Astro 构建的外壳页
 * /briefing-shell/（带站点页头页脚和样式），用 HTMLRewriter 把服务端渲染好的内容注入
 * #briefing-root，同时改写 title / description / canonical，去掉外壳的 noindex。
 * 搜索引擎和 AI 爬虫直接拿到内容，不依赖客户端 JS。
 *
 * 外壳页取不到、或者取到的不是外壳（例如 Pages 的回退把首页当 200 返回）时，改用一个自带
 * 内容的极简页面，不把错误页或首页当成功的播报发出去（Codex review #9）。
 */
import { loadBriefingWithMeta, secondsUntilCutoff, shiftDate, windowClosed } from '../_lib/briefing-sources.js';
import { briefingHttpPolicy } from '../_lib/briefing-http.js';
import { escapeHtml, renderBriefingHtml, renderBriefingTitle } from '../_lib/briefing-render.js';

const DATE_PATH = /^(\d{4}-\d{2}-\d{2})\/?$/;
// 外壳页里必须真的有 id="briefing-root" 的元素（去掉注释后匹配开始标签）。只在注释里出现这个字符串的
// 页面会让 HTMLRewriter 什么都不替换，返回一个不含播报的无关页面（Codex review 2 #9）。
const hasShellRoot = (html) => /<[a-z][a-z0-9]*\b[^>]*\sid=["']briefing-root["'][^>]*>/i.test(html.replace(/<!--[\s\S]*?-->/g, ''));

function emptyHtml(message) {
	return `<h1>每日播报</h1><p>${escapeHtml(message)}</p><p><a href="/briefing/">最新一期</a> · <a href="/topics/">专题汇总</a></p>`;
}

function fallbackPage({ title, description, canonical, body }) {
	return `<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${escapeHtml(title)}</title><meta name="description" content="${escapeHtml(description)}"><link rel="canonical" href="${escapeHtml(canonical)}">
<style>:root{--accent:#2337ff;--gray:96,115,159;--gray-light:229,233,240;--gray-dark:34,41,57;--surface:255,255,255}body{font-family:system-ui,sans-serif;margin:0;background:#fff}main{max-width:860px;margin:0 auto;padding:1.5em 1em}</style>
</head><body><main>${body}</main></body></html>`;
}

export async function onRequestGet({ request, env, params }) {
	const url = new URL(request.url);
	const rest = (Array.isArray(params.path) ? params.path.join('/') : params.path || '').replace(/^\/+/, '');
	let date;
	if (rest !== '') {
		const m = rest.match(DATE_PATH);
		if (!m) return new Response('Not found', { status: 404 });
		date = m[1];
	}
	// 统一带尾斜杠
	const wantPath = `/briefing/${date ? `${date}/` : ''}`;
	if (url.pathname !== wantPath) return Response.redirect(`${url.origin}${wantPath}`, 301);

	let briefing;
	let ttl;
	try {
		({ briefing, ttl } = await loadBriefingWithMeta(env, date));
	} catch (err) {
		// 日期非法或这一期窗口还没结束（北京时间当天 08:00 前）
		if (err instanceof RangeError) {
			const maxAge = Math.min(60, secondsUntilCutoff());
			return new Response('Not found', { status: 404, headers: { 'Cache-Control': `public, max-age=${maxAge}` } });
		}
		throw err;
	}

	let { status, cacheControl } = briefingHttpPolicy(briefing, ttl);
	let title = '每日播报 · Daily Briefing';
	let body;
	if (!briefing.date) {
		body = emptyHtml(
			briefing.degraded ? '源站暂时无法访问，请稍后再试。' : '暂时还没有可用的播报：各领域源站都没有数据。',
		);
		if (status === 200) status = 404;
	} else {
		const prevDate = shiftDate(briefing.date, -1);
		// 「下一期」只在那一期窗口已经结束时给出，和最新一期的发现规则一致（Codex review 2 #7）
		const next = shiftDate(briefing.date, 1);
		const nextDate = windowClosed(next) ? next : undefined;
		body = renderBriefingHtml(briefing, { prevDate, nextDate });
		title = renderBriefingTitle(briefing);
		// 指定日期、确认没有任何条目（不是临时故障）：404，爬虫不收录空页，页面仍给人看缺席原因
		if (date && briefing.items.length === 0 && status === 200) status = 404;
	}

	const canonical = `${url.origin}${wantPath}`;
	const description = briefing.date
		? `${briefing.date} 每日播报：世界要闻、AI 编程 Agent、本地大模型、Agent、以太坊，每条一句话加原文链接。`
		: '每日播报：世界要闻与 AI、以太坊领域的一句话新闻。';

	const headers = new Headers({ 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': cacheControl });

	let shellText = null;
	try {
		const shell = await env.ASSETS.fetch(new URL('/briefing-shell/', url.origin));
		const ct = shell.headers.get('Content-Type') || '';
		if (shell.ok && ct.includes('text/html')) {
			const text = await shell.text();
			if (hasShellRoot(text)) shellText = text;
		}
	} catch {
		/* 落到自带内容的极简页面 */
	}
	if (shellText === null) {
		return new Response(fallbackPage({ title, description, canonical, body }), { status, headers });
	}

	const setAttr = (attr, value) => ({ element: (el) => el.setAttribute(attr, value) });
	const rewritten = new HTMLRewriter()
		.on('title', { element: (el) => el.setInnerContent(title) })
		.on('meta[name="robots"]', { element: (el) => el.remove() })
		.on('meta[name="description"]', setAttr('content', description))
		.on('meta[property="og:title"]', setAttr('content', title))
		.on('meta[property="og:description"]', setAttr('content', description))
		.on('meta[property="og:url"]', setAttr('content', canonical))
		.on('meta[property="twitter:title"]', setAttr('content', title))
		.on('meta[property="twitter:description"]', setAttr('content', description))
		.on('meta[property="twitter:url"]', setAttr('content', canonical))
		.on('link[rel="canonical"]', setAttr('href', canonical))
		.on('#briefing-root', { element: (el) => el.setInnerContent(body, { html: true }) })
		// 用的是新建的 Response，不会带上外壳页静态资源的 ETag / Last-Modified（Codex review #10）
		.transform(new Response(shellText, { headers }));

	return new Response(rewritten.body, { status, headers });
}
