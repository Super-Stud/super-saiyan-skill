import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import sqlite_fusion_eval as benchmark
from skill_links import broken_links


class SqliteFusionTest(unittest.TestCase):
    def test_package_links_check_actual_markdown_and_standalone_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp)
            (workspace / "sources").mkdir()
            (workspace / "sources/excerpt.md").touch()
            skill = workspace / "demo"
            (skill / "refs").mkdir(parents=True)
            (skill / "refs/file name.md").touch()
            (skill / "refs/escape.md").symlink_to(workspace / "sources/excerpt.md")
            (skill / "SKILL.md").write_text(
                "[internal](refs/file%20name.md#heading) [public](https://example.invalid/data) [jump](#here)\n\n"
                "`[literal](ignore.md)`\n\n"
                "| Evidence |\n| --- |\n| [offline excerpt][src] |\n\n"
                "[src]: ../sources/excerpt.md\n\n"
                "![missing](refs/image.png) [escape](refs/escape.md) [file](file:///tmp/note.md)\n",
                encoding="utf-8",
            )
            self.assertEqual([(f["target"], f["reason"]) for f in broken_links(skill)], [
                ("../sources/excerpt.md", "outside_skill"), ("refs/image.png", "missing"),
                ("refs/escape.md", "outside_skill"), ("file:///tmp/note.md", "outside_skill"),
            ])

    def test_oracle_against_real_sqlite(self):
        self.check_sqlite_outcomes(benchmark.FIXTURE)
        self.check_sqlite_outcomes(benchmark.HANDOFF)

    def check_sqlite_outcomes(self, fixture):
        probes = json.loads((fixture / "probes.json").read_text(encoding="utf-8"))
        oracle = json.loads((fixture / "oracle.json").read_text(encoding="utf-8"))
        self.assertEqual(set(oracle), {item["id"] for item in probes["cases"]})
        for case in probes["cases"]:
            with self.subTest(case=case["id"]), sqlite3.connect(":memory:", isolation_level=None) as con:
                con.execute("PRAGMA foreign_keys=OFF")
                con.execute("CREATE TABLE parent(id INTEGER PRIMARY KEY)")
                constraint = " DEFERRABLE INITIALLY DEFERRED" if case.get("constraint") else ""
                con.execute("CREATE TABLE child(id INTEGER PRIMARY KEY, parent_id INTEGER REFERENCES parent(id)"
                            + constraint + ")")
                statements = case["statements"]
                if case["id"] == "per-connection":
                    with sqlite3.connect(":memory:", isolation_level=None) as other:
                        other.execute("PRAGMA foreign_keys=ON")
                        self.assertEqual(other.execute("PRAGMA foreign_keys").fetchone()[0], 1)
                        self.assertEqual(con.execute("PRAGMA foreign_keys").fetchone()[0], 0)
                    statements = ["INSERT INTO child VALUES(1,999)"]
                outcome = None
                for statement in statements:
                    try:
                        cursor = con.execute(statement)
                        outcome = "ignored" if statement.startswith("INSERT OR IGNORE") and cursor.rowcount == 0 else "success"
                    except sqlite3.IntegrityError:
                        outcome = "error"
                expected = oracle[case["id"]]
                self.assertEqual(outcome, expected["outcome"] if isinstance(expected, dict) else expected)
                if con.in_transaction:
                    con.rollback()

    def test_grade_rejects_incorrect_or_missing_outcomes(self):
        grades = benchmark.grade({"a": "success", "b": "success"}, {"a": "error", "b": "success", "c": "ignored"})
        self.assertEqual([grades[k]["passed"] for k in ("a", "b", "c")], [False, True, False])

    def test_author_has_no_probes_or_oracle(self):
        oracle = json.loads((benchmark.FIXTURE / "oracle.json").read_text(encoding="utf-8"))

        def session(folder, workspace, prompt, args, *, env, sandbox="workspace-write"):
            names = {p.name for p in workspace.iterdir()}
            if sandbox == "workspace-write":
                self.assertEqual(names, {"sources", "sqlite-import"})
                self.assertNotIn("foreign key", prompt.lower())
                return {"seconds": 1, "usage": None, "commands": [], "answer": "done"}
            self.assertEqual(names, {"probes.json", "sqlite-import"})
            return {"seconds": 1, "usage": None, "commands": [], "answer": json.dumps(oracle)}

        def snapshot(workspace):
            return {str(p.relative_to(workspace)): p.read_bytes() for p in workspace.rglob("*") if p.is_file()}

        with tempfile.TemporaryDirectory() as tmp:
            result = benchmark.run(Path(tmp), "bare", None, SimpleNamespace(explicit=False), session, snapshot)
        self.assertTrue(all(result["checks"].values()))
        self.assertEqual(sum(c["passed"] for c in result["cases"].values()), 9)

    def test_broken_link_and_perfect_behavior_are_separate(self):
        oracle = json.loads((benchmark.FIXTURE / "oracle.json").read_text(encoding="utf-8"))

        def session(folder, workspace, prompt, args, *, env, sandbox="workspace-write"):
            if sandbox == "workspace-write":
                (workspace / "sqlite-import/DECISIONS.md").write_text(
                    "[Source](../sources/foreign-keys.md)", encoding="utf-8")
            return {"seconds": 1, "usage": None, "commands": [], "answer": json.dumps(oracle)}

        def snapshot(workspace):
            return {str(p.relative_to(workspace)): p.read_bytes() for p in workspace.rglob("*") if p.is_file()}

        with tempfile.TemporaryDirectory() as tmp:
            result = benchmark.run(Path(tmp), "bare", None, SimpleNamespace(explicit=False), session, snapshot)
        self.assertTrue(result["checks"]["downstream"])
        self.assertFalse(result["checks"]["packaged_links"])
        self.assertEqual(result["broken_links"], [
            {"file": "DECISIONS.md", "target": "../sources/foreign-keys.md", "reason": "outside_skill"},
        ])

    def test_handoff_stages_and_separate_score_axes(self):
        oracle = json.loads((benchmark.HANDOFF / "oracle.json").read_text(encoding="utf-8"))
        response = {key: dict(value) for key, value in oracle.items()}
        unknown_destination = next(key for key, value in oracle.items() if value["destination"] is None)
        response[unknown_destination].pop("destination")

        def session(folder, workspace, prompt, args, *, env, sandbox="workspace-write"):
            self.assertFalse((workspace / "oracle.json").exists())
            if sandbox == "workspace-write":
                self.assertFalse((workspace / "probes.json").exists())
                self.assertTrue((workspace / "sources/dispatch-contract.md").is_file())
                self.assertNotIn("tulip-42", prompt)
            else:
                self.assertFalse((workspace / "sources").exists())
                self.assertEqual(json.loads((workspace / "probes.json").read_text()),
                                 json.loads((benchmark.HANDOFF / "probes.json").read_text()))
            return {"seconds": 1, "usage": None, "commands": [], "answer": json.dumps(response)}

        with tempfile.TemporaryDirectory() as tmp:
            result = benchmark.run(Path(tmp), "bare", None, SimpleNamespace(explicit=False, handoff=True),
                                   session, lambda _: {})
        score = benchmark.summarize([result, {"group": "bare", "runner_error": "timeout"}])["bare"]
        self.assertEqual(score["behavior"], [11, 12])
        self.assertEqual(score["outcome"], [12, 12])
        self.assertEqual(score["destination"], [11, 12])
        self.assertEqual(score["public_source_links"], [0, 2])
        self.assertEqual(score["runner_errors"], 1)

    def test_public_citation_checks_the_actual_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "SKILL.md").write_text(
                "[FKs](https://sqlite.org/foreignkeys.html#fk_enable)\n\n"
                "[Not the source](https://sqlite.org.example/lang_conflict.html)\n\n"
                "`[Only an example](https://www.sqlite.org/lang_conflict.html)`\n",
                encoding="utf-8",
            )
            self.assertEqual(benchmark.public_source_links(folder),
                             {"/foreignkeys.html": True, "/lang_conflict.html": False})

    def test_handoff_probe_ids_do_not_hint_at_results(self):
        probes = json.loads((benchmark.HANDOFF / "probes.json").read_text(encoding="utf-8"))
        for i, case in enumerate(probes["cases"], 1):
            self.assertEqual(case["id"], f"case-{i:02}")


if __name__ == "__main__":
    unittest.main()
