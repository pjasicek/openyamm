"""mk.py <base> <new> '<json changes>': a new budget file from another; {"L2": {part: n}, "L3": {...}, other keys replace whole entries, "scale3"/"scale2"/"bars3" ... merge}"""
import json, os, sys; from pathlib import Path
C = Path(__file__).resolve().parents[2] / 'work/reduce/cand'; a = json.loads((C / sys.argv[1] / 'far.json').read_text()); c = json.loads(sys.argv[3]); a['dir'] = str(C / sys.argv[2])
for i, k in enumerate(('L2', 'L3')):
    for p, n in c.pop(k, {}).items(): a['bud'][p][i] = n
for k, v in c.items():
    if k[-1] in '23' and k[:-1] in ('scale', 'bars', 'fingers'): x = a.setdefault(k[:-1], {}); x[k[-1]] = {**x.get(k[-1], {}), **v} if isinstance(v, dict) else v
    else: a[k] = v
os.makedirs(C / sys.argv[2], exist_ok=True); (C / sys.argv[2] / 'far.json').write_text(json.dumps(a, indent=1))
