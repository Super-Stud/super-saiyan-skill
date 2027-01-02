---
name: super-saiyan-skill
description: Fuse verifiable knowledge from source code, research, practitioner guidance, or supplied materials into executable rules for a new or existing Agent Skill. Use to build, upgrade, or audit a Skill, including "融合这些参考资料", "用论文和开源实现迭代这个 Skill", and "验证这些规则是否有效". Also supports focused repairs and regression tests. Not for requests that only use an existing Skill to do a different task.
---

# Super Saiyan Skill

Turn what multiple sources know about the same decision into one Skill that an agent can execute and a user can verify. A source roundup is not a Skill; a passing regression test is not evidence that the knowledge was well chosen.

## Choose the Mode

| Request | Mode | Deliverable |
| --- | --- | --- |
| Design review, source comparison, diagnosis, or test-only request | Audit | Findings, proposed rule changes, and checks with their results or limitations. Do not edit the target. |
| Turn an idea, workflow, or set of sources into a Skill | Build | An installable Skill with runnable instructions and verification results. |
| Integrate new knowledge, reconcile rules, or make a focused repair | Upgrade | Updated rules and resources with evidence, tradeoffs, and before/after checks. |

Use the user's verb and prior context. Ask a focused question when the task or target is unclear enough to block work. Editing a skill does not authorize installing, publishing, pushing, or editing unrelated projects.

## Fuse by Decision

1. **Name the decisions.** Identify the real inputs, outputs, decisions that change the outcome, and user constraints. For an existing Skill, inspect its instructions, routed resources, and relevant execution path. Separate what already works from what is missing, unsupported, or contradictory. No reproduced bug is required to add useful knowledge.
2. **Set the baseline.** Before changing rules, record an observable pass condition for a normal case and a case that distinguishes old from proposed behavior. For an upgrade, retain the original version for comparison without reverting files; for a new Skill, compare against the same task without it when feasible.
3. **Collect and reconcile.** Use [the evidence guide](references/evidence.md) to group findings by decision, not by source. Deduplicate repeated claims, merge agreement, chain complementary methods, and split genuine differences by when each applies. If sources disagree under the same conditions, record the evidence for a choice or leave the decision unresolved. Start with supplied material; use independent sources when they can change the outcome and the scope allows. No quotas or invented evidence.
4. **Write the runnable rule.** In Build or Upgrade, put changes where they take effect: routing, instructions, template, or script. State what to check, when to act, and what to do when evidence is missing. Keep detail in linked references, with a short, traceable record for material changes. Preserve unrelated rules and user constraints. For a narrow repair that needs no new knowledge, use the actual execution path and a reproducer rather than forcing research.
5. **Verify evidence, package, and behavior.** Use [the verification protocol](references/verification.md). Check that the evidence supports the rule at its stated scope. For a delivered Skill, resolve its local Markdown links as if only the Skill folder were shipped; fix any missing or outside targets before calling it installable. Compare baseline and revised behavior on the same inputs, including both sides of material conditional rules. In Audit mode, report issues without patching.

## Report Back

- **Audit:** findings ordered by impact, with the affected decision, evidence, recommended rule or repair, and what was not tested.
- **Build or Upgrade:** usable Skill files, key rules and their sources, material conflicts or exclusions, before/after observations, and how to rerun the checks. Clearly separate observed behavior from inspection and untested claims. Do not substitute a blueprint for requested files when writing them is possible.
