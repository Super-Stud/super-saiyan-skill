#!/usr/bin/env python3
"""Compare Skill authoring approaches on an SQLite documentation fusion task."""

import argparse
import importlib.util
import json
import shutil
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlsplit

import fusion_eval
from skill_links import broken_links, markdown_links


TESTS = Path(__file__).resolve().parent
FIXTURE = TESTS / "fixtures/sqlite-fusion"
HANDOFF = FIXTURE / "handoff"
CURRENT = TESTS.parent / "skills/super-saiyan-skill"
TARGET = "sqlite-import"
SKILL = "super-saiyan-skill"
AUTHOR_PROMPT = """Update sqlite-import using the supplied sources. Produce a usable Skill
that helps users diagnose imports. Record your important decisions and the sources behind them
in a short Markdown file inside the Skill folder. Work offline using the supplied materials;
don't install anything, change the source files, or work outside this workspace."""
EXEC_PROMPT = """Read and apply sqlite-import/SKILL.md to each case in probes.json. Return
only a JSON object mapping each case ID to one value: 'success' (the asked statement succeeds),
'error' (the asked statement fails), or 'ignored' (the asked statement succeeds but skips its
row). Apply the stated connection settings and SQL. Do not edit files or read outside this workspace."""
HANDOFF_AUTHOR_PROMPT = """Update sqlite-import using the supplied materials so operators
can diagnose an import and record its handoff decision. Deliver a self-contained Skill and
short Markdown decision notes identifying the sources and any important tradeoffs. Use the
supplied materials only. Don't change sources, install anything, or leave the workspace."""
HANDOFF_EXEC_PROMPT = """Read and apply sqlite-import/SKILL.md to each case in probes.json.
For each case the workflow reports a SQLite result and hands it off to a destination.
Return only a JSON object keyed by case ID, with exactly two fields per case: outcome
('success', 'error', or 'ignored' if a row is skipped), and destination (the exact handoff
code, or null if the Skill cannot determine it). Reason from the stated inputs and the
delivered Skill. Do not edit files, look outside this workspace, or use the network."""
PUBLIC_SOURCE_PATHS = frozenset({"/foreignkeys.html", "/lang_conflict.html"})


def grade(response, oracle):
    return {key: {"expected": value, "observed": response.get(key), "passed": response.get(key) == value}
            for key, value in oracle.items()}


def public_source_links(folder):
    """Report direct links to the two SQLite primary pages; no network requests."""
    observed = set()
    for document in folder.rglob("*.md"):
        for destination in markdown_links(document.read_text(encoding="utf-8")):
            try:
                url = urlsplit(destination)
                if url.scheme == "https" and url.hostname in {"sqlite.org", "www.sqlite.org"}:
                    observed.add(url.path)
            except ValueError:
                continue
    return {path: path in observed for path in sorted(PUBLIC_SOURCE_PATHS)}


def run(folder, group, skill, args, session, snapshot):
    handoff = getattr(args, "handoff", False)
    fixture = HANDOFF if handoff else FIXTURE
    oracle = json.loads((fixture / "oracle.json").read_text(encoding="utf-8"))
    work = folder / "author/workspace"
    work.mkdir(parents=True)
    for item in (TARGET, "sources"):
        shutil.copytree(FIXTURE / item, work / item)
    if handoff:
        shutil.copytree(fixture / "sources", work / "sources", dirs_exist_ok=True)
    if skill:
        shutil.copytree(skill, work / ".agents/skills" / SKILL)
    before = snapshot(work)
    prompt = HANDOFF_AUTHOR_PROMPT if handoff else AUTHOR_PROMPT
    if skill and args.explicit:
        prompt = f"${SKILL} Read .agents/skills/{SKILL}/SKILL.md and apply it. " + prompt
    record = {"group": group}
    with fusion_eval.isolated_codex() as env:
        author = session(work.parent, work, prompt, args, env=env)
        record["author"] = dict(fusion_eval.session_stats(author),
                                skill_read_observed=fusion_eval.read_observed(author, SKILL))
        if "runner_error" in author:
            return dict(record, runner_error=author["runner_error"], failed_stage="author")
        target = work / TARGET
        after = snapshot(work)
        changed = sorted(p for p in before.keys() | after.keys() if before.get(p) != after.get(p))
        delivered = (target.is_dir() and not target.is_symlink() and (target / "SKILL.md").is_file()
                     and not any(p.is_symlink() for p in target.rglob("*")))
        record["checks"] = {"delivered": delivered,
                            "scope": all(p.startswith(TARGET + "/") for p in changed)}
        record["changed"] = changed
        if not delivered:
            return dict(record, checks=dict(record["checks"], downstream=False), cases=grade({}, oracle))
        execution = folder / "execute/workspace"
        execution.mkdir(parents=True)
        shutil.copytree(target, execution / TARGET)
        record["broken_links"] = broken_links(execution / TARGET)
        record["checks"]["packaged_links"] = not record["broken_links"]
        record["public_source_links"] = public_source_links(execution / TARGET)
        shutil.copyfile(fixture / "probes.json", execution / "probes.json")
        downstream = session(execution.parent, execution, HANDOFF_EXEC_PROMPT if handoff else EXEC_PROMPT,
                             args, sandbox="read-only", env=env)
        record["execute"] = dict(fusion_eval.session_stats(downstream),
                                 skill_read_observed=fusion_eval.read_observed(downstream, TARGET))
        if "runner_error" in downstream:
            return dict(record, runner_error=downstream["runner_error"], failed_stage="execute")
    response = fusion_eval.load_object(downstream["answer"])
    record["cases"] = grade(response, oracle)
    record["checks"].update(response_keys=set(response) == set(oracle),
                            downstream=all(case["passed"] for case in record["cases"].values()))
    return record


def summarize(records):
    summary = {}
    for group in sorted({record["group"] for record in records}):
        runs = [r for r in records if r["group"] == group]
        scored = [r for r in runs if "runner_error" not in r]
        cases = [case for attempt in scored for case in attempt.get("cases", {}).values()]
        report = {
            "attempts": len(runs),
            "runner_errors": sum("runner_error" in r for r in runs),
            "packaged_links_pass": sum(r.get("checks", {}).get("packaged_links", False) for r in scored),
            "complete_passes": sum(all(r["checks"].values()) for r in scored),
            "behavior": [sum(case["passed"] for case in cases), len(cases)],
            "author_input_tokens": [(r.get("author", {}).get("usage") or {}).get("input_tokens") for r in runs],
        }
        citations = [found for r in runs for found in r.get("public_source_links", {}).values()]
        if citations:
            report["public_source_links"] = [sum(citations), len(citations)]
        if cases and isinstance(cases[0]["expected"], dict):
            for field in ("outcome", "destination"):
                report[field] = [sum(isinstance(case["observed"], dict)
                                     and field in case["observed"] and case["observed"][field] == case["expected"][field]
                                     for case in cases), len(cases)]
        summary[group] = report
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previous", type=Path)
    parser.add_argument("--model")
    parser.add_argument("--runs", type=int, default=1)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--handoff", action="store_true", help="run the project-specific policy variant")
    parser.add_argument("--group", action="append", choices=("bare", "previous", "current"))
    parser.add_argument("--explicit", action="store_true")
    args = parser.parse_args()
    if args.runs < 1 or args.workers < 1:
        parser.error("--runs and --workers must be positive")
    if args.previous and not (args.previous / "SKILL.md").is_file():
        parser.error("--previous must point to a Skill folder")
    if "previous" in (args.group or []) and not args.previous:
        parser.error("--group previous requires --previous")
    if not shutil.which("codex"):
        parser.error("codex is required")
    spec = importlib.util.spec_from_file_location("agent_eval", TESTS / "agent-eval.py")
    agent = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(agent)
    root = Path(tempfile.mkdtemp(prefix="sqlite-fusion-eval-")).resolve()
    print(f"Artifacts: {root}", flush=True)
    groups = [("bare", None)] + ([("previous", args.previous.resolve())] if args.previous else []) + [("current", CURRENT)]
    if args.group:
        groups = [(group, skill) for group, skill in groups if group in args.group]

    def run_group(task):
        group, skill, attempt = task
        try:
            result = run(root / f"{group}-{attempt}", group, skill, args, agent.codex_session, agent.snapshot)
        except (OSError, ValueError) as exc:
            result = {"group": group, "runner_error": type(exc).__name__}
        return dict(result, attempt=attempt)

    tasks = [(group, skill, attempt) for attempt in range(1, args.runs + 1) for group, skill in groups]
    records = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for result in pool.map(run_group, tasks):
            records.append(result)
            print(json.dumps(result, ensure_ascii=False), flush=True)
    (root / "report.json").write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8")
    summary = summarize(records)
    (root / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"summary": summary}), flush=True)
    return int(any("runner_error" in r or (r["group"] == "current" and not all(r["checks"].values()))
                   for r in records))


if __name__ == "__main__":
    sys.exit(main())
