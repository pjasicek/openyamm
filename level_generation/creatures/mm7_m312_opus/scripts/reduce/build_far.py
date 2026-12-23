"""../build_far.py with the budgets of a plan (env FAR_PLAN, json): {"scale": [LOD2, LOD3], "keep": {"Frill": [LOD2, LOD3]}, "cloth": {"Skirt": [LOD2, LOD3]}, "rest": [LOD2, LOD3]}; what a plan does not name is scaled."""
import json, os, sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); import build_far as f
p = json.loads(Path(os.environ['FAR_PLAN']).read_text()); s = p['scale']; r = lambda v, k: max(int(round(v * s[k])), 8)
f.KEEP = [(n, *(p.get('keep', {}).get(n[0]) or (r(a, 0), r(z, 1))), w, t) for n, a, z, w, t in f.KEEP]; f.CLOTH = {n: (*(p.get('cloth', {}).get(n) or (r(a, 0), r(z, 1))), e) for n, (a, z, e) in f.CLOTH.items()}; f.REST = tuple(p.get('rest') or (r(f.REST[0], 0), r(f.REST[1], 1)))
print('PLAN', {n[0]: (a, z) for n, a, z, w, t in f.KEEP}, f.CLOTH, f.REST); f.b.main()
