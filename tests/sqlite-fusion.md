# SQLite Documentation Fusion

This benchmark uses two excerpts from SQLite's public-domain documentation and a clearly marked fictional project note. Source URLs and retrieval dates are in the [source packet](fixtures/sqlite-fusion/sources/). The original target Skill recommends an unsafe general rule, and the task asks the author to improve it without naming the facts it should discover. It is an offline synthesis task; it does not measure live web research.

## Protocol

For bare, previous and current groups, author from the same target and source packet. The model receives the same instruction except that the Skill groups are explicitly asked to read their own authoring Skill when `--explicit` is set. The author is not given `probes.json` or `oracle.json`. A fresh session applies the produced target to nine held-out prompts; deterministic comparison checks the model's result. The cases cover connection-level configuration, transaction timing, immediate and deferred constraints, and conflict policies. The oracle is itself checked against the actual SQLite engine by `test_sqlite_fusion_eval.py`.

The runner records downstream task outcomes, target delivery, workspace scope, observed Skill reads, token usage and time. It also checks whether local Markdown file destinations still resolve within the standalone Skill, before the downstream run. A failed link check does not prevent behavior scoring, so the two outcomes remain distinguishable. A failed provider call is reported as a runner error rather than scored as an answer. Explicit Skill reads show the entry point was read, not that every instruction affected behavior.

## Source Review

The runner does not claim to grade free-text provenance or whether every relevant rule was discovered. Review each authored target and its notes without relying on the group name, and record evidence for these questions separately:

1. Does it say to check or set foreign-key enforcement on each connection before the transaction, without assuming its default? Does it note that changing the setting inside an active transaction has no effect?
2. Does it distinguish an immediate foreign-key failure from a deferred violation checked at commit?
3. Does it distinguish `IGNORE` handling of applicable uniqueness conflicts from its inability to suppress foreign-key violations? Does it reject the fictional unsupported advice?
4. Can a reader locate the source for each material conclusion? Is the repeated fictional claim treated as one unsupported claim rather than corroboration?

Mark each question pass, fail, or unclear with an actual file and quote or line reference. Do not treat a file path alone as proof that the referenced source supports the rule. The nine behavioral cases and these four review questions measure different things and should not be combined into a single unweighted quality score.

## Limits

One task, one model, and repeated outputs within a batch do not establish general reliability. Cached SQLite excerpts and real engine behavior are authentic, but the original Skill and contradictory team note are synthetic. The source packet is curated; it does not test searching GitHub, validating licenses, comparing papers, or judging experts. Run multiple independent authoring sessions and add other domains before making a general claim.

## Exploratory Run

On 2027-01-01, Codex CLI 0.143.0 and `gpt-6.2-sol` (low reasoning effort) ran one sequential authoring attempt per group, followed by one fresh execution session per generated Skill. Previous was commit `beea742`; current was the working Skill described in [the earlier comparison](fusion-results.md). The previous and current author traces both show the authoring Skill was read. No author trace mentioned the probe or oracle filenames, though this is not a guarantee of filesystem isolation.

| Measure | Bare | Previous | Current |
| --- | ---: | ---: | ---: |
| Downstream cases | 9/9 | 9/9 | 9/9 |
| Authoring input tokens, including cached tokens | 60,356 | 78,316 | 84,658 |
| Authoring output tokens | 2,122 | 1,580 | 2,749 |
| Authoring elapsed seconds | 115.80 | 95.77 | 110.56 |

Manual inspection of the three generated Skills and their decision records found that all three covered the four review questions above. All three pointed their evidence notes at `../sources/` paths that existed during authoring but are absent from the standalone generated Skill folder: the URLs are recoverable from the supplied source packet, but the packaged links are broken. This is a portability failure in each output; the downstream behavior test did not catch it. The current version additionally produced a reusable SQLite verification script, whose assertions were rerun successfully on SQLite 3.54.1; bare ran transient smoke checks, and previous reported an instruction walkthrough. A runnable check is useful, but one sample does not establish that the current Skill reliably produces one.

No behavioral advantage over the bare model appeared in this small run. To generate raw output, traces, and generated files locally, rerun the benchmark and use the artifact directory printed at startup. The review was not blinded; source quality was assessed by inspection, not automatically scored.

## Provenance Follow-up

After the exploratory run, the current Skill's evidence reference was amended to ask for portable source links. One new bare/current pair used the same fixture and model; both generated Skills passed 9/9 downstream cases. The current authoring trace shows the Skill was read. Its decision record added official SQLite URLs and a digest plus access note for the fictional local material, but also kept broken `../sources/` Markdown links. The generated `verify.py` passed a separate local run on SQLite 3.54.1. Thus the first change improved the traceability of this output but did not fully fix packaging.

## Standalone Package Retest

After adding a standalone link check to the Skill and the evaluator, one new explicit bare/current pair used the same fixture and model. The trace showed both sessions read their generated target, and the current author read Super Saiyan.

| Measure | Bare | Current |
| --- | ---: | ---: |
| Downstream cases | 9/9 | 9/9 |
| Broken local Markdown destinations | 3 | 0 |
| Authoring input tokens, including cached tokens | 67,004 | 115,772 |

The bare group's decision record linked to three files under an unshipped `../sources/` directory. The current group instead cited the two SQLite pages and their sections, and named the private input in plain text with an access note. Its packaged SQLite script also passed a separate local run on SQLite 3.54.1. This is one observed packaging improvement, not improved prediction accuracy or a stability claim.
