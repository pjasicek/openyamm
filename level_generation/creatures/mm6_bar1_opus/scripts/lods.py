"""lods.py [level ...]: work/lod0.glb -> export/mm6_bar1_opus.glb with LOD1 to LOD3 and four shadow meshes. Every level is a collapse of LOD0 by qem.py (cost over poses of all clips, UV and normal drift): each corner stays a vertex of
LOD0 with its own normal and weights. LOD1 keeps LOD0's UVs and textures; LOD2 and LOD3 collapse without regard to UVs and get a small atlas of their own, filled from LOD0 (lod_repair_claude: unwrap_lods.py, transfer_own.py, apply_bake.py).
Given level names are collapsed again (else those whose triangle lists are missing); the file is always written."""
import copy, json, os, subprocess, sys; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(R / 'tools')]
from glblib import Glb; from splice_lods import compact; from build_actor_lods import write_glb, merge_shadow; from PIL import Image
NODE = 'Barbarian'; W = Path(os.environ.get('LOD_DIR', P / 'work/lod')); W.mkdir(exist_ok=True, parents=True); OUT = Path(os.environ.get('LOD_OUT', P / 'export/mm6_bar1_opus.glb')); SRC = P / 'work/lod0.glb'; FZ = P / 'work/frozen'
g = np.load(FZ / 'rig.npz'); PN = np.array([str(x) for x in g['parts']]); geo = {w: np.load(FZ / f'geo_{w}.npz') for w in ('Body', 'Head')}; lab, cen, lit = [], [], []
for w, q in geo.items():                                   # the order of LOD0's primitives and their triangles (export.py)
    ao = np.asarray(Image.open(FZ / f'{w}_ao.png').convert('L'), float) / 255; s = len(ao); uv = q['uv'].reshape(-1, 3, 2) * [1, -1] + [0, 1]; k4 = np.array([[4, 1, 1], [1, 4, 1], [1, 1, 4], [2, 2, 2]])[None, :, :, None] / 6; pt = (uv[:, None] * k4).sum(2)
    lit.append(ao[np.clip((pt[..., 1] * s).astype(int), 0, s - 1), np.clip((pt[..., 0] * s).astype(int), 0, s - 1)].max(1)); lab.append(PN[q['part']]); cen.append(q['v'][q['f']].mean(1))
lab, cen, lit = map(np.concatenate, (lab, cen, lit)); lab = lab.astype(str); fam = np.array([n.split('.')[0] for n in lab]); is_ = lambda *n: np.isin(fam, n); x, y, z = cen.T; nB = len(geo['Body']['f'])
jn = [str(n) for n in g['names']]; fing = [i for i, n in enumerate(jn) if '_Hand' in n or 'Finger' in n]; hand = np.concatenate([g['w'][q['ri']][:, :, fing].sum(2).mean(1) for q in geo.values()]) > .5; inner = np.concatenate([q['lin'] for q in geo.values()]).astype(bool); lining = np.char.find(lab, 'lining') >= 0
face = is_('Head') & (y < -.07) & (z > 1.45); hidden = (lit < .05) & (is_('Head', 'Body'))
def weights(far):
    w = np.ones(len(lab)); w[hand] = 4; w[is_('Head')] = 2; w[face] = 7; w[is_('Eye')] = 12; w[is_('Hair', 'Locks')] = 1.3; w[is_('Body')] = 1.6; w[is_('Pad', 'Cuirass')] = 2.4; w[is_('Belt')] = 2.4; w[is_('FlapF', 'FlapB')] = 2.; w[is_('Stud', 'StrapF', 'StrapB', 'Buckle')] = 2; w[is_('Circlet', 'CircletStones')] = 1.5; w[is_('Choker', 'ChokerStone')] = 1; w[is_('Fur')] = 1.2; w[is_('Boot')] = 1.8; w[is_('Cord', 'ArmRing')] = 1.5; w[is_('Claws', 'FootBand', 'Buckles')] = .8; w[is_('Scabbard', 'Sheath')] = 2; w[is_('ScabbardGold', 'SheathGold')] = 1.; w[lining] = .4
    if far: w[face] = 14; w[is_('Head') & ~face] = 4; w[is_('Eye')] = 500; w[hand] = 7; w[is_('Belt')] = 9; w[is_('Pad', 'Cuirass')] = 5; w[is_('Circlet')] = 60; w[is_('CircletStones')] = 6; w[is_('ArmRing', 'Cord')] = 5; w[is_('Buckle', 'Stud', 'StrapF', 'StrapB')] = 6; w[is_('HipStrap')] = 5; w[is_('Claws')] = 5; w[is_('ScabbardGold')] = 8; w[is_('Scabbard', 'Sheath')] = 14; w[is_('Hair', 'Locks')] = 3.5; w[is_('Choker')] = 5; w[is_('Boot')] = 3; w[is_('ArmRing')] = 12; w[is_('FlapF', 'FlapB')] = 5; w[is_('Fur')] = 5
    w[(lit < .10) & ~hand] *= .3; return w
some = lambda sel, keep: sel & ~np.isin(lab, keep); tiny = is_('ChokerStone', 'Buckles', 'SheathStone', 'ScabbardStone')
GONE = {'LOD1': is_('SheathStone', 'ScabbardStone'), 'LOD2': tiny | is_('FootBand', 'SheathGold', 'CircletStones') | (lining & ~is_('Hair')), 'LOD3': tiny | is_('FootBand', 'SheathGold', 'CircletStones', 'Claws', 'Choker', 'HipStrap', 'StrapB', 'Cord') | np.isin(lab, ['FlapF.rim', 'FlapB.rim']) | lining & ~is_('Hair')}; sh = is_('Eye', 'Choker', 'ChokerStone', 'Circlet', 'CircletStones', 'Stud', 'StrapF', 'StrapB', 'Buckle', 'Buckles', 'HipStrap', 'Cord', 'ArmRing', 'Claws', 'FootBand', 'SheathStone', 'ScabbardStone', 'SheathGold', 'Cuirass') | lining
LV = {'LOD1': (5000, False, GONE['LOD1']), 'LOD2': (2200, True, GONE['LOD2']), 'LOD3': (1250, True, GONE['LOD3']), 'S0': (1600, True, sh), 'S1': (1250, True, sh), 'S2': (800, True, sh), 'S3': (450, True, sh)}
CF = json.loads(os.environ.get('LOD_SET', '{}')); LV = {k: (CF.get(k, {}).get('n', v[0]), *v[1:]) for k, v in LV.items()}      # the lighter levels (scripts/reduce/final.json): {level: {n: triangles, parts: {part family or group: weight factor}, gone: [labels]}}
GROUP = {'FACE': face, 'HAND': hand, 'BACK': is_('Head') & ~face, 'FURRIM': is_('Fur') & ~inner, 'ARMPIT': is_('Body') & (np.abs(x) > .10) & (np.abs(x) < .24) & (z > 1.12) & (z < 1.36), 'TORSO': is_('Body') & (np.abs(x) < .12), 'LEG': is_('Body') & (z < .80), 'ARM': is_('Body') & (np.abs(x) > .20) & (z > .85), 'TIP': is_('Hair', 'Locks') & (z < 1.36), 'CROWN': is_('Hair', 'Locks') & (z > 1.50)}
def veiled(k):
    """skin a far level may leave out: dark at rest and, with the linings of that level gone, hardly ever seen in any clip (scripts/reduce/seen.py <level>); before, the lunge showed the ground through the hip"""
    f = P / f'work/reduce/seen_{k}.npz'; return hidden & (np.load(f)['n'] <= 1000) if CF.get(k, {}).get('seen') and f.exists() else hidden
def boosted(k, far):
    w = weights(far)
    for f, m in CF.get(k, {}).get('parts', {}).items(): w[GROUP[f] if f in GROUP else (is_(f) if (fam == f).any() else lab == f)] *= m
    return w
FL = {'LOD2': ['--nouv', '--flip', '.2', '--wuv', '0', '--wn', '.01'], 'LOD3': ['--nouv', '--flip', '.1', '--wuv', '0', '--wn', '.004'], **{k: ['--nouv', '--flip', '-.2', '--wuv', '0', '--wn', '0'] for k in ('S0', 'S1', 'S2', 'S3')}}
redo = [k for k in LV if k in sys.argv[1:] or not (W / f'{k}.npz').exists()]; job = {}
for k in redo: n, far, gone = LV[k]; gone = gone | np.isin(lab, CF.get(k, {}).get('gone', [])); np.savez(W / f'{k}_w.npz', w=boosted(k, far), lock=np.zeros(len(lab), bool), drop=(veiled(k) if far else np.zeros(len(lab), bool)) | gone, free=np.zeros(len(lab), bool)); job[k] = subprocess.Popen([sys.executable, '-W', 'ignore', '-B', str(P / 'scripts/qem.py'), str(SRC), NODE, str(W / f'{k}.npz'), str(n), '--weights', str(W / f'{k}_w.npz'), *FL.get(k, [])], env={**os.environ, 'OPENBLAS_NUM_THREADS': '1'})
assert not any([j.wait() for j in job.values()])
if os.environ.get('LOD_ONLY'): sys.exit(0)
a = Glb(SRC); M = a.d['meshes']; base = next(m for m in M if m['name'] == NODE); made = {}
def upright(p, F, lim=.35):
    """corner normals of a far level: a corner whose normal points away from its triangle takes the best normal of the same place, else the mean of the triangles round it"""
    V, N = a.acc(p['attributes']['POSITION']), a.acc(p['attributes']['NORMAL']); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); A = np.linalg.norm(fn, axis=1, keepdims=True); fu = fn / np.maximum(A, 1e-12); C = N[F].astype(float); bad = (C * fu[:, None]).sum(2) < lim
    _, w = np.unique(V.round(5), axis=0, return_inverse=True); w = w.ravel(); same = {}; [same.setdefault(x, []).append(i) for i, x in enumerate(w)]; ring = {}
    for t, f in enumerate(F): [ring.setdefault(w[i], []).append(t) for i in f]
    for t, c in np.argwhere(bad):
        i = w[F[t, c]]; m = N[same[i]] @ fu[t]; j = int(np.argmax(m))
        if m[j] > lim: C[t, c] = N[same[i][j]]; continue
        r = [x for x in ring[i] if fu[x] @ fu[t] > .3]; s = (fn[r]).sum(0); C[t, c] = s / max(np.linalg.norm(s), 1e-12)
    return C, int(bad.sum())
cut = [slice(0, nB), slice(nB, len(lab))]; tr = lambda k: np.load(W / f'{k}.npz')[f'tris_{LV[k][0]}']
SINK = {'LOD1': .002, 'LOD2': .010, 'LOD3': .015}; SK = {}
def lifted(k, i, p, u, F, L):
    """positions of a level; skin, boots and gloves sink a little where clothes or hair cover them, so that the coarse triangles do not come through the pieces above (dark spots in belt, scale piece and plates)"""
    V = a.acc(p['attributes']['POSITION']).astype(float)
    if k not in SINK: return V[u].astype('f4')
    for q_ in CF.get(k, {}).get('push', []):      # last corrections of the lighter levels: [part, x, y, z (rest, metres), radius, metres outward from that place's skin or boot (negative: inward)]
        c = cut[i]; on = (fam[c] == q_[0].split('.')[0]) & ((lab[c] == q_[0]) | ('.' not in q_[0])) & (np.linalg.norm(cen[c] - q_[1:4], axis=1) < q_[4]); T0 = a.acc(p['indices']).reshape(-1, 3).astype(int); vi = np.unique(T0[on]); N0 = a.acc(p['attributes']['NORMAL']).astype(float); ref = np.unique(T0[np.isin(fam[c], ['Body', 'Boot'])]); V0 = a.acc(p['attributes']['POSITION']).astype(float)
        if len(vi): V[vi] += q_[5] * N0[ref[np.argmin(np.linalg.norm(V0[vi][:, None] - V0[ref][None], axis=2), axis=1)]]
    if i not in SK:
        c = cut[i]; T0 = a.acc(p['indices']).reshape(-1, 3).astype(int); assert len(T0) == c.stop - c.start if c.stop else True; w_ = np.unique(V.round(5), axis=0, return_inverse=True)[1].ravel(); n_ = w_.max() + 1; on = is_('Body', 'Head', 'Boot', 'Glove')[c] & ~inner[c] & ~(is_('Head') & (y < -.04) & (z > 1.44))[c]; L_ = np.repeat(lit[c][on], 3); id_ = w_[T0[on]].ravel()
        s_ = np.bincount(id_, L_, minlength=n_); m_ = np.bincount(id_, minlength=n_); t = np.clip((.55 - s_ / np.maximum(m_, 1)) / .30, 0, 1); t = t * t * (3 - 2 * t) * (m_ > 0)
        fn = np.cross(V[T0[:, 1]] - V[T0[:, 0]], V[T0[:, 2]] - V[T0[:, 0]])[on]; N_ = np.zeros((n_, 3)); [np.add.at(N_, w_[T0[on][:, j]], fn) for j in range(3)]; N_ /= np.maximum(np.linalg.norm(N_, axis=1, keepdims=True), 1e-12); SK[i] = (t[:, None] * N_)[w_]
    return (V - SINK[k] * SK[i])[u].astype('f4')
for k in LV:
    T = tr(k); pr = []
    for i, p in enumerate(base['primitives']):
        F = T[T[:, 0] == i][:, 1:4]
        if not len(F): continue
        cn, nb_ = upright(p, F, .35); key, ix = np.unique(np.c_[F.ravel(), cn.reshape(-1, 3).round(4)], axis=0, return_inverse=True); ix = ix.ravel(); u = key[:, 0].astype(int); un = key[:, 1:] / np.maximum(np.linalg.norm(key[:, 1:], axis=1, keepdims=True), 1e-9); q = {**copy.deepcopy({s: v for s, v in p.items() if s not in ('attributes', 'indices')}), 'attributes': {s: a.add(un.astype('f4') if s == 'NORMAL' else lifted(k, i, p, u, F, T[T[:, 0] == i][:, 4]) if s == 'POSITION' else a.acc(j)[u], a.d['accessors'][j]['type'], a.d['accessors'][j]['componentType'], s == 'POSITION') for s, j in p['attributes'].items()}}; q['indices'] = a.add(ix.reshape(-1, 1), 'SCALAR', 5123); pr.append(q)
    made[k] = dict(name=f'{NODE}_{k}', primitives=pr); f = fam[T[:, 4] + nB * (T[:, 0] == 1)]; print(k, len(T), dict(zip(*[v.tolist() for v in np.unique(f, return_counts=True)])))
lods = []
for k in ('LOD1', 'LOD2', 'LOD3'): lods.append(len(M)); M.append(made[k])
sm = []; B = bytearray(a.B)
for k, name in (('S0', NODE), ('S1', NODE + '_LOD1'), ('S2', NODE + '_LOD2'), ('S3', NODE + '_LOD3')): m = merge_shadow(a.d, B, dict(made[k], name=name)); sm.append(len(M)); M.append(m)
fam2 = np.unique(np.array([f'{n}|{int(i)}' for n, i in zip(fam, inner)]), return_inverse=True)[1].ravel(); LB = {f'l0_{i}': fam2[cut[i]] for i in (0, 1)} | {f'lit_{i}': lit[cut[i]] for i in (0, 1)}      # part and side of every triangle, for transfer_own.py
for n_, k in ((1, 'LOD1'), (2, 'LOD2'), (3, 'LOD3')): T = tr(k); LB |= {f'l{n_}_{i}': fam2[cut[i]][T[T[:, 0] == i][:, 4]] for i in (0, 1)}
for n_, h_, f_ in ((2, 1.2, -1.), (3, 1.55, -1.3)): LB |= {f'gain{n_}_{i}': np.where(is_('Hair', 'Locks'), h_, np.where(is_('Fur'), f_, 1.))[cut[i]] for i in (0, 1)}
np.savez(W / 'labels.npz', **LB)
base.setdefault('extras', {}).update(openyamm_lods=lods, openyamm_shadow_lods=sm); B = compact(a.d, B); built = W / 'built.glb'; write_glb(built, a.d, bytes(B)); os.environ.get('LOD_BUILT') and sys.exit(0); F = P.parent / 'lod_repair_claude'; py = F / 'venv/bin/python'; bake = W / 'bake'; tmp = W / 'baked.glb'
for c in (['unwrap_lods.py', built, NODE, bake, '2:1024,3:512'], ['transfer_textures.py', built, NODE, bake], ['apply_bake.py', built, NODE, bake, tmp, '2,3']): subprocess.run([py, P / 'scripts/transfer_own.py' if c[0].startswith('transfer') else F / 'scripts' / c[0], *c[1:]], check=True, env={**os.environ, 'LOD_PARAM_TOLERANCE': '0', 'OPENBLAS_NUM_THREADS': '4'})
subprocess.run([sys.executable, '-W', 'ignore', '-B', str(P.parent / 'opus_wave/merge_shadow_doubles.py'), str(tmp), str(OUT)], check=True); print('WROTE', OUT)
