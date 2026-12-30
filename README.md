<h1 align="center">skill-blueprint-research</h1>

<p align="center">
  <strong>Stop writing Agent Skills from scratch. Fuse GitHub open-source skills, peer-reviewed papers, and classic thinkers into a conflict-resolved, evidence-graded Skill blueprint — or surgically iterate an existing Skill.</strong>
</p>

<p align="center">
  <sub>做新 Skill 前别拍脑袋硬写：先扒 GitHub 开源、再挖论文期刊、再抽经典著作/哲学家/顶尖专家，跑完冲突裁决与反膨胀关卡，直接吐出可点菜开建的 Skill 蓝图或现有 Skill 升级补丁。</sub>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Mode-New_Blueprint_%2B_Surgical_Iteration-111827?style=flat-square" alt="Modes"/>
  <img src="https://img.shields.io/badge/Works_With-Claude_%7C_Codex_%7C_Cursor_%7C_Gemini_%7C_OpenCode_%7C_Grok-blueviolet?style=flat-square" alt="Compatible Clients"/>
  <img src="https://img.shields.io/badge/License-MIT-blue?style=flat-square" alt="MIT License"/>
</p>

<p align="center">
  <strong><a href="#english">English</a>&nbsp;&nbsp;·&nbsp;&nbsp;<a href="#中文">中文</a></strong>
</p>

---

<a id="english"></a>

## English

### Why this meta-skill exists

Most hand-written Agent Skills fail in one of two ways: they either rehash generic LLM common sense, or they mash together contradictory advice from random blog posts without verifying sources or licenses.

`skill-blueprint-research` is a **cross-source synthesis & iteration meta-skill** that runs before you write a new Skill (or when you want to upgrade an existing one):

1. **Syntopical Question-Framing** (*Adler & Van Doren*): Define a Scope Card, Prior Snapshot, and 4–7 shared questions before locking into modules — never copy a single source's outline.
2. **Three-Tier Verified Collection**:
   - **Tier 1 (GitHub)**: Inspect real `SKILL.md` / repo code and per-directory licenses (`MIT`, `Apache-2.0`, `CC BY`, vs. restrictive/unlicensed) and identify true open-source gaps.
   - **Tier 2 (Peer-Reviewed Papers)**: Verify exact authors, years, journals, and sample limits; bust popular internet myths.
   - **Tier 3 (Classic Works, Philosophers & Top Experts)**: Distill enduring frameworks into single-sentence executable rules.
3. **Dedicated Fusion & Conflict Resolution** (*Noblit & Hare Meta-Ethnography*, *Denzin Triangulation*, *Hegel's Aufhebung*, *Munger's Latticework*): Classify claims into Consistent / Complementary / Conflicting / Redundant — turn context-dependent conflicts into conditional branches instead of averaging them into mush.
4. **Evidence & Scope Grading** (*GRADE-inspired*): Tag rules by `E-High / E-Mid / E-Low / Practice / Framework` and `General / Scoped / Exclude`.
5. **Anti-Bloat & Progressive Disclosure Gate**: Delete default LLM common sense, keep runtime `SKILL.md` lean (<500 lines), offload deep tables to `references/`, and attach 2–3 edge-case tests.
6. **Mode B — Surgical Iteration**: Audit an existing Skill, protect explicit user rules, pick only the top 3 weakest spots, and patch in strict order: **Delete → Edit → Offload → Add**.

### Quick Install

```bash
git clone https://github.com/Super-Stud/skill-blueprint-research.git
cd skill-blueprint-research
./scripts/install.sh claude   # or: codex | cursor | gemini | opencode | workbuddy | openclaw | agents | all
```

---

<a id="中文"></a>

## 中文

### 为什么需要这个“融合母 Skill”

自己从零写 Agent Skill，最容易掉进两个坑：要么写出一堆大模型本来就会的废话，要么把网上东拼西凑、互相打架的二手观点硬塞进一个文件。

`skill-blueprint-research` 是专门跑在**新建 Skill 之前**或**迭代现有 Skill 之前**的三层融合引擎：

- **模式 A（从 0 新建蓝图）**：
  1. **主题阅读式定题**：先写定题卡、先验快照和 4–7 个共同问题，不提前拍脑袋定模块数量。
  2. **三层核实采集**：同时盘 GitHub 开源源码与目录级协议、核对同行评审论文（顺手打假伪科学）、抽取经典著作/哲学家/领域顶尖专家的方法论。
  3. **独立融合与冲突裁决**：把三层资料打散进原子知识矩阵，按**一致合并 / 互补串联 / 冲突拆条件分支（绝不取平均）/ 重复舍弃**处理，并强制输出“吸收 / 舍弃 / 用户原创”三栏。
  4. **证据分级 + 反膨胀关卡**：给每条规则标清证据强度和适用范围，砍掉模型常识，控制主文件在 500 行以内，并附边界测试用例。
- **模式 B（现有 Skill 体检迭代）**：
  - 读取现有仓库并保护用户已定偏好 → 挑出最拖后腿的 3 个点 → 只针对这 3 个点定向补研 → 严格按 **先删 → 再改 → 细节下沉到 `references/` → 最后才加** 出补丁并对比验收。

### 一键安装

```bash
git clone https://github.com/Super-Stud/skill-blueprint-research.git
cd skill-blueprint-research
./scripts/install.sh claude   # 也支持: codex | cursor | gemini | opencode | workbuddy | openclaw | agents | all
```

### 致谢与灵感来源
本元 Skill 在自举迭代中吸收了以下开源项目与方法论的核心机制：[anthropics/skills](https://github.com/anthropics/skills)（渐进披露与评测）、[alchaincyf/nuwa-skill](https://github.com/alchaincyf/nuwa-skill)（蒸馏流程）、[alchaincyf/darwin-skill](https://github.com/alchaincyf/darwin-skill)（删改移加迭代序）、[agentsope/SkillAlchemy](https://github.com/agentsope/SkillAlchemy)（证据准入与条件分支）、[obra/superpowers](https://github.com/obra/superpowers)（Skill TDD）、Adler《如何阅读一本书》主题阅读、Noblit & Hare 元民族志与芒格格栅思维。
