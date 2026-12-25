"""After mm7_m174_opus/scripts/lods.py. lods.py [level ...]: work/lod0.glb -> export/mm6_dwa1.glb with LOD1 to LOD3 and four shadow meshes. Every level is a collapse of LOD0 by qem.py (cost over poses of all clips, UV and normal drift): each corner stays a vertex of
LOD0 with its own normal and weights. LOD1 keeps LOD0's UVs and textures; the frozen seams leave LOD2 and LOD3 no room, so these collapse without regard to UVs and get a small atlas of their own, filled from LOD0 (lod_repair_claude: unwrap_lods.py, transfer_textures.py, apply_bake.py). Settings: LV. Given level names are collapsed again (else those whose triangle lists are missing), the file is always written."""
import copy, hashlib, os, subprocess, sys; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(R / 'tools')]
from glblib import Glb; from splice_lods import compact; from build_actor_lods import write_glb, merge_shadow; from PIL import Image; import geo, gridparts
NODE = 'Dwarf'; W = Path(os.environ.get('LOD_DIR', P / 'work/lod')); OUT = Path(os.environ.get('LOD_OUT', P / 'export/mm6_dwa1.glb')); SRC = Path(os.environ.get('LOD_SRC', P / 'work/lod0.glb'))
lab, cen, lit, inner, tri = [], [], [], [], []
for w in ('Body', 'Head'):                                 # the order of LOD0's primitives and their triangles (export.py)
    q = geo.load(w); ao = np.asarray(Image.open(geo.U / f'{w}_ao.png').convert('L'), float) / 255; s = len(ao); k4 = np.array([[4, 1, 1], [1, 4, 1], [1, 1, 4], [2, 2, 2]])[None, :, :, None] / 6; pt = (q['uv'][:, None] * k4).sum(2)
    lit.append(ao[np.clip((pt[..., 1] * s).astype(int), 0, s - 1), np.clip((pt[..., 0] * s).astype(int), 0, s - 1)].max(1)); lab.append(q['part']); cen.append(q['v'][q['f']].mean(1)); inner.append(np.load(geo.U / f'{w}_mat.npz')['flin'].astype(bool)); tri.append(q['tri'])
g = np.load(P / 'work/rig.npz'); nB = len(lab[0]); lab, cen, lit, inner, tri = map(np.concatenate, (lab, cen, lit, inner, tri)); fam_ = np.array([str(n).split('.')[0] for n in lab]); x, y, z = cen.T; is_ = lambda *n: np.isin(fam_, n)
hidden = (lit < .06) & is_('Skin', 'HairCap', 'Arm', 'Leg', 'Eye', 'Boot', 'Helm') & ~(is_('Skin') & (y < -.09) & (np.abs(x) < .07)); from scipy.spatial import cKDTree
seen_ = ~hidden & is_('Skin', 'Helm'); near = cKDTree(cen[seen_]).query(cen)[0] < .035; margin = hidden & near & is_('Skin', 'Helm') & (z > 1.0); hidden &= ~margin; print('kept behind beard and band', int(margin.sum()))      # a reduced beard or band draws back a little: without skin and steel behind its rim one looks through the head (LOD3 goes without the steel: its coarse band let it through)
seen = np.load(P / 'work/lod_seen.npy'); assert len(seen) == len(lab), 'run scripts/reduce/seen.py again'      # pixels in which a face of LOD0 is in front, over all clips and 18 directions
under = np.zeros(len(lab), bool); m = is_('Tunic') & (seen == 0); under[m] = cKDTree(cen[is_('Tunic') & (seen > 0)]).query(cen[m])[0] > .02; mouth = is_('Skin') & (y < -.05) & (z > 1.05) & (z < 1.15); print('tunic under belt and yoke', int(under.sum()))      # it came through the lighter belt and yoke
print('never seen', int(hidden.sum()), dict(zip(*[v.tolist() for v in np.unique(fam_[hidden], return_counts=True)])))
def weights(far, k=''):
    w = np.ones(len(lab)); w[is_('Hand')] = 3; face = is_('Skin') & (y < -.055) & (z > 1.12); w[face] = 5; w[is_('Skin') & ~face] = 1.2; w[is_('Eye')] = 14; w[is_('Brow')] = 4; w[is_('Moustache')] = 2.5; w[is_('Beard')] = 1.8; w[is_('Spike')] = 8; w[is_('Knob')] = 2; w[is_('Helm', 'Band')] = 2; w[is_('BandStud', 'CollarStud')] = .6; w[is_('Buckle')] = 2; w[is_('HairRings')] = .8; w[is_('Skirt')] = 1.6
    if far: w[face] *= 1.6; w[is_('Brow')] = 8; w[is_('Eye')] = 40; w[is_('Spike')] = 60; w[is_('Buckle')] = 10; w[is_('Knob')] = 4; w[is_('Bracer_low', 'Bracer_top', 'HairRings', 'Buckle_pin')] = .4; w[is_('Skirt', 'Tunic')] = 2; w[is_('BootSole')] = .8
    w[is_('Collar')] = 3; w[is_('Tunic') & (np.abs(x) > .14) & (z < .88) & ~inner] *= 2      # the flanks under the arms
    if far: rim = is_('Beard', 'Moustache') & (z > 1.03); w[rim] = np.maximum(w[rim], 6); w[is_('Skin') & (y < -.05) & (z > 1.05)] = 9; w[is_('Band')] = 4; w[is_('Helm') & (z < 1.25)] = 3
    if far: w[is_('Tunic') & (z < .775)] = 8; w[is_('Brow')] = 14; w[is_('Arm')] *= 2.5; w[is_('Hair', 'HairCap')] *= 2
    
    if k == 'S2': w[is_('Spike')] = 400
    if k in ('LOD2', 'LOD3'): w[is_('Beard')] = np.maximum(w[is_('Beard')], 3); w[is_('Collar')] = 5
    if k == 'LOD1': w[is_('Belt')] = 8; w[is_('Tunic', 'Skirt') & (z > .66) & (z < .84)] = 3; w[is_('BootSole')] = 4; w[is_('Boot') & (z < .06)] = 3; w[is_('Helm')] = 7; w[is_('Buckle', 'Buckle_pin')] = 25; w[is_('Band')] = 9; w[is_('HairCap', 'Hair') & (z > 1.12)] = 4      # the tunic came through the belt at the back, light showed over the sole, the helmet got corners, the buckle went crooked, hair came through the band
    if k in ('LOD2', 'LOD3'): w[is_('Skin') & (np.abs(x) > .08) & (z > 1.11) & (z < 1.23)] = 12; w[is_('Band')] = 9; w[is_('Boot') & (z < .06)] = 2.5; w[is_('BootSole')] = 2      # ear, helmet band, edge of the sole
    if k == 'LOD3': w[is_('Tunic') & (np.abs(x) > .2)] = 5      # the arm came through the sleeve
    if k == 'LOD3': w[is_('Helm')] = 7; w[is_('Arm')] = 4; w[is_('Band')] = 25; w[is_('Helm') & (z < 1.27)] = 12      # light over the brow, between band and helmet
    if k == 'LOD3': w[mouth] = 40; w[is_('Beard', 'Moustache') & (z > 1.05)] = 14; w[is_('Spike')] = 400      # one looked in at the mouth
    if k == 'LOD3': w[is_('Hand')] = 5; w[is_('Boot') & (z >= .06)] = 1.8      # with 700 to 900 triangles hands and toes went first
    w[lit < .10] *= .15; w[margin] = np.maximum(w[margin], 1.5 if far else .3); w[inner] *= .3; return w
SH = ('Eye', 'Brow', 'BandStud', 'CollarStud', 'Buckle', 'Buckle_pin', 'Bracer_low', 'Bracer_top', 'HairRings', 'Moustache')
# budget, far, parts left out from the start, height below which the lining of the skirt is the exact turned copy of the reduced skirt (reduced on its own it came through the folds)
LV = {'LOD1': (3500, False, (), .62), 'LOD2': (1500, True, ('BandStud', 'CollarStud', 'Buckle_pin'), None), 'LOD3': (900, True, ('BandStud', 'CollarStud', 'Buckle_pin', 'HairRings', 'Bracer_low', 'Bracer_top', 'Buckle'), None), 'S0': (1200, True, SH, None), 'S1': (1000, True, SH, None), 'S2': (600, True, SH, None), 'S3': (350, True, SH, None)}
for q in filter(None, os.environ.get('LOD_SET', '').split(',')): k, n_ = q.split('='); LV[k] = (int(n_), *LV[k][1:])      # LOD_SET=LOD3=900,S3=350: other budgets, for trials
FL = {'LOD2': ['--nouv', '--flip', '.2', '--wuv', '0', '--wn', '.01'], 'LOD3': ['--nouv', '--flip', '.1', '--wuv', '0', '--wn', '.004'], **{k: ['--nouv', '--flip', '-.2', '--wuv', '0', '--wn', '0'] for k in ('S0', 'S1', 'S2', 'S3')}}
def vertex_sum():
    """sum over the vertices and triangles of LOD0: the triangle lists of the levels name its vertices by number, and new corner normals number them anew"""
    a_ = Glb(SRC); return hashlib.sha256(b''.join(np.ascontiguousarray(a_.acc(j)).tobytes() for p in next(m for m in a_.d['meshes'] if m['name'] == NODE)['primitives'] for j in (p['attributes']['POSITION'], p['attributes']['NORMAL'], p['indices']))).hexdigest()
W.mkdir(parents=True, exist_ok=True); (P / 'export').mkdir(exist_ok=True); skirtin = is_('Skirt') & inner; num = W / 'vertices.sha256'; now = vertex_sum(); redo = [k for k in LV if k in sys.argv[1:] or not (W / f'{k}.npz').exists() or not num.exists() or num.read_text() != now]; num.write_text(now); job = {}
def lined(k, T):
    """T and the turned copy of the skirt below LV[k][3]; the copy names the nearest lining triangle of LOD0 as its origin"""
    from scipy.spatial import cKDTree
    m = (T[:, 0] == 0) & is_('Skirt')[T[:, 4]] & ~inner[T[:, 4]] & (z[T[:, 4]] < LV[k][3]); c = T[m][:, [0, 1, 3, 2, 4]].copy(); i = np.flatnonzero(skirtin[:nB]); c[:, 4] = i[cKDTree(cen[i]).query(cen[c[:, 4]])[1]]; return np.vstack([T, c])
a = Glb(SRC); base_ = next(m for m in a.d['meshes'] if m['name'] == NODE); _p = base_['primitives'][0]; _q = geo.load('Body'); GR = {}; BK_ = 24; _up = lambda x_: np.stack([x_[:, 0], -x_[:, 2], x_[:, 1]], -1).astype(float)      # the file is y up, the rig z up
def grid_(k):
    if k not in GR: GR[k] = gridparts.build(k, a.acc(_p['indices']).reshape(-1, 3), _up(a.acc(_p['attributes']['POSITION'])), _up(a.acc(_p['attributes']['NORMAL'])), _q, g['part'], [str(x) for x in g['parts']])
    return GR[k]
def buckle():
    """LOD3 takes the buckle of LOD2: collapsed further it is a yellow lump"""
    t = np.load(W / 'LOD2.npz')[f"tris_{LV['LOD2'][0]}"]; t = t[(t[:, 0] == 0) & is_('Buckle')[t[:, 4]]]; assert abs(len(t) - BK_) <= 4, len(t); return t
def plug():
    """two triangles in the colour of the moustache 3 cm behind the lips of LOD3: between moustache and beard one looked through the head"""
    p = base_['primitives'][1]; X = _up(a.acc(p['attributes']['POSITION'])); F = a.acc(p['indices']).reshape(-1, 3); u = np.unique(F[fam_[nB:] == 'Skin']); q = [int(u[np.argmin(((X[u] - c) ** 2).sum(1))]) for c in ((-.075, -.085, 1.075), (.075, -.085, 1.075), (.06, -.095, 1.15), (-.06, -.095, 1.15))]; assert len(set(q)) == 4; o = np.flatnonzero(fam_[nB:] == 'Moustache'); print('plug', X[q].round(3).tolist())
    return np.array([[1, q[i], q[j], q[l], o[np.argmin(((cen[nB:][o] - X[[q[i], q[j], q[l]]].mean(0)) ** 2).sum(1))]] for i, j, l in ((0, 1, 2), (0, 2, 3))])
for k in redo:
    n, far, gone, li = LV[k]
    if k in gridparts.LEVEL: gone += gridparts.families(k); n -= len(grid_(k)) + (BK_ + 2 if k == 'LOD3' else 0); print(k, 'from the grids', len(grid_(k)))
    dr = (hidden if far else np.zeros(len(lab), bool)) | (is_(*gone) if gone else False) | (skirtin if li or k[0] == 'S' or k == 'LOD3' else False) | (inner & far & is_('Tunic', 'Collar')) | (margin & is_('Helm') if k == 'LOD3' or k[0] == 'S' else False) | (is_('Tunic') & (z < .705) if k in gridparts.LEVEL else False) | (is_('Tunic') & (seen == 0) & (z > .84) if k == 'LOD3' else under); np.savez(W / f'{k}_w.npz', w=weights(far, k), lock=np.zeros(len(lab), bool), drop=dr, free=np.zeros(len(lab), bool)); job[k] = subprocess.Popen([sys.executable, '-W', 'ignore', '-B', str(P / 'scripts/qem.py'), str(SRC), NODE, str(W / f'{k}.npz'), ','.join(str(int(n * q)) for q in np.arange(.80, 1.001, .005)) if li else str(n), '--weights', str(W / f'{k}_w.npz'), *FL.get(k, [])], env={**os.environ, 'OPENBLAS_NUM_THREADS': '1'}, stdout=open(W / f'{k}.log', 'w'), stderr=subprocess.STDOUT)
assert not any([j.wait() for j in job.values()]), 'a collapse failed, see work/lod/*.log'
for k in redo:
    if k in gridparts.LEVEL: q = np.load(W / f'{k}.npz'); m_ = [x_ for x_ in q.files if x_.startswith('tris_')]; assert len(m_) == 1, m_; t_ = np.vstack([q[m_[0]], grid_(k), *([buckle(), plug()] if k == 'LOD3' else [])]); np.savez_compressed(W / f'{k}.npz', **{f'tris_{LV[k][0]}': t_}); print(k, 'triangles', len(t_)); continue
    if LV[k][3]: q = np.load(W / f'{k}.npz'); best = max((lined(k, q[x_]) for x_ in q.files if x_.startswith('tris_')), key=lambda t: len(t) if len(t) <= LV[k][0] else -len(t)); np.savez_compressed(W / f'{k}.npz', **{f'tris_{LV[k][0]}': best}); print(k, 'triangles', len(best), 'of them turned copies', int(skirtin[best[:, 4]][best[:, 0] == 0].sum()))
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
    made[k] = dict(name=f'{NODE}_{k}', primitives=pr); f = lab[T[:, 4] + nB * (T[:, 0] == 1)]; fam = np.array([str(n).split('.')[0].split('_')[0] for n in f]); print(k, len(T), dict(zip(*[v.tolist() for v in np.unique(fam, return_counts=True)])))
lods = []
for k in ('LOD1', 'LOD2', 'LOD3'): lods.append(len(M)); M.append(made[k])
sh = []; B = bytearray(a.B)
for k, name in (('S0', NODE), ('S1', NODE + '_LOD1'), ('S2', NODE + '_LOD2'), ('S3', NODE + '_LOD3')):
    m = merge_shadow(a.d, B, dict(made[k], name=name)); sh.append(len(M)); M.append(m)
fam2 = np.unique(np.array([f'{str(n).split(".")[0]}|{int(i)}' for n, i in zip(lab, inner)]), return_inverse=True)[1].ravel(); cut = [slice(0, nB), slice(nB, None)]; LB = {f'l0_{i}': fam2[cut[i]] for i in (0, 1)}; LB |= {f'lit_{i}': lit[cut[i]] for i in (0, 1)}      # part and side of every triangle, for transfer_own.py
for n_, k in ((1, 'LOD1'), (2, 'LOD2'), (3, 'LOD3')): T = np.load(W / f'{k}.npz')[f'tris_{LV[k][0]}']; LB |= {f'l{n_}_{i}': fam2[cut[i]][T[T[:, 0] == i][:, 4]] for i in (0, 1)}
nm_ = np.unique(np.array([f'{str(n).split(".")[0]}|{int(i)}' for n, i in zip(lab, inner)])); LB['skirt'] = np.flatnonzero([x_.startswith('Skirt|') for x_ in nm_]); np.savez(W / 'labels.npz', **LB)
base.setdefault('extras', {}).update(openyamm_lods=lods, openyamm_shadow_lods=sh); B = compact(a.d, B); built = W / 'built.glb'; write_glb(built, a.d, bytes(B)); F = P.parent / 'lod_repair_claude'; py = F / 'venv/bin/python'; bake = W / 'bake'; tmp = W / 'baked.glb'
if os.environ.get('LOD_BAKE') == '0': import shutil; shutil.copyfile(built, OUT); print('WROTE without far textures', OUT); raise SystemExit      # shape trials
BL = os.environ.get('LOD_BAKE', '2,3').split(','); PX_ = {'2': '2:1024', '3': '3:512'}      # LOD_BAKE=3: a trial that needs new textures for one level only
paint = max(q.stat().st_mtime for q in (P / 'work/maps').glob('dwa1*.png')); tris = max((W / f'{k}.npz').stat().st_mtime for k in ('LOD2', 'LOD3')); old = [q.stat().st_mtime for q in bake.glob('lod*_p*_basecolor.png')]; fresh = len(old) == 2 * len(BL) and min(old) > max(paint, tris); print('far textures', 'as they are' if fresh else 'made again')      # new clips or weights alone do not change them
for c in [q for q in (['unwrap_lods.py', built, NODE, bake, ','.join(PX_[q] for q in BL)], ['transfer_textures.py', built, NODE, bake], ['apply_bake.py', built, NODE, bake, tmp, ','.join(BL)]) if not (fresh and not q[0].startswith('apply'))]: subprocess.run([py, P / 'scripts/transfer_own.py' if c[0].startswith('transfer') else F / 'scripts' / c[0], *c[1:]], check=True, env={**os.environ, 'LOD_PARAM_TOLERANCE': '0', 'OPENBLAS_NUM_THREADS': '4'})
subprocess.run([sys.executable, '-W', 'ignore', '-B', str(P.parent / 'opus_wave/merge_shadow_doubles.py'), str(tmp), str(OUT)], check=True); print('WROTE', OUT)
