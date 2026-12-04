// 专题汇总（/topics/）的数据源。
//
// 两类入口：
//   - daily：站内已有的四条日更栏目（边缘代理路由，内容不在本仓库的 blog collection 里），只做导航。
//   - hub：按标签/slug 关键词从 blog collection 自动聚合的常青专题页，主攻搜索与 AI 引用。
//     2026-11-30 按历史流量 + 标签热度选出前三：AI 编程 Agent、本地大模型、AI 视频生成。
//
// 新文章只要打了 matchTags 里的标签就会自动进入对应专题，不需要手工维护列表。

export type DailyEntry = {
	kind: 'daily';
	slug: string;
	/** 首页专题条用的短名（沿用页脚原有叫法） */
	label: string;
	icon: string;
	title: string;
	titleEn: string;
	description: string;
	descriptionEn: string;
	href: string;
};

export type FaqItem = { q: string; a: string; qEn: string; aEn: string };

export type TopicHub = {
	kind: 'hub';
	slug: string;
	icon: string;
	title: string;
	titleEn: string;
	description: string;
	descriptionEn: string;
	/** 页首「一句话结论」：AI 引擎大多引用页面前 30% 的内容 */
	summary: string;
	summaryEn: string;
	/** 小写比较；文章任一标签命中即归入。已包含每日播报（#320）固定词表里对应领域的标签 */
	matchTags: string[];
	/** slug 片段命中也归入（补漏没打标签的文章） */
	matchSlug: string[];
	/** 置顶必读：历史流量最高的几篇（slug 不存在时自动忽略） */
	featured: string[];
	faq: FaqItem[];
};

export const DAILIES: DailyEntry[] = [
	{
		kind: 'daily',
		slug: 'ethereum',
		label: 'Ethereum Daily',
		icon: '⟠',
		title: '以太坊研究日报',
		titleEn: 'Ethereum Research Daily',
		description: '按日收录以太坊协议、研究和生态的重要动态，每条附来源和日期。',
		descriptionEn: 'Daily notes on Ethereum protocol, research and ecosystem changes, each with source and date.',
		href: '/ethereum/',
	},
	{
		kind: 'daily',
		slug: 'agent',
		label: 'Agent Daily',
		icon: '🤖',
		title: 'Agent 开发日报',
		titleEn: 'Agent Research Digest',
		description: '按日收录 AI Agent 开发相关的模型、框架、协议、评测与社区动态，含周报。',
		descriptionEn: 'Daily AI agent development digest: models, frameworks, protocols, evals and community news, plus weekly reports.',
		href: '/agent/',
	},
	{
		kind: 'daily',
		slug: 'jidan',
		label: 'Jidan Daily',
		icon: '🥚',
		title: '每日 AI 羊毛与鸡蛋',
		titleEn: 'Daily AI Freebies and Deals',
		description: '按日收录 AI 领域的免费额度、试用（羊毛）和折扣、优惠码（鸡蛋）。',
		descriptionEn: 'Daily AI freebies (free credits, trials, quota resets) and deals (discounts, promo codes).',
		href: '/jidan/',
	},
	{
		kind: 'daily',
		slug: 'topic',
		label: 'Topic Research',
		icon: '📑',
		title: '专题研究',
		titleEn: 'Topic Research',
		description: '深度专题研究报告（需登录访问）。',
		descriptionEn: 'In-depth topic research reports (sign-in required).',
		href: '/topic/',
	},
];

export const HUBS: TopicHub[] = [
	{
		kind: 'hub',
		slug: 'ai-coding-agents',
		icon: '🧑‍💻',
		title: 'AI 编程 Agent 专题：Claude Code、Codex、MCP 与 Skills',
		titleEn: 'AI Coding Agents: Claude Code, Codex, MCP and Skills',
		description: 'Claude Code、Codex、Cursor 等 AI 编程 Agent 的实测、工作流、MCP 工具与 Agent Skills 汇总，持续更新。',
		descriptionEn: 'Hands-on reviews and workflows for Claude Code, Codex, Cursor and other AI coding agents, plus MCP tools and Agent Skills. Continuously updated.',
		summary:
			'本专题收录本站所有关于 AI 编程 Agent 的实测与分析：Claude Code、Codex、Cursor 等工具怎么选、怎么组合，MCP 服务器和 Agent Skills 怎么扩展它们的能力，以及多 Agent 并行开发的真实工作流。每篇都基于一手仓库或官方文档，标出了限制和适用场景。',
		summaryEn:
			'This hub collects every hands-on review and analysis of AI coding agents on this site: how to choose and combine Claude Code, Codex and Cursor, how MCP servers and Agent Skills extend them, and real multi-agent development workflows. Each article is grounded in the original repo or official docs and states its limits.',
		matchTags: [
			'claude code', 'claude-code', 'claudecode', 'codex', 'codex skill', 'cursor', 'ai编程', 'ai coding',
			'coding agent', 'coding-agent', '编程agent', 'mcp', 'agent skills', 'agent-skills', 'agent技能', 'harness',
		],
		matchSlug: ['claude-code', 'codex', 'coding-agent', 'mcp-'],
		featured: [
			'superset-parallel-coding-agent-workspace-claude-codex-opencode',
			'claude-mem-persistent-context-agent-session-memory-typescript',
			'harnessrouter-uhp-unified-agent-protocol-self-hosted-codex-claude-code',
			'browser-harness-self-healing-cdp-agent-skill-chrome-automation',
			'stanford-cs329z-ai-agent-engineering-course-curriculum-analysis',
		],
		faq: [
			{
				q: 'Claude Code 和 Codex 该选哪个？',
				a: '两者都能在终端里读写代码、跑命令。实际工作里常见做法是组合使用：一个负责实现，另一个做交叉评审。本专题里的实测文章分别给出了各自擅长的场景和额度、权限上的限制。',
				qEn: 'Should I pick Claude Code or Codex?',
				aEn: 'Both read and write code and run commands from the terminal. A common real-world pattern is to combine them: one implements, the other cross-reviews. The hands-on articles in this hub describe where each one is strongest and their quota and permission limits.',
			},
			{
				q: 'MCP 是什么，和 Agent Skills 有什么区别？',
				a: 'MCP（Model Context Protocol）是让 Agent 调用外部工具和数据源的标准协议，像给 Agent 接 USB 设备；Agent Skills 是一份可按需加载的说明书和脚本，教 Agent 用特定流程完成某类任务。前者扩展「能做什么」，后者规范「怎么做」。',
				qEn: 'What is MCP, and how is it different from Agent Skills?',
				aEn: 'MCP (Model Context Protocol) is a standard protocol for agents to call external tools and data sources, like plugging USB devices into an agent. Agent Skills are on-demand instructions and scripts that teach an agent a specific workflow. MCP extends what an agent can do; skills define how it does it.',
			},
			{
				q: '多个编程 Agent 能同时并行开发吗？',
				a: '可以，常见做法是给每个 Agent 一个独立的 git worktree，避免互相覆盖文件，再由人或调度 Agent 合并结果。专题里有并行工作区和统一调度协议的实测。',
				qEn: 'Can several coding agents work in parallel?',
				aEn: 'Yes. The usual approach gives each agent its own git worktree so they do not overwrite each other, then a human or an orchestrating agent merges the results. This hub includes hands-on tests of parallel workspaces and unified orchestration protocols.',
			},
		],
	},
	{
		kind: 'hub',
		slug: 'local-llm',
		icon: '💻',
		title: '本地大模型专题：Mac / Apple Silicon 本地部署与选型',
		titleEn: 'Local LLMs: Running Models on Mac and Apple Silicon',
		description: '在 Mac 和个人电脑上本地运行大模型：MLX、llama.cpp、GGUF 量化、内存与选型指南，以及值得跑的开源模型实测。',
		descriptionEn: 'Running LLMs locally on Mac and personal computers: MLX, llama.cpp, GGUF quantization, memory sizing and hands-on tests of open models.',
		summary:
			'本专题汇总在个人电脑上本地运行大模型的全部实测，以 Mac / Apple Silicon 为主：多大内存能跑多大的模型、MLX 和 llama.cpp 怎么选、GGUF 量化掉多少质量，以及每个新开源模型在消费级硬件上到底跑不跑得动。数据不出本机，是隐私敏感场景的首选。',
		summaryEn:
			'This hub gathers every hands-on test of running LLMs on personal computers, with a focus on Mac and Apple Silicon: how much memory runs which model size, MLX versus llama.cpp, how much quality GGUF quantization costs, and whether each new open model actually runs on consumer hardware. Data never leaves your machine.',
		matchTags: [
			'apple silicon', 'apple-silicon', 'mlx', '本地推理', '本地大模型', '本地llm', '本地模型', 'local-ai', 'local ai', 'gguf',
			'llama.cpp', 'llama-cpp', 'ollama', '量化', 'quantization', 'local llm', 'lm studio', 'lm-studio',
		],
		matchSlug: ['mlx', 'apple-silicon', 'local-llm', 'gguf', 'llama-cpp', 'ollama', 'm1-max', 'm4-max'],
		featured: [
			'm1-max-64gb-local-ai-model-selection-memory-guide',
			'virtual-ai-infra-team-local-llm-self-upgrade-dflash2-mac',
		],
		faq: [
			{
				q: '16GB / 32GB / 64GB 内存的 Mac 分别能跑多大的模型？',
				a: '粗略估算：4-bit 量化后每 10 亿参数约占 0.6GB 内存，还要给系统和上下文留余量。16GB 适合 7B–8B，32GB 可到 14B–30B（含 MoE），64GB 可跑 70B 级 4-bit。具体模型的实测数字见专题内的选型指南。',
				qEn: 'How large a model can a 16GB, 32GB or 64GB Mac run?',
				aEn: 'Rule of thumb: at 4-bit quantization each billion parameters takes about 0.6GB, plus headroom for the OS and context. 16GB suits 7B–8B, 32GB reaches 14B–30B (including MoE), and 64GB can run 70B-class models at 4-bit. See the selection guides in this hub for measured numbers.',
			},
			{
				q: 'MLX 和 llama.cpp 该用哪个？',
				a: 'MLX 是 Apple 官方为 Apple Silicon 做的框架，对统一内存优化好，新模型的 Mac 适配常常最先出现在 MLX 社区；llama.cpp 跨平台、GGUF 生态最大、工具链（Ollama、LM Studio）最成熟。只在 Mac 上用可以优先试 MLX，需要跨平台就选 llama.cpp。',
				qEn: 'Should I use MLX or llama.cpp?',
				aEn: 'MLX is Apple’s own framework for Apple Silicon, optimized for unified memory, and new models often get Mac support in the MLX community first. llama.cpp is cross-platform with the largest GGUF ecosystem and the most mature tooling (Ollama, LM Studio). Mac-only users can try MLX first; pick llama.cpp for cross-platform needs.',
			},
			{
				q: '本地模型能替代云端大模型吗？',
				a: '日常问答、摘要、翻译、隐私敏感的文档处理，中等规模本地模型已经够用；长链路编程 Agent 和复杂推理目前仍是云端顶级模型更稳。实用做法是按数据敏感度分流：敏感数据走本地，公开数据走云端。',
				qEn: 'Can local models replace cloud LLMs?',
				aEn: 'For everyday Q&A, summarization, translation and privacy-sensitive documents, mid-size local models are already good enough. Long-horizon coding agents and complex reasoning are still more reliable on top cloud models. A practical approach routes by data sensitivity: sensitive data stays local, public data can go to the cloud.',
			},
		],
	},
	{
		kind: 'hub',
		slug: 'ai-video-generation',
		icon: '🎬',
		title: 'AI 视频生成专题：开源模型、工作流与本地部署',
		titleEn: 'AI Video Generation: Open Models, Workflows and Local Deployment',
		description: '开源 AI 视频生成模型的实测与解读：长视频、加速方案、ComfyUI 工作流、硬件需求与许可证，持续更新。',
		descriptionEn: 'Hands-on tests and analysis of open-source AI video generation models: long video, speedups, ComfyUI workflows, hardware needs and licenses. Continuously updated.',
		summary:
			'本专题汇总本站对开源 AI 视频生成的全部实测与解读：各家模型能生成多长、多清晰的视频，需要多大显存，有哪些加速方案，许可证能否商用，以及怎么用 ComfyUI 和 Agent 把生成流程工程化。每篇都区分了官方宣称和可复现的结果。',
		summaryEn:
			'This hub gathers every hands-on test and analysis of open-source AI video generation on this site: how long and how sharp each model’s videos are, how much VRAM they need, which speedups exist, whether licenses allow commercial use, and how to engineer generation pipelines with ComfyUI and agents. Each article separates vendor claims from reproducible results.',
		matchTags: [
			'视频生成', 'ai视频', 'video generation', 'video-generation', '文生视频', '图生视频', 'text-to-video',
			'视频制作', 'video', '视频扩散', 'video diffusion',
		],
		matchSlug: ['video-generation', 'video-diffusion', 'framepack', 'text-to-video', 'wan2', 'ltx-video', 'hunyuanvideo'],
		featured: [
			'magi-2-preview-sand-ai-114b-moe-video-generation-analysis',
			'framepack-lllyasviel-long-video-diffusion-guide',
			'minimax-h3-comfyui-open-source-video-generation-engineering-guide',
			'minimax-h3-accelerated-fasth3-sol-h3-vdn-pdd-lightx2v-five-open-source-speedups',
		],
		faq: [
			{
				q: '开源视频生成模型能在本地显卡上跑吗？',
				a: '部分可以。轻量模型和经过蒸馏、量化的版本能在 12–24GB 显存的消费级显卡上跑短视频；百亿参数以上的模型通常需要数据中心级显卡或多卡。每篇实测文章都写明了官方给出的显存需求。',
				qEn: 'Can open-source video generation models run on a local GPU?',
				aEn: 'Some can. Lightweight models and distilled or quantized variants run short clips on 12–24GB consumer GPUs; models above roughly ten billion parameters usually need data-center or multi-GPU setups. Each hands-on article states the officially published VRAM requirements.',
			},
			{
				q: '开源视频模型生成的内容可以商用吗？',
				a: '要看各模型的许可证：有的是 Apache 2.0 可直接商用，有的限制年收入或只允许非商业使用。专题内每篇文章都单独核对了许可证条款，商用前请以模型仓库的 LICENSE 为准。',
				qEn: 'Can I use output from open video models commercially?',
				aEn: 'It depends on each model’s license: some are Apache 2.0 and allow commercial use, others cap annual revenue or are non-commercial only. Every article in this hub checks the license terms individually; always confirm against the LICENSE in the model repository before commercial use.',
			},
			{
				q: '怎么让 AI 生成更长、更连贯的视频？',
				a: '常见思路有三种：分段生成再拼接并保持首尾帧一致、使用专门为长视频设计的模型（如逐帧打包上下文的方案）、以及用 Agent 编排分镜脚本后批量生成。专题里有这几类方案的对比和实测。',
				qEn: 'How do I generate longer, more coherent AI videos?',
				aEn: 'Three common approaches: generate segments and stitch them while keeping boundary frames consistent, use models designed for long video (such as frame-packing context schemes), or let an agent orchestrate a storyboard and generate in batches. This hub compares and tests these approaches.',
			},
		],
	},
];

/** 首页和 /topics/ 入口的展示顺序：先常青专题，再日更栏目 */
export const ALL_TOPIC_ENTRIES: Array<DailyEntry | TopicHub> = [...HUBS, ...DAILIES];

export function topicHref(entry: DailyEntry | TopicHub): string {
	return entry.kind === 'daily' ? entry.href : `/topics/${entry.slug}/`;
}

type PostLike = { id: string; data: { tags?: string[] } };

export function postMatchesHub(post: PostLike, hub: TopicHub): boolean {
	const tags = (post.data.tags ?? []).map((t) => t.trim().toLowerCase());
	if (tags.some((t) => hub.matchTags.includes(t))) return true;
	return hub.matchSlug.some((frag) => post.id.includes(frag));
}

export function hubsForPost(post: PostLike): TopicHub[] {
	return HUBS.filter((hub) => postMatchesHub(post, hub));
}
