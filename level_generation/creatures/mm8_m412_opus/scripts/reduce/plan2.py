"""plan2.py <new> <base> '<{"part": [LOD2, LOD3]}>': plans/<new>.sh = plans/<base>.sh with other budgets (body parts and head parts alike); prints the sums"""
import json, re, sys; from pathlib import Path; H = Path(__file__).resolve().parent / 'plans'; n, b, c = sys.argv[1:4]; s = (H / f'{b}.sh').read_text(); G = {k: json.loads(re.search(f"^{k}='(.*)'$", s, re.M)[1]) for k in ('FARSET', 'HEADSET')}
for k, v in json.loads(c).items(): t = [g for g in G.values() if k in g]; assert len(t) == 1, k; t[0][k][:2] = v
for k, g in G.items(): s = re.sub(f"^{k}='.*'$", lambda m: f"{k}='{json.dumps(g)}'", s, flags=re.M)
(H / f'{n}.sh').write_text(s); print(n, 'LOD2, LOD3', [sum(v[i] for g in G.values() for v in g.values()) for i in (0, 1)])
