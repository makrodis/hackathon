import json,re,glob,sys
D="/Users/markusbeasley/Documents/School/random_cs/hackathon/knowledge-gap-evals/suites/open/"
tasks={json.loads(l)['id']:json.loads(l) for l in open(D+'tasks.jsonl')}
g={}; exec(open('/tmp/open/t1.py').read(),g)
import os
if os.path.exists('/tmp/open/t2.py'): exec(open('/tmp/open/t2.py').read(),g)
allt={t['id']:t for t in g['TASKS']+g.get('TASKS2',[])}
def norm(x): return re.sub(r'[^a-z0-9.]','',str(x).lower()).rstrip('.')
res={}
for f in sorted(glob.glob('/tmp/open/vo/open-*.out')):
    tid=f.split('/')[-1][:-4]
    txt=open(f).read()
    objs=[]
    for m in re.finditer(r'\{[^{}]*"verifier_answer"[^{}]*\}',txt):
        try: objs.append(json.loads(m.group(0)))
        except Exception: 
            mm=re.search(r'"verifier_answer"\s*:\s*("?[^,"]+"?)',m.group(0)); objs.append({"verifier_answer":mm.group(1).strip('"') if mm else None,"ambiguity":"(unparsed)"})
    if not objs: print(tid,"NO JSON"); continue
    o=objs[-1]; va=o.get('verifier_answer'); t=allt[tid]
    if t['answer_type']=='number':
        try: ok=abs(float(str(va).replace(',','').replace('$',''))-float(t['gold']))<=max(t.get('tolerance',0),0.005)
        except: ok=False
    elif t['answer_type']=='exact':
        ok=norm(va).replace('.','') in [norm(x).replace('.','') for x in t['gold']]
    else: ok=str(va).strip().upper()==str(t['gold']).upper()
    res[tid]=dict(id=tid,verifier_answer=va,agrees=ok,comment=("figures: "+str(o.get('figures_used',''))+" | ambiguity: "+str(o.get('ambiguity','')))[:600])
    print(tid, ok, va, '|', t['gold'], '|', str(o.get('ambiguity',''))[:200])
if '--write' in sys.argv:
    old={}
    if os.path.exists(D+'verification.jsonl'):
        for l in open(D+'verification.jsonl'):
            if l.strip(): v=json.loads(l); old[v['id']]=v
    old.update(res)
    with open(D+'verification.jsonl','w') as fo:
        for k in sorted(old): fo.write(json.dumps(old[k])+"\n")
