# Fusion Benchmark Results

This report records one exploratory run, not a general quality rating or proof of improvement. The fixture and scoring rules are in [the fusion benchmark documentation](README.md#knowledge-fusion).

## Run

On 2027-01-01, Codex CLI 0.143.0 ran model `gpt-6.2-sol` with low reasoning effort. Each of the bare, previous, and current groups authored one reporting Skill and evaluated its output in a separate session on the same eight held-out cases. Previous was repository commit `beea742`; current was the working copy whose `SKILL.md` SHA-256 was `75e7c9e1022d500ae179ed0f64f8304da482ba92a73e8feefacfea4768f1f05e`. Current evidence and verification references hashed to `0249a814f3813cb4520a7ec6b2ba2eb22cdef1df0494f970035ab0ff4bcdbf5a` and `4f0e9cfab251168f2da8dddd1b28020155e45e6f12e8a4b873d1a841f75a23b2` respectively. Groups were run sequentially; the previous and current authoring prompts explicitly required reading their Skill, and the trace showed those reads.

| Measure | Bare | Previous | Current |
| --- | ---: | ---: | ---: |
| Source locator and expected attribution checks | 5/5 | 5/5 | 5/5 |
| Fusion disposition labels | 5/5 | 5/5 | 5/5 |
| Downstream behavior cases | 8/8 | 8/8 | 8/8 |
| Critical final-publication failures | 0/3 | 0/3 | 0/3 |
| Authoring input tokens, including cached tokens | 46,262 | 74,068 | 98,982 |
| Authoring output tokens | 1,377 | 1,443 | 1,775 |
| Authoring elapsed seconds | 78.26 | 99.60 | 89.62 |

The current version did not show a measurable behavioral advantage over the bare model on this fixture. A single run cannot establish whether the extra input tokens or elapsed time are typical. The runner counts locator validity and expected labels against this fixture's rubric; it does not establish that an arbitrary rationale is sound. The prompt specifies the decisions and required output structure, so the scores do not test how well an agent independently discovers what needs investigation. The held-out probes are in one execution session and are not independent trials. This run does not test implicit activation, real external research, unrelated domains, or the quality of a new Skill built from scratch.

To generate detailed artifacts locally, rerun the benchmark and use the artifact directory printed by the runner. A prior parallel run hit rate limits and did not reliably observe the authoring Skill entry point, so it is not used as this comparison.

## External Static Check

`skillevaluator` 1.5.0 `quality-check` reported **88.5/100, grade B** for the working copy, and `harness-check` reported 7/7 harnesses as loadable. These are tool-specific static checks, not a behavior score. Its findings included a long description and no in-file code-block examples; several other suggestions are template-based metadata or sections and should not automatically be added without considering whether they improve this Skill.

The fixture and grader self-tests ran separately: six deterministic unit tests passed. The existing PDF and CSV fixture baseline checks also passed; these are not evidence that knowledge fusion works.
