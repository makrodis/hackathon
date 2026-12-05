import json,sys
D="/Users/markusbeasley/Documents/School/random_cs/hackathon/knowledge-gap-evals/suites/open/"
exec(open('/tmp/open/t1.py').read()); exec(open('/tmp/open/pool.py').read())
extra=[]
import os
if os.path.exists('/tmp/open/t2.py'):
    g={}; exec(open('/tmp/open/t2.py').read(),g); extra=g['TASKS2']
ver={}
if os.path.exists(D+'verification.jsonl'):
    for l in open(D+'verification.jsonl'):
        if l.strip():
            v=json.loads(l); ver[v['id']]=v
DROP=set(open('/tmp/open/drop.txt').read().split()) if os.path.exists('/tmp/open/drop.txt') else set()
order=["id","category","question","answer_type","choices","gold","tolerance","stale_answer","reference_passage","source_url","source_title","source_excerpt_summary","verified","notes"]
with open(D+'tasks.jsonl','w') as f:
    for t in TASKS+extra:
        if t['id'] in DROP: continue
        t['verified']=bool(ver.get(t['id'],{}).get('agrees'))
        f.write(json.dumps({k:t[k] for k in order if k in t})+"\n")
with open(D+'control_pool.jsonl','w') as f:
    for i,x in POOL: f.write(json.dumps({"id":i,"text":x})+"\n")
