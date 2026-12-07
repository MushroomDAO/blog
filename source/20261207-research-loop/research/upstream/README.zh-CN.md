<p align="center">
  <img src="assets/hero.svg" alt="Research Loop — 证据优先的 agent 研究技能" width="880">
</p>

<p align="center">
  <b>把研究组织成可验证的闭环：可追溯的论断、可复现的检验、有用的下一步决策。</b>
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-000000"></a>
  <a href="https://agentskills.io/specification"><img alt="Agent Skills format" src="https://img.shields.io/badge/Agent_Skills-7_skills-000000"></a>
  <img alt="Python 3.9+" src="https://img.shields.io/badge/python-3.9%2B-000000">
  <img alt="No dependencies" src="https://img.shields.io/badge/dependencies-none-000000">
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <a href="#-快速开始">快速开始</a> ·
  <a href="#-技能分工">技能分工</a> ·
  <a href="docs/principles.md">设计原则</a> ·
  <a href="docs/source-notes.md">原文与边界</a> ·
  <a href="CONTRIBUTING.md">参与贡献</a>
</p>

---

Agent 很擅长写出自信的研究文字，却不总能说清：**哪条论断来自哪个来源**、**什么检验本可以推翻它**、**什么时候该停下**。Research Loop 用 7 个可移植的 Markdown skills 给 agent 补上这套研究纪律，并附带一个零依赖的小工具，用来检查研究记录。

推理、检索和工具由你的 agent 提供；研究方法由这个仓库提供。

> 受 Anthropic [How researchers use Claude](https://www.anthropic.com/research/how-researchers-use-claude) 启发的原创工作流。文章没有验证这套方法，本项目与 Anthropic 无隶属关系。详见[原文与边界](docs/source-notes.md)。

## 🔁 研究闭环

```mermaid
flowchart LR
    Q([明确问题]) --> E([梳理证据])
    E --> H([设计能区分假设的检验])
    H --> X([在预算内执行])
    X --> V{{复核论断}}
    V -->|证据改变了问题| Q
    V -->|值得再做一项检验| H
    V -->|证据足够或到达停止条件| S([综合并收尾])

    classDef stage fill:#FFFFFF,stroke:#000000,color:#000000
    classDef verify fill:#FFFFFF,stroke:#000000,stroke-dasharray:5 4,color:#000000
    classDef done fill:#000000,stroke:#000000,color:#FFFFFF
    class Q,E,H,X stage
    class V verify
    class S done
```

**从缺证据的地方进入。** 文献综述不一定需要实验；已有分析可能只需要复核；负结果或无定论也是合法的结束方式。

## 🚀 快速开始

### Claude Code

安装到个人 skills 目录（保留 7 个目录在一起，编排技能会链接同级技能）：

```bash
git clone https://github.com/wrencanfly/research-loop-skills.git
mkdir -p ~/.claude/skills
cp -R research-loop-skills/skills/* ~/.claude/skills/
```

只想在某个项目里用，就复制到该项目的 `.claude/skills/`。然后：

```text
/research-loop 现有证据是否支持下季度在全团队推广工具 X？
```

### 其他能读取工作区的 agent

克隆仓库后，让 agent 执行：

```text
请读取 skills/research-loop/SKILL.md，研究以下问题：
【填写你的问题】

优先使用已有资料，最多做 3 轮研究。
先明确什么证据会改变答案，再选择下一步。
把来源、主要论断、验证记录、局限和下一步保存到 runs/my-question/。
最终用中文回答。不要对外发布。
```

如果只需要复核一份分析，可直接使用 `research-verify`。已有清晰问题时，不必重新进行选题流程。

## 🧩 技能分工

| | Skill | 作用 |
| :-: | --- | --- |
| 🧭 | [**research-loop**](skills/research-loop/SKILL.md) | 根据已有材料和缺失证据，安排下一步 |
| 🎯 | [research-frame](skills/research-frame/SKILL.md) | 明确问题、范围、成功与停止条件 |
| 📚 | [research-evidence](skills/research-evidence/SKILL.md) | 建立论断与来源的对应关系，记录冲突 |
| ⚖️ | [research-hypothesize](skills/research-hypothesize/SKILL.md) | 提出竞争假设，设计能区分它们的检验 |
| 🧪 | [research-execute](skills/research-execute/SKILL.md) | 执行检索、分析或实验，保存过程与失败 |
| ✅ | [research-verify](skills/research-verify/SKILL.md) | 核对来源、重跑计算、检查结论是否越界 |
| 📝 | [research-synthesize](skills/research-synthesize/SKILL.md) | 给出答案、局限、复现入口和下一步 |

## 🧠 指导思想

1. **先定义值得回答的问题。** 写明什么结果会改变判断，避免研究只围着容易自动化的任务转。
2. **自主执行要配套验证方法。** 对可重跑、可比较、可追溯的步骤给予更多执行空间；无法验证时，保留为待检验判断。
3. **围绕当前瓶颈安排下一步。** 缺证据就找证据，缺检验就做检验，不机械跑完所有阶段。
4. **主动寻找反证。** 同时考虑替代解释，保存失败实验和无明显效果的结果。
5. **把证据作为交接材料。** 让后续 agent 能看到来源、方法和局限，而不只接收上一位 agent 的结论。
6. **以可靠结论和有用决策衡量进展。** 到预算或证据边界时交付当前判断，明确尚未解决的问题。

详细操作见[设计原则](docs/principles.md)。

## 🗂️ 一次研究会留下什么

```text
runs/my-question/
├── plan.md            # 问题、范围、证据标准、停止条件
├── evidence-map.md    # 论断 → 来源与位置 → 支持 / 反驳 / 不足
├── checks.md          # 实际做过的检验，以及没做的
├── decision-brief.md  # 答案、不确定性、下一步、停止原因
└── run.json           # 可选：机器可检查的记录
```

示例：[证据综合示例](examples/evidence-demo/README.md)（虚构的推广决策，包含被转述的同一试点、无法获取的论文和嵌入来源的提示注入）与[计算示例](examples/retrieval-demo/README.md)（可复现脚本、`run.json` 与复核记录）。`run.json` 的初始化与检查命令见[记录格式](docs/run-format.md)。

## 🔍 当前能保证什么

记录检查器能检查字段、引用关系和完成条件，**无法证明结论正确**。示例使用合成或虚构数据，仅展示可复现的研究记录。跨领域效果、跨模型效果和实际节省的时间都还需要后续评估，详见[验证记录](docs/validation.md)。

## 🤝 参与贡献

最有价值的贡献是**真实的失败案例**：某个 skill 让 agent 走偏的任务，加上能修正它的最小改动。流程见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 📄 许可

[MIT](LICENSE)。所链接的外部材料遵循其原作者的条款。
