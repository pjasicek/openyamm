"""ring_steps.py <config.json> <source.glb>: adds to work/reduce/rd/ladders.npz what a free collapse cannot reach: rims, belt, bracers, horns, plates and skirts from chosen rows and columns of LOD0's own grids (rings(), rags(), buckle() and GRID of far.py). A rim costs 72 triangles
in the collapse before it closes up; as rings it costs 16 to 40. rd.py then picks them like any other step."""
import json, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
H = Path(__file__).resolve().parent; P = H.parents[1]; sys.path.insert(0, str(P.parent / 'mm7_m170_opus/scripts/reduce')); import rd
conf, src = sys.argv[1:3]; cfg = json.loads(Path(conf).read_text()); rig = rd.Rig(cfg, src); text = (P / 'scripts/far.py').read_text(); text = text[:text.index('\nOUTD = ')]; sys.argv = ['far.py', src, 'x']; G = {'__file__': str(P / 'scripts/far.py'), '__name__': 'far'}; exec(compile(text, 'far.py', 'exec'), G)
NM, base, GRID, V, C = (G[k] for k in ('NM', 'base', 'GRID', 'V', 'C')); Y = rig.X @ C; f = P / 'work/reduce/rd/ladders.npz'; lad = dict(np.load(f)); n0 = len(lad); lad = {k: v for k, v in lad.items()}
def part(p, step, k):
    n = base(NM[p])
    if n in GRID: S, lo, hi, a, b = GRID[n]; rows = (a, b)[k][1]; cols = step if isinstance((a, b)[k][0], int) else (a, b)[k][0]; return None if isinstance(cols, int) and (S % cols or S // cols < 4) else G['rings'](p, S, lo, hi, (cols, rows))
    if n == 'Rags': return G['rags'](p, 0) if step == 1 and not k else None      # the coarser one (96) lets the mail's dark inside through in the run
    if n == 'Buckle': return G['buckle'](p, k) if step == 1 else None
    if n in ('Buckle_pin', 'Belt_loop'): return np.zeros((0, 3), int)
    return None
for x in dict.fromkeys(rig.L.tolist()):
    ps = [p for p, n in enumerate(NM) if rd.group_of(cfg, n) == x]; v = np.unique(rig.F[rig.L == x]); t = cKDTree(Y[v]); got = []
    for step in (1, 2, 3, 4):
        for k in (0, 1):
            q = [part(p, step, k) for p in ps]
            if not q or any(z is None for z in q): continue
            q = np.vstack(q); q = q[(q[:, 0] != q[:, 1]) & (q[:, 1] != q[:, 2]) & (q[:, 0] != q[:, 2])]; d, i = t.query(V[q].reshape(-1, 3)); assert d.max() < 1e-4, (x, d.max()); key = f'{x}|{len(q)}'
            if len(q) and (key not in lad or len(q) < 60): lad[key] = v[i].reshape(-1, 3); got.append(len(q))
    if got: print(x, sorted(set(got)), end='  ')
np.savez(f, **lad); print('\nsteps', n0, '->', len(lad))
