"""Stdlib unittest for eval.export_frontend.

Uses tiny synthetic fixtures in temp dirs; does not touch results/.

Run: python -m unittest   (from repo root)
"""

import json
import tempfile
import unittest
from pathlib import Path

from eval import export_frontend


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj))


def write_jsonl(path: Path, records) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in records))


def read_jsonl(path: Path):
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()]


def make_fixture(tmp: Path) -> dict:
    """results/ + suites/ + config/ for suites 's1' (real) and 'dry' (dry_run)."""
    results, suites, config = tmp / "results", tmp / "suites", tmp / "config"
    out = tmp / "out"

    write_json(results / "summary.json", {
        "s1": {"dry_run": False,
               "models": {"zeta": {}, "alpha": {}}},
        "dry": {"dry_run": True, "models": {"ghost": {}}},
    })
    write_json(results / "headline.json", {"s1": {"pooled": {"B_minus_A": 0.2}}})

    write_jsonl(results / "s1" / "raw.jsonl", [
        {"model_alias": "alpha", "status": "error", "model": "bad/alpha"},
        {"model_alias": "alpha", "status": "ok", "model": "org/alpha-v1"},
        {"model_alias": "zeta", "status": "ok", "model": "org/zeta-v2"},
    ])
    write_jsonl(results / "dry" / "raw.jsonl", [
        {"model_alias": "ghost", "status": "ok", "model": "org/ghost"},
    ])

    write_jsonl(suites / "s1" / "tasks.jsonl", [
        {"id": "t1", "reference_passage": "one two three four five"},
        {"id": "t2", "reference_passage": "six seven",
         "control_passage": "inline control text"},
    ])
    write_jsonl(suites / "s1" / "control_pool.jsonl", [
        {"id": "p_far", "text": "a b c d e f g h i j"},   # 10 words, diff 5
        {"id": "p_close", "text": "x y z w"},             # 4 words, diff 1
    ])
    write_jsonl(suites / "dry" / "tasks.jsonl",
                [{"id": "dt1", "control_passage": "x"}])

    write_json(config / "models.json", [
        {"alias": "alpha"}, {"alias": "zeta"}, {"alias": "beta"},
    ])
    write_json(config / "settings.json", {
        "temperature": 0.7, "top_p": 1.0, "max_tokens": 100,
        "repeats": 2, "reasoning_effort": "low", "budget_usd": 60,
    })
    return {"results": results, "suites": suites, "config": config, "out": out}


class TestExportFrontend(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.f = make_fixture(Path(self._tmp.name))

    def run_export(self, make_zip=False, out=None):
        return export_frontend.export(
            self.f["results"], self.f["suites"], self.f["config"],
            out or self.f["out"], make_zip=make_zip,
            generated_at="2026-01-01T00:00:00+00:00",
            source_commit="abc1234")

    def test_missing_control_passage_filled_inline_kept(self):
        self.run_export()
        tasks = {t["id"]: t for t in
                 read_jsonl(self.f["out"] / "tasks" / "s1.jsonl")}
        # closest in word count to the 5-word reference = 4-word p_close
        self.assertEqual(tasks["t1"]["control_passage"], "x y z w")
        self.assertEqual(tasks["t2"]["control_passage"], "inline control text")

    def test_meta_models_ordered_by_config_and_first_ok_model(self):
        self.run_export()
        meta = json.loads((self.f["out"] / "meta.json").read_text())
        self.assertEqual([m["alias"] for m in meta["models"]],
                         ["alpha", "zeta"])
        by_alias = {m["alias"]: m["model"] for m in meta["models"]}
        self.assertEqual(by_alias["alpha"], "org/alpha-v1")  # skips error rec
        self.assertEqual(by_alias["zeta"], "org/zeta-v2")
        self.assertEqual(set(meta["settings"]),
                         {"temperature", "top_p", "max_tokens",
                          "repeats", "reasoning_effort"})
        self.assertEqual(meta["generated_at"], "2026-01-01T00:00:00+00:00")
        self.assertEqual(meta["source_commit"], "abc1234")
        self.assertEqual(meta["schema_version"],
                         export_frontend.SCHEMA_VERSION)

    def test_dry_run_suite_skipped(self):
        self.run_export()
        self.assertFalse((self.f["out"] / "tasks" / "dry.jsonl").exists())
        self.assertFalse((self.f["out"] / "raw" / "dry.jsonl").exists())
        meta = json.loads((self.f["out"] / "meta.json").read_text())
        self.assertNotIn("ghost", [m["alias"] for m in meta["models"]])

    def test_summary_and_raw_are_byte_identical(self):
        self.run_export()
        for name in ("summary.json", "headline.json"):
            self.assertEqual((self.f["results"] / name).read_bytes(),
                             (self.f["out"] / name).read_bytes())
        self.assertEqual((self.f["results"] / "s1" / "raw.jsonl").read_bytes(),
                         (self.f["out"] / "raw" / "s1.jsonl").read_bytes())

    def test_deterministic_output(self):
        out2 = self.f["out"].parent / "out2"
        self.run_export()
        self.run_export(out=out2)
        files1 = sorted(p.relative_to(self.f["out"])
                        for p in self.f["out"].rglob("*") if p.is_file())
        files2 = sorted(p.relative_to(out2)
                        for p in out2.rglob("*") if p.is_file())
        self.assertEqual(files1, files2)
        for rel in files1:
            self.assertEqual((self.f["out"] / rel).read_bytes(),
                             (out2 / rel).read_bytes(), f"{rel} differs")


if __name__ == "__main__":
    unittest.main()
