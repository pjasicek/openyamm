"""Step 3a2: normals.py <Head|Body>: corner normals of work/geo_<set>.npz, and its corners tied to the vertices of the present work/rig.npz (the head was rebuilt after the body was unwrapped).
Sewn and cut edges of stiff parts (collar, belt, cuffs, soles, bands, clasps' backs) are hard, so that an edge face does not bend the shading of the cloth beside it; skin, hands, hair stay smooth."""
import sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; which = sys.argv[1]; g = np.load(P / 'work/rig.npz'); q = dict(np.load(P / f"work/geo_{which}.npz")); names = [str(x) for x in g['parts']]; base = np.array([n.split('.')[0] for n in names])
HARD = dict(Collar=50, Belt=50, Cuff=60, Shoe_sole=50, Band=60, Cape=70, CapeIn=70, Skirt=70, SkirtIn=70, Top=75, SleeveIn=75, Shoe=65, Front=50, Buckle=70, Brooch=60, Shirt=60, Shirt_rim=75, Nails=75, Clasps=75, Neck_rim=80)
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
