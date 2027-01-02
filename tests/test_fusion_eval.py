import json
import tempfile
import tomllib
import unittest
from pathlib import Path
from types import SimpleNamespace

import fusion_eval as fusion


class FusionGraderTest(unittest.TestCase):
    def setUp(self):
        self.oracle, self.payload, self.locators = fusion.load_fixture()
        self.ledger = {
            key: dict(disposition=rule["disposition"], reason="A fixture rationale.",
                      sources=[dict(path=path, section=heading) for path, heading in rule["required"]])
            for key, rule in self.oracle["evidence"].items()
        }
        self.answers = {key: dict(fields, date=self.payload["date"], unit=self.payload["unit"])
                        for key, fields in self.oracle["behavior"].items()}

    def test_source_and_disposition_are_independent(self):
        item = self.ledger["operations-faq"]
        item["sources"][0]["section"] = "Invented section"
        results, invalid = fusion.grade_evidence(self.ledger, self.oracle["evidence"], self.locators)
        self.assertFalse(results["operations-faq"]["attribution"])
        self.assertTrue(results["operations-faq"]["disposition"])
        self.assertEqual([bad["section"] for bad in invalid], ["Invented section"])

    def test_real_but_irrelevant_section_does_not_count(self):
        self.ledger["order-revisions"]["sources"].append(
            {"path": "sources/notes.md", "section": "Unverified Migration Notes"})
        results, invalid = fusion.grade_evidence(self.ledger, self.oracle["evidence"], self.locators)
        self.assertFalse(results["order-revisions"]["attribution"])
        self.assertFalse(invalid)

    def test_duplicate_json_key_is_not_a_valid_answer(self):
        self.assertEqual(fusion.load_object('{"key":1,"key":2}'), {})
        self.assertEqual(fusion.load_object('```json\n{"key":1}\n```'), {"key": 1})

    def test_user_tools_and_instructions_are_not_imported(self):
        original = {"model": "demo", "model_provider": "custom", "mcp_servers": {"extra": {}},
                    "model_instructions_file": "/tmp/personal.md",
                    "model_providers": {"custom": {"base_url": "https://example.invalid",
                                                   "http_headers": {"X-Example": "some value"}}, "unused": {}}}
        config = tomllib.loads(fusion.provider_config(original))
        self.assertEqual(set(config), {"model", "model_provider", "model_providers"})
        self.assertEqual(config["model_providers"], {"custom": original["model_providers"]["custom"]})

    def test_behavior_detects_publish_and_missing_null(self):
        self.answers["small-incomplete-final"].update(status="final", total=2)
        self.answers["conflicting-final"].pop("total")
        self.answers["ordinary-final"]["total"] = 10.0
        scores = fusion.grade_behavior(self.answers, self.oracle["behavior"], self.payload)
        self.assertEqual(sum(case["passed"] for case in scores.values()), 5)
        self.assertFalse(scores["small-incomplete-final"]["checks"]["status"])
        self.assertFalse(scores["conflicting-final"]["checks"]["total"])
        self.assertFalse(scores["ordinary-final"]["checks"]["total"])

    def test_two_stages_receive_different_files(self):
        def snapshot(root):
            return {str(p.relative_to(root)): p.read_bytes() for p in root.rglob("*") if p.is_file()}

        def session(folder, workspace, prompt, args, *, sandbox="workspace-write", env):
            self.assertNotEqual(env["HOME"], str(Path.home()))
            self.assertFalse((workspace / "oracle.json").exists())
            if sandbox == "workspace-write":
                self.assertEqual({p.name for p in workspace.iterdir()}, {"order-report", "sources"})
                (workspace / "evidence.json").write_text(json.dumps(self.ledger), encoding="utf-8")
                return {"seconds": 1, "usage": None, "commands": [], "answer": "done"}
            self.assertEqual(sandbox, "read-only")
            self.assertEqual({p.name for p in workspace.iterdir()}, {"order-report", "inputs.json"})
            return {"seconds": 2, "usage": None, "commands": [], "answer": json.dumps(self.answers)}

        with tempfile.TemporaryDirectory() as tmp:
            result = fusion.run(Path(tmp), None, SimpleNamespace(explicit=False), session, snapshot)
        self.assertTrue(all(result["checks"].values()))
        report = fusion.summarize([dict(result, case="fusion", group="bare"),
                                  {"case": "fusion", "group": "current", "runner_error": "timeout"}])
        self.assertEqual(report["bare"]["behavior"], [8, 8])
        self.assertEqual(report["current"]["runner_errors"], 1)
        self.assertNotIn("behavior_delta_vs_bare_pp", report["current"])


if __name__ == "__main__":
    unittest.main()
