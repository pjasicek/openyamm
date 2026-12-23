"""plan.py <name> '<{"part": [LOD2, LOD3], ...}>' <head LOD2/LOD3> ['<fit json>'] [base plan]: writes plans/<name>.sh for far.sh; parts not named keep the budget of the base plan or of scripts/build_far.py, weights and method always."""
import ast, json, re, sys; from pathlib import Path; H = Path(__file__).resolve().parent; src = (H.parent / 'build_far.py').read_text(); P = ast.literal_eval(re.search(r'^PLAN = (\{.*?\})\nREST|^PLAN = (\{.*?\n?.*?\})  ', src, re.S | re.M).group(0).split('=', 1)[1].rsplit('}', 1)[0].strip() + '}'); P = {k: list(v) for k, v in P.items()}; P['REST'] = [240, 140]
n, c, head = sys.argv[1:4]; fit = sys.argv[4] if len(sys.argv) > 4 else ''
if len(sys.argv) > 5: P = json.loads(re.search(r"^FARSET='(.*)'$", (H / f'plans/{sys.argv[5]}.sh').read_text(), re.M)[1])
for k, v in json.loads(c).items(): assert k in P, k; P[k][:2] = v
(H / f'plans/{n}.sh').write_text(f"FARSET='{json.dumps(P)}'\nHEAD={head}\nFIT='{fit}'\n"); h = [float(x) * 3981 for x in head.split('/')]; print(n, *(f'LOD{i + 2} {sum(v[i] for v in P.values()) + h[i]:.0f}' for i in (0, 1)))
