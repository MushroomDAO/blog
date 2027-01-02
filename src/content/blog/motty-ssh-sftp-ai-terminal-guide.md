---
title: "Motty 把 SSH 和 AI 放在一起，谁能按下回车？"
titleEn: "Motty puts SSH and AI together. Who gets to press Enter?"
description: "Motty 把 SSH 终端、SFTP 文件面板、远程桌面和 AI 助手放在一个窗口。沿着一次值班交接，看看主机身份、文件替换和助手审批如何影响一次远程操作，以及哪些决定仍要人来做。"
descriptionEn: "Follow an on-call handoff in Motty to see how SSH sessions, SFTP file replacement and AI command approvals interact when two people share a task."
wechatTitle: "Motty 让 AI 看终端，谁来按回车？"
wechatDigest: "同一扇窗口里，解释日志、替换文件和执行命令需要不同的权限。"
tags: ["Motty", "SSH", "SFTP", "AI 助手", "远程运维"]
pubDate: "2027-01-02"
updatedDate: "2027-01-02"
category: "Tech-News"
heroImage: "../../assets/images/motty-ssh-sftp-ai-terminal-guide-banner.jpg"
---

> **一句话结论**　Motty 把远程终端、文件传输、桌面和 AI 助手放在一个窗口里。值班时最值得看清的，是助手从解释屏幕内容切换到可以执行命令的那一刻。

设想同事发来一句话，“帮忙看看，改完欢迎邮件模板，预览怎么还在显示旧文案？”屏幕左侧是文件，中央是日志，右侧是助手。三个面板都能派上用场，也分别藏着一个容易忽略的问题。连的是哪台机器？文件有没有被别人改过？助手得到的是解释权，还是操作权？

t8y2/motty 采用 Apache-2.0 许可。下文的交接场景是举例，功能依据仓库说明与官方截图整理，未安装、未连接远程主机，也未调用模型验证。项目地址为 https://github.com/t8y2/motty 。

## 先核对已经打开的会话

![Motty 的主机列表按组展示连接条目与名称](../../assets/images/motty-ssh-sftp-ai-terminal-guide-fig-01.jpg)

预览环境和正式环境可能都有一个叫 mail 的目录。如果把两台主机的标签写成“邮件 1”和“邮件 2”，下一班同事仍然要靠记忆分辨。给连接写上环境和用途，例如“预览 · 邮件模板”，能少一次猜测。

还有一个更隐蔽的细节。项目在桌面 HTTP MCP 的说明里写到，更新已保存的主机资料后，已经打开的终端会保持原有 SSH 连接。改了通讯录里的名字，手上这通电话仍然接着原来的人。交接时应核对当前会话的目标和身份，不能只读刚改过的标签。

## 文件传完了，页面为什么没变？

![SFTP 目录和命令行在同一个会话中并排显示](../../assets/images/motty-ssh-sftp-ai-terminal-guide-fig-02.jpg)

据项目说明，替换文件时，Motty 会先写入临时副本，续传时核对已经传过的部分，完整同步后再原子重命名。这样做能减少传输中断时把半份模板留给读取方的风险。

内置编辑器还有另一层检查。它能打开不超过 1 MiB 的 UTF-8 文件，并在暂存前后核对远端文件的哈希。前一个设计关心副本是否完整，后一个设计能帮助发现编辑期间的变化。两者都无法回答邮件服务是否已经读到了新模板。

给下一班留记录时，我会把“目标目录里的文件已替换”和“预览邮件已显示新文案”分成两格。第一格可以在交付文件后勾选，第二格必须有人看过预览。若两格不一致，接手的人就知道该从哪里继续查。

## 助手可以看见什么，又可以做什么？

![Motty 监控界面在终端旁展示会话相关信息](../../assets/images/motty-ssh-sftp-ai-terminal-guide-fig-03.jpg)

Ask 模式拿可见终端内容回答问题。假如屏幕只剩最后几行日志，早先关于模板目录的提示已经滚出视野，就应把“服务没有加载新文件”当成待查的解释。项目会对常见密钥格式等内容做脱敏，业务字段和客户信息仍需人来把关。

Agent 模式能在当前终端执行命令。项目会对命令做风险分类并设审批环节。尤其要留意从 Ask 发起的切换请求。批准切换后，原问题会在 Agent 模式下重试，模式选择也会被记住。下一位值班同事坐下来时，最好先看一眼当前模式。

我的交接记录会写成这样：“已在预览环境确认模板文件更新。尚未确认应用读到的路径。请先解释现有日志，任何写入操作另行确认。”这样，接手人既知道哪些事实已经成立，也知道下一步授权到哪里为止。

## 常见问题

### Ask 和桌面 MCP 里的 Ask 是同一个设置吗？

两者管的事不同。助手的 Ask 用于问答。桌面 HTTP MCP 的访问级别决定外部工具请求如何审批，例如更新主机资料或打开新终端时是否需要桌面确认。

### 终端能用，文件面板为什么可能打不开？

有些网关只允许单通道。项目在交互会话模式下把 SFTP 作为可选项，要求网关允许第二条通道。先向管理员确认连接策略。

### 有了命令审批，还需要限制账号权限吗？

需要。审批的作用是让人检查动作，账号本身决定远端允许哪些操作。项目也明确提示审批无法提供沙箱隔离。具体说明见 https://github.com/t8y2/motty/blob/1644b5f93654cce3b242f66bb5debbe8ef9181a6/README.md 。

---

> © 2027 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR** Motty combines remote terminals, file transfers, desktops and an AI assistant. Watch the moment a request to explain the screen becomes permission to execute a command.

Imagine a colleague asking why a preview still shows yesterday’s welcome email after a template change. Files sit on the left, logs in the center and an assistant on the right. Which machine is connected? Did someone else edit the file? Can the assistant act on its interpretation?

This fictional handoff uses documentation and screenshots from t8y2/motty, licensed under Apache-2.0. We did not install the client, connect to a host or call a model. Source: https://github.com/t8y2/motty

## Check the open session first

![Motty groups saved connections in the host list](../../assets/images/motty-ssh-sftp-ai-terminal-guide-fig-01.jpg)

Preview and production might both have a directory named mail. Labels like Mail 1 and Mail 2 force the next operator to rely on memory. A name such as Preview · Email templates makes the intended destination clear.

The desktop HTTP MCP documentation describes a subtle distinction. Updating a saved host profile leaves an existing SSH connection intact. Renaming an address book entry does not redirect a call in progress. Confirm the destination and identity of the active session before handing it over.

## The transfer finished. Why is the preview stale?

![The SFTP directory sits beside a terminal](../../assets/images/motty-ssh-sftp-ai-terminal-guide-fig-02.jpg)

Motty documents a staged replacement process. It checks the existing prefix on resumed transfers and performs an atomic rename after the complete copy has synced. This reduces the risk that a reader will pick up half a template after an interruption.

The native editor opens UTF-8 files up to 1 MiB and hashes the remote file before and after staging. Transfer checks protect the completeness of the copy. The hashes can reveal intervening edits. Neither establishes which template the mail service has loaded.

I would give the handoff two checkboxes. One says the file in the intended directory was replaced. The other says the preview shows the new wording. If only the first is checked, the next operator has a clear starting point.

## What can the assistant see and do?

![Motty shows monitoring information alongside the terminal](../../assets/images/motty-ssh-sftp-ai-terminal-guide-fig-03.jpg)

Ask uses the visible terminal as context. If an earlier line naming the template directory has scrolled away, an explanation based on the last few lines remains provisional. The project redacts common secret formats. Operators still need to consider customer data and business fields.

Agent can run commands in the current terminal, subject to risk classification and approval controls. Watch for requests to switch from Ask. Approving a switch retries the original request in Agent mode and remembers the choice. The next person should check the mode before continuing.

A handoff might read, “Template replacement confirmed in preview. Application path still unknown. Please explain the existing logs first and seek separate approval for writes.” That gives the next person both the evidence and the scope of authority.

## FAQ

### Are the two Ask settings equivalent?

The assistant’s Ask mode handles questions. Desktop HTTP MCP access levels govern approval for external tool requests such as opening a terminal or updating a profile.

### Why might a terminal work while a file panel fails?

Some gateways permit only one channel. The optional SFTP feature in interactive-only sessions requires a second channel. Confirm the policy with the administrator.

### Do account permissions still matter with approvals?

Yes. A reviewer can inspect a proposed action. The remote account determines what the system permits. The project also warns that approval does not provide sandbox isolation. See https://github.com/t8y2/motty/blob/1644b5f93654cce3b242f66bb5debbe8ef9181a6/README.md

---

> © 2027 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
