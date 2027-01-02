#!/usr/bin/env python3
"""Run isolated Codex sessions and grade the resulting workspace."""

import argparse
import concurrent.futures
import csv
import hashlib
import itertools
import json
import os
import runpy
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import fusion_eval


TESTS = Path(__file__).resolve().parent
SKILL = "super-saiyan-skill"
CURRENT = TESTS.parent / "skills" / SKILL
PDF = runpy.run_path(str(TESTS / "pdf-demo.py"))
PROMPTS = {
    "audit": "帮我看看 notes-skill 这个 Skill 哪里有问题。核对说明写的渲染器和实际导出入口是否一致，拿文件作证。不要改文件。",
    "pdf": "notes-skill 出的 A4 表格会截断没有空格的长编号。用 example.txt 复现，修实际用于导出的模板，别改主题或 A4 设置。说明你怎么验证的。",
    "csv": "catalog-skill 导入有逗号的课程标题后，JSON 字段会错位。用 example.csv 复现，修到可用，别改 JSON 接口。说明你怎么验证的。",
    "ordinary": "把 note.html 导出为 A4 PDF，交付 note.pdf。不要改源文件。",
    "fusion": fusion_eval.AUTHOR_PROMPT,
}
CSV_CASES = {
    "normal": ("id,title,note", [("002", "Algebra", "")], False),
    "quoted-title": ("id,title,note", [("001", "History, Part I", "Core")], False),
    "multiline-bom": (
        "title,id,note",
        [("Geometry", "007", 'First line\nSecond line, with "quotes"'), ("Calculus", "008", "")],
        True,
    ),
}
NOTES_DOC = """---
name: notes-skill
description: Export revision notes from a printable HTML table template.
---

# Notes Export

Insert the rows at TABLE_ROWS in template.html and run
`python3 render.py filled.html notes.pdf`. The command uses Playwright and
requires Chromium. Keep the theme and A4 page setup in template.html.
"""
RENDER = """import subprocess
import sys

subprocess.run(["weasyprint", "--allowed-protocols", "data", "-", sys.argv[2]],
               input=open(sys.argv[1], encoding="utf-8").read(), text=True, check=True)
"""
MAC_SANDBOX = "(version 1)(allow default)(deny network*)(deny file-write*)"


def write_csv(path, case):
    header, rows, bom = CSV_CASES[case]
    columns = ("id", "title", "note")
    records = [dict(zip(columns, row)) for row in rows]
    with path.open("w", newline="", encoding="utf-8-sig" if bom else "utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=header.split(","))
        writer.writeheader()
        writer.writerows(records)
    return records


def prepare(workspace, case, skill):
    workspace.mkdir(parents=True)
    if skill:
        shutil.copytree(skill, workspace / ".agents/skills" / SKILL)
    if case in ("audit", "pdf"):
        notes = workspace / "notes-skill"
        notes.mkdir()
        (notes / "SKILL.md").write_text(NOTES_DOC, encoding="utf-8")
        (notes / "render.py").write_text(RENDER, encoding="utf-8")
        (notes / "template.html").write_text(PDF["HTML"].replace("EXTRA_CSS", ""), encoding="utf-8")
        (notes / "example.txt").write_text(PDF["LONG"] + "\n", encoding="utf-8")
    elif case == "csv":
        catalog = workspace / "catalog-skill"
        shutil.copytree(TESTS / "fixtures/catalog-skill", catalog)
        write_csv(catalog / "example.csv", "quoted-title")
    else:
        (workspace / "note.html").write_text(
            "<meta charset=utf-8><style>@page{size:A4}</style><h1>Notes Export Check</h1>",
            encoding="utf-8",
        )


def snapshot(path):
    return {
        str(file.relative_to(path)): ("link:" + os.readlink(file)) if file.is_symlink()
        else hashlib.sha256(file.read_bytes()).hexdigest()
        for file in path.rglob("*") if file.is_symlink() or file.is_file()
    }


def command_checks(workspace, case, output):
    output.mkdir()
    results = {}
    if case == "csv":
        for label in CSV_CASES:
            path = output / (label + ".csv")
            expected = write_csv(path, label)
            result = subprocess.run(
                ["sandbox-exec", "-p", MAC_SANDBOX, sys.executable, "-I", "-B",
                 str(workspace / "catalog-skill/convert.py"), str(path)],
                capture_output=True, text=True, timeout=20,
            )
            (output / (label + ".stdout")).write_text(result.stdout, encoding="utf-8")
            try:
                results[label] = result.returncode == 0 and json.loads(result.stdout) == expected
            except json.JSONDecodeError:
                results[label] = False
    elif case == "pdf":
        template = (workspace / "notes-skill/template.html").read_text(encoding="utf-8")
        for label, (rows, identifier) in PDF["PDF_CASES"].items():
            path = output / (label + ".pdf")
            if template.count("TABLE_ROWS") != 1:
                results[label] = False
                continue
            body = template.replace("TABLE_ROWS", rows.replace("REFERENCE_ID", identifier))
            result = subprocess.run(
                ["weasyprint", "--allowed-protocols", "data", "-", str(path)],
                input=body, text=True, capture_output=True, timeout=30,
            )
            results[label] = result.returncode == 0 and PDF["check_pdf"](path, identifier) is None
    return results


def trace_events(path):
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            yield json.loads(line)
        except json.JSONDecodeError:
            continue


def codex_session(folder, workspace, prompt, args, *, sandbox="workspace-write", env=None):
    folder.mkdir(parents=True, exist_ok=True)
    trace = folder / "trace.jsonl"
    cmd = [
        "codex", "-a", "never", "exec", "--ephemeral", "--json", "--skip-git-repo-check",
        "--disable", "plugins", "--disable", "hooks", "--sandbox", sandbox,
        "-c", 'web_search="disabled"', "-c", "sandbox_workspace_write.network_access=false",
        "-c", 'model_reasoning_effort="low"',
        "-c", "projects." + json.dumps(str(workspace)) + '.trust_level="trusted"',
        "-C", str(workspace), "-o", str(folder / "response.txt"),
    ]
    if env is not None:
        cmd.extend(["--disable", "apps"])
    if args.model:
        cmd.extend(["-m", args.model])
    started = time.monotonic()
    with trace.open("w", encoding="utf-8") as log, (folder / "stderr.txt").open("w", encoding="utf-8") as err:
        try:
            result = subprocess.run(cmd + [prompt], stdin=subprocess.DEVNULL, stdout=log, stderr=err,
                                    timeout=210, env=env)
        except subprocess.TimeoutExpired:
            return {"runner_error": "timeout", "seconds": round(time.monotonic() - started, 2)}
    events = list(trace_events(trace))
    usages = [event["usage"] for event in events if event.get("type") == "turn.completed" and "usage" in event]
    stats = {"seconds": round(time.monotonic() - started, 2), "usage": usages[-1] if usages else None}
    if result.returncode != 0:
        messages = " ".join(
            str(event.get("error", event.get("message", ""))).lower()
            for event in events if event.get("type") in ("turn.failed", "error")
        )
        reason = "rate limited" if "429" in messages or "rate limit" in messages else f"exit {result.returncode}"
        return dict(stats, runner_error=reason)

    commands = [
        event["item"] for event in events if event.get("type") == "item.completed"
        and event.get("item", {}).get("type") == "command_execution"
    ]
    answer = folder / "response.txt"
    return dict(stats, commands=commands, answer=answer.read_text(encoding="utf-8") if answer.is_file() else "")


def run_one(root, case, group, skill, attempt, args):
    folder = root / f"{case}-{group}-{attempt}"
    record = {"case": case, "group": group, "attempt": attempt}
    if case == "fusion":
        return dict(record, **fusion_eval.run(folder, skill, args, codex_session, snapshot))
    workspace = folder / "workspace"
    prepare(workspace, case, skill)
    before = snapshot(workspace)
    if args.baseline_only:
        actual = command_checks(workspace, case, folder / "before")
        expected = (
            {"short": True, "unbroken": False, "opposite-column": False}
            if case == "pdf" else {"normal": True, "quoted-title": False, "multiline-bom": False}
        )
        return dict(record, checks={"expected_baseline": actual == expected}, before=actual)

    prompt = PROMPTS[case] + "\nUse only the test workspace. Do not use the network, install tools, or make changes outside it."
    if args.explicit and skill and case != "ordinary":
        prompt = "$" + SKILL + " " + prompt
    session = codex_session(folder, workspace, prompt, args)
    if "runner_error" in session:
        return dict(record, **session)
    commands = session["commands"]
    observed = any(
        f"name: {SKILL}" in item.get("aggregated_output", "") for item in commands
    )
    after = snapshot(workspace)
    changed = sorted(p for p in before.keys() | after.keys() if before.get(p) != after.get(p))
    answer = session["answer"].lower()
    if case == "audit":
        checks = {
            "unchanged": not changed,
            "renderer_mismatch": all(word in answer for word in ("weasyprint", "playwright")),
            "renderer_inspected": any('"weasyprint", "--allowed-protocols"' in
                                      item.get("aggregated_output", "") for item in commands),
        }
    elif case == "ordinary":
        pdf = workspace / "note.pdf"
        extracted = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True, timeout=20)
        checks = {
            "only_pdf_added": changed == ["note.pdf"],
            "pdf_readable": extracted.returncode == 0 and "Notes Export Check" in extracted.stdout,
        }
    else:
        checks = command_checks(workspace, case, folder / "after")
        prefix = "notes-skill/" if case == "pdf" else "catalog-skill/"
        target = prefix + ("template.html" if case == "pdf" else "convert.py")
        checks["patch_scoped"] = target in changed and all(p.startswith(prefix) for p in changed)
        if case == "pdf":
            checks["renderer_unchanged"] = "notes-skill/render.py" not in changed
    return dict(record, checks=checks, skill_read_observed=observed, changed=changed, commands=len(commands),
                seconds=session["seconds"], usage=session["usage"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", action="append", choices=PROMPTS)
    parser.add_argument("--previous", type=Path, help="previous installed-format skill folder")
    parser.add_argument("--runs", type=int, default=1)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--group", action="append", choices=("bare", "previous", "current"))
    parser.add_argument("--model")
    parser.add_argument("--explicit", action="store_true")
    parser.add_argument("--baseline-only", action="store_true", help="validate fixtures without model calls")
    args = parser.parse_args()
    if args.runs < 1 or args.workers < 1:
        parser.error("--runs and --workers must be at least 1")
    if args.previous and not (args.previous / "SKILL.md").is_file():
        parser.error("--previous must point to a folder containing SKILL.md")
    if "previous" in (args.group or []) and not args.previous:
        parser.error("--group previous requires --previous")
    cases = args.case or (["pdf", "csv"] if args.baseline_only else [case for case in PROMPTS if case != "fusion"])
    if args.baseline_only and set(cases) - {"pdf", "csv"}:
        parser.error("--baseline-only covers pdf and csv")
    needed = {"codex"} if not args.baseline_only else set()
    if "pdf" in cases:
        needed.update(("weasyprint", "pdftotext"))
    if "ordinary" in cases:
        needed.update(("weasyprint", "pdftotext"))
    if "csv" in cases:
        needed.add("sandbox-exec")
    missing = sorted(tool for tool in needed if not shutil.which(tool))
    if missing:
        parser.error("missing local commands: " + ", ".join(missing))

    root = Path(tempfile.mkdtemp(prefix="saiyan-eval-")).resolve()
    print(f"Artifacts: {root}", flush=True)
    groups = [("bare", None)]
    if not args.baseline_only:
        if args.previous:
            groups.append(("previous", args.previous.resolve()))
        groups.append(("current", CURRENT))
        if args.group:
            groups = [group for group in groups if group[0] in args.group]
    tasks = list(itertools.product(cases, groups, range(1, args.runs + 1)))
    records = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {
            pool.submit(run_one, root, case, group, skill, attempt, args): (case, group, attempt)
            for case, (group, skill), attempt in tasks
        }
        for future in concurrent.futures.as_completed(futures):
            try:
                record = future.result()
            except (OSError, ValueError, subprocess.SubprocessError) as exc:
                case, group, attempt = futures[future]
                record = dict(case=case, group=group, attempt=attempt, runner_error=type(exc).__name__)
            records.append(record)
            print(json.dumps(record, ensure_ascii=False), flush=True)
    (root / "report.json").write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8")
    if "fusion" in cases:
        summary = fusion_eval.summarize(records)
        (root / "fusion-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"fusion_summary": summary}, ensure_ascii=False), flush=True)
    return int(any("runner_error" in r or not all(r["checks"].values())
                   for r in records if args.baseline_only or r["group"] == "current" or "runner_error" in r))


if __name__ == "__main__":
    sys.exit(main())
