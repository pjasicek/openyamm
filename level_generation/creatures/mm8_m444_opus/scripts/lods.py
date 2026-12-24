"""lods.py [level ...]: work/lod0.glb -> export/mm8_m444.glb with LOD1 to LOD3 and four shadow meshes. Every level is a collapse of LOD0 by qem.py (cost over poses of all clips, UV and normal drift): each corner stays a vertex of
LOD0 with its own normal and weights. LOD1 keeps LOD0's UVs and textures; the frozen seams leave LOD2 and LOD3 no room, so these collapse without regard to UVs and get a small atlas of their own, filled from LOD0 (lod_repair_claude: unwrap_lods.py, transfer_textures.py, apply_bake.py). Settings: LV. Given level names are collapsed again (else those whose triangle lists are missing), the file is always written.
This script alone writes the levels of the first install; scripts/reduce/final.sh runs it again with LOD_SET, LOD_KEEP, LOD_DIR and LOD_OUT for the lighter LOD2 and the shadow of LOD1 (2026-12-24)."""
import copy, os, subprocess, sys; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(R / 'tools')]
from glblib import Glb; from splice_lods import compact; from build_actor_lods import write_glb, merge_shadow; from PIL import Image
NODE = 'Smuggler'; W = Path(os.environ.get('LOD_DIR', P / 'work/lod')); OUT = Path(os.environ.get('LOD_OUT', P / 'export/mm8_m444.glb')); SRC = P / 'work/lod0.glb'
g = np.load(P / 'work/closed/rig.npz'); PN = np.array([str(x) for x in g['parts']]); lab, cen, lit = [], [], []
for w in ('Body', 'Head'):                                 # the order of LOD0's primitives and their triangles (export.py)
    q = np.load(P / ('work/closed/geo_Body.npz' if w == 'Body' else 'work/closed/geo_Head.npz')); ao = np.asarray(Image.open(P / f'work/{w}_ao.png').convert('L'), float) / 255; s = len(ao); uv = q['uv'].reshape(-1, 3, 2) * [1, -1] + [0, 1]; k4 = np.array([[4, 1, 1], [1, 4, 1], [1, 1, 4], [2, 2, 2]])[None, :, :, None] / 6; pt = (uv[:, None] * k4).sum(2)
    lit.append(ao[np.clip((pt[..., 1] * s).astype(int), 0, s - 1), np.clip((pt[..., 0] * s).astype(int), 0, s - 1)].max(1)); lab.append(PN[q['part']]); cen.append(q['v'][q['f']].mean(1))
lab, cen, lit = map(np.concatenate, (lab, cen, lit)); is_ = lambda *n: np.any([np.char.startswith(lab.astype(str), x) for x in n], 0); x, y, z = cen.T
hidden = (lit < .06) & ((is_('Jumper') & (z > 1.15)) | (is_('Boot') & (z > .30)) | (is_('Skin') & (z < 1.50)) | (is_('Trousers') & (z > .75)))      # the face behind the moustache, the hems, the soles' upper side and the jumper under the belt stay
def weights(far):
    w = np.ones(len(lab)); w[is_('Hand')] = 5; w[is_('Skin')] = 4; w[is_('Skin') & (y < -.07) & (z > 1.58) & (np.abs(x) < .06)] = 14; w[is_('Skin') & (np.abs(x) > .07) & (z > 1.56)] = 6; w[is_('Eye')] = 30; w[is_('Moustache')] = 5; w[is_('Lock')] = 3; w[is_('Collar', 'Cuff', 'Belt')] = (6 if far else 2.5); w[is_('Bandolier', 'HangStrap', 'ThighStrap')] = 4; w[is_('Buckle', 'Tongue', 'Drop', 'Sheath')] = 3
    if far: w[is_('Skin')] *= 2.5; w[is_('Moustache')] = 22; w[is_('Lock')] = 14; w[is_('Beard')] = 5; w[is_('Eye')] = 300; w[is_('Hand')] = 6; w[is_('Belt', 'Bandolier')] = 3; w[is_('Skin') & (np.abs(x) > .07) & (z > 1.56)] = 3
    w[lit < .10] *= .15; return w
LV = {'LOD1': (5000, False, ()), 'LOD2': (2100, True, ('Tongue',)), 'LOD3': (1200, True, ('Tongue', 'Case')), 'S0': (1600, True, ('Tongue', 'NeckBand', 'Eye', 'Moustache', 'Shirt')), 'S1': (1600, True, ('Tongue', 'NeckBand', 'Eye', 'Moustache', 'Shirt')), 'S2': (850, True, ('Tongue', 'NeckBand', 'Eye', 'Moustache', 'Shirt', 'Buckle')), 'S3': (500, True, ('Tongue', 'NeckBand', 'Eye', 'Moustache', 'Shirt', 'Buckle', 'Case', 'Drop', 'PocketFlap'))}
FL = {'LOD2': ['--nouv', '--flip', '.2', '--wuv', '0', '--wn', '.01'], 'LOD3': ['--nouv', '--flip', '.1', '--wuv', '0', '--wn', '.004'], **{k: ['--nouv', '--flip', '-.2', '--wuv', '0', '--wn', '0'] for k in ('S0', 'S1', 'S2', 'S3')}}
BASE = {k: v[0] for k, v in LV.items()}; KEEP = {q.split(':')[0]: q.split(':')[1].split(',') for q in filter(None, os.environ.get('LOD_KEEP', '').split(';'))}      # LOD_KEEP=LOD2:Hand,Cuff;LOD3:Hand: these parts take the triangles of work/lod, only the rest is collapsed; the parts share no corners, so no border opens
fam_ = np.array([str(n).split('.')[0] for n in lab]); nB = len(np.load(P / 'work/closed/geo_Body.npz')['f'])
def kept(k): T = np.load(P / f'work/lod/{k}.npz')[f'tris_{BASE[k]}']; return T[np.isin(fam_[T[:, 4] + nB * (T[:, 0] == 1)], KEEP[k])]
for q in filter(None, os.environ.get('LOD_SET', '').split(',')): k, n = q.split('='); LV[k] = (int(n), *LV[k][1:])      # LOD_SET=LOD3=1000,S3=400: other budgets, for the reduction
from scipy.spatial import cKDTree
near = cKDTree(cen[fam_ == 'Bandolier']).query(cen)[0] < .05; soft = np.where(is_('Trousers') & (z < .47), 6, 1) * np.where(is_('Boot'), 1.5, 1) * np.where(is_('Jumper') & near, 6, 1)      # reduced LOD1: the hem over the boots and the jumper under the bandolier stay, or boot and jumper show through
redo = [k for k in LV if k in sys.argv[1:] or not (W / f'{k}.npz').exists()]; job = {}
for k in redo:
    n, far, gone = LV[k]; n -= len(kept(k)) if k in KEEP else 0; dr = np.isin(fam_, KEEP.get(k, [])) | (hidden if far or k in KEEP else np.zeros(len(lab), bool)) | (is_(*gone) if gone else False); np.savez(W / f'{k}_w.npz', w=weights(far) * np.where((k == 'LOD3') & is_('Hand'), 3, 1) * (soft if k == 'LOD1' and k in KEEP else 1), lock=np.zeros(len(lab), bool), drop=dr, free=np.zeros(len(lab), bool)); job[k] = subprocess.Popen([sys.executable, '-W', 'ignore', '-B', str(P / 'scripts/qem.py'), str(SRC), NODE, str(W / f'{k}.npz'), str(n), '--weights', str(W / f'{k}_w.npz'), *FL.get(k, [])], env={**os.environ, 'OPENBLAS_NUM_THREADS': '1'})
assert not any(j.wait() for j in job.values())
for k in KEEP:
    if k in redo: t = np.load(W / f'{k}.npz')[f'tris_{LV[k][0] - len(kept(k))}']; np.savez_compressed(W / f'{k}.npz', **{f'tris_{LV[k][0]}': np.vstack([t, kept(k)])}); print(k, 'kept', len(kept(k)), 'collapsed', len(t))
a = Glb(SRC); M = a.d['meshes']; base = next(m for m in M if m['name'] == NODE); made = {}
for k in LV:
    T = np.load(W / f'{k}.npz')[f'tris_{LV[k][0]}']; pr = []
    for i, p in enumerate(base['primitives']):
        F = T[T[:, 0] == i][:, 1:4]
        if not len(F): continue
        u, ix = np.unique(F, return_inverse=True); q = {**copy.deepcopy({s: v for s, v in p.items() if s not in ('attributes', 'indices')}), 'attributes': {s: a.add(a.acc(j)[u], a.d['accessors'][j]['type'], a.d['accessors'][j]['componentType'], s == 'POSITION') for s, j in p['attributes'].items()}}; q['indices'] = a.add(ix.reshape(-1, 1), 'SCALAR', 5123); pr.append(q)
    made[k] = dict(name=f'{NODE}_{k}', primitives=pr); f = np.concatenate([lab[T[:, 4] + 0 * T[:, 0]][T[:, 0] == i] if i == 0 else lab[(np.load(P / 'work/closed/geo_Body.npz')['f'].shape[0]) + T[T[:, 0] == i][:, 4]] for i in range(2)]); fam = np.array([str(n).split('.')[0].split('_')[0] for n in f]); print(k, len(T), dict(zip(*[v.tolist() for v in np.unique(fam, return_counts=True)])))
lods = []
for k in ('LOD1', 'LOD2', 'LOD3'): lods.append(len(M)); M.append(made[k])
sh = []; B = bytearray(a.B)
for k, name in (('S0', NODE), ('S1', NODE + '_LOD1'), ('S2', NODE + '_LOD2'), ('S3', NODE + '_LOD3')):
    m = merge_shadow(a.d, B, dict(made[k], name=name)); sh.append(len(M)); M.append(m)
base.setdefault('extras', {}).update(openyamm_lods=lods, openyamm_shadow_lods=sh); B = compact(a.d, B); built = W / 'built.glb'; write_glb(built, a.d, bytes(B)); F = P.parent / 'lod_repair_claude'; py = F / 'venv/bin/python'; bake = W / 'bake'; tmp = W / 'baked.glb'
for c in (['unwrap_lods.py', built, NODE, bake, '2:512,3:512'], ['transfer_textures.py', built, NODE, bake], ['apply_bake.py', built, NODE, bake, tmp, '2,3']): subprocess.run([py, F / 'scripts' / c[0], *c[1:]], check=True, env={**os.environ, 'LOD_PARAM_TOLERANCE': '0', 'OPENBLAS_NUM_THREADS': '4'})
subprocess.run([sys.executable, '-W', 'ignore', '-B', str(P.parent / 'opus_wave/merge_shadow_doubles.py'), str(tmp), str(OUT)], check=True); print('WROTE', OUT)
