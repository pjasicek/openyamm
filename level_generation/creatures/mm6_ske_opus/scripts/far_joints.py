"""far_joints.py <levels>: every frame of every clip: widest opening at each joint (nearest surface points, mm) and the lowest point against the floor, far level against LOD0; and the length of every far part against its place at rest (a bar between two joints must not stretch)."""
import sys
from scipy.spatial import cKDTree
from far_view import *
ALL = ('Standing', 'Walking', 'Running', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death', 'Dead'); at, N, JX, SWJ = poser(ALL); PN = np.load(P / 'work/frozen/body.npz')['parts'].astype(str); Q0 = np.load(P / 'work/frozen/body.npz')
G = dict(skull=('Skull',), jaw=('Jaw',), neck=('Neck',), back=('Back', 'Chestbone', 'Lumbar'), sacrum=('Sacrum',), chest=('Rib', 'Sternum', 'Arch'))
for S in 'LR': G.update({'collar' + S: (f'Collar.{S}',), 'blade' + S: (f'Scapula.{S}',), 'hum' + S: (f'Humerus.{S}',), 'fore' + S: (f'Ulna.{S}', f'Radius.{S}', f'Forearm.{S}'), 'hand' + S: (f'Hand.{S}', f'Palm.{S}', f'Carpus.{S}'), 'hip' + S: (f'Wing.{S}',), 'fem' + S: (f'Femur.{S}',), 'shin' + S: (f'Tibia.{S}', f'Shin.{S}'), 'foot' + S: (f'Foot.{S}',)})
PAIR = [('skull', 'neck'), ('neck', 'back'), ('back', 'sacrum'), ('back', 'chest')] + [(a + S, b + S if b not in ('chest', 'sacrum') else b) for S in 'LR' for a, b in (('collar', 'chest'), ('collar', 'blade'), ('blade', 'hum'), ('hum', 'fore'), ('fore', 'hand'), ('hip', 'sacrum'), ('hip', 'fem'), ('fem', 'shin'), ('shin', 'foot'))]
def key(n):      # LOD0 names -> the side at the end
    a = n.split('.'); return a[0] + '.' + a[-1] if a[-1] in 'LR' and len(a) > 1 else a[0]
rng = np.random.default_rng(0); T = {}
for l in ['0'] + sys.argv[1:]:
    if l == '0': v, f, w, lab = Q0['v'], Q0['f'], Q0['w'], PN[Q0['part'][Q0['f'][:, 0]]]
    else: z = np.load(O / f'geo_{l}.npz'); v, f, w, lab = z['v'], z['f'], z['w'], z['lab'].astype(str)
    lab = np.array([key(x) for x in lab]); tri = v[f]; ar = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1); S = {}
    for g, names in G.items():
        k = np.flatnonzero(np.isin(lab, names)); k = k if len(k) else np.flatnonzero(np.isin([x.split('.')[0] for x in lab], names)); i = rng.choice(k, 500 if g != 'chest' else 1500, p=ar[k] / ar[k].sum()); r = rng.random((len(i), 2)); r[r.sum(1) > 1] = 1 - r[r.sum(1) > 1]; b = np.c_[1 - r.sum(1), r]; S[g] = (f[i], b)
    res = {p: (0, '') for p in PAIR}; floor = {}
    for c in ALL:
        for fr in range(N[c]):
            R, p = at(c, fr); x = np.einsum('vab,vb->va', np.einsum('vj,jab->vab', w, R), v) + w @ (p - np.einsum('jab,jb->ja', R, JX)); y = {g: np.einsum('nk,nkc->nc', b, x[i]) for g, (i, b) in S.items()}; tr = {g: cKDTree(q) for g, q in y.items()}; floor.setdefault(c, []).append(x[:, 2].min())
            for a, b in PAIR:
                d = tr[b].query(y[a])[0].min() * 1000
                if d > res[a, b][0]: res[a, b] = (d, f'{c} f{fr}')
    T[l] = (res, floor)
for p in PAIR: print(f'{p[0]:8s}{p[1]:8s}', ' | '.join(f'LOD{l} {T[l][0][p][0]:5.1f} {T[l][0][p][1]:12s}' for l in T))
for c in ALL: print(f'floor {c:9s}', ' | '.join(f'LOD{l} lowest {min(T[l][1][c]) * 1000:6.1f}, against LOD0 {1000 * (np.array(T[l][1][c]) - T["0"][1][c]).min():5.1f} to {1000 * (np.array(T[l][1][c]) - T["0"][1][c]).max():5.1f}' for l in T))
