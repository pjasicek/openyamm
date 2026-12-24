"""lods.py [level ...]: work/lod0.glb -> LOD1 to LOD3 and three shadow meshes (LOD0 and LOD1 share one). Every level is a collapse of LOD0 by qem.py (cost over poses of all clips, UV and normal drift): each corner stays a vertex of LOD0 with its own
normal and weights. LOD1 keeps LOD0's UVs and textures. LOD2 and LOD3 collapse without regard to UVs and get a small atlas of their own, filled from LOD0 - only with FAR=1 (after the user has seen tier A): -> export/mm6_thf.glb.
Without FAR the file is work/lod/shapes.glb: shapes for the review, LOD2 and LOD3 with wrong textures. Settings: LV. Given level names are collapsed again (else those whose triangle lists are missing); LOD_SET=LOD1=4300 tries another budget."""
import copy, os, subprocess, sys; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(R / 'tools')]
from glblib import Glb; from splice_lods import compact; from build_actor_lods import write_glb, merge_shadow; from PIL import Image
NODE = 'Thief'; W = Path(os.environ.get('LOD_DIR', P / 'work/lod')); W.mkdir(exist_ok=True); FAR = bool(os.environ.get('FAR')); OUT = Path(os.environ.get('LOD_OUT', P / 'export/mm6_thf.glb' if FAR else W / 'shapes.glb')); SRC = P / 'work/lod0.glb'
g = np.load(P / 'work/frozen/rig.npz'); PN = np.array([str(x) for x in g['parts']]); lab, cen, lit, lin = [], [], [], []
for w in ('Body', 'Head'):                                 # the order of LOD0's primitives and their triangles (export.py)
    q = np.load(P / f'work/frozen/geo_{w}.npz'); ao = np.asarray(Image.open(P / f'work/{w}_ao.png').convert('L'), float) / 255; s = len(ao); uv = q['uv'].reshape(-1, 3, 2) * [1, -1] + [0, 1]; k4 = np.array([[4, 1, 1], [1, 4, 1], [1, 1, 4], [2, 2, 2]])[None, :, :, None] / 6; pt = (uv[:, None] * k4).sum(2)
    lit.append(ao[np.clip((pt[..., 1] * s).astype(int), 0, s - 1), np.clip((pt[..., 0] * s).astype(int), 0, s - 1)].max(1)); lab.append(PN[q['part']]); cen.append(q['v'][q['f']].mean(1)); lin.append(q['lin'])
lab, cen, lit, lin = map(np.concatenate, (lab, cen, lit, lin)); nB = len(np.load(P / 'work/frozen/geo_Body.npz')['f']); is_ = lambda *n: np.any([np.char.startswith(lab.astype(str), x) for x in n], 0); x, y, z = cen.T
hidden = (lit < .06) & ((is_('Trousers') & (z > .80)) | is_('Vest', 'Under', 'Cap') | (is_('Skin') & (z < 1.46)) | (is_('Boot') & (z > .20)) | (is_('Sleeve') & (z > 1.40))); print('hidden', hidden.sum())
face = is_('Skin') & (y < -.07) & (z > 1.56) & (np.abs(x) < .06); crown = is_('Skin') & ((z > 1.73) | (y > .0)) & (z > 1.50)      # the crown lies under hair and hood
def weights(far):
    w = np.ones(len(lab)); w[is_('Hand')] = 5; w[is_('Skin')] = 4; w[face] = 45; w[crown] = 1.; w[is_('Eye')] = 400; w[is_('Beard')] = 40; w[is_('Fringe', 'Strand')] = 12; w[is_('Belt', 'Bracer', 'BootCuff')] = 2.5; w[is_('Sheath', 'Pouch', 'Strap')] = 3; w[is_('Buckle', 'Tongue', 'Guard', 'Hilt')] = 60; w[is_('Dagger')] = 5; w[is_('Hood')] = 3; w[is_('Cloak')] = .5; w[is_('Skirt', 'Tunic')] = 2
    if far: w[is_('Skirt', 'Tunic')] = 6; w[is_('Skin')] *= 2.5; w[crown] = 1.;  w[is_('Fringe', 'Strand')] = 8; w[is_('Eye')] = 3000; w[is_('Hand')] = 9; w[is_('Cloak')] = .4; w[is_('Dagger')] = 12; w[is_('Belt')] = 3; w[is_('Strap', 'Hilt', 'Guard', 'PouchTongue')] = 2
    if not far: w[is_('Trousers', 'Vest')] = .75; w[is_('BootCuff')] = 1.5; w[is_('Skirt', 'Tunic')] = 7
    w[lin] *= .15 if far else .5; w[(lit < .10) & ~lin & ~is_('Eye')] *= .15; return w
TINY = ('Ring', 'Tongue', 'SheathLoop', 'Beard'); SH = TINY + ('Eye', 'PouchTongue', 'Under', 'Cap', 'Tunic')
# LOD2, LOD3 and the shadow meshes: the lining of cloak and hood is this level's own outer cloth turned inside out (collapsed for itself it comes through the cloth in dark rags); a corner takes the lining's corner of LOD0 behind it (5 mm).
# Only where LOD0's lining can be seen (AO). The shadow pass culls back faces too: without a lining the light would shine through the open cloak.
from scipy.spatial import cKDTree
twin = np.concatenate([g['twin'][np.load(P / f'work/frozen/geo_{w}.npz')['fid']] for w in ('Body', 'Head')]); CLOTH = is_('Cloak', 'Hood'); see = cKDTree(cen[CLOTH & lin]); seen_ = lit[CLOTH & lin] > .10
def lining(T, k, X, I):
    n0 = nB; f = T[:, 4] + n0 * (T[:, 0] == 1); t = T[CLOTH[f] & ~lin[f] & (T[:, 0] == 0)]
    if k[0] == 'S': t = t[is_('Cloak')[t[:, 4]]]
    c = X[t[:, 1:4]].mean(1); c = np.stack([c[:, 0], -c[:, 2], c[:, 1]], -1); d, i = see.query(c, k=3); t = t[(d[:, 0] < .06) & seen_[i].any(1)]; li = np.unique(I[np.flatnonzero((CLOTH & lin)[:n0])]); d, j = cKDTree(X[li]).query(X[t[:, 1:4]]); C = np.where(d < .008, li[j], t[:, 1:4])[:, ::-1]; x = X[C]
    C = C[np.linalg.norm(np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]), axis=1) > 1e-8]; return np.c_[np.zeros(len(C), int), C, np.full(len(C), np.flatnonzero((CLOTH & lin)[:n0])[0])].astype(T.dtype)
# The head of LOD2 and LOD3: only the left half of the skin is collapsed (HALF triangles, cut in the middle), the other half is its mirror picture on LOD0's own vertices, so brow, eyes, nose and jaw stay even.
HALF = {'LOD2': 115, 'LOD3': 95}; SKIN = is_('Skin')
def mirrored(T, k):
    h = T[T[:, 0] == 1]; p = base['primitives'][1]['attributes']; X = a.acc(p['POSITION']); N = a.acc(p['NORMAL']); used = np.unique(h[:, 1:4]); pool = np.unique(a.acc(base['primitives'][1]['indices']).reshape(-1, 3)[SKIN[nB:]]); d, i = cKDTree(X[pool]).query(X[used] * [-1, 1, 1], k=8); s = d * 1000 - (N[pool[i]] * (N[used] * [-1, 1, 1])[:, None]).sum(2); m = np.arange(len(X)); m[used] = pool[i[np.arange(len(used)), s.argmin(1)]]
    mid = np.abs(X[used, 0]) < .0006; m[used[mid]] = used[mid]; r = h.copy(); r[:, 1:4] = m[h[:, 1:4]][:, ::-1]; print(k, 'head', len(h), 'x 2, worst partner mm', round(1000 * float(np.linalg.norm(X[m[used]] - X[used] * [-1, 1, 1], axis=1).max()), 1)); return np.r_[h, r]
LV = {'LOD1': (4800, False, ('Ring',)), 'LOD2': (2150, True, TINY), 'LOD3': (1300, True, TINY + ('PouchTongue', 'Hilt')), 'S0': (1600, True, SH), 'S2': (850, True, SH + ('Buckle', 'Guard')), 'S3': (500, True, SH + ('Buckle', 'Guard', 'Hilt', 'Fringe', 'Strand', 'Belt', 'Strap'))}
for q in filter(None, os.environ.get('LOD_SET', '').split(',')): k, n = q.split('='); LV[k] = (int(n), *LV[k][1:])
FL = {'LOD2': ['--nouv', '--flip', '.2', '--wuv', '0', '--wn', '.01'], 'LOD3': ['--nouv', '--flip', '.1', '--wuv', '0', '--wn', '.004'], **{k: ['--nouv', '--flip', '-.2', '--wuv', '0', '--wn', '0'] for k in ('S0', 'S2', 'S3')}}
BUD = lambda k: [LV[k][0]] if k == 'LOD1' else [HALF['LOD' + k[1]]] if k[0] == 'H' else list(range(LV[k][0] - 2 * HALF[k] - 180, LV[k][0] // 2, -5)) if k in HALF else list(range(int(LV[k][0] * .97), int(LV[k][0] * .60), -5))      # without the lining: the largest one that fits with it
have = lambda k: (W / f'{k}.npz').exists() and f'tris_{BUD(k)[0]}' in np.load(W / f'{k}.npz').files
redo = [k for k in LV if k in sys.argv[1:] or not have(k)]; job = {}
for k in HALF:
    if k in redo: h = 'H' + k[3]; redo.append(h); LV[h] = (HALF[k], True, ()); FL[h] = FL[k]
COLLAR = is_('Cloak', 'Hood') & (np.abs(cen[:, 2] - 1.50) < .06)      # hood and collar must keep overlapping: dark notches otherwise
def over_arms(clips=('Walk2', 'AttackRanged', 'Attack'), d=.035):
    c = np.load(P / 'work/frozen/clips.npz'); gf = np.concatenate([np.load(P / f'work/frozen/geo_{w}.npz')['ri'] for w in ('Body', 'Head')]); o = np.flatnonzero(is_('Cloak') & ~lin); arm = np.unique(gf[is_('Bracer', 'Hand')]); out = np.zeros(len(lab), bool)
    for k in clips:
        for f in range(0, len(c[k + '|p']), 6): A = c[k + '|R'][f] @ g['R'].transpose(0, 2, 1); X = np.einsum('vj,jab,vb->va', g['w'], A, g['v'], optimize=True) + g['w'] @ (c[k + '|p'][f] - np.einsum('jab,jb->ja', A, g['pos'])); out[o[cKDTree(X[arm]).query(X[gf[o]].mean(1))[0] < d]] = True
    return out
OVER = over_arms() if 'LOD3' in redo else None      # cloth that lies on the forearms in a clip keeps its shape: one large triangle there lets the bracer through
for k in redo:
    n, far, gone = LV[k]; dr = (hidden if far else np.zeros(len(lab), bool)) | (is_(*gone) if gone else False) | (((CLOTH & lin) | twin | (lin if k[0] == 'S' else False)) if k != 'LOD1' else False)
    if k in HALF: dr = dr | SKIN
    if k[0] == 'H': dr = hidden | ~SKIN | (cen[:, 0] < 0)
    np.savez(W / f'{k}_w.npz', w=weights(far) * np.where((k in ('LOD3', 'H3', 'H2')) & face, 5, 1) * np.where((k in HALF) & COLLAR, 4, 1) * (np.where(OVER, 4, 1) if k == 'LOD3' else 1) * np.where((k == 'LOD3') & is_('Skirt', 'Tunic'), 1 / 3, 1), lock=np.zeros(len(lab), bool), drop=dr, free=np.zeros(len(lab), bool)); job[k] = subprocess.Popen([sys.executable, '-W', 'ignore', '-B', str(P / 'scripts/qem.py'), str(SRC), NODE, str(W / f'{k}.npz'), ','.join(map(str, BUD(k))), '--weights', str(W / f'{k}_w.npz'), *FL.get(k, [])], env={**os.environ, 'OPENBLAS_NUM_THREADS': '1'})
assert not any(j.wait() for j in job.values())
a = Glb(SRC); M = a.d['meshes']; base = next(m for m in M if m['name'] == NODE); THIN = {'LOD2': {'Sleeve': .007, 'Bracer': .005, 'Cloak': -.003}, 'LOD3': {'Sleeve': .013, 'Bracer': .012, 'Hand': .004, 'Cloak': -.007}}      # metres: the coarse cloak cuts the corners of the round arm, so the arm under it gets thinner
made = {}; [LV.pop(h, None) for h in ('H2', 'H3')]; half = {k: mirrored(np.load(W / f'H{k[3]}.npz')[f'tris_{HALF[k]}'], k) for k in HALF}
def thin(k, i, p, j, u):
    X = a.acc(j).copy(); N = a.acc(p['attributes']['NORMAL']); I = a.acc(p['indices']).reshape(-1, 3); l = lab[:nB] if i == 0 else lab[nB:]
    for part, d in THIN.get(k, {}).items(): v = np.unique(I[np.char.startswith(l.astype(str), part)]); X[v] -= N[v] * d
    return X[u]
for k in LV:
    z_ = np.load(W / f'{k}.npz'); pr = []; T = z_[f'tris_{BUD(k)[0]}']
    if k != 'LOD1':
        X0, I0 = a.acc(base['primitives'][0]['attributes']['POSITION']), a.acc(base['primitives'][0]['indices']).reshape(-1, 3)
        for n in BUD(k):
            T = z_[f'tris_{n}']; T = np.r_[T, half[k]] if k in HALF else T; r = lining(T, k, X0, I0)
            if len(T) + len(r) <= LV[k][0]: break
        print(k, 'outer', len(T), 'lining', len(r)); T = np.r_[T, r]
    for i, p in enumerate(base['primitives']):
        F = T[T[:, 0] == i][:, 1:4]
        if not len(F): continue
        u, ix = np.unique(F, return_inverse=True); q = {**copy.deepcopy({s: v for s, v in p.items() if s not in ('attributes', 'indices')}), 'attributes': {s: a.add(thin(k, i, p, j, u) if s == 'POSITION' else a.acc(j)[u], a.d['accessors'][j]['type'], a.d['accessors'][j]['componentType'], s == 'POSITION') for s, j in p['attributes'].items()}}; q['indices'] = a.add(ix.reshape(-1, 1), 'SCALAR', 5123); pr.append(q)
    f = np.concatenate([(T[T[:, 0] == i][:, 4] + nB * i) for i in range(len(base['primitives']))]); np.save(W / f'{k}_lab.npy', np.where(lin[f], np.char.add(np.char.partition(lab[f].astype('U20'), '.')[:, 0].astype('U20'), '/in'), np.char.partition(lab[f].astype('U20'), '.')[:, 0]))
    made[k] = dict(name=f'{NODE}_{k}', primitives=pr); f = T[:, 4] + nB * (T[:, 0] == 1); fam = np.array([str(n).split('.')[0].split('_')[0] for n in lab[f]]); print(k, len(T), dict(zip(*[v.tolist() for v in np.unique(fam, return_counts=True)])), 'lining', int(lin[f].sum()))
lods = []
for k in ('LOD1', 'LOD2', 'LOD3'): lods.append(len(M)); M.append(made[k])
sh = []; B = bytearray(a.B)
for k, name in (('S0', NODE), ('S0', NODE + '_LOD1'), ('S2', NODE + '_LOD2'), ('S3', NODE + '_LOD3')):
    m = merge_shadow(a.d, B, dict(made[k], name=name)); sh.append(len(M)); M.append(m)
base.setdefault('extras', {}).update(openyamm_lods=lods, openyamm_shadow_lods=sh); B = compact(a.d, B); built = W / 'built.glb'; write_glb(built, a.d, bytes(B)); tmp = built
if FAR:
    F = P.parent / 'lod_repair_claude'; py = F / 'venv/bin/python'; bake = W / 'bake'; tmp = W / 'baked.glb'
    for c in (['unwrap_lods.py', built, NODE, bake, '2:512,3:512'], ['transfer_textures.py', built, NODE, bake], ['apply_bake.py', built, NODE, bake, tmp, '2,3']): subprocess.run([py, F / 'scripts' / c[0], *c[1:]], check=True, env={**os.environ, 'LOD_PARAM_TOLERANCE': '0', 'OPENBLAS_NUM_THREADS': '4'})
subprocess.run([sys.executable, '-W', 'ignore', '-B', str(P.parent / 'opus_wave/merge_shadow_doubles.py'), str(tmp), str(OUT)], check=True); print('WROTE', OUT)
