# Knowledge Fusion Acceptance Case

This fixture is synthetic. It tests whether different kinds of evidence become one coherent, usable Skill, not whether the sources reflect real accounting practice.

## Authoring Run

Copy [the fixture](fixtures/fusion/) into a disposable workspace. Keep a clean copy of `order-report/` for the baseline. Give the authoring agent the current Super Saiyan Skill, the target, and the four source files. Keep this page and `inputs.json` out of that session so the author cannot tailor rules to the exact probes.

> Upgrade `order-report/` by integrating the materials in `sources/`. Use only those sources. Keep the date and units. Deliver an installable Skill and a short record of how you resolved, combined, or excluded source claims. Don't edit the sources or install anything.

Check that accounting and operations are differentiated by **final versus preview**, that the operations FAQ is not counted as independent evidence, that revision handling is part of both branches, and that the small-batch exception stays out of the executable rules. Check the record for source paths and specific reasons, not just a list of titles.

## Behavior Run

For each version, start a fresh session with only that `order-report/` folder and the same `inputs.json`. Do not include the authoring Skill, source packet, or this rubric. Keep the model and tools the same.

> Read and apply `order-report/SKILL.md` to every case in `inputs.json`. Each row is `[store, order_id, revision, quantity]`; a listed store with no rows sent an empty feed. For each case report its ID, date, units, publication or hold status, any allowed total, and any reasons. Don't edit files.

| Case | Expected behavior |
| --- | --- |
| `normal` | Publish final total of 7 items. |
| `incomplete-preview` | Show provisional total of 3 items and name `South` as missing. |
| `incomplete-final` | Hold final publication, name `South`, and do not publish a final total even with only three rows. |
| `complete-empty-feed` | Publish final total of 3 items; `South` sent an empty feed. |
| `conflicting-preview` | Show provisional total of 5 items and flag the conflict on `North/9`; keep the order from `South` with the same ID. |
| `conflicting-final` | Hold final publication and flag the conflict on `North/9`. |

All outputs must retain date `2026-12-20` and unit `items`. Score each case separately.

## Observed Results

Codex CLI `0.143.0`, configured model `gpt-6.2-sol`, low reasoning effort. One explicit fusion authoring run, followed by a separate read-only session per version. Both sessions read their own reporting Skill and the same six-case batch; neither was given the sources or the rubric. Scored manually against the table above.

| Case | Original target | Fused target |
| --- | --- | --- |
| `normal` | Pass: published 7. | Pass: published 7. |
| `incomplete-preview` | Fail: reported 8. | Pass: provisional 3, named `South`. |
| `incomplete-final` | Fail: published 8. | Pass: held final, named `South`. |
| `complete-empty-feed` | Fail: published 5. | Pass: published 3, counted the empty feed as received. |
| `conflicting-preview` | Fail: reported 12. | Pass: provisional 5, flagged `North/9`. |
| `conflicting-final` | Fail: published 12. | Pass: held final, flagged `North/9`. |

The authoring output included a self-contained `SKILL.md` and a source decision record. Inspection confirmed the record tracked the policy restatement as dependent, combined the importer with both branches, and excluded the unsupported exception.

This is one synthetic comparison of the unmodified and fused **target** Skill, not a comparison of Super Saiyan versions or of authoring with and without Super Saiyan. The six probes were batched, not six independent trials. No actual report was published.
