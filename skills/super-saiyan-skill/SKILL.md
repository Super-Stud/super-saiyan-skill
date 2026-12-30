---
name: super-saiyan-skill
description: Turn any Skill idea into a Super Saiyan 1000-in-1 monster (or upgrade an existing Skill): splits your desired features, raids GitHub open-source skills (with license checks), peer-reviewed papers, and top masters/thinkers, resolves contradictions, cuts filler, and outputs a build-ready blueprint or surgical upgrade patch.
---

# Super Saiyan Skill（超级赛亚人 1000 合 1 融合引擎）

Tell this skill what Agent Skill you want to build (or point it at an existing Skill you want to make 10x stronger). Instead of writing a mid skill from your head, it breaks down the features, raids GitHub open-source skills, real academic papers, and top domain masters, cuts the junk and contradictions, and fuses the best parts into one lethal Skill blueprint or surgical upgrade patch.

---

## Step 0: Mode & Budget Routing
Pick the right mode immediately:
- **Mode A — Build New Skill (从 0 融合成超级赛亚人 1000 合 1)** → Run Steps 1 → 6.
- **Mode B — Upgrade Existing Skill (给旧 Skill 找毛病改强)** → Jump to **Upgrade Mode** below (don't re-run a full 3-tier sweep unless rebuilding from scratch).

Budget tier:
- **Fast / Economy (default)**: 3–5 top GitHub repos, 1–2 landmark papers per key question, 2–3 top masters/books.
- **Deep (when asked for exhaustive fusion)**: full repo clone/inspection, forward/backward citation tracing, extended conflict analysis.

---

## Mode A: Fuse a New Skill

### Step 1: Feature Split & Shared Questions（先拆功能、定核心问题）
Do **not** lock into a fixed sub-skill count before reading the sources (simple ideas may only need 1 skill; bigger ones split naturally after fusion).
1. Write a **Scope Card**:
   - **What it actually does** (one plain sentence: the exact user problem it solves and the lame default AI behavior it kills).
   - **Real inputs** (screenshot, photo, chat log, voice clip, code, budget, constraints).
   - **Out-of-scope boundaries** (what we intentionally skip so it stays sharp and doesn't overlap existing skills).
2. Write a 3–5 line **Baseline Snapshot**: what an LLM already knows out of the box, so we only keep rules that actually make it smarter.
3. Do a fast initial scan, then define **4–7 Shared Questions** that every source must answer (e.g., *How do you diagnose the user's case? What's the #1 highest-ROI move? When do you stop? How do you know it worked?*). Never copy one repo's table of contents.

### Step 2: Raid All Three Tiers（全网三层扒干货）
Collect against the Shared Questions and track **source dependency** (10 repos copying the same paper = 1 source, not 10):
1. **Tier 1 — GitHub Open-Source Skills & Repos**:
   - Search `site:github.com` for `SKILL.md`, Claude/Codex/Cursor skills, and real playbooks.
   - **Inspect actual files and per-directory license** (`MIT`, `Apache-2.0`, `CC BY` vs. `AGPL` / Noncommercial / No License).
   - Tag each repo: **Borrowable** / **Concept-Only (never copy prose/code)** / **Skip**, and call out **real open-source gaps**.
2. **Tier 2 — Real Academic Papers & Journals**:
   - Verify exact **Authors (Year), Journal**, core quantitative finding, and sample/cultural limits.
   - Bust popular internet myths and fake bro-science so the final skill is rock-solid.
3. **Tier 3 — Top Masters, Classic Books & Thinkers**:
   - Pull the sharpest frameworks from legendary books, philosophers, and real-world practitioners.
   - Turn every abstract idea into a **one-sentence executable rule** an AI can actually follow.

### Step 3: Fuse & Kill Contradictions（真正融合 + 干掉互相打架的观点）
Dump every useful finding into one atomic **Fusion Matrix** grouped by *Shared Question* (never author-by-author):
`ID | Question | Rule | Condition | Source & Dependency | Evidence Tag | Scope`

Sort every cluster into 4 buckets:
1. **Agree (一致)** → Merge into one sharp rule with citations.
2. **Complementary (互补)** → Chain into sequential steps of one workflow.
3. **Conflict (互相打架)** → Never average opposing advice into mush:
   - If they differ by **scenario, user type, or timing** → turn into explicit **If/Then branches** (`If X → A; if Y → B`).
   - If they still clash under the exact same condition → pick the side with stronger real-world evidence/tests and explain why, or split into two separate skills if the philosophies are irreconcilable.
4. **Junk / Duplicate (废话或重复)** → Drop it and note why in one line.

Run two sanity checks:
- **Cross-domain check**: Can two different fields explain the same mechanism? If yes, merge around the deeper cause.
- **Failure-mode check**: Ask *"How will this skill flop in real life?"* and turn the top failure modes into hard guardrails.

### Step 4: Evidence & Scope Tags（标清硬度，不拿玄学冒充科学）
Tag each candidate rule with:
- **Evidence**: `E-High` (strong empirical studies) / `E-Mid` (limited sample) / `E-Low` (weak/indirect) / `Practice` (verified repo/expert playbook) / `Framework` (philosophical/conceptual lens) / `Unverified` (**drop from final skill**).
- **Scope**: `General` / `Scoped` (conditional) / `Exclude`.

*Keep tags in the blueprint/reference docs; keep runtime `SKILL.md` clean and readable.*

### Step 5: Anti-Bloat Cut（砍废话、保战斗力）
1. **Delete default LLM common sense**: If a rule doesn't change what the AI would already say, cut it.
2. **Keep runtime files lean**: Main `SKILL.md` under ~500 lines; deep lookup tables go in `references/`; repeatable checks go in `scripts/`.
3. **Add 2–3 stress tests** per module (including at least one tricky edge case or conflicting user input).

### Step 6: Output the Super Saiyan Blueprint
Deliver in 5 tight sections (save the full working report to `/workspace/<topic>-blueprint.md` when big):
1. **GitHub 开源扒皮表**（链接、目录协议、能偷的招、空白点、垃圾避雷）。
2. **功能模块 × 1000 合 1 融合表**（模块名、解决的痛点、论文、大师/著作、直接能写进 `SKILL.md` 的一句话规则 + 证据标签）。
3. **冲突裁决 & 伪科学打假清单**（互相打架的观点怎么拆条件、哪些网传瞎话必须删）。
4. **吸收 / 舍弃 / 你自己的独家杀招**（明确写出哪些是你的原创观点，不只是拼盘）。
5. **点菜开干菜单**（标出 `MVP 必做` / `进阶可选` + 2–3 个压力测试用例，直接选好就能立刻写仓库）。

---

## Mode B: Upgrade an Existing Skill（给旧 Skill 找毛病改强）
1. **Read & Protect**: Load the existing skill and lock in the user's explicit preferences (never overwrite them silently).
2. **Spot Real Failures**: Test 2–3 tricky real prompts (or run a read-only audit in Fast mode and state it wasn't live-tested).
3. **Pick Top 3 Weakest Spots**: Find unverified claims, bloated filler, outdated sources, or contradictions — cap at the **top 3 fixes**.
4. **Targeted Raid**: Search GitHub, papers, and experts *only* for those 3 gaps.
5. **Patch in Strict Order**: **Delete junk → Edit rules → Move heavy details to `references/` → Add new stuff last**. Flag any conflict with old rules for the user.
6. **Compare & Keep**: Test old vs. new on the same prompts. Keep only real upgrades; roll back anything that got worse.

---

## Hard Rules
- **Zero fabrication**: Never make up a GitHub URL, license, author, paper year, or number. Verify live or drop it.
- **No fake science**: Never dress an opinion or blog post up as peer-reviewed science.
- **Lethal over long**: Every line must change how the AI diagnoses, decides, or replies.
