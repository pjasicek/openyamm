"""lods.py [level ...]: work/lod0.glb -> export/mm7_m410.glb with LOD1 to LOD3 and four shadow meshes. Every level is a collapse of LOD0 by qem.py (cost over poses of all clips, UV and normal drift): each corner stays a vertex of
LOD0 with its own normal and weights. LOD1 keeps LOD0's UVs and textures; the frozen seams leave LOD2 and LOD3 no room, so these collapse without regard to UVs and get a small atlas of their own, filled from LOD0 (lod_repair_claude: unwrap_lods.py, transfer_textures.py, apply_bake.py). Settings: LV. Given level names are collapsed again (else those whose triangle lists are missing), the file is always written."""
import copy, os, subprocess, sys; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(R / 'tools')]
from glblib import Glb; from splice_lods import compact; from build_actor_lods import write_glb, merge_shadow; from PIL import Image; import sets
FIRST = P / 'scripts/reduce/first'      # LOD1 to LOD3 of 24 December (triangle lists): the parts named in LOD_KEEP are taken from them
LIGHT = dict(LOD_SET='LOD1=3815,LOD2=1384,LOD3=736,S0=1200,S1=1000,S2=600,S3=350', LOD_FIT='LOD1:.008,LOD2:.02,LOD3:.03',      # the lighter levels of 25 December (README.md); the environment overrides each
             LOD_KEEP='LOD1:Skin,Eye,Mask,Knot,Boot,Cap,Bangle,Pouch;LOD2:Skin,Eye,Mask,Knot,Hat,Collar,Cap_pipe,Boot_pipe,Boot_lid@LOD1;LOD3:Skin,Eye,Mask,Knot,Hat', LOD_W='LOD1:Collar=3,Arm=1.5,Hat=2.5;LOD2:Tab=2.5,Trousers=1.5;LOD3:Pouch=4')
opt = lambda k: os.environ.get(k, LIGHT[k])
NODE = 'M410'; W = Path(os.environ.get('LOD_DIR', P / 'work/lod')); OUT = Path(os.environ.get('LOD_OUT', P / 'export/mm7_m410.glb')); SRC = P / 'work/lod0.glb'
g = np.load(P / 'work/frozen/rig.npz'); PN = np.array([str(x) for x in g['parts']]); lab, cen, lit = [], [], []
for w in ('Body', 'Head'):                                 # the order of LOD0's primitives and their triangles (export.py)
    q = np.load(P / ('work/frozen/geo_Body.npz' if w == 'Body' else 'work/frozen/geo_Head.npz')); ao = np.asarray(Image.open(P / f'work/{w}_ao.png').convert('L'), float) / 255; s = len(ao); uv = q['uv'].reshape(-1, 3, 2) * [1, -1] + [0, 1]; k4 = np.array([[4, 1, 1], [1, 4, 1], [1, 1, 4], [2, 2, 2]])[None, :, :, None] / 6; pt = (uv[:, None] * k4).sum(2)
    lit.append(ao[np.clip((pt[..., 1] * s).astype(int), 0, s - 1), np.clip((pt[..., 0] * s).astype(int), 0, s - 1)].max(1)); lab.append(PN[q['part']]); cen.append(q['v'][q['f']].mean(1))
lab, cen, lit = map(np.concatenate, (lab, cen, lit)); is_ = lambda *n: np.any([np.char.startswith(lab.astype(str), x) for x in n], 0); x, y, z = cen.T
hidden = (lit < .05) & is_('Vest', 'Boot', 'Skin', 'Trousers', 'Arm', 'Hat_lid', 'Cap', 'Collar')      # under collar, caps, mask, hat and boot tops
inner = np.concatenate([np.load(P / f'work/frozen/geo_{w}.npz')['inner'] for w in ('Body', 'Head')]).astype(bool)
fam_ = np.array([str(n).split('.')[0].split('_')[0].rstrip('0123456789') for n in lab]); hand = np.concatenate([np.char.startswith(sets.labels(dict(v=q['v'], f=q['f'], part=q['part'])).astype(str), 'Hand') for q in (np.load(P / 'work/frozen/geo_Body.npz'), np.load(P / 'work/frozen/geo_Head.npz'))])
sub_ = np.array([str(n).split('.')[0] + '_' + str(n).split('_', 1)[1] if '.' in str(n) and '_' in str(n) else str(n) for n in lab])      # Boot.L_cuff -> Boot_cuff
sub_ = np.where(np.isin(sub_, ('Boot', 'Boot.L', 'Boot.R')) & (z > .33), 'Boot_top', sub_)      # the rim of the shaft under the cuff: where it goes coarse, a slit opens
def pick(names): return np.isin(fam_, list(names)) | np.isin(sub_, [n for n in names if '_' in n])      # parts by family (Boot) or by one piece of it (Boot_cuff)
pipe = np.char.find(lab.astype(str), 'pipe') >= 0; button = np.char.find(lab.astype(str), 'button') >= 0
def weights(far):
    w = np.ones(len(lab)); w[hand] = 4; w[is_('Skin')] = 3; w[is_('Skin') & (y < -.05) & (z > 1.62)] = 10; w[is_('Eye')] = 30; w[is_('Mask', 'Knot')] = 3; w[is_('Hat')] = 3; w[is_('Collar', 'Cuff', 'Cap', 'Tab')] = 2; w[is_('Stud', 'Belt', 'Frontpipe')] = .6; w[pipe] = 1.2; w[is_('Sheath', 'Pouch', 'Sack')] = 2; w[is_('Boot')] = 1.2
    if far: w[is_('Skin')] *= 2; w[is_('Eye')] = 60; w[hand] = 7; w[is_('Hat')] = 6; w[is_('Mask')] = 8; w[is_('Knot')] = 4; w[is_('Sheath')] = 6; w[is_('Pouch', 'Sack')] = 3; w[is_('Tab')] = 10; w[is_('Belt')] = 1.; w[pipe] = 2; w[is_('Bangle')] = 3
    w[lit < .10] *= .15; w[inner] *= .3
    for n_, k_ in WX.items(): w[pick([n_])] *= k_
    return w
WX = {}
SMALL = ('Stud', 'Ring', 'Frontpipe', 'Cuff_edge', 'Sack_cord', 'Sack_loop', 'Sheath_loop'); SH = (*SMALL, 'Belt', 'Eye', 'Knot', 'Bangle')
LV = {'LOD1': (4850, False, ('Stud',)), 'LOD2': (1990, True, SMALL), 'LOD3': (1110, True, (*SMALL, 'Bangle')), 'S0': (1600, True, SH), 'S1': (1250, True, SH), 'S2': (850, True, SH), 'S3': (500, True, (*SH, 'Tab'))}
FL = {'LOD2': ['--nouv', '--flip', '.2', '--wuv', '0', '--wn', '.01'], 'LOD3': ['--nouv', '--flip', '.1', '--wuv', '0', '--wn', '.004'], **{k: ['--nouv', '--flip', '-.2', '--wuv', '0', '--wn', '0'] for k in ('S0', 'S1', 'S2', 'S3')}}
BASE = {k: v[0] for k, v in LV.items()}; FROM = {q.split(':')[0]: [x.split('@') for x in q.split(':')[1].split(',')] for q in filter(None, opt('LOD_KEEP').split(';'))}; KEEP = {k: [x[0] for x in v] for k, v in FROM.items()}      # LOD_KEEP=LOD2:Hand,Horn;LOD3:Hand: these parts (families, exact) take the triangles of scripts/reduce/first, only the rest is collapsed; parts share no corners, so no border opens. Bangle@LOD2 in LOD1: the triangles of that level (each then has one single colour on LOD1, whose seams they cross)
nB = np.load(P / 'work/frozen/geo_Body.npz')['f'].shape[0]
def kept(k):
    out = []
    for n, *s in FROM[k]: s = s[0] if s else k; T = np.load(FIRST / f'{s}.npz')[f'tris_{BASE[s]}']; m = pick([n]) & (~pick([x[0] for x in FROM[k] if len(x) > 1]) if s == k else True); out.append(T[m[T[:, 4] + nB * (T[:, 0] == 1)]])
    return np.unique(np.vstack(out), axis=0)
for q in filter(None, opt('LOD_SET').split(',')): k, n = q.split('='); LV[k] = (int(n), *LV[k][1:])      # LOD_SET=LOD3=1000,S3=400: other budgets, for the reduction
redo = [k for k in LV if k in sys.argv[1:] or not (W / f'{k}.npz').exists()]; job = {}; W.mkdir(parents=True, exist_ok=True)
LW = {q.split(':')[0]: {x.split('=')[0]: float(x.split('=')[1]) for x in q.split(':')[1].split(',')} for q in filter(None, opt('LOD_W').split(';'))}      # LOD_W=LOD3:Hand=.5,Cap=2;LOD2:...: weights of parts (families, exact) times this
for k in redo:
    WX = LW.get(k, {}); n, far, gone = LV[k]; n -= len(kept(k)) if k in KEEP else 0; dr = pick(KEEP.get(k, [])) | ((hidden | button) if far else np.zeros(len(lab), bool)) | ((k in ('LOD2', 'LOD3')) & inner & is_('Cap', 'Boot')) | ((k in ('LOD3', 'S2', 'S3')) & pipe) | (is_(*gone) if gone else False); np.savez(W / f'{k}_w.npz', w=weights(far) * np.where((k == 'LOD3') & hand, 2, 1), lock=np.zeros(len(lab), bool), drop=dr, free=np.zeros(len(lab), bool)); job[k] = subprocess.Popen([sys.executable, '-W', 'ignore', '-B', str(P / 'scripts/qem.py'), str(SRC), NODE, str(W / f'{k}.npz'), str(n), '--weights', str(W / f'{k}_w.npz'), *FL.get(k, [])], env={**os.environ, 'OPENBLAS_NUM_THREADS': '1'})
assert not any(j.wait() for j in job.values())
for k in KEEP:
    if k in redo: t = np.load(W / f'{k}.npz')[f'tris_{LV[k][0] - len(kept(k))}']; np.savez_compressed(W / f'{k}.npz', **{f'tris_{LV[k][0]}': np.vstack([t, kept(k)])}); print(k, 'kept', len(kept(k)), 'collapsed', len(t))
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
FIT = {q.split(':')[0]: float(q.split(':')[1]) for q in filter(None, opt('LOD_FIT').split(','))}; STAY = ('Hat', 'Eye', 'Skin', 'Mask', 'Knot', 'Bangle', 'Ring', 'Stud', 'Belt', 'Tab', 'Cuff_edge', 'Sack_cord', 'Sack_loop', 'Sheath_loop', 'Frontpipe', 'Collar', 'Pouch_flap')      # LOD_FIT=LOD3:.02: a collapse keeps LOD0's vertices, which cuts every round form smaller; these levels move their vertices onto LOD0's surface again (reduce/fit.py), at most that many metres; not the face, trims and open rims
X0 = [a.acc(p['attributes']['POSITION']).astype(float) for p in base['primitives']]; F0 = [a.acc(p['indices']).reshape(-1, 3).astype(int) for p in base['primitives']]
def fitted(k, T):
    """the vertices of level k moved onto LOD0, part by part; a place keeps one place"""
    X = [x.copy() for x in X0]; at = T[:, 4] + nB * (T[:, 0] == 1); T0 = np.concatenate([x[f] for x, f in zip(X0, F0)]); say = []
    if k not in FIT: return X
    sys.path.insert(0, str(P / 'scripts/reduce')); import fit
    for n in np.unique(lab[at]):
        if n.startswith(STAY) or pick(KEEP.get(k, ()))[lab == n].any(): continue
        m = (lab[at] == n) & ~inner[at]; o = (lab == n) & ~inner & ~hidden
        if m.sum() < 6 or o.sum() < 6: continue
        i = int(T[m][0, 0]); u, y_, e0, e1 = fit.fit(X0[i], T[m][:, 1:4], T0[o], cap=FIT[k], stiff=.1); all_ = T[lab[at] == n][:, 1:4]; c = np.unique(all_); key = {tuple(q): z_ for q, z_ in zip(u.round(6), y_ - u)}; w = np.unique(X0[i].round(6), axis=0, return_inverse=True)[1].ravel(); e = np.sort(w[all_][:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), 1); e, k_ = np.unique(e, axis=0, return_counts=True); rim = np.isin(w[c], e[k_ == 1]); mv = np.array([key.get(tuple(q), (0, 0, 0)) for q in X0[i][c].round(6)]); mv[rim] = 0; X[i][c] += mv; say.append('%s %.1f>%.1f' % (n, 1000 * e0, 1000 * e1))
    s = np.unique(T[lab[at] == 'Trousers'][:, 1:4]) if k != 'LOD1' else np.zeros(0, int); q = X0[0][s]; h = np.clip((q[:, 1:2] - 1.05) / .02, 0, 1); e = q * [1, 0, 1] - [0, 0, X0[0][s[q[:, 1] > 1.05], 2].mean() if len(s) else 0]; X[0][s] += h * ([0, .01, 0] - e / np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-6) * .01);  c = np.c_[np.sign(q[:, 0]) * .194, q[:, 1], np.full(len(q), -.028)]; d = c - q; r = np.linalg.norm(d, axis=1, keepdims=True); X[0][s] += (k == 'LOD3') * d / np.maximum(r, 1e-6) * .008 * np.clip((.42 - q[:, 1:2]) / .02, 0, 1)      # the trouser ends sit 6 mm inside the boot tops: a lighter boot cuts its round shorter than that, so they go 8 mm further in (LOD3 only: the lid between trousers and cuff of LOD1 and LOD2 would no longer close); their waist goes 10 mm up and 10 mm in, under belt and vest
    f = np.unique(T[lab[at] == 'Frontpipe'][:, 1:4]); X[0][f, 2] += .003 if len(f) else 0      # the piping of the vest front: 3 mm forward, or the coarser vest covers it
    print(k, 'fit, mean distance mm:', '; '.join(say)); return X
MY, MX = [], []
for k in LV:
    T = np.load(W / f'{k}.npz')[f'tris_{LV[k][0]}']; pr = []; XF = fitted(k, T)
    if k in ('LOD2', 'LOD3'): MY += [q.astype('f4') for q in XF]; MX += X0
    for i, p in enumerate(base['primitives']):
        F = T[T[:, 0] == i][:, 1:4]
        if not len(F): continue
        cn, nb_ = upright(p, F, .1 if k == 'LOD1' else .35); uv = a.acc(p['attributes']['TEXCOORD_0']); uc = uv[F].copy(); one = pick([x[0] for x in FROM.get(k, []) if len(x) > 1])[T[T[:, 0] == i][:, 4] + nB * (i == 1)] if k == 'LOD1' else np.zeros(len(F), bool); uc[one] = uv[F0[i][T[T[:, 0] == i][one, 4]]].mean(1, keepdims=True)
        key, ix = np.unique(np.c_[F.ravel(), cn.reshape(-1, 3).round(4), uc.reshape(-1, 2)], axis=0, return_inverse=True); ix = ix.ravel(); u = key[:, 0].astype(int); un = key[:, 1:4] / np.maximum(np.linalg.norm(key[:, 1:4], axis=1, keepdims=True), 1e-9); print(k, 'primitive', i, 'normals turned', nb_); q = {**copy.deepcopy({s: v for s, v in p.items() if s not in ('attributes', 'indices')}), 'attributes': {s: a.add(un.astype('f4') if s == 'NORMAL' else XF[i][u] if s == 'POSITION' else key[:, 4:].astype(a.acc(j).dtype) if s == 'TEXCOORD_0' else a.acc(j)[u], a.d['accessors'][j]['type'], a.d['accessors'][j]['componentType'], s == 'POSITION') for s, j in p['attributes'].items()}}; q['indices'] = a.add(ix.reshape(-1, 1), 'SCALAR', 5123); pr.append(q)
    made[k] = dict(name=f'{NODE}_{k}', primitives=pr); f = np.concatenate([lab[T[:, 4] + 0 * T[:, 0]][T[:, 0] == i] if i == 0 else lab[(np.load(P / 'work/frozen/geo_Body.npz')['f'].shape[0]) + T[T[:, 0] == i][:, 4]] for i in range(2)]); fam = np.array([str(n).split('.')[0].split('_')[0] for n in f]); print(k, len(T), dict(zip(*[v.tolist() for v in np.unique(fam, return_counts=True)])))
lods = []
for k in ('LOD1', 'LOD2', 'LOD3'): lods.append(len(M)); M.append(made[k])
sh = []; B = bytearray(a.B)
for k, name in (('S0', NODE), ('S1', NODE + '_LOD1'), ('S2', NODE + '_LOD2'), ('S3', NODE + '_LOD3')):
    m = merge_shadow(a.d, B, dict(made[k], name=name)); sh.append(len(M)); M.append(m)
base.setdefault('extras', {}).update(openyamm_lods=lods, openyamm_shadow_lods=sh); B = compact(a.d, B); built = W / 'built.glb'; write_glb(built, a.d, bytes(B))
if os.environ.get('LOD_GEO'): print('shape only', built); sys.exit()
F = P.parent / 'lod_repair_claude'; py = F / 'venv/bin/python'; np.savez(W / 'moved.npz', Y=np.concatenate(MY), X=np.concatenate(MX)); bake = W / 'bake'; tmp = W / 'baked.glb'
far = Glb(built); mt = next(m for m in far.d['materials'] if m['name'] == 'M410_A'); bl = {i: bytes(far.B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]) for i, v in enumerate(far.d['bufferViews'])}
for t, name in ((mt['pbrMetallicRoughness']['baseColorTexture'], 'basecolor'), (mt['extras']['openyamm_region_mask'], 'region_mask')): bl[far.d['images'][far.d['textures'][t['index']]['source']]['bufferView']] = (P / f'work/maps/m410_far_{name}.png').read_bytes()
nb = bytearray()
for i, v in enumerate(far.d['bufferViews']): nb += b'\0' * (-len(nb) % 4); v['byteOffset'], v['byteLength'] = len(nb), len(bl[i]); nb += bl[i]
far.d['buffers'][0]['byteLength'] = len(nb); src = W / 'built_far.glb'; write_glb(src, far.d, bytes(nb))
for c in (['unwrap_lods.py', built, NODE, bake, '2:512,3:512'], ['transfer_textures.py', src, NODE, bake] if not FIT else [P / 'scripts/reduce/transfer_fitted.py', W / 'moved.npz', src, NODE, bake], ['apply_bake.py', built, NODE, bake, tmp, '2,3']): subprocess.run([py, F / 'scripts' / c[0], *c[1:]], check=True, env={**os.environ, 'LOD_PARAM_TOLERANCE': '0', 'OPENBLAS_NUM_THREADS': '4'})
subprocess.run([sys.executable, '-W', 'ignore', '-B', str(P.parent / 'opus_wave/merge_shadow_doubles.py'), str(tmp), str(OUT)], check=True); print('WROTE', OUT)
