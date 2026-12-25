"""lods.py [level ...]: work/lod0.glb -> export/mm7_m174.glb with LOD1 to LOD3 and four shadow meshes. Every level is a collapse of LOD0 by qem.py (cost over poses of all clips, UV and normal drift): each corner stays a vertex of
LOD0 with its own normal and weights. LOD1 keeps LOD0's UVs and textures; the frozen seams leave LOD2 and LOD3 no room, so these collapse without regard to UVs and get a small atlas of their own, filled from LOD0 (lod_repair_claude: unwrap_lods.py, transfer_textures.py, apply_bake.py). Settings: LV. Given level names are collapsed again (else those whose triangle lists are missing), the file is always written."""
import copy, json, os, subprocess, sys; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(R / 'tools')]
from glblib import Glb; from splice_lods import compact; from build_actor_lods import write_glb, merge_shadow; from PIL import Image
NODE = 'ClericSun'; W = Path(os.environ.get('LOD_DIR', P / 'work/lod')); OUT = Path(os.environ.get('LOD_OUT', P / 'export/mm7_m174.glb')); SRC = Path(os.environ.get('LOD_SRC', P / 'work/lod0.glb'))
g = np.load(P / 'work/frozen/rig.npz'); PN = np.array([str(x) for x in g['parts']]); lab, cen, lit = [], [], []
for w in ('Body', 'Head'):                                 # the order of LOD0's primitives and their triangles (export.py)
    q = np.load(P / ('work/frozen/geo_Body.npz' if w == 'Body' else 'work/frozen/geo_Head.npz')); ao = np.asarray(Image.open(P / f'work/{w}_ao.png').convert('L'), float) / 255; s = len(ao); uv = q['uv'].reshape(-1, 3, 2) * [1, -1] + [0, 1]; k4 = np.array([[4, 1, 1], [1, 4, 1], [1, 1, 4], [2, 2, 2]])[None, :, :, None] / 6; pt = (uv[:, None] * k4).sum(2)
    lit.append(ao[np.clip((pt[..., 1] * s).astype(int), 0, s - 1), np.clip((pt[..., 0] * s).astype(int), 0, s - 1)].max(1)); lab.append(PN[q['part']]); cen.append(q['v'][q['f']].mean(1))
lab, cen, lit = map(np.concatenate, (lab, cen, lit)); is_ = lambda *n: np.any([np.char.startswith(lab.astype(str), x) for x in n], 0); x, y, z = cen.T
hidden = (lit < .06) & (is_('Skin', 'Cap') | (is_('Arm') & (z > 1.2)) | is_('SkirtIn', 'Bodice') & ~is_('Skirt'))
hand = np.concatenate([g['w'][np.load(P / f'work/frozen/geo_{w}.npz')['ri']][:, :, [i for i, n in enumerate(g['names']) if '_Hand' in str(n) or 'Finger' in str(n)]].sum(2).mean(1) for w in ('Body', 'Head')]) > .5
inner = np.concatenate([np.load(P / f'work/frozen/geo_{w}.npz')['lin'] for w in ('Body', 'Head')]).astype(bool)
def weights(far, full=()):      # full: parts whose dark places keep their weight (LOD_LIT=LOD1:Skirt: the dress behind the front cloth caved in while he walks)
    w = np.ones(len(lab)); w[hand] = 4; w[is_('Skin')] = 1.5; w[is_('Mask')] = 6; w[is_('Mask') & (np.abs(x) < .055) & (z > 1.50)] = 10; w[is_('Eye')] = 20; w[is_('Ray')] = 5; w[is_('Rim')] = 2; w[is_('Collar', 'Cuff')] = 2.5; w[is_('Front')] = 2.5; w[is_('Mantle')] = 1.6; w[is_('Cap')] = 1.5; w[is_('Band')] = .3
    if far: w[is_('Mask')] *= 3; w[is_('Eye')] = 200; w[hand] = 6; w[is_('Ray')] = 16; w[is_('Collar')] = 6; w[is_('Front')] = 5; w[is_('Cuff')] = 16; w[is_('Mantle')] = 3; w[is_('Rim', 'Strap')] = 2; w[is_('Cord')] = 8; w[is_('Front') & (z > .92)] = 16
    arm = is_('Arm') & ~hidden; w[(lit < .10) & ~(arm & far) & ~(is_(*full) if full else False)] *= .15; w[arm & far & (z < 1.02)] *= 2.5;      # the wrist lies in the cuff's shadow and collapsed to a point
    w[inner] *= .3; w[is_('SkirtIn')] *= .25; return w
SH = ('Eye', 'Band', 'Strap', 'Rim', 'Front', 'Cord', 'SkirtIn')
LV = {'LOD1': (4800, False, ('SkirtIn',)), 'LOD2': (2250, True, ('Skirt', 'SkirtIn', 'Cuff')), 'LOD3': (1300, True, ('Strap', 'Skirt', 'SkirtIn', 'Cuff', 'Mantle')), 'S0': (1600, True, SH), 'S1': (1250, True, SH), 'S2': (850, True, SH), 'S3': (500, True, SH)}
FL = {'LOD2': ['--nouv', '--flip', '.2', '--wuv', '0', '--wn', '.01'], 'LOD3': ['--nouv', '--flip', '.1', '--wuv', '0', '--wn', '.004'], **{k: ['--nouv', '--flip', '-.2', '--wuv', '0', '--wn', '0'] for k in ('S0', 'S1', 'S2', 'S3')}}
TOP = np.quantile(z[is_('Front')], .86)      # the top edge of the front cloth stays whole at far levels
LINED = {'LOD1': float(os.environ.get('LOD_LINED', '.46'))}      # the lining of the dress is the exact turned copy of the reduced dress up to this height: reduced on its own it came through the pleats (dark slits, 1 to 2 % of rays through). LOD2 and LOD3: gridparts.py
BASE = {k: v[0] for k, v in LV.items()}; KEEP = {q.split(':')[0]: q.split(':')[1].split(',') for q in filter(None, os.environ.get('LOD_KEEP', '').split(';'))}      # LOD_KEEP=LOD2:Hand,Horn;LOD3:Hand: these parts (families, exact) take the triangles of work/lod, only the rest is collapsed; parts share no corners, so no border opens
fam_ = np.array([str(n).split('.')[0] for n in lab]); nB = np.load(P / 'work/frozen/geo_Body.npz')['f'].shape[0]
def kept(k): T = np.load(P / f'work/lod/{k}.npz')[f'tris_{BASE[k]}']; return T[np.isin(fam_[T[:, 4] + nB * (T[:, 0] == 1)], KEEP[k])]
for q in filter(None, os.environ.get('LOD_SET', '').split(',')): k, n = q.split('='); LV[k] = (int(n), *LV[k][1:])      # LOD_SET=LOD3=1000,S3=400: other budgets, for the reduction
BK = os.environ.get('LOD_BAKE', '23')      # LOD_BAKE=3: only LOD3 gets its textures (a trial of one level); 1: none
import gridparts      # LOD_GRID={"LOD3":{"rows":[0,4,8,12]}}: other rows and columns of the grid parts
for k, v in json.loads(os.environ.get('LOD_GRID', '{}')).items(): gridparts.LEVEL[k].update({x: gridparts.crests(y) if x == 'cols' and isinstance(y, int) else np.array(y) if x in ('cols', 'cuff') else y for x, y in v.items()})
_a = Glb(SRC); _p = next(m for m in _a.d['meshes'] if m['name'] == NODE)['primitives'][0]; GP = {k: gridparts.build(k, np.asarray(_a.acc(_p['indices'])).reshape(-1, 3).astype(int), np.asarray(_a.acc(_p['attributes']['POSITION']), float), np.asarray(_a.acc(_p['attributes']['NORMAL']), float)) for k in ('LOD2', 'LOD3')}; print('grid parts', {k: len(v) for k, v in GP.items()})
for k in GP:
    LV[k] = (*LV[k][:2], (*LV[k][2], *[n for q, n in (('front', 'Front'), ('mantle', 'Mantle')) if q in gridparts.LEVEL[k]]))
for q in filter(None, os.environ.get('LOD_DROP', '').split(';')): k, n = q.split(':'); LV[k] = (*LV[k][:2], (*(LV[k][2] or ()), *n.split(',')))      # LOD_DROP=LOD3:Band: parts this level does without
GAIN = {q.split(':')[0]: dict((a.split('=')[0], float(a.split('=')[1])) for a in q.split(':')[1].split(',')) for q in filter(None, os.environ.get('LOD_GAIN', '').split(';'))}      # LOD_GAIN=LOD3:Arm=4: weight of a part times this
def gain(k): w = np.ones(len(lab)); [w.__setitem__(is_(n), v) for n, v in GAIN.get(k, {}).items()]; return w
LIT = {q.split(':')[0]: q.split(':')[1].split(',') for q in filter(None, os.environ.get('LOD_LIT', '').split(';'))}
TWIN = set(filter(None, os.environ.get('LOD_TWIN', '').split(',')))      # LOD_TWIN=LOD1: the mantle's lining and edge are not collapsed but made from the reduced outer cloth (point i outside = point i + rows x columns inside): sheets collapsed one by one came through each other
_q = np.load(P / 'work/frozen/geo_Body.npz'); _pr = _p; _F = np.asarray(_a.acc(_pr['indices'])).reshape(-1, 3).astype(int); _X, _N = (np.asarray(_a.acc(_pr['attributes'][s]), float) for s in ('POSITION', 'NORMAL')); _rig = np.full(len(_X), -1); _rig[_F.ravel()] = _q['ri'].ravel(); MN = gridparts.GR * gridparts.GC; MF = {}
for s_ in 'LR':
    o_ = _q['ri'] - gridparts.S['Mantle.' + s_]; k_ = _q['part'] == gridparts.PN.index('Mantle.' + s_); MF[s_] = (k_ & (o_ < MN).all(1), k_ & (o_ >= MN).all(1), k_ & ~(o_ < MN).all(1) & ~(o_ >= MN).all(1))
not_outer = np.r_[MF['L'][1] | MF['L'][2] | MF['R'][1] | MF['R'][2], np.zeros(len(lab) - nB, bool)]
def twin(T):
    out = [T]
    for s_, (fo, fi, fr) in MF.items():
        b = gridparts.S['Mantle.' + s_]; at = [{}, {}]; [at[j].setdefault(int(_rig[v]), []).append(int(v)) for j, m in enumerate((fi, fr)) for v in np.unique(_F[m])]; cen_ = _X[_F].mean(1)
        def tri(rigs, j, src):
            x = [_X[(at[j].get(r) or at[0].get(r) or at[1][r])[0]] for r in rigs]; n = np.cross(x[1] - x[0], x[2] - x[0]); vs = [(lambda c: c[int(np.argmax(_N[c] @ n))])(at[j].get(r) or at[0].get(r) or at[1][r]) for r in rigs]; i = np.flatnonzero(src); return [0, *vs, i[np.argmin(((cen_[i] - np.mean(x, 0)) ** 2).sum(1))]]
        O = T[(T[:, 0] == 0) & fo[np.minimum(T[:, 4], nB - 1)]]; R = b + (_rig[O[:, 1:4]] - b) % MN; E = {(int(t[i]), int(t[(i + 1) % 3])) for t in R for i in range(3)}; new = [tri((t[0] + MN, t[2] + MN, t[1] + MN), 0, fi) for t in R.tolist()]
        for p_, r_ in sorted(E):
            if (r_, p_) in E or (p_ - b < gridparts.GC and r_ - b < gridparts.GC): continue      # the neck edge is closed by the band under the collar
            new += [tri((r_, p_, p_ + MN), 1, fr), tri((r_, p_ + MN, r_ + MN), 1, fr)]
        out.append(np.array(new))
    return np.vstack(out)
redo = [k for k in LV if k in sys.argv[1:] or not (W / f'{k}.npz').exists()]; job = {}
for k in redo:
    n, far, gone = LV[k]; n -= (len(kept(k)) if k in KEEP else 0) + len(GP.get(k, ())); dr = (np.isin(fam_, KEEP.get(k, []))) | (hidden if far else np.zeros(len(lab), bool)) | (is_(*gone) if gone else False) | (not_outer if k in TWIN else False); np.savez(W / f'{k}_w.npz', w=gain(k) * weights(far, LIT.get(k, ())) * np.where(hand & far & k.startswith('LOD'), 4, 1), lock=is_('Front') & (z > TOP) & far, drop=dr, free=np.zeros(len(lab), bool)); job[k] = subprocess.Popen([sys.executable, '-W', 'ignore', '-B', str(P / 'scripts/qem.py'), str(SRC), NODE, str(W / f'{k}.npz'), ','.join(str(int(n * q)) for q in np.arange(.50 if k in TWIN else .80, 1.001, .005)) if k in LINED else str(n), '--weights', str(W / f'{k}_w.npz'), *FL.get(k, [])], env={**os.environ, 'OPENBLAS_NUM_THREADS': '1'})
assert not any(j.wait() for j in job.values())
def lined(k, T):
    """T and the turned copy of the dress below LINED[k]; the copy names the nearest lining triangle of LOD0 as its origin (colour, normal map)"""
    from scipy.spatial import cKDTree
    nb = np.load(P / 'work/frozen/geo_Body.npz')['f'].shape[0]; m = (T[:, 0] == 0) & is_('Skirt')[T[:, 4]] & ~is_('SkirtIn')[T[:, 4]] & (z[T[:, 4]] < LINED[k]); c = T[m][:, [0, 1, 3, 2, 4]].copy(); i = np.flatnonzero(is_('SkirtIn')[:nb]); c[:, 4] = i[cKDTree(cen[i]).query(cen[c[:, 4]])[1]]; return np.vstack([T, c])
for k in LINED:
    if k in redo:
        e = LV[k][0] - (len(kept(k)) if k in KEEP else 0); q = np.load(W / f'{k}.npz'); best = max(((twin if k in TWIN else np.asarray)(lined(k, q[x])) for x in q.files if x.startswith('tris_')), key=lambda t: len(t) if len(t) <= e else -len(t)); np.savez_compressed(W / f'{k}.npz', **{f'tris_{e}': best}); print(k, 'lined, triangles', len(best), 'of them turned copies', int(is_('SkirtIn')[best[:, 4]][best[:, 0] == 0].sum()))
for k in GP:
    if k in redo: e = len(kept(k)) if k in KEEP else 0; t = np.load(W / f'{k}.npz')[f'tris_{LV[k][0] - len(GP[k]) - e}']; np.savez_compressed(W / f'{k}.npz', **{f'tris_{LV[k][0] - e}': np.vstack([t, GP[k]])}); print(k, 'collapsed', len(t), 'from grids', len(GP[k]))
for k in KEEP:
    if k in redo: t = np.load(W / f'{k}.npz')[f'tris_{LV[k][0] - len(kept(k))}']; np.savez_compressed(W / f'{k}.npz', **{f'tris_{LV[k][0]}': np.vstack([t, kept(k)])}); print(k, 'kept', len(kept(k)), 'collapsed', len(t))
def tips(T):
    """LOD_TIPS=LOD2,LOD3,S0...: the collapse cuts the points of the rays off (up to 11 cm); the corner nearest to each point goes back onto LOD0's own tip vertex, no triangle more"""
    T = T.copy(); g_ = np.load(P / 'work/frozen/rig.npz'); n_ = [str(x) for x in g_['parts']]
    for b, geo in ((0, 'Body'), (1, 'Head')):
        pr = _a.d['meshes'][0]['primitives'][b]; F = np.asarray(_a.acc(pr['indices'])).reshape(-1, 3).astype(int); X, N = (np.asarray(_a.acc(pr['attributes'][s]), float) for s in ('POSITION', 'NORMAL')); part = np.load(P / f'work/frozen/geo_{geo}.npz')['part']
        for n in (x for x in n_ if x.startswith('Ray')):
            m = part == n_.index(n); t = np.flatnonzero((T[:, 0] == b) & m[np.where(T[:, 0] == b, T[:, 4], 0)])
            if not m.any() or not len(t): continue
            v = np.unique(F[m]); top = X[v[np.argmax(np.linalg.norm(X[v] - [0, 1.62, X[v, 2].mean()], axis=1))]]; at = v[np.linalg.norm(X[v] - top, axis=1) < 1e-5]; w = np.unique(T[t, 1:4]); near = X[w[np.argmin(np.linalg.norm(X[w] - top, axis=1))]]
            for i in t:
                c = np.flatnonzero(np.linalg.norm(X[T[i, 1:4]] - near, axis=1) < 1e-5)
                if len(c) == 1: x = X[T[i, 1:4]].copy(); x[c[0]] = top; T[i, 1 + c[0]] = at[np.argmax(N[at] @ np.cross(x[1] - x[0], x[2] - x[0]))]
    return T
for k in filter(None, os.environ.get('LOD_TIPS', '').split(',')):
    if k in redo: z_ = np.load(W / f'{k}.npz'); x_ = z_.files[-1]; np.savez_compressed(W / f'{k}.npz', **{x_: tips(z_[x_])}); print(k, 'tips of the rays put back')
for r_ in filter(None, os.environ.get('LOD_LIKE', '').split(';')):      # LOD_LIKE=LOD3:LOD2:Ray0: these parts take the triangles of another level (a thin ray that the lighter level no longer draws)
    k, k2, n_ = r_.split(':')
    if k in redo: A_, B_ = (dict(np.load(W / f'{x}.npz')) for x in (k, k2)); x_ = list(A_)[-1]; Ta, Tb = A_[x_], list(B_.values())[-1]; on_ = lambda T: np.isin(fam_[T[:, 4] + nB * (T[:, 0] == 1)], n_.split(',')); T = np.vstack([Ta[~on_(Ta)], Tb[on_(Tb)]]); np.savez_compressed(W / f'{k}.npz', **{x_: T}); print(k, n_, 'as on', k2, int(on_(Ta).sum()), '->', int(on_(Tb).sum()), 'all', len(T))
a = Glb(SRC); M = a.d['meshes']; base = next(m for m in M if m['name'] == NODE); made = {}
def upright(p, F, lim=.35):
    """corner normals of a far level: a collapse can leave an outer triangle on a vertex of the lining (same place, normal inwards), which lights it from behind. Such a corner takes the best normal of the same place, else the mean of the triangles round it."""
    V, N = a.acc(p['attributes']['POSITION']), a.acc(p['attributes']['NORMAL']); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); A = np.linalg.norm(fn, axis=1, keepdims=True); fu = fn / np.maximum(A, 1e-12); C = N[F].astype(float); bad = (C * fu[:, None]).sum(2) < lim
    _, w = np.unique(V.round(5), axis=0, return_inverse=True); w = w.ravel(); same = {}; [same.setdefault(x, []).append(i) for i, x in enumerate(w)]; ring = {}
    for t, f in enumerate(F): [ring.setdefault(w[i], []).append(t) for i in f]
    for t, c in np.argwhere(bad):
        i = w[F[t, c]]; m = N[same[i]] @ fu[t]; j = int(np.argmax(m))
        if m[j] > lim: C[t, c] = N[same[i][j]]; continue
        r = [x for x in ring[i] if fu[x] @ fu[t] > .3]; s = (fn[r]).sum(0); C[t, c] = s / max(np.linalg.norm(s), 1e-12)
    return C, int(bad.sum())
for k in LV:
    T = np.load(W / f'{k}.npz')[f'tris_{LV[k][0]}']; pr = []
    for i, p in enumerate(base['primitives']):
        F = T[T[:, 0] == i][:, 1:4]
        if not len(F): continue
        cn, nb_ = upright(p, F, .1 if k == 'LOD1' else .35); key, ix = np.unique(np.c_[F.ravel(), cn.reshape(-1, 3).round(4)], axis=0, return_inverse=True); ix = ix.ravel(); u = key[:, 0].astype(int); un = key[:, 1:] / np.maximum(np.linalg.norm(key[:, 1:], axis=1, keepdims=True), 1e-9); print(k, 'primitive', i, 'normals turned', nb_); q = {**copy.deepcopy({s: v for s, v in p.items() if s not in ('attributes', 'indices')}), 'attributes': {s: a.add(un.astype('f4') if s == 'NORMAL' else a.acc(j)[u], a.d['accessors'][j]['type'], a.d['accessors'][j]['componentType'], s == 'POSITION') for s, j in p['attributes'].items()}}; q['indices'] = a.add(ix.reshape(-1, 1), 'SCALAR', 5123); pr.append(q)
    made[k] = dict(name=f'{NODE}_{k}', primitives=pr); f = np.concatenate([lab[T[:, 4] + 0 * T[:, 0]][T[:, 0] == i] if i == 0 else lab[(np.load(P / 'work/frozen/geo_Body.npz')['f'].shape[0]) + T[T[:, 0] == i][:, 4]] for i in range(2)]); fam = np.array([str(n).split('.')[0].split('_')[0] for n in f]); print(k, len(T), dict(zip(*[v.tolist() for v in np.unique(fam, return_counts=True)])))
lods = []
for k in ('LOD1', 'LOD2', 'LOD3'): lods.append(len(M)); M.append(made[k])
sh = []; B = bytearray(a.B)
for k, name in (('S0', NODE), ('S1', NODE + '_LOD1'), ('S2', NODE + '_LOD2'), ('S3', NODE + '_LOD3')):
    m = merge_shadow(a.d, B, dict(made[k], name=name)); sh.append(len(M)); M.append(m)
fam2 = np.unique(np.array([f'{str(n).split(".")[0]}|{int(i)}' for n, i in zip(lab, inner)]), return_inverse=True)[1].ravel(); cut = [slice(0, nB), slice(nB, None)]; LB = {f'l0_{i}': fam2[cut[i]] for i in (0, 1)}; LB |= {f'lit_{i}': lit[cut[i]] for i in (0, 1)}      # part and side of every triangle, for transfer_own.py
for n_, k in ((1, 'LOD1'), (2, 'LOD2'), (3, 'LOD3')): T = np.load(W / f'{k}.npz')[f'tris_{LV[k][0]}']; LB |= {f'l{n_}_{i}': fam2[cut[i]][T[T[:, 0] == i][:, 4]] for i in (0, 1)}
ri_ = np.load(P / 'work/frozen/geo_Body.npz')['ri']; F0_ = np.asarray(a.acc(base['primitives'][0]['indices'])).reshape(-1, 3).astype(int); rv = np.full(F0_.max() + 1, -1); rv[F0_.ravel()] = ri_.ravel(); LB['g0'], LB['rc0'] = gridparts.corners(ri_)
for n_, k in ((2, 'LOD2'), (3, 'LOD3')): T = np.load(W / f'{k}.npz')[f'tris_{LV[k][0]}']; LB[f'g{n_}'], LB[f'rc{n_}'] = gridparts.corners(rv[T[T[:, 0] == 0][:, 1:4]])
np.savez(W / 'labels.npz', **LB)
base.setdefault('extras', {}).update(openyamm_lods=lods, openyamm_shadow_lods=sh); B = compact(a.d, B); built = W / 'built.glb'; write_glb(built, a.d, bytes(B)); F = P.parent / 'lod_repair_claude'; py = F / 'venv/bin/python'; bake = W / 'bake'; tmp = W / 'baked.glb'
for c in () if BK == '1' else (['unwrap_lods.py', built, NODE, bake, ','.join(f'{x}:{dict(zip("23", (1024, 512)))[x]}' for x in BK)], ['transfer_textures.py', built, NODE, bake, ','.join(BK)], ['apply_bake.py', built, NODE, bake, tmp, ','.join(BK)]): subprocess.run([py, P / 'scripts/transfer_own.py' if c[0].startswith('transfer') else F / 'scripts' / c[0], *c[1:]], check=True, env={**os.environ, 'LOD_PARAM_TOLERANCE': '0', 'OPENBLAS_NUM_THREADS': '1'})
tmp = tmp if BK != '1' else built
subprocess.run([sys.executable, '-W', 'ignore', '-B', str(P.parent / 'opus_wave/merge_shadow_doubles.py'), str(tmp), str(OUT)], check=True); print('WROTE', OUT)
