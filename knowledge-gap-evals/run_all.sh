#!/usr/bin/env bash
# One command: validate -> run -> analyze, across all (or selected) suites.
#   ./run_all.sh                    real run (needs .env keys)
#   ./run_all.sh --dry-run          mock model, no keys needed
#   ./run_all.sh --dry-run --pilot  10 tasks/suite, 1 repeat
#   ./run_all.sh --suite coding --suite open   selected suites only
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
SUITES=()
RUNARGS=()
while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRY="--dry-run" ;;
    --suite) SUITES+=(--suite "$2"); shift ;;
    --pilot) RUNARGS+=(--max-tasks-per-suite 10 --repeats 1) ;;
    *) RUNARGS+=("$1") ;;
  esac
  shift
done

echo "=== 1/3 validate ==="
"$PY" -m eval.validate $DRY ${SUITES[@]+"${SUITES[@]}"} || \
  echo "note: validation reported errors — bad suites will be skipped at run time."

echo "=== 2/3 run ==="
"$PY" -m eval.run $DRY ${SUITES[@]+"${SUITES[@]}"} ${RUNARGS[@]+"${RUNARGS[@]}"} || exit $?

echo "=== 2.5/3 rescore ==="
"$PY" -m eval.rescore $DRY ${SUITES[@]+"${SUITES[@]}"} || exit $?

echo "=== 3/3 analyze ==="
"$PY" -m eval.analyze $DRY ${SUITES[@]+"${SUITES[@]}"} || exit $?

if [ -n "$DRY" ]; then
  echo "Done (DRY RUN — MOCK DATA). See results/dryrun/summary.md"
else
  echo "Done. See results/summary.md"
fi
