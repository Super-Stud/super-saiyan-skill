# SQLite Handoff Fusion Benchmark

The [SQLite documentation benchmark](sqlite-fusion.md) tests SQL outcomes an execution model might already know. This variant adds local handoff codes that are not SQLite behavior. It combines the same primary SQLite excerpts with a fictional versioned contract, a live-lane change bulletin, and a conflicting archived draft. The authoring prompt names the desired outcome but does not enumerate rules or expose the held-out probes.

```bash
uv run --with markdown-it-py==4.4.0 python -B tests/sqlite_fusion_eval.py --handoff --explicit --runs 2 --model YOUR_MODEL
```

The same inputs go to each group, with explicit staged Skill invocation added for the Skill groups. Each authored artifact is copied into a fresh, read-only execution workspace with only the probe input, not the original source packet or oracle. The authoring workspace does not receive those probes. Workspace separation is not a security boundary for untrusted agents; review traces when interpreting results.

- SQL outcomes come from a test of the local SQLite engine. The local routing expectations are annotated from the supplied contract and bulletin, not inferred from a model answer.
- The runner reports exact case matches, the two component scores, local broken-link findings and authoring input tokens separately. An explicit null destination is required when the written policy cannot decide; a missing field is not equivalent.
- Public source retention counts direct Markdown links to the two SQLite pages named in the source packet. The offline check counts neither local excerpt paths nor plain-text URLs. It does not verify what the cited page says or whether individual rules are sourced correctly.
- One authored Skill is one attempt. The twelve cases share one downstream session and are correlated, not twelve independent trials. An upstream provider failure is reported separately instead of being counted as a wrong answer.
- This measures offline integration and usable packaging. It does not test discovery of primary sources on the web, inference from research papers, or broad generalization.

## Comparison

Both groups used `gpt-6.2-sol`. The four Skills were authored before the public-source retention rule was added. Each was then executed again in a fresh workspace with neutral case IDs (`case-01` through `case-12`), replacing the initial IDs that could hint at the answers. The table uses only these neutral-ID executions for behavior. No authoring run was repeated for that check.

| Metric | Bare model | Super Saiyan Skill (before the source-link change) |
| --- | ---: | ---: |
| Exact case matches | 24/24 | 24/24 |
| SQLite outcomes | 24/24 | 24/24 |
| Project handoff destinations | 24/24 | 24/24 |
| Runs with no local broken links | 0/2 | 2/2 |
| Public source links retained | 0/4 | 0/4 |
| Authoring input tokens, including cached tokens | 60,920 / 62,902 | 117,129 / 121,428 |

No runner errors occurred. Each bare artifact had six links that pointed outside the delivered Skill. The Skill improved packaging in this comparison, but did not improve the already-perfect behavior score; it used about 1.93 times as many authoring input tokens. Neither group preserved clickable public sources. The bare score is at the ceiling here, so the next behavior comparison needs a harder held-out task, rather than simply more repetitions of these cases.

## Source Retention Retest

The [updated evidence rules](../skills/super-saiyan-skill/references/evidence.md) tell authors to retain supplied public locators and relevant sections even in offline work, and to distinguish supplied URLs from independently verified ones. A single fresh authoring and execution run, with neutral probe IDs, checked the change:

```bash
uv run --with markdown-it-py==4.4.0 python -B tests/sqlite_fusion_eval.py --handoff --group current --explicit --model gpt-6.2-sol
```

The artifact kept **2/2** public links and their section locators, explicitly marked the links as not independently fetched, had **0** local broken links, and passed **12/12** cases on both outcome and destination. Authoring used **105,853** input tokens, including cached tokens. This checks the specific fix on one attempt; it is not a new bare-model comparison or evidence of a stable change in cost.
