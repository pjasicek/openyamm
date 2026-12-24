"""lods.py [level ...]: work/lod0.glb -> export/mm8_m472.glb with LOD1 to LOD3 and four shadow meshes. Every level is a collapse of LOD0 by qem.py (cost over poses of all clips, UV and normal drift): each corner stays a vertex of
LOD0 with its own normal and weights. LOD1 keeps LOD0's UVs and textures; the frozen seams leave LOD2 and LOD3 no room, so these collapse without regard to UVs and get a small atlas of their own, filled from LOD0 (lod_repair_claude: unwrap_lods.py, transfer_textures.py, apply_bake.py). Settings: LV. Given level names are collapsed again (else those whose triangle lists are missing), the file is always written."""
import copy, os, subprocess, sys; from pathlib import Path; import numpy as np; from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(R / 'tools')]
from glblib import Glb; from splice_lods import compact; from build_actor_lods import write_glb, merge_shadow; from PIL import Image
NODE = 'Necromancer'; W = P / 'work/lod'; SRC = P / 'work/lod0.glb'
g = np.load(P / 'work/frozen/rig.npz'); PN = np.array([str(x) for x in g['parts']]); lab, cen, lit = [], [], []
for w in ('Body', 'Head'):                                 # the order of LOD0's primitives and their triangles (export.py)
    q = np.load(P / ('work/frozen/geo_Body.npz' if w == 'Body' else 'work/frozen/geo_Head.npz')); ao = np.asarray(Image.open(P / f'work/{w}_ao.png').convert('L'), float) / 255; s = len(ao); uv = q['uv'].reshape(-1, 3, 2) * [1, -1] + [0, 1]; k4 = np.array([[4, 1, 1], [1, 4, 1], [1, 1, 4], [2, 2, 2]])[None, :, :, None] / 6; pt = (uv[:, None] * k4).sum(2)
    lit.append(ao[np.clip((pt[..., 1] * s).astype(int), 0, s - 1), np.clip((pt[..., 0] * s).astype(int), 0, s - 1)].max(1)); lab.append(PN[q['part']]); cen.append(q['v'][q['f']].mean(1))
lab, cen, lit = map(np.concatenate, (lab, cen, lit)); is_ = lambda *n: np.any([np.char.startswith(lab.astype(str), x) for x in n], 0); x, y, z = cen.T
arm = np.zeros(len(lab)); jn = [str(q) for q in g['names']]
for s in 'LR': w_, e_ = g['pos'][jn.index(f'B_{s}_Hand')], g['pos'][jn.index(f'B_{s}_Forearm')]; k = lab == 'Hand.' + s; arm[k] = (cen[k] - w_) @ (e_ - w_) / np.linalg.norm(e_ - w_)
lining = np.concatenate([np.load(P / f'work/frozen/geo_{w}.npz')['lin'] for w in ('Body', 'Head')])
hidden = (lit < .06) & (is_('Cuirass') | (is_('Skin') & (z < 1.42)) | (is_('Hair') & (z > 1.50)) | (is_('Shoe') & (z > .10)))
face = is_('Skin') & (y < -.07) & (z > 1.50) & (np.abs(x) < .06)
head3 = is_('Skin') & (z > 1.485) & (y < -.015) & (lit > .12)      # jaw, cheeks and nose: LOD3 needs about 90 triangles here to keep a face
chin = is_('Skin') & (y < -.10) & (z > 1.47) & (z < 1.56) & (np.abs(x) < .035); part = is_('Hair') & (y < -.07) & (np.abs(x) < .05)      # chin and nose tip; the hair's edge at the parting
cend = np.zeros(len(lab), bool)
for q in 'LR': k = is_('Cord' + q) & ~is_('CordRing'); sk = is_('Skull' + q); cend[np.flatnonzero(k)[cKDTree(cen[sk]).query(cen[k])[0] < .035]] = True; cend |= k & (z > .955)
print('cord ends', cend.sum(), 'triangles')
def weights(far):
    w = np.ones(len(lab)); w[is_('Hand')] = 5; w[arm > .05] = .8; w[is_('Skin')] = 3; w[face] = 14; w[is_('Eye')] = 200; w[is_('Brow')] = 6; w[is_('Hair')] = 2.5; w[is_('Hair') & (y < -.05)] = 5; w[is_('Skull')] = 14; w[is_('Cord', 'Knot')] = 2.5; w[is_('Rim')] = 2.5; w[is_('Sleeve') & ~lining] = 2.
    if far: w[face] *= 2.5; w[is_('Brow')] = 25; w[is_('Eye')] = 2500; w[is_('Hair')] = 3; w[is_('Hair') & (y < -.05)] = 10; w[is_('Hand')] = 16; w[arm > .05] = .5; w[is_('Skull')] = 45; w[is_('Rim')] = 8; w[chin] = 90; w[part] = 300
    if far: w[cend] = 600                                  # the cord's last ring must stay, or it tapers off above the skull and the skull floats
    w[(lit < .10) & ~lining & ~is_('Eye', 'Skull') & ~cend] *= .15; return w
SMALL = ('Knot', 'Collar', 'Eye', 'Brow'); RINGS = {'LOD2': {'CordRing': (20, 2, (0, 1, 2)), 'RimNeck': (24, 2, (0, 1, 2, 3))}, 'LOD3': {'CordRing': (20, 2, (0, 1, 2)), 'RimNeck': (24, 2, (0, 2, 3))}}      # built by ring(), not collapsed: corner rows of LOD0, every which one, corners of the row
LV = {'LOD1': (4690, False, ()), 'LOD2': (1840, True, ('Knot1', 'CordRing', 'RimNeck')), 'LOD3': (1040, True, ('Knot', 'Collar', 'PlugWaist', 'CordRing', 'RimNeck')), 'S0': (1600, True, SMALL), 'S2': (850, True, SMALL + ('CordRing', 'Skull')), 'S3': (500, True, SMALL + ('CordRing', 'Skull', 'Cord', 'RimWaist'))}
FL = {'LOD2': ['--nouv', '--flip', '.2', '--wuv', '0', '--wn', '.01'], 'LOD3': ['--nouv', '--flip', '.1', '--wuv', '0', '--wn', '.004'], **{k: ['--nouv', '--flip', '-.2', '--wuv', '0', '--wn', '0'] for k in ('S0', 'S2', 'S3')}}
HOLD = ('Skin', 'Hair', 'Brow', 'Eye', 'Hand', 'Cord', 'Knot', 'Skull', 'Rim', 'Collar', 'Plug')      # LOD1: these keep the triangles of work/lod/LOD1.npz, whatever LOD1_REST says
REST = int(os.environ.get('LOD1_REST', 0)); OUT = Path(os.environ.get('LOD_OUT', P / 'export/mm8_m472.glb'))      # REST: triangles for everything else in LOD1 before the lining (0: as LOD1.npz has it)
n0_ = len(np.load(P / 'work/frozen/geo_Body.npz')['f'])
def lighter(T):
    """LOD1 with fewer triangles in robe, sleeves, plate and shoes; face, hair, hands, cords, skulls and rims stay as they are"""
    f = W / f'LOD1_rest{REST}.npz'; wr = weights(False); wr[is_('Shoe')] = .5; wr[is_('Sleeve') & ~lining] = 2.5; wr[is_('Skirt') & ~is_('SkirtIn')] = 1.5
    if not f.exists(): np.savez(W / 'rest_w.npz', w=wr, lock=np.zeros(len(lab), bool), drop=is_('SkirtIn') | is_(*HOLD), free=np.zeros(len(lab), bool)); subprocess.run([sys.executable, '-W', 'ignore', '-B', str(P / 'scripts/qem.py'), str(SRC), NODE, str(f), str(REST), '--weights', str(W / 'rest_w.npz')], check=True, env={**os.environ, 'OPENBLAS_NUM_THREADS': '1'})
    keep = is_(*HOLD)[T[:, 4] + n0_ * T[:, 0]]; r = np.load(f)[f'tris_{REST}']; print('LOD1 held', keep.sum(), 'rest', (~keep).sum(), '->', len(r)); return np.r_[T[keep], r].astype(T.dtype)
redo = [k for k in LV if k in sys.argv[1:] or not (W / f'{k}.npz').exists()]; job = {}
for k in redo:
    n, far, gone = LV[k]; dr = is_('SkirtIn') | (hidden if far else np.zeros(len(lab), bool)) | (is_(*gone) if gone else False); np.savez(W / f'{k}_w.npz', w=weights(far) * np.where((k == 'LOD3') & is_('Hand'), 2.2, 1) * np.where((k == 'LOD3') & head3, 9, 1), lock=np.zeros(len(lab), bool), drop=dr, free=np.zeros(len(lab), bool)); job[k] = subprocess.Popen([sys.executable, '-W', 'ignore', '-B', str(P / 'scripts/qem.py'), str(SRC), NODE, str(W / f'{k}.npz'), str(n), '--weights', str(W / f'{k}_w.npz'), *FL.get(k, [])], env={**os.environ, 'OPENBLAS_NUM_THREADS': '1'})
assert not any(j.wait() for j in job.values())
a = Glb(SRC); M = a.d['meshes']; base = next(m for m in M if m['name'] == NODE); made = {}
def ring(part, rows, step, side):
    """a closed ring with fewer sides instead of a collapsed cord or rim (a collapse breaks them into dashes and teeth): every `step`th row of LOD0's corners, without the side that lies on the body"""
    at = base['primitives'][0]['attributes']; X, NO = a.acc(at['POSITION']), a.acc(at['NORMAL']); I = a.acc(base['primitives'][0]['indices']).reshape(-1, 3); fi = np.flatnonzero(lab[:len(I)] == part); own = np.unique(I[fi])
    v = g['v'][g['parts'][g['part']] == part].reshape(rows, 4, 3)[::step][:, list(side)]; dist, q = cKDTree(X[own]).query(np.stack([v[..., 0], v[..., 2], -v[..., 1]], -1)); assert dist.max() < 1e-4, dist.max(); q = own[q]; r = np.roll(q, -1, 0)
    C = np.concatenate([np.c_[q[:, i], r[:, i], r[:, i + 1], q[:, i], r[:, i + 1], q[:, i + 1]].reshape(-1, 3) for i in range(len(side) - 1)]); w = (np.cross(X[C[:, 1]] - X[C[:, 0]], X[C[:, 2]] - X[C[:, 0]]) * NO[C].sum(1)).sum(1) < 0; C = C[:, ::-1] if w.mean() > .5 else C; print(part, len(C), 'triangles', w.sum(), 'turned')
    return np.c_[np.zeros(len(C), int), C, np.full(len(C), fi[0])]
def inner(T, k):
    """the inside of the robe for one level: the lining is this level's own lower skirt turned inside out (left to the collapse, the double cloth cannot move): each corner has a lining corner of LOD0 at its place, corners above the
    lining use the outer cloth's own; and the black ceiling (at LOD2 and LOD3 its innermost points, or it pokes through the coarser cloth), or one looks up through the robe"""
    n0 = np.load(P / 'work/frozen/geo_Body.npz')['f'].shape[0]; at = base['primitives'][0]['attributes']; X = a.acc(at['POSITION']); I = a.acc(base['primitives'][0]['indices']).reshape(-1, 3); fi = np.flatnonzero(lab[:n0] == 'SkirtIn')
    n = np.cross(X[I[fi][:, 1]] - X[I[fi][:, 0]], X[I[fi][:, 2]] - X[I[fi][:, 0]]); up = X[I[fi]][:, :, 1]; ce = (np.abs(n[:, 1]) > .7 * np.linalg.norm(n, axis=1)) & (up.min(1) > .85 * up.max()); li = np.unique(I[fi[~ce]]);
    t = T[(T[:, 0] == 0) & (lab[np.minimum(T[:, 4], len(lab) - 1)] == 'Skirt')]; d, q = cKDTree(X[li]).query(X[t[:, 1:4]]); on = d < 1e-4; use = on.any(1); c = np.where(on, li[q], t[:, 1:4])[use][:, ::-1]
    x = X[c]; c = c[np.linalg.norm(np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]), axis=1) > 1e-7]
    if k == 'LOD1': C = I[fi[ce]]
    else: v = np.unique(I[fi[ce]]); m = X[v].mean(0); v = v[np.linalg.norm((X[v] - m)[:, [0, 2]], axis=1) > .05]; v = v[np.argsort(np.arctan2(X[v][:, 2] - m[2], X[v][:, 0] - m[0]))]; r = np.linalg.norm((X[v] - m)[:, [0, 2]], axis=1); v = np.array([b[np.argmin(r[np.isin(v, b)])] for b in np.array_split(v, {'LOD2': 16, 'LOD3': 10}[k])]); C = np.c_[np.full(len(v) - 2, v[0]), v[1:-1], v[2:]]; w = np.cross(X[C[:, 1]] - X[C[:, 0]], X[C[:, 2]] - X[C[:, 0]])[:, 1] > 0; C[w] = C[w][:, ::-1]
    C = np.r_[c, C]; return np.c_[np.zeros(len(C), int), C, np.full(len(C), fi[ce][0])].astype(T.dtype)
for k in LV:
    T = np.load(W / f'{k}.npz')[f'tris_{LV[k][0]}']; pr = []
    if k == 'LOD1' and REST: T = lighter(T)
    if k in RINGS: T = np.r_[T, *[ring(n, *q) for n, q in RINGS[k].items()]].astype(T.dtype)
    if k.startswith('LOD'): r = inner(T, k); T = np.r_[T, r]; print(k, 'lining and ceiling', len(r), 'triangles')
    for i, p in enumerate(base['primitives']):
        if k[:3] == 'LOD': gi = np.load(P / f"work/frozen/geo_{('Body', 'Head')[i]}.npz"); fi = T[T[:, 0] == i][:, 4]; np.save(W / f'label_{k[3]}_{i}.npy', gi['part'][fi].astype(int) + 100 * (gi['lin'][fi] & (gi['part'][fi] != list(PN).index('SkirtIn'))))
        F = T[T[:, 0] == i][:, 1:4]
        if not len(F): continue
        u, ix = np.unique(F, return_inverse=True); q = {**copy.deepcopy({s: v for s, v in p.items() if s not in ('attributes', 'indices')}), 'attributes': {s: a.add(a.acc(j)[u], a.d['accessors'][j]['type'], a.d['accessors'][j]['componentType'], s == 'POSITION') for s, j in p['attributes'].items()}}; q['indices'] = a.add(ix.reshape(-1, 1), 'SCALAR', 5123); pr.append(q)
    made[k] = dict(name=f'{NODE}_{k}', primitives=pr); f = np.concatenate([lab[T[:, 4] + 0 * T[:, 0]][T[:, 0] == i] if i == 0 else lab[(np.load(P / 'work/frozen/geo_Body.npz')['f'].shape[0]) + T[T[:, 0] == i][:, 4]] for i in range(2)]); fam = np.array([str(n).split('.')[0].split('_')[0] for n in f]); print(k, len(T), dict(zip(*[v.tolist() for v in np.unique(fam, return_counts=True)])))
lods = []
for k in ('LOD1', 'LOD2', 'LOD3'): lods.append(len(M)); M.append(made[k])
sh = []; B = bytearray(a.B)
for k, name in (('S0', NODE), ('S0', NODE + '_LOD1'), ('S2', NODE + '_LOD2'), ('S3', NODE + '_LOD3')):
    m = merge_shadow(a.d, B, dict(made[k], name=name)); sh.append(len(M)); M.append(m)
base.setdefault('extras', {}).update(openyamm_lods=lods, openyamm_shadow_lods=sh); B = compact(a.d, B); built = W / 'built.glb'; write_glb(built, a.d, bytes(B)); F = P.parent / 'lod_repair_claude'; py = F / 'venv/bin/python'; bake = W / 'bake'; tmp = W / 'baked.glb'
for c in ([P / 'scripts/unwrap_far.py', built, NODE, bake, '2:1024,3:512'], [P / 'scripts/transfer_far.py', built, NODE, bake], [F / 'scripts/apply_bake.py', built, NODE, bake, tmp, '2,3']): subprocess.run([py, '-B', '-W', 'ignore', *c], check=True, env={**os.environ, 'LOD_PARAM_TOLERANCE': '0', 'OPENBLAS_NUM_THREADS': '4'})
subprocess.run([sys.executable, '-W', 'ignore', '-B', str(P.parent / 'opus_wave/merge_shadow_doubles.py'), str(tmp), str(OUT)], check=True); print('WROTE', OUT)
