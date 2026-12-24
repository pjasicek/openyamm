"""lods.py [level ...]: work/lod0.glb -> export/mm8_m656.glb with LOD1 to LOD3 and four shadow meshes. Every level is a collapse of LOD0 by qem.py (cost over poses of all clips, UV and normal drift): each corner stays a vertex of
LOD0 with its own normal and weights. LOD1 keeps LOD0's UVs and textures; the frozen seams leave LOD2 and LOD3 no room, so these collapse without regard to UVs and get a small atlas of their own, filled from LOD0 (lod_repair_claude: unwrap_lods.py, transfer_textures.py, apply_bake.py). Settings: LV. Given level names are collapsed again (else those whose triangle lists are missing), the file is always written."""
import copy, os, subprocess, sys; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(R / 'tools')]
from glblib import Glb; from splice_lods import compact; from build_actor_lods import write_glb, merge_shadow; from PIL import Image
NODE = 'Mercenary'; W = Path(os.environ.get('LOD_DIR', P / 'work/lod')); OUT = Path(os.environ.get('LOD_OUT', P / 'export/mm8_m656.glb')); SRC = P / 'work/lod0.glb'
g = np.load(P / 'work/frozen/rig.npz'); PN = np.array([str(x) for x in g['parts']]); lab, cen, lit = [], [], []
for w in ('Body', 'Head'):                                 # the order of LOD0's primitives and their triangles (export.py)
    q = np.load(P / ('work/frozen/geo_Body.npz' if w == 'Body' else 'work/frozen/geo_Head.npz')); ao = np.asarray(Image.open(P / f'work/{w}_ao.png').convert('L'), float) / 255; s = len(ao); uv = q['uv'].reshape(-1, 3, 2) * [1, -1] + [0, 1]; k4 = np.array([[4, 1, 1], [1, 4, 1], [1, 1, 4], [2, 2, 2]])[None, :, :, None] / 6; pt = (uv[:, None] * k4).sum(2)
    lit.append(ao[np.clip((pt[..., 1] * s).astype(int), 0, s - 1), np.clip((pt[..., 0] * s).astype(int), 0, s - 1)].max(1)); lab.append(PN[q['part']]); cen.append(q['v'][q['f']].mean(1))
lab, cen, lit = map(np.concatenate, (lab, cen, lit)); is_ = lambda *n: np.any([np.char.startswith(lab.astype(str), x) for x in n], 0); x, y, z = cen.T
hidden = (lit < .06) & ((is_('Tunic') & (z > 1.25)) | (is_('Boot') & (z > .33)) | (is_('Skin') & (z < 1.44)) | (is_('Trousers') & (z > .76)) | is_('UpperArm', 'Shirt') & (z > 1.22))      # under collar, shoulder plates, fur and skirt
inner = np.concatenate([np.load(P / f'work/frozen/geo_{w}.npz')['inner'] for w in ('Body', 'Head')]).astype(bool)
def weights(far):
    w = np.ones(len(lab)); w[is_('Hand')] = 4; w[is_('Skin')] = 4; w[is_('Skin') & (y < -.07) & (z > 1.45) & (np.abs(x) < .05)] = 12; w[is_('Eye')] = 30; w[is_('Moustache')] = 6; w[is_('Locks', 'Hair')] = 3; w[is_('Collar', 'Cuff', 'Fur')] = 2.5; w[is_('Horn', 'Crest', 'Nasal')] = 5; w[is_('Helmet', 'Pauldron')] = 2.5; w[is_('Buckle')] = 3; w[is_('BeltPlates', 'Studs', 'LimbStuds', 'Sole')] = .5; w[is_('Tabs')] = 2; w[is_('Spikes')] = 3
    if far: w[is_('Skin')] *= 2; w[is_('Moustache')] = 22; w[is_('Locks', 'Hair')] = 10; w[is_('Eye')] = 300; w[is_('Hand')] = 6; w[is_('Horn', 'Crest')] = 14; w[is_('Nasal')] = 10; w[is_('Belt', 'Strap')] = 3; w[is_('BeltPlates')] = .5; w[is_('Tabs')] = 3; w[is_('Spikes')] = 6
    w[lit < .10] *= .15; w[inner] *= .3
    if far: w[is_('Moustache')] = 60      # the moustache is the face at a distance
    return w
ST = ('Studs', 'LimbStuds'); SH = (*ST, 'BeltPlates', 'Buckle', 'Eye', 'Moustache', 'Socket', 'Shirt')
LV = {'LOD1': (5300, False, ()), 'LOD2': (2300, True, ST), 'LOD3': (1290, True, (*ST, 'Socket')), 'S0': (1600, True, SH), 'S1': (1600, True, SH), 'S2': (850, True, SH), 'S3': (500, True, (*SH, 'Spikes'))}
FL = {'LOD2': ['--nouv', '--flip', '.2', '--wuv', '0', '--wn', '.01'], 'LOD3': ['--nouv', '--flip', '.1', '--wuv', '0', '--wn', '.004'], **{k: ['--nouv', '--flip', '-.2', '--wuv', '0', '--wn', '0'] for k in ('S0', 'S1', 'S2', 'S3')}}
BASE = {k: v[0] for k, v in LV.items()}; KEEP = {q.split(':')[0]: q.split(':')[1].split(',') for q in filter(None, os.environ.get('LOD_KEEP', '').split(';'))}      # LOD_KEEP=LOD2:Hand,Horn;LOD3:Hand: these parts (families, exact) take the triangles of work/lod, only the rest is collapsed; parts share no corners, so no border opens
fam_ = np.array([str(n).split('.')[0] for n in lab]); nB = np.load(P / 'work/frozen/geo_Body.npz')['f'].shape[0]
def kept(k): T = np.load(P / f'work/lod/{k}.npz')[f'tris_{BASE[k]}']; return T[np.isin(fam_[T[:, 4] + nB * (T[:, 0] == 1)], KEEP[k])]
for q in filter(None, os.environ.get('LOD_SET', '').split(',')): k, n = q.split('='); LV[k] = (int(n), *LV[k][1:])      # LOD_SET=LOD3=1000,S3=400: other budgets, for the reduction
redo = [k for k in LV if k in sys.argv[1:] or not (W / f'{k}.npz').exists()]; job = {}
for k in redo:
    n, far, gone = LV[k]; n -= len(kept(k)) if k in KEEP else 0; dr = (np.isin(fam_, KEEP.get(k, []))) | (hidden if far else np.zeros(len(lab), bool)) | ((k in ('LOD3', 'S3')) & (lit < .30) & (z > 1.24) & (z < 1.36) & (is_('Collar', 'Shirt') | is_('Skin'))) | (is_(*gone) if gone else False); np.savez(W / f'{k}_w.npz', w=weights(far) * np.where((k == 'LOD3') & is_('Hand'), 3, 1), lock=np.zeros(len(lab), bool), drop=dr, free=np.zeros(len(lab), bool)); job[k] = subprocess.Popen([sys.executable, '-W', 'ignore', '-B', str(P / 'scripts/qem.py'), str(SRC), NODE, str(W / f'{k}.npz'), str(n), '--weights', str(W / f'{k}_w.npz'), *FL.get(k, [])], env={**os.environ, 'OPENBLAS_NUM_THREADS': '1'})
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
base.setdefault('extras', {}).update(openyamm_lods=lods, openyamm_shadow_lods=sh); B = compact(a.d, B); built = W / 'built.glb'; write_glb(built, a.d, bytes(B)); F = P.parent / 'lod_repair_claude'; py = F / 'venv/bin/python'; bake = W / 'bake'; tmp = W / 'baked.glb'
far = Glb(built); mt = next(m for m in far.d['materials'] if m['name'] == 'M656_A'); bl = {i: bytes(far.B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]) for i, v in enumerate(far.d['bufferViews'])}
for t, name in ((mt['pbrMetallicRoughness']['baseColorTexture'], 'basecolor'), (mt['extras']['openyamm_region_mask'], 'region_mask')): bl[far.d['images'][far.d['textures'][t['index']]['source']]['bufferView']] = (P / f'work/maps/m656_far_{name}.png').read_bytes()
nb = bytearray()
for i, v in enumerate(far.d['bufferViews']): nb += b'\0' * (-len(nb) % 4); v['byteOffset'], v['byteLength'] = len(nb), len(bl[i]); nb += bl[i]
far.d['buffers'][0]['byteLength'] = len(nb); src = W / 'built_far.glb'; write_glb(src, far.d, bytes(nb))
for c in (['unwrap_lods.py', built, NODE, bake, '2:512,3:512'], ['transfer_textures.py', src, NODE, bake], ['apply_bake.py', built, NODE, bake, tmp, '2,3']): subprocess.run([py, F / 'scripts' / c[0], *c[1:]], check=True, env={**os.environ, 'LOD_PARAM_TOLERANCE': '0', 'OPENBLAS_NUM_THREADS': '4'})
subprocess.run([sys.executable, '-W', 'ignore', '-B', str(P.parent / 'opus_wave/merge_shadow_doubles.py'), str(tmp), str(OUT)], check=True); print('WROTE', OUT)
