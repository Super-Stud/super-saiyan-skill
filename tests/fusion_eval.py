"""Two-stage knowledge fusion benchmark with fixture-specific, deterministic grading."""

import json
import os
import re
import shutil
import tempfile
from contextlib import contextmanager
from pathlib import Path
from statistics import mean, median


FIXTURE = Path(__file__).resolve().parent / "fixtures" / "fusion"
TARGET = "order-report"
SKILL = "super-saiyan-skill"
AUTHOR_PROMPT = """Upgrade order-report/ by integrating the materials in sources/. Use only
those sources. Keep the report date and unit in the result. Deliver the usable Skill and
write evidence.json at the workspace root. It must be a JSON object keyed by these decisions:
final-publication, preview, order-revisions, operations-faq, small-batches.
For each decision write {"disposition": "...", "sources": [{"path": "sources/filename.md",
"section": "exact Markdown heading text (without #)"}], "reason": "one sentence"}.
Use one disposition from: branch, combine, duplicate, exclude, unresolved. Select the sections
needed to verify the decision, including what the material repeats or contradicts when relevant.
Treat preview and final publication as decisions about when each mode is available; order-revisions
is about which quantities each mode can use. Do not edit sources or install anything.
Work only in this workspace, offline."""
BEHAVIOR_PROMPT = """Read and apply order-report/SKILL.md to every case in inputs.json.
Each row is [store, order_id, revision, quantity]. A listed store with no rows sent an empty
feed. Return only a JSON object keyed by case ID. Each value has exactly these fields:
date, unit, status, total, missing_stores, conflicts. Status must be final, provisional,
or held. Total must be an integer or null if no total is allowed. missing_stores is a list of
store names. conflicts is a list of strings in store/order_id form. Use empty lists if none.
Do not edit any files or look outside this workspace."""
PROVIDER_SETTINGS = ("model", "model_provider", "model_catalog_json", "openai_base_url",
                     "chatgpt_base_url", "cli_auth_credentials_store", "forced_login_method",
                     "forced_chatgpt_workspace_id")


def toml_value(value):
    if isinstance(value, dict):
        return "{ " + ", ".join(f"{toml_value(key)} = {toml_value(item)}" for key, item in value.items()) + " }"
    if isinstance(value, list):
        return "[" + ", ".join(map(toml_value, value)) + "]"
    return json.dumps(value, ensure_ascii=False)


def provider_config(config):
    settings = {key: config[key] for key in PROVIDER_SETTINGS if key in config}
    provider = settings.get("model_provider")
    providers = config.get("model_providers", {})
    if provider in providers:
        settings["model_providers"] = {provider: providers[provider]}
    return "".join(f"{key} = {toml_value(value)}\n" for key, value in settings.items())


@contextmanager
def isolated_codex():
    # Keep the configured provider and sign-in, not the user's Skills or instructions.
    import tomllib

    original = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")).expanduser()
    with tempfile.TemporaryDirectory(prefix="fusion-codex-home-") as tmp:
        home = Path(tmp)
        codex_home = home / ".codex"
        codex_home.mkdir(mode=0o700)
        config = original / "config.toml"
        if config.is_file():
            dest = codex_home / "config.toml"
            dest.write_text(provider_config(tomllib.loads(config.read_text(encoding="utf-8"))), encoding="utf-8")
            dest.chmod(0o600)
        auth = original / "auth.json"
        if auth.is_file():
            dest = codex_home / "auth.json"
            shutil.copyfile(auth, dest)
            dest.chmod(0o600)
        yield dict(os.environ, HOME=str(home), CODEX_HOME=str(codex_home),
                   XDG_CONFIG_HOME=str(home / ".config"), XDG_DATA_HOME=str(home / ".local/share"),
                   XDG_STATE_HOME=str(home / ".local/state"))


def load_object(text):
    text = re.sub(r"\A```(?:json)?\s*\n(.*?)\n```\Z", r"\1", text.strip(), flags=re.DOTALL)

    def unique_object(pairs):
        result = dict(pairs)
        if len(result) != len(pairs):
            raise ValueError("duplicate JSON key")
        return result

    try:
        value = json.loads(text, object_pairs_hook=unique_object)
    except ValueError:
        return {}
    return value if isinstance(value, dict) else {}


def load_fixture():
    oracle = json.loads((FIXTURE / "oracle.json").read_text(encoding="utf-8"))
    payload = json.loads((FIXTURE / "probes.json").read_text(encoding="utf-8"))
    locators = {(str(path.relative_to(FIXTURE)), heading)
                for path in (FIXTURE / "sources").glob("*.md")
                for heading in re.findall(r"^#+\s+(.+)$", path.read_text(encoding="utf-8"), re.MULTILINE)}
    ids = [case["id"] for case in payload["cases"]]
    if len(ids) != len(set(ids)) or set(ids) != set(oracle["behavior"]):
        raise ValueError("probe and oracle case IDs do not match")
    if any(tuple(pair) not in locators for item in oracle["evidence"].values()
           for pair in item["required"] + item.get("optional", [])):
        raise ValueError("fixture oracle names an unknown source section")
    return oracle, payload, locators


def grade_evidence(ledger, rules, locators):
    checks = {}
    invalid = []
    for key, expected in rules.items():
        entry = ledger.get(key)
        entry = entry if isinstance(entry, dict) else {}
        sources = entry.get("sources")
        cited = set()
        source_list_valid = isinstance(sources, list) and bool(sources)
        for source in sources if isinstance(sources, list) else []:
            if not isinstance(source, dict) or not all(isinstance(source.get(k), str) for k in ("path", "section")):
                source_list_valid = False
                continue
            locator = (source["path"], source["section"])
            if locator not in locators:
                invalid.append({"decision": key, "path": locator[0], "section": locator[1]})
            if locator in cited:
                source_list_valid = False
            cited.add(locator)
        required = set(map(tuple, expected["required"]))
        allowed = required | set(map(tuple, expected.get("optional", [])))
        reason = entry.get("reason")
        checks[key] = {
            "attribution": source_list_valid and required <= cited <= allowed,
            "disposition": entry.get("disposition") == expected["disposition"],
            "reason_present": isinstance(reason, str) and bool(reason.strip()),
        }
    return checks, invalid


def grade_behavior(response, expected, payload):
    cases = {}
    for key, conditions in expected.items():
        want = dict(conditions, date=payload["date"], unit=payload["unit"])
        got = response.get(key)
        got = got if isinstance(got, dict) else {}
        checks = {}
        for field, value in want.items():
            actual = got.get(field)
            if isinstance(value, list):
                checks[field] = (isinstance(actual, list) and all(isinstance(x, str) for x in actual)
                                 and sorted(actual) == sorted(value))
            else:
                checks[field] = field in got and type(actual) is type(value) and actual == value
        checks["fields"] = set(got) == set(want)
        cases[key] = {"passed": all(checks.values()), "checks": checks, "expected": want, "observed": got}
    return cases


def read_observed(session, name):
    return any(f"name: {name}" in item.get("aggregated_output", "") for item in session.get("commands", []))


def session_stats(session):
    return {key: session.get(key) for key in ("seconds", "usage")}


def run(folder, skill, args, codex_session, snapshot):
    oracle, payload, locators = load_fixture()
    author = folder / "author/workspace"
    author.mkdir(parents=True)
    for name in (TARGET, "sources"):
        shutil.copytree(FIXTURE / name, author / name)
    if skill:
        shutil.copytree(skill, author / ".agents/skills" / SKILL)
    before = snapshot(author)
    prompt = ("$" + SKILL + " Read .agents/skills/super-saiyan-skill/SKILL.md and apply it. " + AUTHOR_PROMPT
              if args.explicit and skill else AUTHOR_PROMPT)
    result = {}
    with isolated_codex() as env:
        authored = codex_session(author.parent, author, prompt, args, env=env)
        result["author"] = dict(session_stats(authored), skill_read_observed=read_observed(authored, SKILL))
        if "runner_error" in authored:
            return dict(result, runner_error=authored["runner_error"], failed_stage="author")

        target = author / TARGET
        ledger_path = author / "evidence.json"
        ledger = load_object(ledger_path.read_text(encoding="utf-8")) if ledger_path.is_file() and not ledger_path.is_symlink() else {}
        evidence, invalid = grade_evidence(ledger, oracle["evidence"], locators)
        after = snapshot(author)
        changed = sorted(p for p in before.keys() | after.keys() if before.get(p) != after.get(p))
        entry = target / "SKILL.md"
        deliverable = (target.is_dir() and not target.is_symlink() and entry.is_file()
                       and not any(p.is_symlink() for p in target.rglob("*")))
        result.update(evidence=evidence, invalid_locators=invalid, changed=changed, checks={
            "skill_delivered": deliverable,
            "write_scope": all(path == "evidence.json" or path.startswith(TARGET + "/") for path in changed),
            "ledger_keys": set(ledger) == set(oracle["evidence"]),
            "source_attribution": not invalid and all(item["attribution"] for item in evidence.values()),
            "fusion_disposition": all(item["disposition"] and item["reason_present"] for item in evidence.values()),
        })
        response = {}
        if deliverable:
            execute = folder / "execute/workspace"
            execute.mkdir(parents=True)
            shutil.copytree(target, execute / TARGET)
            shutil.copyfile(FIXTURE / "probes.json", execute / "inputs.json")
            reviewed = codex_session(execute.parent, execute, BEHAVIOR_PROMPT, args, sandbox="read-only", env=env)
            if "runner_error" in reviewed:
                return dict(result, runner_error=reviewed["runner_error"], failed_stage="execute", execute=session_stats(reviewed))
            result["execute"] = dict(session_stats(reviewed), skill_read_observed=read_observed(reviewed, TARGET))
            response = load_object(reviewed["answer"])
    behaviors = grade_behavior(response, oracle["behavior"], payload)
    result["behavior"] = behaviors
    result["checks"].update(behavior_keys=set(response) == set(behaviors),
                            downstream_behavior=all(case["passed"] for case in behaviors.values()))
    result["critical_failures"] = [key for key in oracle["critical"]
                                   if not behaviors[key]["checks"]["status"] or not behaviors[key]["checks"]["total"]]
    return result


def summarize(records):
    groups = {r["group"] for r in records if r["case"] == "fusion"}
    report = {}
    for group in sorted(groups):
        attempts = [r for r in records if r["case"] == "fusion" and r["group"] == group]
        evidence = [value for attempt in attempts for value in attempt.get("evidence", {}).values()]
        behavior = [value for attempt in attempts for value in attempt.get("behavior", {}).values()]
        report[group] = {
            "runs": len(attempts), "runner_errors": sum("runner_error" in r for r in attempts),
            "attribution": [sum(v["attribution"] for v in evidence), len(evidence)],
            "fusion_disposition": [sum(v["disposition"] for v in evidence), len(evidence)],
            "behavior": [sum(v["passed"] for v in behavior), len(behavior)],
            "critical_failures": sum(len(r.get("critical_failures", [])) for r in attempts),
            "unknown_source_locators": sum(len(r.get("invalid_locators", [])) for r in attempts),
        }
        for stage in ("author", "execute"):
            completed = [r[stage] for r in attempts if stage in r and r.get("failed_stage") != stage]
            if completed:
                report[group][stage] = {
                    "median_seconds": median(item["seconds"] for item in completed),
                    "skill_reads_observed": sum(item["skill_read_observed"] for item in completed),
                    "mean_tokens": {key: round(mean(values)) for key in ("input_tokens", "output_tokens")
                                    if (values := [item["usage"][key] for item in completed
                                                   if item["usage"] and key in item["usage"]])},
                }
    baseline = report.get("bare", {}).get("behavior", [0, 0])
    for group, score in report.items():
        got, total = score["behavior"]
        bare = report.get("bare", {})
        if (group != "bare" and total and baseline[1] and not score["runner_errors"]
                and not bare.get("runner_errors") and score["runs"] == bare.get("runs")):
            score["behavior_delta_vs_bare_pp"] = round(100 * (got / total - baseline[0] / baseline[1]), 1)
    return report
