import { getCollection } from 'astro:content';
import { HUBS, postMatchesHub } from '../data/topics';

export async function GET(context) {
	const posts = await getCollection('blog');
	const site = context.site.toString().replace(/\/$/, '');

	const staticLastmod = '2026-04-01T00:00:00.000Z';
	const staticPages = [
		{ path: '', priority: '1.0', changefreq: 'daily' },
		{ path: '/about', priority: '0.6', changefreq: 'monthly' },
		{ path: '/blog', priority: '0.9', changefreq: 'daily' },
	].map(({ path, priority, changefreq }) => `  <url>
    <loc>${site}${path}/</loc>
    <lastmod>${staticLastmod}</lastmod>
    <changefreq>${changefreq}</changefreq>
    <priority>${priority}</priority>
  </url>`);

	// 专题页：lastmod 取专题内最新一篇文章的日期，新文章入专题时搜索引擎能感知到更新
	const newest = (list) => list.reduce((m, p) => Math.max(m, (p.data.updatedDate || p.data.pubDate).valueOf()), 0);
	const topicEntries = [
		{ path: '/topics/', lastmod: newest(posts), priority: '0.9' },
		...HUBS.map((hub) => ({ path: `/topics/${hub.slug}/`, lastmod: newest(posts.filter((p) => postMatchesHub(p, hub))), priority: '0.9' })),
	].map(({ path, lastmod, priority }) => `  <url>
    <loc>${site}${path}</loc>
    <lastmod>${new Date(lastmod || Date.now()).toISOString()}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>${priority}</priority>
  </url>`);

	const blogEntries = posts
		.sort((a, b) => b.data.pubDate.valueOf() - a.data.pubDate.valueOf())
		.map((post) => {
			const lastmod = (post.data.updatedDate || post.data.pubDate).toISOString();
			return `  <url>
    <loc>${site}/blog/${post.id}/</loc>
    <lastmod>${lastmod}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.7</priority>
  </url>`;
		});

	const xml = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${[...staticPages, ...topicEntries, ...blogEntries].join('\n')}
</urlset>`;

	return new Response(xml, {
		headers: { 'Content-Type': 'application/xml; charset=utf-8' },
	});
}
