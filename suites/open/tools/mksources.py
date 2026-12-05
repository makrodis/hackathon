import json
D="/Users/markusbeasley/Documents/School/random_cs/hackathon/knowledge-gap-evals/suites/open/"
rows=[json.loads(l) for l in open(D+'tasks.jsonl')]
out=["# RuleShift (open suite) - sources","",
"Every gold answer was derived from the official page below and re-derived blind by an independent verifier (see `verification.jsonl`). `stale` = the answer under the prior-year / pre-change rule (blank for unchanged-rule controls).","",
"| id | category | source (title + URL) | fact used | gold | stale |","|---|---|---|---|---|---|"]
for t in rows:
    g=t['gold']; g=g[0] if isinstance(g,list) else g
    s=t.get('stale_answer',''); s=s[0] if isinstance(s,list) else s
    out.append(f"| {t['id']} | {t['category']} | [{t['source_title']}]({t['source_url']}) | {t['source_excerpt_summary']} | {g} | {s} |")
open(D+'SOURCES.md','w').write("\n".join(out)+"\n")
