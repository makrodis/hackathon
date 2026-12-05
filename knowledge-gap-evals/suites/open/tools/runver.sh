#!/bin/bash
cd /tmp/open
for f in "$@"; do
  id=$(basename $f .txt)
  ( claude -p "$(cat $f)" --allowedTools "WebFetch,WebSearch" --output-format text > vo/$id.out 2>&1 ) &
done
wait
echo ALLDONE
