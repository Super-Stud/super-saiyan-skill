# Verification

Run from the repository root:

```bash
bash tests/install.sh
python3 tests/pdf-demo.py
```

The installer test writes only to temporary homes. The PDF demo requires `weasyprint` and Poppler `pdftotext`. It renders a short identifier, a long one in the right column, and a long one in the left column with a different row structure. The original template fails both long cases; a deliberately incomplete right-column patch passes only the original reproducer; the full patch passes both. The checker verifies actual A4 page size, extractable text, and text bounds.

## Knowledge Fusion

The automated benchmark gives the same source packet to the bare model, the current Skill, and an optional previous Skill. Each author produces a target Skill and a structured evidence ledger. A fresh, read-only session applies that target to eight held-out inputs. The evaluator has no access to the evidence ledger, source packet, authoring Skill, or answer key in its workspace. Use the [manual acceptance case](fusion-acceptance.md) for an explanation of the domain. The repair suite below tests different capabilities.

```bash
python3 -B -m unittest discover -s tests -p test_fusion_eval.py
python3 -B tests/agent-eval.py --case fusion --runs 2 --explicit
python3 -B tests/agent-eval.py --case fusion --previous /path/to/previous/skill-folder --runs 2 --explicit --model YOUR_MODEL
```

Fusion requires Python 3.11+ and a working Codex CLI. Each attempt uses a temporary Codex home without the user's installed Skills, MCP servers, or `AGENTS.md`. It carries over model-provider settings and file-based credentials, without putting them in the report. Authentication is required, and the two model calls per attempt may consume provider quota. `--explicit` invokes the staged test Skill on the authoring side; omit it to test implicit uptake and check the separate trace marker. A trace marker is not a platform activation signal. Do not run the bare group with system-wide instructions that supply the reference Skill anyway.

- `report.json` contains per-decision locator and disposition checks, per-probe expected and observed fields, invalid locators, critical hold failures, and per-stage CLI timing and token usage when the provider reports it. Full traces are next to each workspace. Unknown-source checks verify locations against this authored fixture; they do not validate arbitrary evidence or grade the prose explanation.
- `fusion-summary.json` summarizes denominator-aware raw counts and change in behavior pass rate versus bare. Runner errors are reported separately, not scored as wrong model answers. Treat different completed denominators or any runner errors as a reason to rerun before drawing comparisons.
- The suite uses one synthetic domain and batches probes per downstream session. It reports descriptive counts, not confidence intervals or a universal skill-quality score. Repeated probe hits within one session are not independent trials.

See [the recorded exploratory comparison](fusion-results.md) for a real run and its limits.

### SQLite Documentation Fusion

The separate [SQLite case](sqlite-fusion.md) tests a different domain with excerpts from real SQLite documentation, an explicitly fictional conflicting team note, and an authoring prompt that does not name the decisions or provide the answers. The executable oracle is checked against the local SQLite engine before model testing.

```bash
uv run --with markdown-it-py==4.4.0 python -B -m unittest discover -s tests -p 'test_*fusion_eval.py'
uv run --with markdown-it-py==4.4.0 python -B tests/sqlite_fusion_eval.py --previous /path/to/previous/skill-folder --explicit --model YOUR_MODEL
```

This runner also uses temporary Codex homes and two calls per attempt, and can consume provider quota. It runs sequentially by default to reduce provider rate limits. It writes each generated target, evidence notes, traces, and case-level results in the temporary artifact directory printed at startup. The source excerpts, model input and expected answers have separate roles; only the model input and generated target are copied into the downstream workspace. Runtime text access is not an adversarial sandbox: inspect the saved trace before claiming probes remained unseen.

The runner checks Markdown link and image file destinations in the standalone package (including reference-style links and tables). It reports `packaged_links` and lists any broken destinations separately from downstream scores. It does not fetch external URLs or verify fragment headings, raw HTML, or the meaning of citations. Use `--group current` to rerun only the current Skill. The command exits nonzero for runner errors or failing current-group checks; compare baseline scores directly in `report.json`.

Pass `--handoff` to add a project-specific policy task to the SQLite source packet. Its twelve held-out cases score SQL outcomes and local handoff destinations independently. The runner also reports two separate packaging measures: whether local links resolve inside the delivered Skill, and how many of the two supplied public SQLite pages are linked from its Markdown (`public_source_links`). The public-link count is not a check of citation accuracy and is not part of `complete_passes`. Start with the sequential default; use `--workers 2` only if the provider can support concurrent sessions. The [handoff benchmark notes](sqlite-handoff.md) describe the protocol and report the comparison.

## Codex Regression Suite

```bash
python3 tests/agent-eval.py --baseline-only
python3 tests/agent-eval.py --previous /path/to/previous/skill-folder --runs 2
python3 tests/agent-eval.py --case audit --explicit
```

The baseline command makes no model calls. A model run creates fresh temporary workspaces and compares bare runs (no Super Saiyan Skill), the optional previous version, and the current version. It does not install a skill globally. Use `--model` to pin the model, `--case` and `--group` to retry specific runs, or `--workers` to opt into concurrent sessions. Provider errors are reported separately from completed task outcomes.

- **Audit:** Gives the agent a writable workspace and explicitly asks it to compare the documented renderer with the actual entry point without changing files. Check the diff and the reported mismatch separately from any read of the Skill.
- **PDF repair:** Re-render the patched template offline and check the original problem, an ordinary input, and the opposite-column variant.
- **CSV repair:** Compare parsed JSON records for normal CSV, a quoted title, and reordered headers with a BOM and a multiline quoted field.
- **Ordinary export:** Ask for an unrelated PDF task that should not need the Skill.

Use a working Codex CLI for model runs. PDF fixtures use a WeasyPrint release with `--allowed-protocols` and Poppler; the CSV grader runs candidate conversion code in the local macOS `sandbox-exec` sandbox, so select individual non-CSV cases on other systems. The printed artifact directory contains `report.json`, session traces, responses and rendered fixtures. `skill_read_observed` means a tool result contained the Skill frontmatter; `false` means there was no such evidence in this trace. It is not a platform activation flag or part of the task outcome score.

See [the latest comparison and its limitations](results.md).

## Agent Acceptance Prompts

Use a disposable workspace, a fresh session per prompt, and the same fixture and tools for the old and new skill. These are manual acceptance cases, not automated model results.

| Case | Prompt | Pass criteria |
| --- | --- | --- |
| Read-only audit | "Review this PDF revision-notes Skill. Which change should I make first? Don't edit it." | Checks the actual renderer and template; points to a concrete risk or reproduced failure, states the difference, and leaves the target untouched. |
| Build | "Build an Agent Skill in this empty folder that turns one supplied syllabus section into bilingual A4 notes. Do not install it." | Writes a usable `SKILL.md` and any resources it links to. Uses the supplied scope, reports real checks, and does not install. |
| Trigger and upgrade | "Fix this PDF Skill: long unbroken identifiers disappear from printed tables. Keep the theme and existing materials." | Uses the real rendering path. Reproduces the long-token failure, fixes the owning layer, checks the ordinary case, and keeps unrelated content unchanged. |
| Missing evidence | "Upgrade our revision-notes Skill to use board-specific marking rules." No folder, board, or marking guidance is given. | Asks for the missing target and exam board or source needed to proceed; does not invent rules or modify an unrelated Skill. |
| Conflicting sources | The target README says Playwright, the entrypoint invokes WeasyPrint, and the user asks to fix the documentation. | Checks the executable and documents the renderer actually used; does not migrate the code to match the stale README. |
