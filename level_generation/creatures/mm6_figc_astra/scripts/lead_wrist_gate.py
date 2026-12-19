"""Lead's wrist gate for the FighterChain skeleton (numpy, read only), after mm6_cle_astra/scripts/lead_wrist_gate.py.
python3 scripts/lead_wrist_gate.py <glb>   dev = sideways bend, + towards the little finger; ext = bend across the palm."""
import contextlib, io, sys
import numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]
src = (P / 'review/shoulder_fault/shoulder.py').read_text()
g = {'__name__': 'x'}
with contextlib.redirect_stdout(io.StringIO()):
    exec(src.replace("'export/mm6_figc_astra.glb'", repr(sys.argv[1])), g)
names = g['names']
if '--names' in sys.argv:
    print([n for n in names if any(k in n for k in ('Arm', 'arm', 'Hand', 'Finger'))]); sys.exit()
g['V'], g['W'], g['JJ'] = g['V'][:1], g['W'][:1], g['JJ'][:1]
unit = lambda v: v / np.linalg.norm(v)
ang = lambda a, b: np.degrees(np.arccos(np.clip(unit(a) @ unit(b), -1, 1)))
def f(side, *keys):
    return next(n for n in names if n.startswith(f'B_{side}_') and n[4:] in keys)
for an in sorted(g['j']['animations'], key=lambda a: a['name']):
    D = max(x[0][-1] for x in an['_s']); ts = np.arange(0, D + 1e-6, 1 / 60)
    R = {'R': [], 'L': []}
    for t in ts:
        _, J = g['pose'](an, t)
        for s in R:
            a, e, w = J[f(s, 'UpperArm')], J[f(s, 'Forearm', 'ForeArm')], J[f(s, 'Hand')]
            i, m, p = (J[f(s, k)] for k in ('Finger1', 'Finger2', 'Finger4'))
            fore, hand = unit(w - e), unit(m - w); across = unit(i - p)
            normal = unit(np.cross(across, hand)) * (1 if s == 'R' else -1)
            R[s].append((t, ang(e - a, w - e), np.degrees(np.arcsin(fore @ normal)), np.degrees(np.arcsin(fore @ across))))
    for s, v in R.items():
        v = np.array(v); lo, hi = v[:, 3].argmin(), v[:, 3].argmax(); n, x = v[:, 2].argmin(), v[:, 2].argmax()
        chop = (an['name'] == 'Attack') & (s == 'R') & (v[:, 0] >= .75) & (v[:, 0] <= 1.10)
        bad = (v[:, 3] < -18) | (v[:, 3] > np.where(chop,35,25)) | (abs(v[:, 2]) > 55) | ((v[:, 2] > 35) & (abs(v[:, 3]) > 15)) | (v[:, 1] > 140)
        print(f"{an['name']:9}{s} dev {v[lo,3]:6.1f}@{v[lo,0]:.2f} {v[hi,3]:6.1f}@{v[hi,0]:.2f}  ext {v[n,2]:6.1f}@{v[n,0]:.2f} {v[x,2]:6.1f}@{v[x,0]:.2f}"
              f"  elbow {v[:,1].min():5.1f}-{v[:,1].max():5.1f}  {'FAIL' if bad.any() else 'ok'} {bad.sum()}/{len(v)}")
