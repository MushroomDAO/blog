---
title: "Answer me with HTML 把 AI 回答画成图，省在哪？"
titleEn: "How Answer me with HTML turns AI answers into diagrams"
description: "用 TCP 三次握手看懂 Answer me with HTML 如何把 Markdown 稿件排成图解网页，再对照作者公开的两组计费记录，弄清输出 token 缩到八分之一，为什么账单只少了部分。"
descriptionEn: "Follow a TCP handshake from Markdown to a diagram, then compare two Claude Code setups to see why shorter output does not translate directly into savings."
wechatTitle: "让 AI 少写网页代码，图解还能画清楚吗？"
wechatDigest: "用 TCP 握手看图解怎么生成，再算一算，输出缩到八分之一，账单能省多少？"
pubDate: "2027-01-01"
updatedDate: "2027-01-01"
category: "Tech-News"
tags: ["Answer me with HTML", "Markdown", "Claude Code", "SVG", "Agent Skills"]
heroImage: "../../assets/images/answer-me-with-html-markdown-agent-skill-guide-banner.jpg"
lastPublishedAt: "2027-01-01T14:10:23Z"
---

> **一句话结论**　Answer me with HTML 让智能体写出谁给谁发了什么，再由本地命令行工具计算箭头、间距和版面。对经常解释协议和流程的人，最值得留存的是那份能逐行核对的 Markdown 稿件。

解释 TCP 三次握手时，读者常卡在最后一步。服务端已经发回了确认，客户端为什么还得再回一次？

把第二条消息拆开看就明白了。服务端既确认收到了客户端的起始序号，又送出了自己的起始序号。客户端最后那条 ACK，确认的正是后者。把三条消息画成箭头，再把两端各自的状态放在旁边，读者就能自己沿着线找答案。

[QingYunA 的 Answer me with HTML](https://github.com/QingYunA/answer-me-with-html) 用这道题演示了一种写图解的办法。下面的封面和正文图均来自项目仓库。本文只做静态资料核对，未安装或运行项目，未调用模型验证。

## 三个箭头和一张状态图，各管一个问题

![TCP 示例把握手、挥手、服务端状态和常见问题放进同一张图纸](../../assets/images/answer-me-with-html-markdown-agent-skill-guide-fig-01.jpg)

打开[示例源稿](https://github.com/QingYunA/answer-me-with-html/blob/0cb929d89232ab64a70c96620410f026a43b087a/examples/tcp.md)，先看 `sequence` 块。每一行写明发送方、接收方和消息。假设客户端和服务端的初始序号分别是 x 和 y，第二条消息里的确认号应为 x+1，第三条应为 y+1。把这两个值对调，图仍然可以画得很漂亮，协议却讲错了。

再看 `flow` 块。它记录的是一端收到某条消息后，从什么状态转到什么状态。追问“最后一个 ACK 没到时，服务端在哪里等”，这时读者要找的是服务端状态图里的 SYN_RCVD。只看三条箭头，很容易错过两端进入连接已建立状态的时间差。

这也是我会保留源稿的原因。审阅时可以分别核对消息和状态。改一个确认号，版本记录里就只需要出现那一行变化。

## 哪部分工作可以交给程序？

![项目的深色架构示例用流程图、表格和目录树说明页面生成过程](../../assets/images/answer-me-with-html-markdown-agent-skill-guide-fig-02.jpg)

按[项目中文说明](https://github.com/QingYunA/answer-me-with-html/blob/0cb929d89232ab64a70c96620410f026a43b087a/README.zh-CN.md)，命令行工具会选择模板、排列面板，用 dagre 计算流程图节点的位置，并根据标签宽度调整时序图的间距。如果稿件的组件语法有误，工具会返回行号、组件名和示例。

这给修改意见提供了一个很实用的分法。“第二个箭头方向反了”要改稿件里的发送方和接收方。“中文标签挤在一起”该查布局规则。前者要懂协议，后者可以用同一套排版逻辑反复处理。

如果你想把它用在团队文档里，可以从一条具体要求开始。

> 把这份接口文档整理成一页图解。时序图只画文档明确写出的请求与响应，旁边列出每步对应的原文小节。超时后的行为若无说明，标为未知。保留 Markdown 源稿和 HTML 页面。

这样，评审者能顺着小节号回查。尤其是重试、超时、退款这类分支，少画一条未确认的箭头，往往比多画一张流程图更有用。

## 输出缩到八分之一，账单怎么变？

[作者的基准记录](https://github.com/QingYunA/answer-me-with-html/blob/0cb929d89232ab64a70c96620410f026a43b087a/bench/README.md)里有两种统计口径。第一种数的是存下来的文件。九份直接生成的 HTML 平均有 4,893 个 token，对应的九份 Markdown 稿件平均有 612 个。原网页里，SVG 占 47%，CSS 占 15%，HTML 标签占 17%。把这些交给程序生成，模型确实少写了很多。

第二种看一次完整回答。作者用 Claude Code 分别问 TCP、缓存选型和 Git 分支操作三个问题，每个条件运行三次，先取各题中位数，再汇总。以下是作者报告的平均值。

| 环境 | 输出 token | 耗时 | 每次回答费用 |
| --- | ---: | ---: | ---: |
| 精简配置 | 4,932 → 1,007 | 31 → 12 秒 | 0.091 → 0.077 美元 |
| 加载较多插件和规则 | 7,656 → 1,070 | 50 → 14 秒 | 0.220 → 0.138 美元 |

这两组的费用分别下降约 15% 和 37%。文件统计只看成稿，完整调用还要读取上下文。两套环境每轮读取量约为 2.5 万和 8.6 万 token，安装方式也有差异。拿八倍去除自己的月账单，或者据此推断多装插件更省钱，都超出了这组数据能回答的范围。

![简化技术英语示例通过并排表格呈现术语、写作规则和修改前后的句子](../../assets/images/answer-me-with-html-markdown-agent-skill-guide-fig-03.jpg)

最后这张英语写作规范示例展示了另一种用途。读者想知道某个词能否使用、应该换成什么，视线只需在一行里左右移动。决定要不要做成网页时，可以先问一句，读者会反复对照哪两处信息？如果找不到这样的两处，一段短回答通常就够了。

## 常见问题

### 可以不装智能体插件，直接使用吗？

可以。项目提供[命令行参考](https://github.com/QingYunA/answer-me-with-html/blob/0cb929d89232ab64a70c96620410f026a43b087a/docs/reference.zh-CN.md)，可以自行编写稿件。按[安装说明](https://github.com/QingYunA/answer-me-with-html/blob/0cb929d89232ab64a70c96620410f026a43b087a/INSTALL.md)，需要 Node.js 20 或更高版本。

### 在本地打开 HTML，能证明资料始终留在本机吗？

不能。页面渲染和智能体处理输入是两个环节。涉及内部文档时，要另外确认智能体向哪里发送提示词和原文。

### 图能生成，说明解释正确吗？

工具能检查组件写法。要判断业务规则是否正确，可以挑一个异常分支，沿着图走一遍，再找出每个转折对应的原始依据。

---

> © 2027 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR** Answer me with HTML lets an agent describe who sent what. A local command-line tool computes arrow positions, spacing and page layout. For a team explaining protocols, the most useful artifact may be the Markdown draft that reviewers can check line by line.

Why does a TCP client need to send one more acknowledgment when the server has already acknowledged its request?

The second message does two jobs. The server acknowledges the client's initial sequence number and sends its own. The final ACK acknowledges that second number. Put the three messages next to the state transitions and readers can follow the exchange for themselves.

[QingYunA’s Answer me with HTML](https://github.com/QingYunA/answer-me-with-html) uses this example to demonstrate its approach. The cover and illustrations come from the repository. This article is a static review of public materials. We did not install or run the project or call a model to verify it.

## Three arrows and a state diagram answer different questions

![The TCP sheet groups connection setup, teardown, server states and common questions](../../assets/images/answer-me-with-html-markdown-agent-skill-guide-fig-01.jpg)

Start with the `sequence` block in the [TCP draft](https://github.com/QingYunA/answer-me-with-html/blob/0cb929d89232ab64a70c96620410f026a43b087a/examples/tcp.md). Each line identifies a sender, a recipient and a message. With initial sequence numbers x for the client and y for the server, the acknowledgment in message two should be x+1. In message three it should be y+1. Swap the values and the diagram can look immaculate while teaching the wrong lesson.

The `flow` block follows one side of the connection. Where does the server wait if the last ACK has yet to arrive? Look for SYN_RCVD on the server diagram. A sequence of arrows alone can obscure the fact that the two ends enter the established state at different times.

That is why I would keep the draft. A reviewer can inspect messages and states separately. A correction to one acknowledgment number can produce a one-line diff.

## What can the renderer take over?

![The project’s dark architecture page combines a flowchart, a table and a directory tree](../../assets/images/answer-me-with-html-markdown-agent-skill-guide-fig-02.jpg)

According to the [project documentation](https://github.com/QingYunA/answer-me-with-html/blob/0cb929d89232ab64a70c96620410f026a43b087a/README.md), the CLI picks a template, places panels, uses dagre to position flowchart nodes and adjusts sequence spacing to fit labels. Component syntax errors come with a line number, a component name and an example.

This gives a team a practical way to route feedback. A reversed arrow calls for checking the sender and recipient in the draft. Crowded labels call for a look at layout rules. The first decision requires protocol knowledge. The second can be shared across many pages.

Here is a brief I would use for an internal API guide.

> Turn this specification into a one-page explanation. Draw only documented requests and responses. Put the source section beside each step. Mark timeout behavior as unknown wherever the document is silent. Keep both the Markdown draft and the HTML page.

Section numbers give reviewers a way back to the evidence. For retries, timeouts and refunds, leaving out an unconfirmed transition can be more valuable than adding a second chart.

## What happens to the bill when the draft shrinks eightfold?

The [maintainer’s benchmark](https://github.com/QingYunA/answer-me-with-html/blob/0cb929d89232ab64a70c96620410f026a43b087a/bench/README.md) measures two different things. First, nine saved HTML files averaged 4,893 tokens against 612 for nine corresponding Markdown drafts. SVG accounted for 47% of the HTML, CSS for 15% and tags for 17%. A renderer can produce all of that markup.

The second measurement covers whole answers in Claude Code. The author asked about TCP, cache selection and Git branching, taking the median of three runs per topic and condition. These are the reported averages across topics.

| Configuration | Output tokens | Elapsed time | Cost per answer |
| --- | ---: | ---: | ---: |
| Lean | 4,932 → 1,007 | 31 → 12 seconds | $0.091 → $0.077 |
| Many plugins and rules | 7,656 → 1,070 | 50 → 14 seconds | $0.220 → $0.138 |

Costs fell by about 15% and 37% respectively. A file count covers only the saved artifact. A full turn also reads context, roughly 25,000 and 86,000 tokens in these setups. Installation methods differed too. These results cannot predict an eightfold reduction in a monthly bill or establish that adding plugins saves money.

![The Simplified Technical English example sets terminology and writing rules alongside sentence revisions](../../assets/images/answer-me-with-html-markdown-agent-skill-guide-fig-03.jpg)

The writing guide above shows a different use for the format. A reader checking whether a word is allowed and what to use instead can scan across one row. Before requesting a webpage, ask which two pieces of information people will keep comparing. If none come to mind, a short answer may be enough.

## FAQ

### Can I use it without an agent plugin?

Yes. You can write drafts yourself using the [CLI reference](https://github.com/QingYunA/answer-me-with-html/blob/0cb929d89232ab64a70c96620410f026a43b087a/docs/reference.md). The [installation guide](https://github.com/QingYunA/answer-me-with-html/blob/0cb929d89232ab64a70c96620410f026a43b087a/INSTALL.md) specifies Node.js 20 or later.

### Does opening a local HTML file guarantee that input stayed on my machine?

No. Rendering the page and processing the source material are separate steps. Check where the agent sends prompts and documents before sharing internal material.

### Does successful rendering establish accuracy?

The tool can check component syntax. To check business logic, trace one exception path and find the source for each transition.

---

> © 2027 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
