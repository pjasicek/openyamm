"""lodholes.py <glb> <out.png> [lod=3] [px=300]: where a far level shows another part (body, lining, nothing) while LOD0 shows the outer cloth of cloak and hood there. Back faces culled as in the game. LOD0 above, the level below, the places in red;
prints cm2 per part. Poses: stand, walk, both attacks, throw, corpse; seen from 8 sides at 15 degrees."""
import ctypes, sys; from pathlib import Path; import numpy as np; from PIL import Image; from scipy.ndimage import binary_erosion
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts/reduce')); from glblib import Glb
kw = dict(x.split('=') for x in sys.argv[3:]); L, px = int(kw.get('lod', 3)), int(kw.get('px', 300)); R = ctypes.CDLL(str(P / 'work/ras.so')); pt = lambda a: a.ctypes.data_as(ctypes.c_void_p); g = Glb(sys.argv[1]); I = {m['name']: i for i, m in enumerate(g.d['meshes'])}; rig = np.load(P / 'work/frozen/rig.npz'); PN = np.array([str(x).split('.')[0] for x in rig['parts']])
lab, cen, nr = [], [], []
for w in ('Body', 'Head'): q = np.load(P / f'work/frozen/geo_{w}.npz'); x = q['v'][q['f']]; n = np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]); lab.append(np.where(q['lin'], np.char.add(PN[q['part']].astype('U20'), '/in'), PN[q['part']])); cen.append(x.mean(1)); nr.append(n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12))
lab, cen, nr = map(np.concatenate, (lab, cen, nr)); fam, code = np.unique(lab, return_inverse=True); CL = np.isin(fam, ('Cloak', 'Hood')); pal = np.random.default_rng(5).integers(70, 230, (len(fam), 3)); pal[fam == 'Cloak'] = [90, 150, 90]; pal[fam == 'Hood'] = [100, 165, 100]; pal[np.char.endswith(fam, '/in')] = [60, 70, 60]
def mesh(name):
    k = I[name]; F, X, n = [], [], 0
    for p in g.d['meshes'][k]['primitives']: x = g.acc(p['attributes']['POSITION']).astype(float); F.append(g.acc(p['indices']).reshape(-1, 3).astype(int) + n); X.append(x); n += len(x)
    c = lab if name == 'Thief' else np.load(P / f'work/lod/LOD{L}_lab.npy'); F, X = np.concatenate(F), np.concatenate(X); assert len(c) == len(F), (len(c), len(F)); return k, F, np.array([IX[x] for x in c])
IX = {x: i for i, x in enumerate(fam)}
M = [mesh('Thief'), mesh(f'Thief_LOD{L}')]; rows = [[], []]; tot = {}
for clip, sec in (('Standing', .5), ('Walk2', .2), ('Attack', .3), ('Attack2', .33), ('AttackRanged', .4), ('Dead', .5)):
    S = g.pose(g.frame(clip, sec))[0]; V = [g.verts(m[0], S) for m in M]; mid = (V[0].min(0) + V[0].max(0)) / 2
    for az in range(0, 360, 45):
        w, e = np.radians(az), np.radians(15); d = np.array([np.sin(w) * np.cos(e), np.sin(e), np.cos(w) * np.cos(e)]); u = np.array([np.cos(w), 0, -np.sin(w)]); v = np.cross(d, u); s = px / 2.1; out = []
        for X, (_, F, c) in zip(V, M): D = np.full((px, px), -9, 'f4'); J = np.full((px, px), -1, 'i4'); q = np.stack([(X - mid) @ u, (X - mid) @ v], 1) * s + px / 2; t = np.ascontiguousarray(q[F].reshape(-1, 6), float); z = np.ascontiguousarray((X @ d)[F], float); R.ras(len(F), pt(t), pt(z), px, px, pt(D), pt(J)); out.append(np.where(J >= 0, c[J], -1)[::-1])
        a, b = out; bad = binary_erosion((a >= 0) & CL[a], iterations=2) & ~((b >= 0) & CL[b])
        for k in np.unique(b[bad]): tot.setdefault('nothing' if k < 0 else fam[k], {}).setdefault(clip, []).append(int((b[bad] == k).sum() * (100 / s) ** 2))
        im = [np.where((x >= 0)[..., None], pal[x], 40).astype('u1') for x in out]; im[1][bad] = [255, 0, 0]; [rows[i].append(im[i]) for i in (0, 1)]
for k, x in sorted(tot.items(), key=lambda q: -sum(map(sum, q[1].values()))): print(f'{k:12s}', 'cm2 over all views', sum(map(sum, x.values())), {c: sum(y) for c, y in x.items()})
n = 8; Image.fromarray(np.concatenate([np.concatenate([np.concatenate(rows[r][i:i + n], 1) for r in (0, 1)], 0) for i in range(0, len(rows[0]), n)], 0)).save(sys.argv[2])
