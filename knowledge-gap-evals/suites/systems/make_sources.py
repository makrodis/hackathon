"""Regenerate SOURCES.md from tasks.jsonl. Run: python3 suites/systems/make_sources.py"""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
rows = [json.loads(l) for l in open(HERE / "tasks.jsonl") if l.strip()]
out = ["# SLO-Knobs (systems) sources", "",
       "Every page below was opened and read on 2026-12-05 (AWS pages fetched with curl because the "
       "webfetch tool got HTTP 403; content is the same public page). The fact column says where on "
       "the page the gold-deciding fact is.", "",
       "| id | category | source | fact used |", "|---|---|---|---|"]
for t in rows:
    fact = t["source_excerpt_summary"].replace("|", "/")
    out.append(f"| {t['id']} | {t['category']} | [{t['source_title']}]({t['source_url']}) | {fact} |")
(HERE / "SOURCES.md").write_text("\n".join(out) + "\n")
print(len(rows), "rows")
