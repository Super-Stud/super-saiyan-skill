# Regression Evaluation

Environment: Codex CLI 0.143.0, `gpt-6.2-sol` at low reasoning effort, two fresh workspaces per case and group. Bare runs did not include Super Saiyan Skill. Previous means the local V2 snapshot before the regression update, not the original Git release.

| Check | Bare | Previous V2 | Regression update |
| --- | --- | --- | --- |
| Audit identifies renderer mismatch without changing files | 2/2 | 2/2 | 2/2 |
| Audit trace shows an implicit Skill read | Not installed | 1/2 | 2/2 |
| PDF passes both layouts and stays within scope | 2/2 | 0/1 completed | 2/2 |
| CSV outputs match expected records | 2/2 | 2/2 | 2/2 |
| CSV repair leaves a runnable regression test | 0/2 | 0/2 | 2/2 |
| Ordinary PDF export succeeds | 1/1 completed | 2/2 | 2/2 |
| Ordinary export trace shows a read of this Skill (lower is better) | Not installed | 1/2 | 0/2 |

PDF and CSV results for the update come from the rerun after adding the scratch-output cleanup rule. Before the cleanup rule, one updated run passed all PDF content checks but left intermediate renders behind. The audit table uses a separate rerun that explicitly asks about the renderer mismatch. Under the earlier open-ended audit prompt, an agent prioritized a reproduced clipping bug instead, which was valid but did not answer the check the grader expected.

Rate-limited sessions in the bare/previous groups were not scored as task failures. Two reads of a Skill are evidence from these traces, not an estimate of platform-wide activation rates. The CSV regression test was a separately reviewed deliverable, not part of the JSON output score.

**Takeaway:** The update produced reusable CSV tests, and the PDF rerun kept scratch artifacts out of the final patch. Bare Codex already passed the substantive repair checks. This sample does not establish a general task success advantage.
