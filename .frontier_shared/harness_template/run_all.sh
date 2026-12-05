#!/usr/bin/env bash
# One command: validate -> run (all models, A/B/C, repeats) -> analyze.
#   ./run_all.sh            real run (needs .env keys)
#   ./run_all.sh --dry-run  mock model, no keys needed
set -u
cd "$(dirname "$0")"

PY=python3
if ! "$PY" -c "import requests" 2>/dev/null; then
  if [ -x .venv/bin/python ]; then PY=.venv/bin/python;
  else
    echo "ERROR: 'requests' not installed for $PY." >&2
    echo "Install deps: pip install -r requirements.txt  (or: uv venv .venv && uv pip install -r requirements.txt)" >&2
    exit 1
  fi
fi
if ! "$PY" -c "import matplotlib" 2>/dev/null; then
  echo "WARNING: matplotlib not installed; chart step will fail." >&2
fi

DRY=""
for a in "$@"; do [ "$a" = "--dry-run" ] && DRY="--dry-run"; done

echo "=== 1/3 validate ==="
if ! "$PY" -m eval.validate $DRY; then
  echo "Validation failed — fix tasks.jsonl (see errors above)." >&2
  exit 1
fi

echo "=== 2/3 run ==="
"$PY" -m eval.run "$@" || exit $?

echo "=== 3/3 analyze ==="
"$PY" -m eval.analyze $DRY || exit $?

if [ -n "$DRY" ]; then
  echo "Done (DRY RUN — MOCK DATA). See results/dryrun/summary.md"
else
  echo "Done. See results/summary.md"
fi
