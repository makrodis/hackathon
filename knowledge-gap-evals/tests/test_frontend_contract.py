"""Contract test: exported frontend_data matches the Lovable frontend's types.

Exports the real results/ + suites/ + config/ into a temp dir and asserts that
every field required by the frontend's src/lib/eval/types.ts is present with
the right JSON type. Skipped if results/summary.json does not exist.

Raw-record contract mirrors eval/run.py: error/timeout records carry only the
common fields plus `error`; the ok-only fields must be absent or null on them.

Run: python -m unittest tests.test_frontend_contract   (from repo root)
"""

import json
import tempfile
import unittest
from pathlib import Path

from eval import export_frontend

REPO_ROOT = Path(export_frontend.__file__).resolve().parent.parent

HINT = ("If this change is intentional, bump SCHEMA_VERSION and update the "
        "Lovable frontend types (src/lib/eval/types.ts).")

ANSWER_TYPES = {"choice", "number", "exact", "set"}
CONDITIONS = {"A", "B", "C"}
STATUSES = {"ok", "error", "timeout"}
WRONG_KINDS = {"stale", "other_wrong", None}
COND_INTS = ("n_tasks", "n_records", "n_unparseable", "n_truncated",
             "n_correct", "n_stale", "n_other_wrong")
USAGE_INTS = ("prompt_tokens", "completion_tokens", "total_tokens")
# written only on status == "ok" records by eval/run.py
OK_ONLY_FIELDS = ("model", "response", "parsed", "correct", "parseable",
                  "truncated", "wrong_kind", "finish_reason", "reasoning_len",
                  "usage", "latency_s")


def read_jsonl(path: Path):
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()]


# --- typed-field helpers; bad(fname, field, why) must raise on violation ---

def _req(obj, key, fname, bad):
    if not isinstance(obj, dict) or key not in obj:
        bad(fname, key, "missing")
    return obj[key]


def _int(obj, key, fname, bad):
    v = _req(obj, key, fname, bad)
    if type(v) is not int:
        bad(fname, key, f"expected int, got {v!r}")
    return v


def _num(obj, key, fname, bad):
    v = _req(obj, key, fname, bad)
    if type(v) not in (int, float):
        bad(fname, key, f"expected number, got {v!r}")
    return v


def _str(obj, key, fname, bad):
    v = _req(obj, key, fname, bad)
    if not isinstance(v, str):
        bad(fname, key, f"expected str, got {v!r}")
    return v


def _str_or_null(obj, key, fname, bad):
    v = _req(obj, key, fname, bad)
    if v is not None and not isinstance(v, str):
        bad(fname, key, f"expected str | null, got {v!r}")
    return v


def _bool(obj, key, fname, bad):
    v = _req(obj, key, fname, bad)
    if type(v) is not bool:
        bad(fname, key, f"expected bool, got {v!r}")
    return v


def _obj(obj, key, fname, bad):
    v = _req(obj, key, fname, bad)
    if not isinstance(v, dict):
        bad(fname, key, f"expected object, got {v!r}")
    return v


def _ci95(obj, key, fname, bad):
    v = _req(obj, key, fname, bad)
    if (not isinstance(v, list) or len(v) != 2
            or not all(type(x) in (int, float) for x in v)):
        bad(fname, key, f"expected [number, number], got {v!r}")
    return v


def _gap(obj, key, fname, bad):
    """{gap: number, ci95: [number, number]}."""
    blk = _obj(obj, key, fname, bad)
    ctx = f"{fname}.{key}"
    _num(blk, "gap", ctx, bad)
    _ci95(blk, "ci95", ctx, bad)
    return blk


def _conditions(conds, ctx, bad):
    if set(conds) != CONDITIONS:
        bad(ctx, "conditions", f"expected keys A/B/C, got {sorted(conds)}")
    for c, blk in conds.items():
        cctx = f"{ctx}.conditions[{c}]"
        _num(blk, "accuracy", cctx, bad)
        _ci95(blk, "ci95", cctx, bad)
        for k in COND_INTS:
            _int(blk, k, cctx, bad)


def _gap_block(blk, ctx, bad):
    """conditions A/B/C + repeat_agreement + B_minus_A + C_minus_A."""
    _conditions(_obj(blk, "conditions", ctx, bad), ctx, bad)
    _num(blk, "repeat_agreement", ctx, bad)
    _gap(blk, "B_minus_A", ctx, bad)
    _gap(blk, "C_minus_A", ctx, bad)


def _headline_block(blk, ctx, bad):
    """{A, B, C: number, B_minus_A, C_minus_A: {gap, ci95}}."""
    for c in "ABC":
        _num(blk, c, ctx, bad)
    _gap(blk, "B_minus_A", ctx, bad)
    _gap(blk, "C_minus_A", ctx, bad)


def check_raw_record(r, ctx, bad):
    """Validate one raw.jsonl record against the frontend contract.

    bad(fname, field, why) is called on any violation and must raise.
    """
    for k in ("suite", "task_id", "model_alias"):
        _str(r, k, ctx, bad)
    _str_or_null(r, "category", ctx, bad)  # run.py uses task.get("category")
    cond = _req(r, "condition", ctx, bad)
    if cond not in CONDITIONS:
        bad(ctx, "condition", f"expected A|B|C, got {cond!r}")
    _int(r, "repeat", ctx, bad)
    st = _req(r, "status", ctx, bad)
    if st not in STATUSES:
        bad(ctx, "status", f"expected {sorted(STATUSES)}, got {st!r}")

    if st == "ok":
        for k in ("model", "response"):
            _str(r, k, ctx, bad)
        _str_or_null(r, "parsed", ctx, bad)
        for k in ("correct", "parseable", "truncated"):
            _bool(r, k, ctx, bad)
        wk = _req(r, "wrong_kind", ctx, bad)
        if wk not in WRONG_KINDS:
            bad(ctx, "wrong_kind",
                f"expected stale | other_wrong | null, got {wk!r}")
        _str_or_null(r, "finish_reason", ctx, bad)
        rl = _req(r, "reasoning_len", ctx, bad)
        if rl is not None and type(rl) is not int:
            bad(ctx, "reasoning_len", f"expected int | null, got {rl!r}")
        usage = _obj(r, "usage", ctx, bad)
        for k in USAGE_INTS:
            _int(usage, k, f"{ctx}.usage", bad)
        _num(r, "latency_s", ctx, bad)
    elif st in ("error", "timeout"):
        _str(r, "error", ctx, bad)
        for k in OK_ONLY_FIELDS:
            if k in r and r[k] is not None:
                bad(ctx, k,
                    f"must be absent or null on status={st!r}, got {r[k]!r}")


class TestFrontendContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        results = REPO_ROOT / "results"
        if not (results / "summary.json").exists():
            raise unittest.SkipTest(
                "results/summary.json not found — run the harness first")
        cls._tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls._tmp.cleanup)
        cls.out = Path(cls._tmp.name) / "frontend_data"
        export_frontend.export(results, REPO_ROOT / "suites",
                               REPO_ROOT / "config", cls.out)
        cls.summary = json.loads((cls.out / "summary.json").read_text())
        cls.headline = json.loads((cls.out / "headline.json").read_text())
        cls.meta = json.loads((cls.out / "meta.json").read_text())
        cls.suite_names = [
            s for s, e in cls.summary.items()
            if s != "example" and not (e or {}).get("dry_run")]
        cls.tasks = {s: read_jsonl(cls.out / "tasks" / f"{s}.jsonl")
                     for s in cls.suite_names}
        cls.raw = {s: read_jsonl(cls.out / "raw" / f"{s}.jsonl")
                   for s in cls.suite_names}

    def bad(self, fname, field, why):
        self.fail(f"{fname}: field {field} {why}. {HINT}")

    # thin wrappers so existing call sites stay terse
    def t_int(self, obj, key, fname):
        return _int(obj, key, fname, self.bad)

    def t_num(self, obj, key, fname):
        return _num(obj, key, fname, self.bad)

    def t_str(self, obj, key, fname):
        return _str(obj, key, fname, self.bad)

    def t_bool(self, obj, key, fname):
        return _bool(obj, key, fname, self.bad)

    def t_obj(self, obj, key, fname):
        return _obj(obj, key, fname, self.bad)

    def req(self, obj, key, fname):
        return _req(obj, key, fname, self.bad)

    # --- contract assertions ---

    def test_summary_contract(self):
        for suite, e in self.summary.items():
            ctx = f"summary.json[{suite}]"
            for k in ("n_records", "n_ok", "n_error", "n_timeout",
                      "n_repeats"):
                self.t_int(e, k, ctx)
            for k in ("has_stale", "dry_run"):
                self.t_bool(e, k, ctx)
            self.t_num(e, "baseline_random", ctx)
            models = self.t_obj(e, "models", ctx)
            pooled = self.t_obj(e, "pooled", ctx)
            percat = self.t_obj(e, "per_category_B_minus_A", ctx)
            _gap_block(pooled, f"{ctx}.pooled", self.bad)
            for alias, blk in models.items():
                _gap_block(blk, f"{ctx}.models[{alias}]", self.bad)
            for alias, cats in percat.items():
                for cat, c in cats.items():
                    cctx = (f"{ctx}.per_category_B_minus_A"
                            f"[{alias}][{cat}]")
                    self.t_num(c, "B_minus_A", cctx)
                    self.t_int(c, "n_tasks", cctx)
                    self.t_int(c, "n_shared", cctx)

    def test_headline_contract(self):
        for suite, e in self.headline.items():
            ctx = f"headline.json[{suite}]"
            self.t_int(e, "n_tasks", ctx)
            self.t_int(e, "n_repeats", ctx)
            self.t_num(e, "baseline_random", ctx)
            _headline_block(self.t_obj(e, "pooled", ctx),
                            f"{ctx}.pooled", self.bad)
            for alias, blk in self.t_obj(e, "models", ctx).items():
                _headline_block(blk, f"{ctx}.models[{alias}]", self.bad)

    def test_tasks_contract(self):
        for s, tasks in self.tasks.items():
            self.assertTrue(tasks, f"tasks/{s}.jsonl is empty. {HINT}")
            for t in tasks:
                ctx = f"tasks/{s}.jsonl[{t.get('id', '?')}]"
                for k in ("id", "category", "question"):
                    self.t_str(t, k, ctx)
                at = self.req(t, "answer_type", ctx)
                if at not in ANSWER_TYPES:
                    self.bad(ctx, "answer_type",
                             f"expected one of {sorted(ANSWER_TYPES)}, "
                             f"got {at!r}")
                gold = self.req(t, "gold", ctx)
                if type(gold) not in (str, int, float, list):
                    self.bad(ctx, "gold",
                             f"expected str | number | list, got {gold!r}")
                for k in ("reference_passage", "control_passage"):
                    if not self.t_str(t, k, ctx):
                        self.bad(ctx, k, "must be non-empty")
                for k in ("source_url", "source_title",
                          "source_excerpt_summary"):
                    self.t_str(t, k, ctx)
                self.t_bool(t, "verified", ctx)
                if at == "choice":
                    ch = self.req(t, "choices", ctx)
                    if (not isinstance(ch, list)
                            or not all(isinstance(x, str) for x in ch)):
                        self.bad(ctx, "choices",
                                 f"expected list of str, got {ch!r}")

    def test_raw_contract(self):
        for s, records in self.raw.items():
            self.assertTrue(records, f"raw/{s}.jsonl is empty. {HINT}")
            for r in records:
                ctx = f"raw/{s}.jsonl[{r.get('task_id', '?')} " \
                      f"{r.get('model_alias', '?')} " \
                      f"{r.get('condition', '?')}#{r.get('repeat', '?')}]"
                check_raw_record(r, ctx, self.bad)

    def test_meta_contract(self):
        fname = "meta.json"
        models = self.req(self.meta, "models", fname)
        if not isinstance(models, list):
            self.bad(fname, "models", f"expected list, got {models!r}")
        for m in models:
            self.t_str(m, "alias", f"{fname}.models[]")
            self.t_str(m, "model", f"{fname}.models[]")
        settings = self.t_obj(self.meta, "settings", fname)
        for k in ("temperature", "top_p", "max_tokens", "repeats",
                  "reasoning_effort"):
            self.req(settings, k, f"{fname}.settings")
        self.t_str(self.meta, "generated_at", fname)
        sc = self.req(self.meta, "source_commit", fname)
        if sc is not None and not isinstance(sc, str):
            self.bad(fname, "source_commit",
                     f"expected str | null, got {sc!r}")
        sv = self.req(self.meta, "schema_version", fname)
        if sv != export_frontend.SCHEMA_VERSION:
            self.bad(fname, "schema_version",
                     f"expected {export_frontend.SCHEMA_VERSION}, got {sv!r}")

    def test_files_present_and_task_ids_link(self):
        for s in self.suite_names:
            self.assertTrue((self.out / "tasks" / f"{s}.jsonl").exists(),
                            f"tasks/{s}.jsonl missing. {HINT}")
            self.assertTrue((self.out / "raw" / f"{s}.jsonl").exists(),
                            f"raw/{s}.jsonl missing. {HINT}")
            task_ids = {t["id"] for t in self.tasks[s]}
            for r in self.raw[s]:
                self.assertIn(
                    r["task_id"], task_ids,
                    f"raw/{s}.jsonl: task_id {r['task_id']!r} not in "
                    f"tasks/{s}.jsonl. {HINT}")

    def test_raw_record_validator_synthetic(self):
        """run.py-shaped timeout record passes; ok record missing
        `response` fails. Synthetic — does not touch real data."""
        def fail(fname, field, why):
            raise AssertionError(f"{fname}: field {field} {why}")

        timeout_rec = {  # exactly what eval/run.py writes on ApiTimeout
            "suite": "coding", "task_id": "t1", "category": None,
            "model_alias": "m", "condition": "A", "repeat": 1,
            "status": "timeout", "error": "request timed out after 300s",
        }
        check_raw_record(timeout_rec, "synthetic", fail)

        ok_rec = {
            "suite": "coding", "task_id": "t1", "category": "cat",
            "model_alias": "m", "model": "org/m", "response": "ANSWER: 1",
            "condition": "B", "repeat": 2, "status": "ok",
            "parsed": "1", "correct": True, "parseable": True,
            "wrong_kind": None, "truncated": False,
            "finish_reason": "stop", "reasoning_len": 0,
            "usage": {"prompt_tokens": 1, "completion_tokens": 1,
                      "total_tokens": 2},
            "latency_s": 0.5,
        }
        check_raw_record(ok_rec, "synthetic", fail)  # complete record passes
        del ok_rec["response"]
        with self.assertRaises(AssertionError):
            check_raw_record(ok_rec, "synthetic", fail)


if __name__ == "__main__":
    unittest.main()
