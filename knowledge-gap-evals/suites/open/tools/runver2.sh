#!/bin/bash
cd /tmp/open
for f in "$@"; do
  id=$(basename $f .txt)
  ( mkdir -p /tmp/open/vwork/$id; cd /tmp/open/vwork/$id; claude -p "$(cat /tmp/open/$f)

Note: CMS publishes the ICD-10-CM files as ZIP archives linked from the source page (e.g. '2027 Code Descriptions in Tabular Order', '2027 Addendum', '2027 Conversion Table', and the FY 2027 guidelines PDF). You may download them with curl into the current directory and inspect them with unzip/grep/python. Use only these official files." --allowedTools "WebFetch,WebSearch,Bash" --output-format text > /tmp/open/vo/$id.out 2>&1 ) &
done
wait
echo ALLDONE
