// 文章末尾「相关文章」的打分。
//
// 旧算法「同分类 +2、每个共享标签 +1」的问题（2026-11-30 实测）：全站 1057 篇里 565 篇是
// Tech-News，分类分压过了标签分，像素画文章推荐出来的是三篇 AI 视频文章；标签也没有归一，
// "Game Development" 和 "game development" 算两个。读者看到不相关的推荐不会点，
// 站点每次访问只看 1.07 页。
//
// 新算法：
//   - 标签小写归一，按 IDF 加权：越稀有的共享标签越说明两篇讲的是同一件事，
//     "开源""AI" 这种几百篇都有的标签几乎不加分。
//   - slug 里的英文词同样按 IDF 加权（补没打好标签的文章；slug 是英文关键词串）。
//   - 同分类只做很小的加成，用于打破平局。
//   - 同分最近的优先。

type PostLike = { id: string; data: { tags?: string[]; category?: string; pubDate: Date } };

const SLUG_STOPWORDS = new Set([
	'the', 'and', 'for', 'with', 'how', 'what', 'why', 'guide', 'open', 'source', 'opensource', 'analysis', 'review',
	'model', 'models', 'tool', 'tools', 'your', 'from', 'into', 'new', 'via', 'using', 'based', 'free', 'local',
	'agent', 'agents', 'llm', 'app', 'system', 'platform', 'framework', 'setup', 'native', 'first', 'teardown',
	'2025', '2026', 'v2', 'v3',
]);

function normTags(post: PostLike): string[] {
	return [...new Set((post.data.tags ?? []).map((t) => t.trim().toLowerCase()).filter(Boolean))];
}

function slugTokens(post: PostLike): string[] {
	return [...new Set(post.id.toLowerCase().split(/[^a-z0-9]+/).filter((w) => w.length >= 3 && !SLUG_STOPWORDS.has(w)))];
}

type Index = {
	tagIdf: Map<string, number>;
	slugIdf: Map<string, number>;
	tags: Map<string, string[]>;
	slugs: Map<string, string[]>;
};

let cached: { posts: PostLike[]; index: Index } | null = null;

function buildIndex(posts: PostLike[]): Index {
	const n = posts.length;
	const tagDf = new Map<string, number>();
	const slugDf = new Map<string, number>();
	const tags = new Map<string, string[]>();
	const slugs = new Map<string, string[]>();
	for (const p of posts) {
		const t = normTags(p);
		const s = slugTokens(p);
		tags.set(p.id, t);
		slugs.set(p.id, s);
		for (const x of t) tagDf.set(x, (tagDf.get(x) ?? 0) + 1);
		for (const x of s) slugDf.set(x, (slugDf.get(x) ?? 0) + 1);
	}
	const idf = (df: Map<string, number>) =>
		new Map([...df].map(([k, v]) => [k, v <= 1 ? 0 : Math.log(n / v)])); // 只出现一次的词匹配不到别人，记 0
	return { tagIdf: idf(tagDf), slugIdf: idf(slugDf), tags, slugs };
}

function getIndex(posts: PostLike[]): Index {
	// getCollection 每次调用可能返回新数组，按长度+首尾 id 判断是不是同一批文章，
	// 避免构建 1000 多个页面时每页都重建一次索引。
	const key = (ps: PostLike[]) => `${ps.length}:${ps[0]?.id}:${ps[ps.length - 1]?.id}`;
	if (!cached || key(cached.posts) !== key(posts)) cached = { posts, index: buildIndex(posts) };
	return cached.index;
}

export function relatedScore(a: PostLike, b: PostLike, index: Index): number {
	const at = index.tags.get(a.id) ?? normTags(a);
	const bt = new Set(index.tags.get(b.id) ?? normTags(b));
	const as = index.slugs.get(a.id) ?? slugTokens(a);
	const bs = new Set(index.slugs.get(b.id) ?? slugTokens(b));
	let score = 0;
	for (const t of at) if (bt.has(t)) score += index.tagIdf.get(t) ?? 0;
	for (const w of as) if (bs.has(w)) score += 0.6 * (index.slugIdf.get(w) ?? 0);
	if (a.data.category && a.data.category === b.data.category) score += 0.3;
	return score;
}

/**
 * 返回最相关的 limit 篇。相关度太低（只靠分类加成）的不凑数，
 * 不足 limit 篇时由调用方决定是否补「专题」入口。
 */
export function getRelatedPosts<T extends PostLike>(current: PostLike, allPosts: T[], limit = 3): T[] {
	const index = getIndex(allPosts);
	const MIN_SCORE = 1.5; // 约等于至少共享一个中等稀有度的标签
	return allPosts
		.filter((p) => p.id !== current.id)
		.map((p) => ({ p, s: relatedScore(current, p, index) }))
		.filter((x) => x.s >= MIN_SCORE)
		.sort((x, y) => y.s - x.s || y.p.data.pubDate.valueOf() - x.p.data.pubDate.valueOf())
		.slice(0, limit)
		.map((x) => x.p);
}
