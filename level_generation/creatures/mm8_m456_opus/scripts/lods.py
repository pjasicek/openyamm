"""lods.py [level ...]: work/lod0.glb -> export/mm8_m456_opus.glb with LOD1 to LOD3 and four shadow meshes. Every level is a collapse of LOD0 by qem.py (cost over poses of all clips, UV and normal drift): each corner stays a vertex of
LOD0 with its own normal and weights. LOD1 keeps LOD0's UVs and textures; the frozen seams leave LOD2 and LOD3 no room, so these collapse without regard to UVs and get a small atlas of their own, filled from LOD0 (lod_repair_claude: unwrap_lods.py, transfer_textures.py, apply_bake.py). Settings: LV. Given level names are collapsed again (else those whose triangle lists are missing), the file is always written."""
import copy, os, subprocess, sys; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(R / 'tools')]
from glblib import Glb; from splice_lods import compact; from build_actor_lods import write_glb, merge_shadow; from PIL import Image
FIRST = P / 'scripts/reduce/first'; ONE = bool(os.environ.get('LOD_FIRST'))      # two passes: the first, heavier LOD1 to LOD3 (triangle lists only, LOD_FIRST=1, a source file: collapsed on 24 Dec before the reshape, made anew only when missing) give the parts that the light levels keep whole
K_ = 'Prongs,Beard,Moustache,Cheek,Skin,Dome'
LIGHT = dict(LOD_SET='LOD1=3700,LOD2=1380,LOD3=800,S0=1200,S1=1000,S2=600,S3=350',      # the light levels of 2026-12-25; the environment overrides each of the four
             LOD_KEEP=f'LOD1:{K_},Eye,Crest,Guard,Rail,Band;LOD2:{K_},Eye;LOD3:{K_},Crest',
             LOD_W='LOD1:Cuirass=4,Hand=.7,Sole=2;LOD2:Hand=1.6,Boot=1.5,Sole=2;LOD3:Hand=.5,Boot=1.6,Sole=4,Sleeve=1.3,Waist=4,Belly=2,Belt=2',
             LOD_FIT='LOD1:.008,LOD2:.02,LOD3:.03')
opt = lambda k: '' if ONE else os.environ.get(k, LIGHT[k])
NODE = 'DragonHunter'; W = FIRST if ONE else Path(os.environ.get('LOD_DIR', P / 'work/lod')); OUT = Path(os.environ.get('LOD_OUT', P / 'export/mm8_m456_opus.glb')); SRC = P / os.environ.get('LOD0', 'work/lod0.glb'); MAPS = P / os.environ.get('MAPS', 'work/maps')
g = np.load(P / 'work/frozen/rig.npz'); PN = np.array([str(x) for x in g['parts']]); lab, cen, lit = [], [], []
for w in ('Body', 'Head'):                                 # the order of LOD0's primitives and their triangles (export.py)
    q = np.load(P / ('work/frozen/geo_Body.npz' if w == 'Body' else 'work/frozen/geo_Head.npz')); ao = np.asarray(Image.open(P / f'work/{w}_ao.png').convert('L'), float) / 255; s = len(ao); uv = q['uv'].reshape(-1, 3, 2) * [1, -1] + [0, 1]; k4 = np.array([[4, 1, 1], [1, 4, 1], [1, 1, 4], [2, 2, 2]])[None, :, :, None] / 6; pt = (uv[:, None] * k4).sum(2)
    lit.append(ao[np.clip((pt[..., 1] * s).astype(int), 0, s - 1), np.clip((pt[..., 0] * s).astype(int), 0, s - 1)].max(1)); lab.append(PN[q['part']]); cen.append(q['v'][q['f']].mean(1))
lab, cen, lit = map(np.concatenate, (lab, cen, lit)); is_ = lambda *n: np.any([np.char.startswith(lab.astype(str), x) for x in n], 0); x, y, z = cen.T
hidden = (lit < .06) & ((is_('Boot') & (z > .40)) | (is_('Skin') & (z < 1.47)) | (is_('Legs') & (z > .93)) | (is_('Sleeve') & (z > 1.25)) | is_('Collar', 'Waist'))      # under rings, belt, plate and helmet
inner = np.concatenate([np.load(P / f'work/frozen/geo_{w}.npz')['inner'] for w in ('Body', 'Head')]).astype(bool)
web = np.concatenate([np.load(P / f'work/frozen/geo_{w}.npz')['mat'].astype(str) == 'web' for w in ('Body', 'Head')])
fam_ = np.array([str(n).split('.')[0] for n in lab]); WX = {}      # LOD_W=LOD3:Hand=.5,Crest=2;LOD2:...: weights of parts times this, for the reduction
def weights(far):
    w = np.ones(len(lab)); w[is_('Hand')] = 4; w[is_('Skin')] = 4; w[is_('Skin') & (y < -.07) & (z > 1.48) & (np.abs(x) < .05)] = 12; w[is_('Eye')] = 30; w[is_('Moustache')] = 6; w[is_('Beard')] = 4; w[is_('Prongs')] = 6; w[is_('Cheek', 'Guard')] = 3; w[is_('Crest')] = 3; w[is_('Dome', 'Band', 'Cuirass')] = 2.5; w[is_('Belly', 'Belt', 'Knee')] = 2.5; w[is_('Rail', 'Sole')] = .7
    if far: w[is_('Skin')] *= 2; w[is_('Moustache')] = 20; w[is_('Beard')] = 10; w[is_('Eye')] = 300; w[is_('Hand')] = 6; w[is_('Crest')] = 10; w[is_('Prongs')] = 14; w[is_('Cheek', 'Guard')] = 6; w[is_('Belt', 'Ring')] = 3; w[is_('Belly')] = 4; w[is_('Rail')] = 1.5
    w[lit < .10] *= .15; w[inner] *= .3
    if far: w[is_('Moustache')] = 40      # the beard is the face at a distance
    for n_, k_ in WX.items(): w[fam_ == n_] *= k_
    w[web] = 400                          # two triangles close the free fist: without them one looks through it
    return w
SH = ('Rail', 'Eye', 'Moustache', 'Prongs', 'Cheek', 'Collar')
LV = {'LOD1': (5400, False, ()), 'LOD2': (2400, True, ()), 'LOD3': (1300, True, ('Rail',)), 'S0': (1600, True, SH), 'S1': (1600, True, SH), 'S2': (850, True, SH), 'S3': (500, True, SH)}
FL = {'LOD2': ['--nouv', '--flip', '.2', '--wuv', '0', '--wn', '.01'], 'LOD3': ['--nouv', '--flip', '.1', '--wuv', '0', '--wn', '.004'], **{k: ['--nouv', '--flip', '-.2', '--wuv', '0', '--wn', '0'] for k in ('S0', 'S1', 'S2', 'S3')}}
BASE = {k: v[0] for k, v in LV.items()}; KEEP = {q.split(':')[0]: q.split(':')[1].split(',') for q in filter(None, opt('LOD_KEEP').split(';'))}      # LOD_KEEP=LOD2:Hand,Horn;LOD3:Hand: these parts (families, exact) take the triangles of the first pass, only the rest is collapsed; parts share no corners, so no border opens
nB = np.load(P / 'work/frozen/geo_Body.npz')['f'].shape[0]
def kept(k): T = np.load(FIRST / f'{k}.npz')[f'tris_{BASE[k]}']; return T[np.isin(fam_[T[:, 4] + nB * (T[:, 0] == 1)], KEEP[k])]
for q in filter(None, opt('LOD_SET').split(',')): k, n = q.split('='); LV[k] = (int(n), *LV[k][1:])      # LOD_SET=LOD3=1000,S3=400: other budgets, for the reduction
redo = sys.argv[1:] if ONE else [k for k in LV if k in sys.argv[1:] or not (W / f'{k}.npz').exists()]; job = {}; W.mkdir(parents=True, exist_ok=True)
need = [k for k in redo if k in KEEP and not (FIRST / f'{k}.npz').exists()]      # the lists name faces of the frozen LOD0: they stay good until the freeze is done anew, then delete work/lod/*.npz and scripts/reduce/first
if need: subprocess.run([sys.executable, '-W', 'ignore', '-B', __file__, *need], check=True, env={**os.environ, 'LOD_FIRST': '1'})
LW = {q.split(':')[0]: {x.split('=')[0]: float(x.split('=')[1]) for x in q.split(':')[1].split(',')} for q in filter(None, opt('LOD_W').split(';'))}
for k in redo:
    WX = LW.get(k, {}); n, far, gone = LV[k]; n -= len(kept(k)) if k in KEEP else 0; dr = (np.isin(fam_, KEEP.get(k, []))) | (hidden if far else np.zeros(len(lab), bool)) | (is_(*gone) if gone else False); np.savez(W / f'{k}_w.npz', w=weights(far) * np.where((k == 'LOD3') & is_('Hand'), 3, 1), lock=np.zeros(len(lab), bool), drop=dr, free=np.zeros(len(lab), bool)); job[k] = subprocess.Popen([sys.executable, '-W', 'ignore', '-B', str(P / 'scripts/qem.py'), str(SRC), NODE, str(W / f'{k}.npz'), str(n), '--weights', str(W / f'{k}_w.npz'), *FL.get(k, [])], env={**os.environ, 'OPENBLAS_NUM_THREADS': '1'})
assert not any(j.wait() for j in job.values())
if ONE: print('first pass', redo); sys.exit()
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
FIT = {q.split(':')[0]: float(q.split(':')[1]) for q in filter(None, opt('LOD_FIT').split(','))}; FL_ = ('Eye', 'Moustache', 'Beard', 'Skin', 'Prongs', 'Cheek', 'Rail', 'Collar')      # LOD_FIT=LOD3:.02,S3:.02: the collapse keeps LOD0's vertices, which cuts every round limb thinner; these levels move their vertices onto LOD0's surface again (reduce/fit.py), at most that many metres; not the face
X0 = [a.acc(p['attributes']['POSITION']).astype(float) for p in base['primitives']]; F0 = [a.acc(p['indices']).reshape(-1, 3).astype(int) for p in base['primitives']]; T0 = np.concatenate([x[f] for x, f in zip(X0, F0)])
def fitted(k, T):
    """the vertices of level k moved onto LOD0, part by part; a place keeps one place. The open rims of LOD2 and LOD3 stay where they are: moved, they gaped (sole and boot, leg and boot top)"""
    X = [x.copy() for x in X0]; at = T[:, 4] + nB * (T[:, 0] == 1); say = []
    if k not in FIT: return X
    sys.path.insert(0, str(P / 'scripts/reduce')); import fit; dead = hidden | web
    for n in np.unique(lab[at]):
        if n.split('.')[0] in FL_ + tuple(KEEP.get(k, ())) or (k == 'LOD1' and n.split('.')[0] not in ('Legs', 'Boot', 'Sole', 'Sleeve', 'Forearm')): continue      # LOD1: only the round limbs, trims stay on their edges
        m = (lab[at] == n) & ~web[at] & ~inner[at]; o = (lab == n) & ~web & ~inner & ~hidden
        if m.sum() < 6 or o.sum() < 6: continue
        i = int(T[m][0, 0]); u, y, e0, e1 = fit.fit(X0[i], T[m][:, 1:4], T0[o], cap=FIT[k], stiff=.1); c = np.unique(T[(lab[at] == n)][:, 1:4]); key = {tuple(x): z for x, z in zip(u.round(6), y - u)}; w = np.unique(X0[i].round(6), axis=0, return_inverse=True)[1].ravel(); e = np.sort(w[T[lab[at] == n][:, 1:4]][:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), 1); e, k_ = np.unique(e, axis=0, return_counts=True); rim = np.isin(w[c], e[k_ == 1]); mv = np.array([key.get(tuple(x), (0, 0, 0)) for x in X0[i][c].round(6)]); mv[rim] *= k == 'LOD1'; X[i][c] += mv; say.append('%s %.1f>%.1f' % (n, 1000 * e0, 1000 * e1))
    print(k, 'fit, mean distance mm:', '; '.join(say)); return X
MY, MX = [], []
for k in LV:
    T = np.load(W / f'{k}.npz')[f'tris_{LV[k][0]}']; pr = []; XF = fitted(k, T)
    if k in ('LOD2', 'LOD3'): MY += [x.astype('f4') for x in XF]; MX += X0
    for i, p in enumerate(base['primitives']):
        F = T[T[:, 0] == i][:, 1:4]
        if not len(F): continue
        cn, nb_ = upright(p, F, .1 if k == 'LOD1' else .35); key, ix = np.unique(np.c_[F.ravel(), cn.reshape(-1, 3).round(4)], axis=0, return_inverse=True); ix = ix.ravel(); u = key[:, 0].astype(int); un = key[:, 1:] / np.maximum(np.linalg.norm(key[:, 1:], axis=1, keepdims=True), 1e-9); print(k, 'primitive', i, 'normals turned', nb_); q = {**copy.deepcopy({s: v for s, v in p.items() if s not in ('attributes', 'indices')}), 'attributes': {s: a.add(un.astype('f4') if s == 'NORMAL' else XF[i][u] if s == 'POSITION' else a.acc(j)[u], a.d['accessors'][j]['type'], a.d['accessors'][j]['componentType'], s == 'POSITION') for s, j in p['attributes'].items()}}; q['indices'] = a.add(ix.reshape(-1, 1), 'SCALAR', 5123); pr.append(q)
    made[k] = dict(name=f'{NODE}_{k}', primitives=pr); f = np.concatenate([lab[T[:, 4] + 0 * T[:, 0]][T[:, 0] == i] if i == 0 else lab[(np.load(P / 'work/frozen/geo_Body.npz')['f'].shape[0]) + T[T[:, 0] == i][:, 4]] for i in range(2)]); fam = np.array([str(n).split('.')[0].split('_')[0] for n in f]); print(k, len(T), dict(zip(*[v.tolist() for v in np.unique(fam, return_counts=True)])))
lods = []
for k in ('LOD1', 'LOD2', 'LOD3'): lods.append(len(M)); M.append(made[k])
sh = []; B = bytearray(a.B)
for k, name in (('S0', NODE), ('S1', NODE + '_LOD1'), ('S2', NODE + '_LOD2'), ('S3', NODE + '_LOD3')):
    m = merge_shadow(a.d, B, dict(made[k], name=name)); sh.append(len(M)); M.append(m)
base.setdefault('extras', {}).update(openyamm_lods=lods, openyamm_shadow_lods=sh); B = compact(a.d, B); built = W / 'built.glb'; write_glb(built, a.d, bytes(B))
if os.environ.get('LOD_GEO'): print('shape only', built); sys.exit()      # for the look for holes
F = P.parent / 'lod_repair_claude'; py = F / 'venv/bin/python'; bake = W / 'bake'; tmp = W / 'baked.glb'
far = Glb(built); mt = next(m for m in far.d['materials'] if m['name'] == 'M456_A'); bl = {i: bytes(far.B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]) for i, v in enumerate(far.d['bufferViews'])}
for t, name in ((mt['pbrMetallicRoughness']['baseColorTexture'], 'basecolor'), (mt['extras']['openyamm_region_mask'], 'region_mask')): bl[far.d['images'][far.d['textures'][t['index']]['source']]['bufferView']] = (MAPS / f'm456_far_{name}.png').read_bytes()
nb = bytearray()
for i, v in enumerate(far.d['bufferViews']): nb += b'\0' * (-len(nb) % 4); v['byteOffset'], v['byteLength'] = len(nb), len(bl[i]); nb += bl[i]
far.d['buffers'][0]['byteLength'] = len(nb); src = W / 'built_far.glb'; write_glb(src, far.d, bytes(nb))
np.savez(W / 'moved.npz', Y=np.concatenate(MY), X=np.concatenate(MX))
for c in (['unwrap_lods.py', built, NODE, bake, '2:512,3:512'], ['transfer_textures.py', src, NODE, bake] if not FIT else [P / 'scripts/reduce/transfer_fitted.py', W / 'moved.npz', src, NODE, bake], ['apply_bake.py', built, NODE, bake, tmp, '2,3']): subprocess.run([py, F / 'scripts' / c[0], *c[1:]], check=True, env={**os.environ, 'LOD_PARAM_TOLERANCE': '0', 'OPENBLAS_NUM_THREADS': '4'})
subprocess.run([sys.executable, '-W', 'ignore', '-B', str(P.parent / 'opus_wave/merge_shadow_doubles.py'), str(tmp), str(OUT)], check=True)
subprocess.run([sys.executable, '-B', str(P.parent / 'claude_shared/add_clip_alias.py'), str(OUT), str(OUT), 'Running', 'Jog'], check=True); print('WROTE', OUT)      # published mods bind the old clip name
