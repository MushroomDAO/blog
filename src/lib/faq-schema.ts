// 从渲染后的文章 HTML 里抽出 FAQ，生成 schema.org FAQPage 结构化数据。
//
// 2026-11-30 体检：361 篇文章正文里已经写了 FAQ，但页面从未输出 FAQPage schema——
// AI 引擎和 Bing 读不到这层结构。这里在模板层统一抽取，老文章不用逐篇改。
//
// 识别规则（和 scripts/geo-lint.mjs、docs/TEMPLATE.md 的约定一致）：
//   - 区块：文本含「常见问题」或「FAQ」的 <h2>，直到下一个 <h2>。
//   - 问题写法一：<h3>问题</h3> + 后续段落为答案。
//   - 问题写法二：<p><strong>Q: 问题</strong> ... A: 答案</p>（Q/A 同段或分段均可）。

export type FaqPair = { question: string; answer: string };

function stripTags(html: string): string {
	return html
		.replace(/<[^>]+>/g, ' ')
		.replace(/&nbsp;/g, ' ')
		.replace(/&amp;/g, '&')
		.replace(/&lt;/g, '<')
		.replace(/&gt;/g, '>')
		.replace(/&quot;/g, '"')
		.replace(/&#39;|&#x27;/g, "'")
		.replace(/&#x([0-9a-f]+);/gi, (_, h) => String.fromCodePoint(parseInt(h, 16)))
		.replace(/&#(\d+);/g, (_, d) => String.fromCodePoint(Number(d)))
		.replace(/\s+/g, ' ')
		.trim();
}

function faqSections(html: string): string[] {
	const out: string[] = [];
	const h2re = /<h2\b[^>]*>([\s\S]*?)<\/h2>/gi;
	const heads: Array<{ start: number; end: number; text: string }> = [];
	for (let m = h2re.exec(html); m; m = h2re.exec(html)) {
		heads.push({ start: m.index, end: m.index + m[0].length, text: stripTags(m[1]) });
	}
	heads.forEach((h, i) => {
		if (!/常见问题|FAQ/i.test(h.text)) return;
		const stop = i + 1 < heads.length ? heads[i + 1].start : html.length;
		// FAQ 常是中文部分的最后一节：后面紧跟版权块（blockquote）、分隔线和 <!--EN-->，
		// 或者 298 篇都有的斜体签名行「*Mycelium Protocol — …*」；下一个 <h2> 已经在英文正文里。不在这里截断，最后一问的答案会吞进版权声明和英文内容。
		let sec = html.slice(h.end, stop);
		const cut = sec.search(/<!--EN-->|<hr\b|<blockquote\b|<p><em>Mycelium Protocol —/i);
		if (cut >= 0) sec = sec.slice(0, cut);
		out.push(sec);
	});
	return out;
}

function fromH3(section: string): FaqPair[] {
	const pairs: FaqPair[] = [];
	const parts = section.split(/<h3\b[^>]*>/i).slice(1);
	for (const part of parts) {
		const close = part.search(/<\/h3>/i);
		if (close < 0) continue;
		const question = stripTags(part.slice(0, close)).replace(/^(FAQ|Q)\s*[:：]\s*/i, '');
		const answer = stripTags(part.slice(close + 5));
		if (question && answer) pairs.push({ question, answer });
	}
	return pairs;
}

function fromBoldQ(section: string): FaqPair[] {
	// 按段落切：stripTags 会把段内换行压成空格，Q 和 A 写在同一段时靠正则拆开
	const paras = section
		.split(/<\/p>/i)
		.map((p) => stripTags(p))
		.filter(Boolean);
	const pairs: FaqPair[] = [];
	let q: string | null = null;
	let a: string[] = [];
	const flush = () => {
		if (q && a.length) pairs.push({ question: q, answer: a.join(' ') });
		q = null;
		a = [];
	};
	for (const p of paras) {
		const m = p.match(/^Q\s*\d*\s*[:：.]\s*(.+?)(?:\s+A\s*[:：]\s*(.*))?$/);
		if (m) {
			flush();
			q = m[1].trim();
			if (m[2]) a.push(m[2].trim());
			continue;
		}
		if (q) a.push(p.replace(/^A\s*[:：]\s*/, ''));
	}
	flush();
	return pairs;
}

const MAX_ANSWER = 600;

export function extractFaq(html: string, limit = 10): FaqPair[] {
	const all: FaqPair[] = [];
	for (const sec of faqSections(html)) {
		const h3 = fromH3(sec);
		all.push(...(h3.length ? h3 : fromBoldQ(sec)));
	}
	const seen = new Set<string>();
	return all
		.filter((p) => !seen.has(p.question) && (seen.add(p.question), true))
		.slice(0, limit)
		.map((p) => ({
			question: p.question,
			answer: p.answer.length > MAX_ANSWER ? `${p.answer.slice(0, MAX_ANSWER)}…` : p.answer,
		}));
}

/** 给 <script type="application/ld+json" set:html> 用：转义 <，防止正文里的 </script> 提前闭合标签 */
export function jsonLdString(obj: unknown): string {
	return JSON.stringify(obj).replace(/</g, '\\u003c');
}

export function faqPageJsonLd(pairs: FaqPair[], url?: string): Record<string, unknown> | null {
	if (pairs.length === 0) return null;
	return {
		'@context': 'https://schema.org',
		'@type': 'FAQPage',
		...(url ? { '@id': `${url}#faq` } : {}),
		mainEntity: pairs.map((p) => ({
			'@type': 'Question',
			name: p.question,
			acceptedAnswer: { '@type': 'Answer', text: p.answer },
		})),
	};
}
