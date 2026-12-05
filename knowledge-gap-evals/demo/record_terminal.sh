#!/usr/bin/env bash
# Capture a dry-run for use as a 'text' slide in the demo video.
set -u
cd "$(dirname "$0")/.."
./run_all.sh --dry-run "$@" 2>&1 | tee demo/dryrun_output.txt
