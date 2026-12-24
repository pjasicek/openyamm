"""Step 5a: normals.py <Head|Body>: ties work/geo_<set>.npz to the present work/rig.npz (same triangles, vertices may have moved) and gives every corner its normal.
Sewn and cut edges of stiff parts (plates, belt, cuffs, soles, rims) are hard, so that an edge face does not bend the shading beside it; skin, hands and horns stay smooth."""
import sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; which = sys.argv[1]; g = np.load(P / 'work/rig.npz'); q = dict(np.load(P / f"work/geo_{which}.npz")); names = [str(x) for x in g['parts']]; base = np.array([n.split('.')[0] for n in names])
HARD = dict(Belt=50, Strap=50, Buckle=62, Cuff=60, Gorget=62, Helmet=50, Pauldron=55, Socket=50, Sole=45, SpikeBase=40, Quiver=60, Tunic=75, Mail=80, Coif=78, Boot=75, Arrows=70, Fletching=50, Thighs=80, String=80)
if q['part'].dtype.kind == 'U': q['part'] = np.array([names.index(x) for x in q['part']])
fp = g['part'][g['f'][:, 0]]
if len(g['v']) != len(q['v']) or q['tri'].max() >= len(fp) or not (g['f'][q['tri']] == q['f']).all():      # another part was rebuilt since: the same triangles are found again part by part, in their old order
    for p in np.unique(q['part']): k, now = np.flatnonzero(q['part'] == p), np.flatnonzero(fp == p); assert len(k) == len(now), names[p]; assert np.abs(q['v'][q['f'][k]] - g['v'][g['f'][now]]).max() < 5e-4, names[p]; q['tri'][k] = now
    q['f'] = g['f'][q['tri']]; print('triangles found again', len(q['f']))
q['v'] = g['v']
v = q['v'][q['f']]; ri = np.zeros_like(q['f']); n = np.zeros((*q['f'].shape, 3)); assert (q['part'] < len(names)).all(); vp = g['part']
for p in np.unique(q['part']):
    k = q['part'] == p; i = np.flatnonzero(vp == p); d, j = cKDTree(g['v'][i]).query(v[k].reshape(-1, 3)); assert d.max() < 5e-5, (names[p], d.max()); ri[k] = i[j].reshape(-1, 3); T = g['v'][ri[k]]; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); fu = fn / np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None]
    e = [T[:, (c + 1) % 3] - T[:, c] for c in range(3)]; ang = np.stack([np.arccos(np.clip((e[c] * -e[c - 1]).sum(1) / np.maximum(np.linalg.norm(e[c], axis=1) * np.linalg.norm(e[c - 1], axis=1), 1e-12), -1, 1)) for c in range(3)], 1); w = np.unique(np.round(T.reshape(-1, 3), 5), axis=0, return_inverse=True)[1].reshape(-1, 3); lim = np.cos(np.radians(HARD.get(names[p] if names[p] in HARD else base[p], 180))); at = {}
    for f in range(len(w)):
        for c in range(3): at.setdefault(w[f, c], []).append((f, c))
    m = np.zeros((*w.shape, 3)); bent = 0
    for f in range(len(w)):
        for c in range(3):
            o = at[w[f, c]]; s = sum(fu[a] * ang[a, b] for a, b in o if fu[a] @ fu[f] >= lim - 1e-9); l = np.linalg.norm(s); m[f, c] = s / l if l > 1e-6 else fu[f]
            if np.linalg.norm(m[f, c]) < .5: m[f, c] = [0, 0, 1]
    n[k] = m; print(f'{names[p]:12s} corners bent over 60 degrees {int(((m * fu[:, None]).sum(2) < .5).sum()):4d} of {m.shape[0] * 3}')
q['ri'], q['n'] = ri, n; q.pop("fid", None); np.savez(P / f'work/geo_{which}.npz', **q); print('NORMALS', which, 'shortest', np.linalg.norm(n, axis=2).min().round(3))
