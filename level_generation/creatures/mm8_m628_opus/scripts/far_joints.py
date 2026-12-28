"""far_joints.py <levels>: every frame of every clip: widest opening at each joint (nearest surface points, mm) and the lowest point against the floor, far level against LOD0; and the length of every far part against its place at rest (a bar between two joints must not stretch)."""
import sys
from scipy.spatial import cKDTree
from far_view import *
ALL = ('Standing', 'Walk', 'Run', 'Attack', 'Hit', 'Fidget', 'Death', 'Dead'); at, N, JX, SWJ = poser(ALL); R0 = np.load(P / 'work/frozen/rig.npz', allow_pickle=True); PN = R0['parts'].astype(str); Z0 = [np.load(P / f'work/frozen/geo_{g}.npz') for g in ('Body', 'Head', 'Bow')]; Q0 = dict(v=R0['v'], w=R0['w'], f=np.concatenate([z['f'] for z in Z0]), part=np.concatenate([z['part'] for z in Z0]))
G = dict(skull=('Skull',), jaw=('Jaw',), neck=('Bone.neck', 'Neck'), coif=('Mail.coif', 'Coif'), coat=('Coat',), humL=('Bone.humerus.L',), humR=('Bone.humerus.R',), foreL=('Bone.ulna', 'Bone.radius'), wristL=('Bone.wrist', 'Bone.meta', 'Palm'), fingL=('Bone.finger', 'BF', 'BT'), glove=('Glove.arm', 'Glove.hand', 'Glove'), fingR=('Glove.finger', 'GF'), breL=('Breeches.L',), breR=('Breeches.R',), boot=('Boot',), shoe=('Shoe.R',), tibia=('Bone.tibia',), tarsus=('Bone.tarsus',), instep=('Bone.instep', 'Foot'), toes=('Bone.toe', 'Toe', 'Toes'), grip=('Bow.Grip',), riser=('Bow.Riser',), plate=('Bow.Shoe',), limb=('Bow.Limb',), wheel=('Bow.Wheel',), string=('Bow.String',))
PAIR = [('jaw', 'skull'), ('coif', 'coat'), ('skull', 'coif'), ('coat', 'breL'), ('coat', 'breR'), ('humR', 'glove'), ('humL', 'foreL'), ('foreL', 'wristL'), ('wristL', 'fingL'), ('fingL', 'grip'), ('glove', 'fingR'), ('breR', 'boot'), ('boot', 'shoe'), ('breL', 'tibia'), ('tibia', 'tarsus'), ('tarsus', 'instep'), ('instep', 'toes'), ('grip', 'riser'), ('riser', 'plate'), ('plate', 'limb'), ('limb', 'wheel'), ('wheel', 'string')]
def member(lab, names): return np.array([any(x == n or x.startswith(n) and (n.startswith('Bone') or n.startswith('Glove.f') or x[len(n)] == '.') and not (n == 'Glove' and x.startswith('Glove.finger')) for n in names) for x in lab])
rng = np.random.default_rng(0); T = {}
for l in ['0'] + sys.argv[1:]:
    if l == '0': v, f, w, lab = Q0['v'], Q0['f'], Q0['w'], PN[Q0['part']]
    else: z = np.load(O / f'geo_{l}.npz'); v, f, w, lab = z['v'], z['f'], z['w'], z['lab'].astype(str)
    lab = np.array([x.split('|')[0] for x in lab]); tri = v[f]; ar = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1); S = {}
    for g, names in G.items():
        k = np.flatnonzero(member(lab, names)); i = rng.choice(k, 500 if g not in ('coat', 'coif') else 1500, p=ar[k] / ar[k].sum()); r = rng.random((len(i), 2)); r[r.sum(1) > 1] = 1 - r[r.sum(1) > 1]; b = np.c_[1 - r.sum(1), r]; S[g] = (f[i], b)
    res = {p: (0, '') for p in PAIR}; floor = {}
    for c in ALL:
        for fr in range(N[c]):
            R, p = at(c, fr); T_ = np.einsum('jab,jcb->jac', R, JX[1]); x = np.einsum('vab,vb->va', np.einsum('vj,jab->vab', w, T_), v) + w @ (p - np.einsum('jab,jb->ja', T_, JX[0])); y = {g: np.einsum('nk,nkc->nc', b, x[i]) for g, (i, b) in S.items()}; tr = {g: cKDTree(q) for g, q in y.items()}; floor.setdefault(c, []).append(x[:, 2].min())
            for a, b in PAIR:
                d = tr[b].query(y[a])[0].min() * 1000
                if d > res[a, b][0]: res[a, b] = (d, f'{c} f{fr}')
    T[l] = (res, floor)
for p in PAIR: print(f'{p[0]:8s}{p[1]:8s}', ' | '.join(f'LOD{l} {T[l][0][p][0]:5.1f} {T[l][0][p][1]:12s}' for l in T))
for c in ALL: print(f'floor {c:9s}', ' | '.join(f'LOD{l} lowest {min(T[l][1][c]) * 1000:6.1f}, against LOD0 {1000 * (np.array(T[l][1][c]) - T["0"][1][c]).min():5.1f} to {1000 * (np.array(T[l][1][c]) - T["0"][1][c]).max():5.1f}' for l in T))
