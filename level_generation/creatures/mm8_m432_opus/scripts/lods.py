"""lods.py [level ...]: work/lod0.glb -> export/mm8_m432.glb with LOD1 to LOD3 and four shadow meshes. Every level is a collapse of LOD0 by qem.py (cost over poses of all clips, UV and normal drift): each corner stays a vertex of
LOD0 with its own normal and weights. LOD1 keeps LOD0's UVs and textures; the frozen seams leave LOD2 and LOD3 no room, so these collapse without regard to UVs and get a small atlas of their own, filled from LOD0 (lod_repair_claude: unwrap_lods.py, transfer_textures.py, apply_bake.py). Settings: LV. Given level names are collapsed again (else those whose triangle lists are missing), the file is always written."""
import copy, os, subprocess, sys; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(R / 'tools')]
from glblib import Glb; from splice_lods import compact; from build_actor_lods import write_glb, merge_shadow; from PIL import Image
NODE = 'Warrior'; W = Path(os.environ.get('LOD_DIR', P / 'work/lod')); OUT = Path(os.environ.get('LOD_OUT', P / 'export/mm8_m432.glb')); SRC = Path(os.environ.get('LOD_SRC', P / 'work/lod0.glb'))
g = np.load(P / 'work/frozen/rig.npz'); PN = np.array([str(x) for x in g['parts']]); lab, cen, lit = [], [], []
for w in ('Body', 'Head'):                                 # the order of LOD0's primitives and their triangles (export.py)
    q = np.load(P / ('work/frozen/geo_Body.npz' if w == 'Body' else 'work/frozen/geo_Head.npz')); ao = np.asarray(Image.open(P / f'work/{w}_ao.png').convert('L'), float) / 255; s = len(ao); uv = q['uv'].reshape(-1, 3, 2) * [1, -1] + [0, 1]; k4 = np.array([[4, 1, 1], [1, 4, 1], [1, 1, 4], [2, 2, 2]])[None, :, :, None] / 6; pt = (uv[:, None] * k4).sum(2)
    lit.append(ao[np.clip((pt[..., 1] * s).astype(int), 0, s - 1), np.clip((pt[..., 0] * s).astype(int), 0, s - 1)].max(1)); lab.append(PN[q['part']]); cen.append(q['v'][q['f']].mean(1))
lab, cen, lit = map(np.concatenate, (lab, cen, lit)); lit[np.char.startswith(lab.astype(str), 'Shoulder')] = 1; is_ = lambda *n: np.any([np.char.startswith(lab.astype(str), x) for x in n], 0); x, y, z = cen.T
hidden = (lit < .06) & ((is_('Skin') & (z < 1.40)) | (is_('Legs') & (z > .885)) | (is_('Collar') & (z < 1.36)) | (is_('Arm') & (z > 1.27)) | (is_('Hand') & (z > 1.0)))      # under collar, shoulder plates, girdle, boot tops and gauntlets
inner = np.concatenate([np.load(P / f'work/frozen/geo_{w}.npz')['inner'] for w in ('Body', 'Head')]).astype(bool)
mat = np.concatenate([np.load(P / f'work/frozen/geo_{w}.npz')['mat'].astype(str) for w in ('Body', 'Head')]); lid = is_('Sole') & (mat == 'dark'); backs = is_('Hair') & inner & (np.arange(len(lab)) >= len(lab) - 50)      # stop_b_fixes.py: the lids on the soles stay, the backs of the hair are for LOD0 only
hidden |= is_('Boot') & (z < .03) & (lit < .12)      # inside the sole, under the lid
scalp = is_('Skin') & (z > 1.46) & (lit < .2) & (y > -.06)      # under the hair
hidden |= scalp; caps = is_('Breast') & (mat == 'mail')      # the old dark lids inside the armholes, behind the closed shoulders
BT = z[is_('Boot')].max(); print('boot top', BT.round(3))
def weights(far):
    w = np.ones(len(lab)); w[is_('Hand')] = 4; w[is_('Skin')] = 4; w[is_('Skin') & (y < -.07) & (z > 1.395) & (np.abs(x) < .05)] = 12; w[is_('Eye')] = 30; w[is_('Moustache', 'Brows')] = 8; w[is_('Hair')] = 3; w[is_('Collar')] = 2.5; w[is_('Pauldron', 'Discs')] = 2.5; w[is_('Buckle', 'Couter')] = 2; w[is_('LimbStuds', 'Bosses', 'Sole')] = .5
    if far: w[is_('Skin')] *= 2; w[is_('Skin') & (np.abs(x) > .060) & (z > 1.44)] = 14; w[is_('Moustache')] = 60; w[is_('Brows')] = 40; w[is_('Hair')] = 18; w[is_('Eye')] = 60; w[is_('Hand')] = 6; w[is_('Pauldron')] = 5; w[is_('Strap')] = 2
    w[is_('Shoulder')] = 1.5 if far else .3; w[is_('Discs')] = 14
    if far: w[is_('Breast')] = 1.6; w[is_('Fore')] = 2; w[is_('Girdle')] = 1.7; w[is_('Boot') & (z > BT - .07)] = 4
    else: w[is_('Sole')] = .1; w[is_('Hair')] = 5; w[is_('Strap')] = 9; w[is_('Couter')] = 5; w[is_('Discs')] = 16
    w[lit < .10] *= .15; w[inner] *= .3; w[lid] = 2 if far else .4
    if not far: w[scalp] = 1.2      # stays, coarse: without it the sky shows between the strands
    if not far: w[is_('Legs') & (z < BT + .06)] = 3      # inside the boot tops: a bent knee opened a hole between boot and leg
    if not far: w[is_('Arm') & (z > 1.12) & (z < 1.30) & ~inner] = 2.5      # the armpit: thinner arms let the sky through beside the breastplate
    return w
ST = ('LimbStuds', 'Bosses', 'Rings', 'Buckle'); SH = (*ST, 'Eye', 'Moustache', 'Brows', 'Discs', 'Strap')
LV = {'LOD1': (3265, False, ()), 'LOD2': (1239, True, ST), 'LOD3': (668, True, ST), 'S0': (1200, True, SH), 'S1': (1000, True, SH), 'S2': (600, True, SH), 'S3': (350, True, SH)}
FL = {'LOD2': ['--nouv', '--flip', '.2', '--wuv', '0', '--wn', '.01'], 'LOD3': ['--nouv', '--flip', '.1', '--wuv', '0', '--wn', '.004'], **{k: ['--nouv', '--flip', '-.2', '--wuv', '0', '--wn', '0'] for k in ('S0', 'S1', 'S2', 'S3')}}
BASE = {k: v[0] for k, v in LV.items()}; KEEP = {q.split(':')[0]: q.split(':')[1].split(',') for q in filter(None, os.environ.get('LOD_KEEP', '').split(';'))}      # LOD_KEEP=LOD2:Hand,Horn;LOD3:Hand: these parts (families, exact) take the triangles of work/lod, only the rest is collapsed; parts share no corners, so no border opens
fam_ = np.array([str(n).split('.')[0] for n in lab]); nB = np.load(P / 'work/frozen/geo_Body.npz')['f'].shape[0]
def kept(k): T = np.load(W / f'keep_{k}.npz')[f'tris_{BASE[k]}']; return T[np.isin(fam_[T[:, 4] + nB * (T[:, 0] == 1)], KEEP[k])]
for q in filter(None, os.environ.get('LOD_SET', '').split(',')): k, n = q.split('='); LV[k] = (int(n), *LV[k][1:])      # LOD_SET=LOD3=1000,S3=400: other budgets, for the reduction
redo = [k for k in LV if k in sys.argv[1:] or not (W / f'{k}.npz').exists()]; job = {}
for k in redo:
    n, far, gone = LV[k]; n -= len(kept(k)) if k in KEEP else 0; dr = backs | caps | (np.isin(fam_, KEEP.get(k, []))) | (hidden if far else (hidden & (lit < .03) & ~scalp) | is_('Shoulder')) | (k[0] == 'L') & is_('Shoulder') | ((k in ('LOD3', 'S3')) & (lit < .30) & (z > 1.24) & (z < 1.36) & (is_('Collar') | is_('Skin'))) | (is_(*gone) if gone else False); np.savez(W / f'{k}_w.npz', w=weights(far) * np.where((k == 'LOD3') & is_('Hand'), 3, 1), lock=np.zeros(len(lab), bool), drop=dr, free=np.zeros(len(lab), bool)); job[k] = subprocess.Popen([sys.executable, '-W', 'ignore', '-B', str(P / 'scripts/qem.py'), str(SRC), NODE, str(W / f'{k}.npz'), str(n), '--weights', str(W / f'{k}_w.npz'), *FL.get(k, [])], env={**os.environ, 'OPENBLAS_NUM_THREADS': '1'})
assert not any(j.wait() for j in job.values())
for k in KEEP:
    if k in redo: t = np.load(W / f'{k}.npz')[f'tris_{LV[k][0] - len(kept(k))}']; np.savez_compressed(W / f'{k}.npz', **{f'tris_{LV[k][0]}': np.vstack([t, kept(k)])}); print(k, 'kept', len(kept(k)), 'collapsed', len(t))
def domes(k):
    """the closed shoulders of LOD1 to LOD3, laid by hand on corners of LOD0's (shoulder_caps.py: rim, four rings of 14 and the pole): the whole rim, two rings of seven and the pole, 42 triangles each; LOD2 the rim, one ring of seven and the pole, 28; LOD3 seven corners of the rim, 21"""
    q = np.load(P / 'work/frozen/geo_Body.npz'); c = np.load(P / 'work/shoulder/caps.npz'); o = []; F0 = LOD0F[0]
    for s in 'LR':
        t = c[f'LOD0|{s}|t']; f = np.flatnonzero(q['part'] == PN.tolist().index(f'Shoulder.{s}')); m = np.zeros(71, int); m[t.ravel()] = F0[f].ravel(); fwd = (t[0] == [0, 1, 15]).all(); a, b, R = 1, 0, []
        for i in range(0, 14, 2):
            if k != 'LOD1': x, y, w = 3 * 14 + i, 3 * 14 + (i + 2) % 14, (i + 2) % 14; R += ([(i, i + 1, x), (i + 1, w, y), (i + 1, y, x), (x, y, 70)] if k == 'LOD2' else [(i, w, y), (i, y, x), (x, y, 70)]); continue
            x, y, z = 2 * 14 + i, 2 * 14 + (i + 2) % 14, 4 * 14 + i; w = 4 * 14 + (i + 2) % 14; R += [(i, i + 1, x), (i + 1, (i + 2) % 14, y), (i + 1, y, x), (x, y, w), (x, w, z), (z, w, 70)]
        R = np.array(R); R = R if fwd else R[:, ::-1]; o.append(np.c_[np.zeros(len(R), int), m[R], np.full(len(R), f[0])])
    return np.vstack(o)
a = Glb(SRC); LOD0F = [a.acc(p['indices']).reshape(-1, 3).astype(int) for p in next(m for m in a.d['meshes'] if m['name'] == NODE)['primitives']]; M = a.d['meshes']; base = next(m for m in M if m['name'] == NODE); made = {}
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
FIT = {q.split(':')[0]: float(q.split(':')[1]) for q in filter(None, os.environ.get('LOD_FIT', 'LOD1:.006,LOD2:.015,LOD3:.025,S0:.012,S1:.012,S2:.015,S3:.02').split(','))}; FL_ = ('Eye', 'Moustache', 'Brows', 'Skin', 'Discs', 'Strap', 'Shoulder'); OUT_ = ('Fore', 'Girdle', 'Boot')      # the collapse keeps LOD0's vertices, which cuts every round limb thinner; every level moves its vertices onto LOD0's surface again (reduce/fit.py), at most that many metres; not the face
X0 = [a.acc(p['attributes']['POSITION']).astype(float) for p in base['primitives']]; N0 = [a.acc(p['attributes']['NORMAL']).astype(float) for p in base['primitives']]; T0 = np.concatenate([x[f] for x, f in zip(X0, LOD0F)]); fam2 = np.array([str(n).split('.')[0] for n in lab])
def fitted(k, T):
    """the vertices of level k moved onto LOD0, part by part; a place keeps one place, open rims stay (those of parts worn over others may move outwards). Then what lies on something else is lifted clear of it: discs and strap over the breastplate, hair over the scalp"""
    X = [x.copy() for x in X0]; at = T[:, 4] + nB * (T[:, 0] == 1); say = []
    if k not in FIT: return X
    sys.path.insert(0, str(P / 'scripts/reduce')); import fit
    for n in np.unique(lab[at]):
        if n.split('.')[0] in FL_ or (k == 'LOD1' and n.split('.')[0] in ('Hand', 'Breast', 'Couter', 'Collar')) or n in ('Couter.L', 'Couter.R'): continue
        m = (lab[at] == n) & ~inner[at]; o = (lab == n) & ~inner & ~hidden
        if m.sum() < 6 or o.sum() < 6: continue
        i = int(T[m][0, 0]); nv = N0[i]; u, y, e0, e1 = fit.fit(X0[i], T[m][:, 1:4], T0[o], n=3000, cap=FIT[k], stiff=.1); c = np.unique(T[(lab[at] == n)][:, 1:4]); key = {tuple(x): z for x, z in zip(u.round(6), y - u)}; w = np.unique(X0[i].round(6), axis=0, return_inverse=True)[1].ravel(); e = np.sort(w[T[lab[at] == n][:, 1:4]][:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), 1); e, k_ = np.unique(e, axis=0, return_counts=True); rim = np.isin(w[c], e[k_ == 1]); mv = np.array([key.get(tuple(x), (0, 0, 0)) for x in X0[i][c].round(6)]); mv[rim] = fit.un(nv[c[rim]]) * np.maximum((mv[rim] * fit.un(nv[c[rim]])).sum(1), 0)[:, None] if n.split('.')[0] in OUT_ else 0; X[i][c] += mv; say.append('%s %.1f>%.1f' % (n, 1000 * e0, 1000 * e1))
    g_ = {'LOD1': .001, 'LOD2': .002, 'LOD3': .004}.get(k); far = k != 'LOD1'; cap = {'LOD1': .002, 'LOD2': .004, 'LOD3': .007}.get(k, 0)
    for top, low in (('Shoulder', 'Arm'), ('Fore', 'Arm'), ('Fore', 'Hand'), ('Girdle', 'Legs'), ('Boot', 'Legs'), ('Breast', 'Girdle'), ('Discs', 'Breast'), ('Strap', 'Breast')) if cap else ():
        A = T[(fam2[at] == top) & ~inner[at]]; L = T[(fam2[at] == low) & ~inner[at]]
        if not len(A) or not len(L): continue
        i, j = int(A[0, 0]), int(L[0, 0]); BC = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [.5, .5, 0], [0, .5, .5], [.5, 0, .5], [1 / 3] * 3]); w = np.unique(X0[i].round(6), axis=0, return_inverse=True)[1].ravel(); lift = 0; cap_ = cap * dict(Discs=.6, Strap=2 if far else .8, Shoulder=0 if far else 1., Couter=.5).get(top, 1)
        for _ in range(3):
            tl = X[j][L[:, 1:4]]; nl = fit.un(np.cross(tl[:, 1] - tl[:, 0], tl[:, 2] - tl[:, 0])); ta = X[i][A[:, 1:4]]; na = fit.un(np.cross(ta[:, 1] - ta[:, 0], ta[:, 2] - ta[:, 0])); S = np.einsum('bk,fkc->fbc', BC, ta).reshape(-1, 3); ns = np.repeat(na, 7, 0); kk = min(30, len(L)); q = fit.cKDTree(tl.mean(1)).query(S, k=kk)[1].reshape(len(S), kk); B, d = fit.closest(S, tl[q][:, :, 0], tl[q][:, :, 1], tl[q][:, :, 2]); d = d + np.where((nl[q] * ns[:, None]).sum(-1) < .3, 1, 0); b = d.argmin(1); z_ = np.arange(len(S)); pt = (B[z_, b][..., None] * tl[q[z_, b]]).sum(1); sd = ((S - pt) * nl[q[z_, b]]).sum(1); need = np.where(d[z_, b] < 2 * cap, np.clip(g_ - sd, 0, cap_), 0).reshape(-1, 7).max(1); v = np.zeros(w.max() + 1); [np.maximum.at(v, w[A[:, 1 + c]], need) for c in range(3)]; nn = np.zeros((w.max() + 1, 3)); [np.add.at(nn, w[A[:, 1 + c]], na) for c in range(3)]; nn = fit.un(nn); used = np.unique(A[:, 1:4]); X[i][used] += (nn * v[:, None])[w[used]]; lift = max(lift, v.max())
            if v.max() < 2e-4: break
        say.append('%s over %s: lifted %.1f' % (top, low, 1000 * lift))
    print(k, 'fit, mean distance mm:', '; '.join(say)); return X
def faces(k):
    T = np.load(W / f'{k}.npz')[f'tris_{LV[k][0]}']; T = np.vstack([T, domes(k)]) if k[0] == 'L' else T
    return np.vstack([T, np.load(W / f'{k}_backs.npz')['backs']]) if (W / f'{k}_backs.npz').exists() and k not in redo else T      # reversed twins of what is seen from inside (sky.py); a level collapsed again needs new ones
def fit_(k): return fitted(k, faces(k))
from multiprocessing import get_context
with get_context('fork').Pool(4) as pool: XFs = dict(zip(LV, pool.map(fit_, LV, 1)))
MY, MX = [], []
for k in LV:
    T = faces(k); pr = []; XF = XFs[k]
    if k in ('LOD2', 'LOD3'): MY += [x.astype('f4') for x in XF]; MX += X0
    np.save(W / f'{k}_all.npy', np.concatenate([T[T[:, 0] == i] for i in range(2)]))      # the order of the faces in the model
    for i, p in enumerate(base['primitives']):
        F = T[T[:, 0] == i][:, 1:4]
        if not len(F): continue
        cn, nb_ = upright(p, F, .1 if k == 'LOD1' else .35); key, ix = np.unique(np.c_[F.ravel(), cn.reshape(-1, 3).round(4)], axis=0, return_inverse=True); ix = ix.ravel(); u = key[:, 0].astype(int); un = key[:, 1:] / np.maximum(np.linalg.norm(key[:, 1:], axis=1, keepdims=True), 1e-9); print(k, 'primitive', i, 'normals turned', nb_); q = {**copy.deepcopy({s: v for s, v in p.items() if s not in ('attributes', 'indices')}), 'attributes': {s: a.add(un.astype('f4') if s == 'NORMAL' else XF[i][u].astype('f4') if s == 'POSITION' else a.acc(j)[u], a.d['accessors'][j]['type'], a.d['accessors'][j]['componentType'], s == 'POSITION') for s, j in p['attributes'].items()}}; q['indices'] = a.add(ix.reshape(-1, 1), 'SCALAR', 5123); pr.append(q)
    made[k] = dict(name=f'{NODE}_{k}', primitives=pr); f = np.concatenate([lab[T[:, 4] + 0 * T[:, 0]][T[:, 0] == i] if i == 0 else lab[(np.load(P / 'work/frozen/geo_Body.npz')['f'].shape[0]) + T[T[:, 0] == i][:, 4]] for i in range(2)]); fam = np.array([str(n).split('.')[0].split('_')[0] for n in f]); print(k, len(T), dict(zip(*[v.tolist() for v in np.unique(fam, return_counts=True)])))
lods = []
for k in ('LOD1', 'LOD2', 'LOD3'): lods.append(len(M)); M.append(made[k])
sh = []; B = bytearray(a.B)
for k, name in (('S0', NODE), ('S1', NODE + '_LOD1'), ('S2', NODE + '_LOD2'), ('S3', NODE + '_LOD3')):
    m = merge_shadow(a.d, B, dict(made[k], name=name)); sh.append(len(M)); M.append(m)
base.setdefault('extras', {}).update(openyamm_lods=lods, openyamm_shadow_lods=sh); B = compact(a.d, B); built = W / 'built.glb'; write_glb(built, a.d, bytes(B)); F = P.parent / 'lod_repair_claude'; py = F / 'venv/bin/python'; bake = W / 'bake'; tmp = W / 'baked.glb'
if os.environ.get('BUILT_ONLY'): print('built only'); raise SystemExit(0)
far = Glb(built); mt = next(m for m in far.d['materials'] if m['name'] == 'M432_A'); bl = {i: bytes(far.B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]) for i, v in enumerate(far.d['bufferViews'])}
for t, name in ((mt['pbrMetallicRoughness']['baseColorTexture'], 'basecolor'), (mt['extras']['openyamm_region_mask'], 'region_mask')): bl[far.d['images'][far.d['textures'][t['index']]['source']]['bufferView']] = (P / f'work/maps/m432_far_{name}.png').read_bytes()
mh = next(m for m in far.d['materials'] if m['name'].startswith('M432Head')); bl[far.d['images'][far.d['textures'][mh['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]['bufferView']] = (P / 'work/maps/m432_head_far_basecolor.png').read_bytes()
nb = bytearray()
for i, v in enumerate(far.d['bufferViews']): nb += b'\0' * (-len(nb) % 4); v['byteOffset'], v['byteLength'] = len(nb), len(bl[i]); nb += bl[i]
far.d['buffers'][0]['byteLength'] = len(nb); src = W / 'built_far.glb'; write_glb(src, far.d, bytes(nb))
np.savez(W / 'moved.npz', Y=np.concatenate(MY), X=np.concatenate(MX))
for c in (['unwrap_lods.py', built, NODE, bake, '2:512,3:512'], [P / 'scripts/reduce/transfer_fitted.py', W / 'moved.npz', src, NODE, bake], ['apply_bake.py', built, NODE, bake, tmp, '2,3']): subprocess.run([py, F / 'scripts' / c[0], *c[1:]], check=True, env={**os.environ, 'LOD_PARAM_TOLERANCE': '0', 'OPENBLAS_NUM_THREADS': '4'})
subprocess.run([sys.executable, '-W', 'ignore', '-B', str(P.parent / 'opus_wave/merge_shadow_doubles.py'), str(tmp), str(W / 'merged.glb')], check=True)
for i, o, c, n in ((W / 'merged.glb', W / 'named.glb', 'Walking', 'Walk2'), (W / 'named.glb', W / 'named2.glb', 'Running', 'Jog')): subprocess.run([sys.executable, str(P.parent / 'claude_shared/add_clip_alias.py'), str(i), str(o), c, n], check=True)      # the installed model's old clip names: a published mod may bind them
os.replace(W / 'named2.glb', OUT); print('WROTE', OUT)
