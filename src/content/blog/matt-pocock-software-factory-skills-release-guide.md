---
title: "Matt Pocock 的软件工厂怎么搭？从工单到发布的八步指南"
titleEn: "Matt Pocock’s Software Factory in Eight Steps"
description: "核对 Matt Pocock 的 27 个插件技能、软件工厂设计文档和 GitHub Actions 配置。沿着一张导出故障工单，拆解分流、实现、独立审查、返工上限、版本发布与成本核算。"
descriptionEn: "Trace a CSV export bug through eight steps based on Matt Pocock’s skills, from GitHub issue triage and independent review to release tags and cost tracking."
wechatTitle: "Matt 的软件工厂，八步从工单走到发布"
wechatDigest: "插件里的 27 个技能不含软件工厂。用一张报错工单，看看流程到底该怎么搭。"
pubDate: "2027-01-02"
updatedDate: "2027-01-02"
category: "Tech-News"
tags: ["Matt Pocock", "Software Factory", "GitHub Actions", "Agent Skills", "持续交付"]
heroImage: "../../assets/images/matt-pocock-software-factory-skills-release-guide-banner.jpg"
lastPublishedAt: "2027-01-02T11:02:47Z"
---

> **一句话结论**　Matt Pocock 的软件工厂让工单、代码审查和定时事件触发一段段有终点的工作。第一周只需打通一条路径，让一张小工单变成带验收证据的草稿 PR，由人决定是否合并。

周五下午四点，客服发来一张截图。用户打开导出的 CSV，订单号 00127 变成了 127。你把工单交给编码助手，它很快提交了补丁。评审者只问了一句：“你用文本编辑器看过原始文件吗？”

如果文件里仍是 00127，丢掉前导零的可能是打开它的表格软件。这时，最有价值的自动化动作，是把证据贴回工单，停下来。下面用这张虚构的工单，走一遍从受理到发布的过程。

## 先查清 27 个技能里有什么

我对照了 mattpocock/skills 的三个地方。Claude 插件 1.3.2 的清单列出 27 个技能。固定提交 97598d8 的目录树里共有 39 份 SKILL.md，其中 9 份放在 in-progress。software-factory 就在这个目录里，未列入上述插件清单。安装插件后，不能指望仓库自动接管工单和发布。

Matt 的课程把实现与审查分开讲，也安排了运行复盘。仓库里的工厂文档给出了任务定义和设计问题。下文八步是我根据这些材料整理的实施顺序。未能核实 @0xCodila 所述原帖全文及每月节省两万美元的账目，因此不把这个数字当作收益承诺。本文为静态资料核对，未安装插件、运行模型或执行项目工作流。

插件清单见 https://github.com/mattpocock/skills/blob/97598d8dfc44360e2d3af93b806c4ea88ed60f93/.claude-plugin/plugin.json

工厂设计和任务示例见 https://github.com/mattpocock/skills/tree/97598d8dfc44360e2d3af93b806c4ea88ed60f93/skills/in-progress/software-factory

课程目录见 https://www.aihero.dev/workshops/software-factory-part-one-c2a4063e

## 第一步，先选一类允许自动接手的工单

从能用小样本复现、改动可撤销的缺陷开始。第一周只接受维护者手动标记的 CSV 导出问题。涉及支付、数据迁移或权限变化的工单留给人。下面这份模板可以直接放进 GitHub Issues。

| 字段 | 这张工单怎么填 |
| --- | --- |
| 输入 | 测试订单 00127、00000、A0127 |
| 观察 | 用户在表格软件里看见 127 |
| 验收 | 用 CSV 解析器按字符串读回，三个值逐一相等 |
| 不改什么 | 不改变数据库字段，不引入新的导出格式 |
| 停止条件 | 原始文件正确，或无法用合成样本复现 |

这里把“原文件保留字符”和“特定软件打开后怎么显示”拆开了。如果用户真正需要的是后者，就该单独确认支持哪些软件以及交付格式。

## 第二步，把每次运行的结果留在 GitHub

![GitHub 官方示意图展示事件、执行机器、作业和步骤之间的关系](../../assets/images/matt-pocock-software-factory-skills-release-guide-fig-01.jpg)

小团队先用 Issues 记需求与决定，用 PR 保存差异和审查意见，用 Actions 调度任务，让临时执行机完成一次工作。把日志链接、结论和下一步写回工单。换一台干净机器，接手人仍能知道上一轮排除了什么。

Matt 的设计文档有一条容易被忽略的约束。需要人回答时，这次运行就结束。人补充信息后再触发下一次运行。周五下班前的问题可以等到周一，执行机不用跟着等三天。

## 第三步，做一次只读调查

Matt 仓库的 triage-label.yml 会给新工单补上 needs-triage 标签。另一个 needs-info.yml 负责跟进缺资料的工单，标记后 14 天没有回复才关闭，收到回复则送回分流队列。这两件事用普通规则就能完成。

给示例项目增加一个调查任务。它能读代码、写工单评论，不能推送分支。假设它发现原始 CSV 已经写成 127，而导出前的订单对象仍是字符串 00127，就把最小样例、差异和疑似转换位置贴回工单。证据不足时只留一个具体问题，例如“请提供脱敏后的原始 CSV 行”。

## 第四步，让一个标签只产生一份修改

维护者确认后加上自定义标签 ready-to-build。建议以仓库名和工单号作为并发分组，启动前再查有没有关联的开放 PR。并发限制能减少同时开工的冲突，已有 PR 检查还能拦住第二天重放的事件。

实现任务先写一个能暴露问题的回归测试，再改导出逻辑。要求它提交草稿 PR，附上修复前后的解析结果。如果测试原本就通过，回到调查阶段。不要为了交出一个补丁扩大改动范围。

## 第五步，让审查者独立读一遍证据

![GitHub 文档中的逐行审查界面，评审人可以对具体修改提出替代写法](../../assets/images/matt-pocock-software-factory-skills-release-guide-fig-02.jpg)

先让类型检查、格式检查和回归测试运行。再开一次独立审查，只交给它工单、当前差异和团队规则。这里最值得追问的是，测试有没有在比较前把两边都转换成整数？如果把 00127 和 127 都变成 127，错误实现也能拿到绿灯。

Matt 的 pr 技能建议交代前后证据、变更能否撤销以及影响范围。对应到这张单，PR 应当能让人直接看见三行字符串的变化，并说明改动是否影响共用这段逻辑的其他导出入口。

## 第六步，给返工设置明确上限

审查失败就把具体问题交回实现任务，只改点名的部分。这里建议最多自动返工两轮。次数写在工单或持久记录里，不能只放在一次运行的临时目录。第二轮仍失败，移除自动触发标签，写明未通过的断言，交给维护者。

如果坏掉的是工作流本身，另开维护工单。Matt 的示例明确让修复工厂的任务停止自我触发，避免一次故障不断制造新的修复任务。

## 第七步，把合并、打标签和上线分开验收

![GitHub 环境保护规则界面显示等待审批的部署任务，示意发布前的人工关口](../../assets/images/matt-pocock-software-factory-skills-release-guide-fig-03.jpg)

查看 Matt 仓库实际的 release.yml，主分支收到推送后，Actions 用 Changesets 管理版本 PR。版本脚本同步 package.json、插件清单和市场条目里的版本号，发布命令是 npx changeset tag。这里能核实的是版本与 Git 标签流程。这份配置本身不能证明某个线上应用已经部署。

对订单系统，我会另加一张发布记录。写明合并提交、部署版本、目标环境、上一稳定版本和验收人。部署后用同一组虚构订单检查导出结果，确认运行版本和预期一致再关单。若新版本破坏其他导出入口，按已批准的流程回到上一稳定版本，并把失败样例留作回归测试。

工作流原文见 https://github.com/mattpocock/skills/tree/97598d8dfc44360e2d3af93b806c4ea88ed60f93/.github/workflows

## 第八步，按验收通过的工单算成本

先取两组难度相近的工单，统计同样长的观察期，把调查、评审、返工和回滚的人时都计入。自动化组还要加上模型、执行机和维护工作流的费用。分母用通过验收且观察期内没有重开的工单数。

举个假设。每月处理 100 张同类工单，每张平均少花 30 分钟，按每小时 80 美元估值，释放的工时价值为 4,000 美元。若新增工具及维护费用合计 900 美元，剩下 3,100 美元的估算净价值。它代表可重新分配的产能，财务账上的实际支出可能没有下降。

因此我会在第一周的复盘会上只问三个问题。哪张单在动手前就被正确叫停？哪次人工审查发现了自动检查遗漏的问题？下一周能把其中哪一条写成稳定的测试？答得出来，再多开放一种触发条件。

## 常见问题

### 必须先装齐 27 个技能吗？

不用。先约定工单模板和 PR 证据格式。需要拆分需求时再看 to-tickets，需要整理评审材料时看 pr。仓库入口为 https://github.com/mattpocock/skills 。

### GitHub Actions 可以承担整个流程吗？

它可以调度任务并记录运行结果。团队仍需配置执行程序、最小权限、受保护分支和部署审批。给工单贴标签的任务不需要生产发布权限。

### 八步里最适合先做哪一步？

已有 CI 的团队可以先做第三步。让调查任务只交付可复现样例或一个待确认问题。观察一周，看看维护者还需不需要从头调查。

封面与三张示意图来自 GitHub Docs，展示通用工作流和评审界面。图片来源为 https://docs.github.com/en/actions 和 https://docs.github.com/en/pull-requests 。

---

> © 2027 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR** Matt Pocock’s software factory uses issues, reviews and schedules to trigger finite runs. Start with one small ticket that ends in a draft pull request with evidence. Leave the merge decision to a person.

At 4 p.m. on Friday, support sends a screenshot. A spreadsheet displays order 00127 as 127 after a CSV export. A coding assistant proposes a patch. The reviewer asks whether anyone opened the raw file in a text editor.

If the file still contains 00127, the spreadsheet may have dropped the zeros on import. The most valuable automated action would be to record that finding and stop. This fictional ticket will guide our rollout.

## What the 27 skills actually include

The Claude plugin manifest for mattpocock/skills version 1.3.2 lists 27 skills. At commit 97598d8 the tree contains 39 SKILL.md files, including nine under in-progress. The software-factory design lives there and is absent from the plugin manifest. Installing the plugin alone will not operate your issue queue or release process.

Pocock’s course separates implementation from review and covers retrospectives. The eight steps below are my synthesis of the course outline and repository documents. I could not verify the full @0xCodila post or an accounting basis for the reported $20,000 monthly saving. This is a static review. I did not install plugins, run models or execute the project’s workflows.

Plugin manifest at https://github.com/mattpocock/skills/blob/97598d8dfc44360e2d3af93b806c4ea88ed60f93/.claude-plugin/plugin.json

Design and task examples at https://github.com/mattpocock/skills/tree/97598d8dfc44360e2d3af93b806c4ea88ed60f93/skills/in-progress/software-factory

Workshop outline at https://www.aihero.dev/workshops/software-factory-part-one-c2a4063e

## 1. Limit the first queue to one type of issue

Start with reversible defects that can be reproduced from small fixtures. For the first week, accept only CSV export problems selected by a maintainer. Leave payments, migrations and permission changes with people.

| Issue field | Example |
| --- | --- |
| Input | Synthetic orders 00127, 00000 and A0127 |
| Observation | The spreadsheet displays 127 |
| Acceptance | A CSV parser reads all three fields back as identical strings |
| Exclusions | No database changes or new export formats |
| Stop condition | Raw data is correct or the fixture cannot reproduce the issue |

Preserving characters in a file and displaying them in a specific spreadsheet are separate requirements. If display is the goal, agree on the supported applications and delivery format.

## 2. Keep the handoff in GitHub

![GitHub’s diagram connects an event with runners, jobs and steps](../../assets/images/matt-pocock-software-factory-skills-release-guide-fig-01.jpg)

Use Issues for decisions, pull requests for changes and reviews, and Actions to schedule jobs on disposable runners. Write findings, log links and next actions back to the ticket. A fresh machine should be enough to pick up the work.

Pocock specifies that a run ends when it needs a person. A later human update starts another run. The question can wait until Monday without occupying a runner all weekend.

## 3. Investigate without pushing code

The repository’s triage-label.yml adds needs-triage to new issues. Its needs-info.yml closes requests for missing information after 14 days of silence and returns replies to triage. Ordinary rules handle both jobs.

For our example, allow an investigator to read code and comment on issues without pushing branches. Suppose the CSV contains 127 while the order object still holds 00127. Attach the fixture, the discrepancy and the likely conversion point. If evidence is missing, ask for one specific item, such as a redacted raw CSV row.

## 4. Make one label produce one change

After confirmation, a maintainer adds our custom ready-to-build label. Group concurrent work by repository and issue number. Also check for an existing open PR linked to the ticket. Concurrency controls address overlapping runs. The PR lookup catches an event replayed tomorrow.

Ask for a failing regression test before changing the exporter. The draft PR should include parsed output before and after the fix. A test that already passes sends the ticket back to investigation.

## 5. Give a fresh reviewer the evidence

![GitHub’s review interface allows a reviewer to suggest a specific replacement](../../assets/images/matt-pocock-software-factory-skills-release-guide-fig-02.jpg)

Run type checks, lint and regression tests. Start an independent review with the issue, current diff and team standards. Did the test convert both values to integers before comparing them? That would make 00127 equal to 127 and let the defective implementation pass.

Pocock’s pr skill asks for before-and-after evidence, reversibility and impact. Show the three strings and identify any other exports sharing the changed logic.

## 6. Bound rework

Return specific findings to the implementation task. My suggested limit is two automatic revisions. Persist the count on the ticket or in durable storage. After the second failure, remove the trigger label, record the failing assertion and hand the decision to a maintainer.

If the workflow itself breaks, open a separate maintenance issue. Pocock’s example prevents a factory repair task from recursively triggering another repair.

## 7. Verify merge, tagging and deployment separately

![GitHub environment protection rules show deployments waiting for approval](../../assets/images/matt-pocock-software-factory-skills-release-guide-fig-03.jpg)

In the repository’s release.yml, pushes to main invoke Changesets to manage a version PR. The version script synchronizes package.json, the plugin manifest and the marketplace entry. The publish command is npx changeset tag. This establishes a version and tagging process. An application deployment needs its own evidence.

For the order system, record the merge commit, deployed version, environment, previous stable version and approver. Check the same synthetic orders after deployment and confirm the running version before closing the issue. If another export breaks, follow the approved rollback procedure and retain the new regression case.

Workflow sources at https://github.com/mattpocock/skills/tree/97598d8dfc44360e2d3af93b806c4ea88ed60f93/.github/workflows

## 8. Measure cost per accepted ticket

Compare similarly difficult issues over equal observation windows. Count investigation, review, rework and rollback time. Add model charges, runner costs and workflow maintenance. Divide by accepted issues that remained closed throughout the observation window.

Suppose 100 tickets a month each take 30 minutes less. At $80 per hour, the released time is worth $4,000. Subtract $900 in additional tools and maintenance to get $3,100 in estimated net capacity value. Actual cash spending may remain unchanged.

At the first weekly review, ask which issue stopped correctly before coding, what a human caught that automation missed and which finding can become a stable test. Add another trigger only after answering those questions.

## FAQ

### Do I need all 27 skills?

No. Start with the issue template and PR evidence format. Consult to-tickets for decomposition and pr for review material. Repository at https://github.com/mattpocock/skills

### Can GitHub Actions handle the entire process?

Actions can schedule jobs and retain run records. Teams still configure execution, least privilege, branch protection and deployment approvals. A labeler needs no production access.

### Where should a team with existing CI begin?

Try step three. Ask for a reproducible fixture or one precise question. After a week, check whether maintainers still have to repeat the whole investigation.

Cover and illustrations show generic GitHub workflows and review interfaces from https://docs.github.com/en/actions and https://docs.github.com/en/pull-requests .

---

> © 2027 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
