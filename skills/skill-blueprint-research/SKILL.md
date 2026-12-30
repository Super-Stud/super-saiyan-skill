---
name: skill-blueprint-research
description: Use before building any new Agent Skill OR when auditing and iterating an existing Skill: runs syntopical question-framing, mines GitHub open-source skills (with license checks), peer-reviewed papers, and classic thinkers/experts, resolves source conflicts, applies evidence/anti-bloat gates, and outputs a modular blueprint or surgical upgrade patch.
---

# Skill Blueprint Research v2（新 Skill 三层融合与迭代引擎）

Use this workflow **before building a new Agent Skill** or **when auditing and iterating an existing Skill**. Instead of brainstorming from scratch or stitching summaries together, systematically mine open-source skills, peer-reviewed research, and classic thinkers/practitioners, then run a dedicated synthesis & conflict-resolution pass to produce a build-ready modular blueprint or targeted upgrade patch.

---

## Step 0: Mode & Budget Routing
First determine which mode the user needs:
- **Mode A — New Skill Blueprint (从 0 新建)** → Run Steps 1 → 6.
- **Mode B — Existing Skill Audit & Iteration (现有 Skill 体检与迭代)** → Jump to **Iteration Mode** below (do not re-run a full 3-tier sweep unless the entire skill is being rebuilt).

Choose a research budget tier:
- **Economy (default)**: 3–5 top GitHub repos, 1–2 landmark papers per question, 2–3 core thinkers/experts.
- **Deep (when user asks for exhaustive research)**: full repo clone/inspection, forward/backward citation tracing, extended conflict analysis.

---

## Mode A: New Skill Blueprint

### Step 1: Syntopical Question-Framing（主题阅读式定题）
Do **not** lock into a fixed module count before reading the sources (simple topics may need only 1 skill; complex ones emerge naturally after synthesis).
1. Write a **Scope Card**:
   - **Core thesis** (one plain sentence: what concrete transformation this skill delivers and what bad default AI behavior it rejects).
   - **Target user & typical inputs** (photo, screenshot, chat log, voice clip, code, budget, constraints).
   - **Success criteria & Out-of-scope boundaries** (including overlap with the user's existing skills).
2. Write a 3–5 line **Prior Snapshot**: what the model already knows by default, so later research highlights only what overturns, sharpens, or adds to baseline behavior.
3. Do a quick initial scan, then define a **neutral glossary** and **4–7 Shared Questions** that every source must answer (e.g., *How to diagnose? What is the highest-ROI first step? When must you stop/avoid? How to verify it worked?*). Never copy any single source's table of contents.

### Step 2: Three-Tier Collection（三层定向收集）
Collect against the Shared Questions, recording exact provenance and **source dependency** (10 repos paraphrasing 1 paper = 1 evidence source, not 10):
1. **Tier 1 — GitHub Open-Source Skills & Repos**:
   - Search `site:github.com` for `SKILL.md`, Claude/Codex/Cursor skills, and structured playbooks.
   - **Verify actual code/markdown and per-directory license** (MIT / Apache-2.0 / CC BY / AGPL / Noncommercial / No License). Record commit hash or version when relevant.
   - Classify each repo: **Borrowable (permissive license)** / **Concept-Only (no license or restrictive — never copy prose/code)** / **Skip**, and list **true open-source gaps**.
2. **Tier 2 — Peer-Reviewed Academic Papers & Journals**:
   - Verify exact **Authors (Year), Journal**, core quantitative/behavioral finding, and sample/cultural limits.
   - Match evidence type to question type (empirical efficacy → trials/meta-analyses; engineering workflow → real implementations/tests).
   - Flag popular internet myths or failed replications for the Myth-Busting list.
3. **Tier 3 — Classic Works, Philosophers & Top Domain Experts**:
   - Extract enduring frameworks from classic books, philosophers, and leading modern practitioners.
   - Translate every conceptual insight into a **concrete decision rule** an AI can execute in a turn.

### Step 3: Fusion & Conflict Resolution（独立融合与冲突裁决）
Convert all findings into an atomic **Synthesis Matrix** organized by *Shared Question* (never author-by-author):
`ID | Shared Question | Claim / Rule | Applicability Condition | Provenance & Dependency | Evidence Tag | Scope`

Classify relationships across sources under each question:
1. **Consistent (一致)** → Merge into one crisp rule keeping all independent citations.
2. **Complementary (互补)** → Sequence into distinct stages of one workflow.
3. **Conflicting (冲突)** → Never average opposing advice into mush:
   - First check if they differ by **context, audience, time, or terminology** → turn into explicit **conditional branches** (`If X → A; if Y → B`).
   - If still contradictory under the same condition → adopt the higher-evidence/better-tested side and explain why, or preserve as an explicit open trade-off (if core philosophies are irreconcilable, recommend two separate skills instead of forcing a merge).
4. **Redundant or Off-Scope (重复/无关)** → Discard and log a 1-line reason.

Apply two synthesis checks before finalizing modules:
- **Cross-Domain Transfer (Munger / Wilson)**: For each core module, check whether at least two disciplines explain the same mechanism; look for shared underlying causes to merge rules cleanly.
- **Inversion (逆向排雷)**: Ask *"How will this skill definitely fail in real use?"* and convert the top failure modes into explicit guardrails.

### Step 4: Evidence & Scope Tagging（证据分级与范围标签）
Tag each candidate rule with two independent labels (inspired by GRADE, adapted for skills):
- **Evidence Type**:
  - `E-High`: Strong, consistent empirical research directly relevant to the target context → default rule.
  - `E-Mid`: Moderate empirical evidence or limited sample/transferability → state applicability limits.
  - `E-Low`: Single weak study or correlational/indirect evidence → frame as tentative option.
  - `Practice`: Verified open-source implementation or practitioner playbook (note whether code was inspected/tested) → operational step, never disguised as science.
  - `Framework`: Philosophical, literary, or conceptual lens → framing/trade-off rule.
  - `Unverified`: Cannot verify provenance → **exclude from executable skill**.
- **Scope**: `General` (always apply) / `Scoped` (conditional branch) / `Exclude` (audited & dropped).

*Keep evidence tags in the blueprint/reference docs; in runtime `SKILL.md`, keep only decision-critical caveats so prompts stay clean.*

### Step 5: Anti-Bloat & Progressive Disclosure Gate（反膨胀关卡）
Before delivering the blueprint, filter every candidate rule:
1. **Delta test**: Does this rule actually change default model behavior? Delete generic common sense the model already knows.
2. **Progressive disclosure**: Keep each runtime `SKILL.md` lean (<500 lines ideal). Always-needed routing/rules stay in `SKILL.md`; conditional deep tables move to `references/`; deterministic checks move to `scripts/`.
3. **Failure-mode test cases**: Attach **2–3 concrete test prompts** per candidate skill, including at least one edge case (conflicting signals, missing info, or a common user trap).

### Step 6: Deliver the Build-Ready Blueprint
Output in five concise sections (save full working report to `/workspace/<topic>-blueprint.md` when extensive):
1. **GitHub 开源盘点与协议表**（链接、具体目录协议、可借鉴机制、开源空白、不建议采用名单）。
2. **子模块 × 三层融合映射表**（模块名、解决的问题、核心论文、著作/哲学/专家、一句话可执行规则 + 证据/范围标签）。
3. **主要冲突裁决 & 伪科学打假清单**（条件分支怎么拆、哪些流行说法必须纠偏）。
4. **吸收 / 舍弃 / 用户原创三栏**（Bruce Lee 原则：明确写出哪些是用户独有的核心观点与差异化动作）。
5. **点菜式构建菜单**（按 `MVP 必做` / `进阶可选` 排列模块 + 2–3 个边界测试用例，让用户直接点选立刻开建）。

---

## Mode B: Existing Skill Audit & Iteration（现有 Skill 体检与迭代）
When upgrading an existing skill, skip full re-research and run a surgical 6-step loop:
1. **Inventory**: Read the existing skill, references, and user preferences; mark explicit user rules as **protected** (never overwrite silently).
2. **Baseline**: Run 2–3 real failure cases or tricky edge prompts against the current skill (in Economy mode, do a read-only audit and explicitly note it was not live-tested).
3. **Diagnose**: Audit each module for unverified claims, outdated sources, internal contradictions, bloat/common-sense filler, or overlap with other skills. Pick at most the **top 3 highest-impact problems**.
4. **Targeted Research**: Research only those top 3 gaps across GitHub, papers, and experts; reuse prior notes.
5. **Patch in Strict Order**: Propose diffs in priority order: **Delete (删废话) → Edit (改规则) → Offload (细节下沉到 `references/`) → Add (最后才新增)**. Surface any conflict with prior conclusions for user approval instead of silently overwriting.
6. **Verify & Rollback Gate**: Compare old vs. new output on the same test cases (plus 1 held-out prompt). Keep only changes that demonstrably improve output; roll back regressions.

---

## Hard Rules
- **Zero fabrication**: Never invent a GitHub URL, license, commit, author, paper year, journal, or statistic. Verify live or drop it.
- **Separate evidence from opinion**: Never dress practitioner advice or philosophy up as peer-reviewed science.
- **Action over encyclopedia**: Every source kept must change how the resulting skill diagnoses, prioritizes, or outputs.
