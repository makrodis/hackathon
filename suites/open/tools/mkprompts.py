import json,sys
D="/Users/markusbeasley/Documents/School/random_cs/hackathon/knowledge-gap-evals/suites/open/"
ids=sys.argv[1:]
import os; os.makedirs('/tmp/open/vp',exist_ok=True)
for l in open(D+'tasks.jsonl'):
    t=json.loads(l)
    if ids and t['id'] not in ids: continue
    p=f"""You are an independent fact-checker for an evaluation dataset. Derive the correct answer to the question below yourself, using ONLY the official source page given (fetch it with WebFetch; if the page itself cannot be fetched, you may use WebSearch to find the same official document, e.g. a PDF or Federal Register/GPO copy of it). Do not guess from memory: every figure you use must come from the source. Show a brief derivation, then on the LAST line output exactly one JSON object: {{"id": "{t['id']}", "verifier_answer": <your answer>, "figures_used": "<figures and where on page>", "ambiguity": "<any ambiguity in the question, or none>"}}

Question id: {t['id']}
Question: {t['question']}
"""
    if t.get('choices'): p+="Choices: "+json.dumps(t['choices'])+"\n"
    p+=f"Answer type: {t['answer_type']} (number = plain number; exact = the code/token only)\nOfficial source URL: {t['source_url']}\n"
    open(f"/tmp/open/vp/{t['id']}.txt",'w').write(p)
