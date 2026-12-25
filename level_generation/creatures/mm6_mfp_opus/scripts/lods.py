"""lods.py [level ...]: work/lod0.glb -> export/mm6_mfp_opus.glb with LOD1 to LOD3 and four shadow meshes. Every level is a collapse of LOD0 by qem.py (cost over poses of all clips, UV and normal drift): each corner stays a vertex of
LOD0 with its own normal and weights. LOD1 keeps LOD0's UVs and textures; LOD2 and LOD3 collapse without regard to UVs and get a small atlas of their own, filled from LOD0 (lod_repair_claude: unwrap_lods.py, transfer_own.py, apply_bake.py).
Given level names are collapsed again (else those whose triangle lists are missing); the file is always written."""
import copy, json, os, subprocess, sys; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(R / 'tools')]
from glblib import Glb; from splice_lods import compact; from build_actor_lods import write_glb, merge_shadow; from PIL import Image
NODE = 'PeasantF3'; W = Path(os.environ.get('LOD_DIR', P / 'work/lod')); W.mkdir(exist_ok=True, parents=True); OUT = Path(os.environ.get('LOD_OUT', P / 'export/mm6_mfp_opus.glb')); SRC = P / 'work/lod0.glb'; FZ = P / 'work/frozen'
g = np.load(FZ / 'rig.npz'); PN = np.array([str(x) for x in g['parts']]); geo = {w: np.load(FZ / f'geo_{w}.npz') for w in ('Body', 'Head')}; lab, cen, lit = [], [], []
for w, q in geo.items():                                   # the order of LOD0's primitives and their triangles (export.py)
    ao = np.asarray(Image.open(FZ / f'{w}_ao.png').convert('L'), float) / 255; s = len(ao); uv = q['uv'].reshape(-1, 3, 2) * [1, -1] + [0, 1]; k4 = np.array([[4, 1, 1], [1, 4, 1], [1, 1, 4], [2, 2, 2]])[None, :, :, None] / 6; pt = (uv[:, None] * k4).sum(2)
    lit.append(ao[np.clip((pt[..., 1] * s).astype(int), 0, s - 1), np.clip((pt[..., 0] * s).astype(int), 0, s - 1)].max(1)); lab.append(PN[q['part']]); cen.append(q['v'][q['f']].mean(1))
lab, cen, lit = map(np.concatenate, (lab, cen, lit)); lab = lab.astype(str); fam = np.array([n.split('.')[0] for n in lab]); is_ = lambda *n: np.isin(fam, n); x, y, z = cen.T; nB = len(geo['Body']['f'])
jn = [str(n) for n in g['names']]; fing = [i for i, n in enumerate(jn) if '_Hand' in n or 'Finger' in n]; hand = np.concatenate([g['w'][q['ri']][:, :, fing].sum(2).mean(1) for q in geo.values()]) > .5; inner = np.concatenate([q['lin'] for q in geo.values()]).astype(bool); bang = np.char.startswith(lab, 'Bangle') | np.char.startswith(lab, 'Anklet'); lining = np.char.endswith(lab, 'lining') | (lab == 'Skirt.edge')
face = is_('Head') & (y < -.07) & (z > 1.41); hidden = (lit < .05) & (is_('Head', 'Belly') | (is_('Leg') & (z > .30)) | (is_('Arm') & (z > 1.12)))
from scipy.spatial import cKDTree
rim = is_('Blouse') & (cKDTree(cen[is_('Blouse') & inner]).query(cen)[0] < .022) if (is_('Blouse') & inner).any() else np.zeros(len(lab), bool)      # cuffs, hem and neck of the blouse: they must stay closed
_t = np.concatenate([q['v'][q['f']] for q in geo.values()]); _n = np.cross(_t[:, 1] - _t[:, 0], _t[:, 2] - _t[:, 0]); _a = np.linalg.norm(_n, axis=1) / 2 * 1e6; _o = cen - np.array([0, -.035, 0]); _o[:, 2] = 0; back = is_('Coins') & ~((_a > 40) & (_a < 56) & ((_n * _o).sum(1) > 0)); print('coin faces kept', int((is_('Coins') & ~back).sum()))      # on the levels a coin is its front only (6 triangles): the whole solid collapses to a sliver
def weights(far):
    w = np.ones(len(lab)); w[hand] = 4; w[is_('Head')] = 2; w[face] = 7; w[is_('Eye')] = 12; w[is_('Hair')] = 2; w[is_('Braid')] = 1.5; w[is_('Blouse')] = 1.6; w[is_('Skirt', 'Sash')] = 1.6; w[is_('Chain', 'Parting')] = .6; w[is_('Drops', 'Coins', 'Earrings', 'BraidRings')] = .8; w[is_('Coins')] = 20; w[is_('Earrings')] = 8; w[is_('Skirt')] = 2.4; w[rim & ~inner] = 6; w[bang] = .8; w[lining] = .4
    if far: w[face] = 14; w[is_('Head') & ~face] = 4; w[is_('Eye')] = 60; w[hand] = 7; w[is_('Braid')] = 4; w[is_('Earrings')] = 8; w[bang] = 3; w[is_('Coins')] = 90; w[is_('Sandal')] = 2; w[is_('Necklace')] = 12; w[is_('Skirt', 'Waistband', 'Blouse')] = 2.4; w[is_('Waistband')] = 6; w[is_('Sash')] = 5; w[rim & ~inner] = 14
    w[(lit < .10) & ~hand & ~(rim & ~inner)] *= .3; return w
some = lambda sel, keep: sel & ~np.isin(lab, keep)       # of the bangles only these stay
B1 = [f'{a}{i}.{s}' for a in ('Bangle', 'Anklet') for i in (0, 2) for s in 'LR']; B2 = [f'{a}1.{s}' for a in ('Bangle', 'Anklet') for s in 'LR']; tiny = is_('NoseRing')
GONE = {'LOD1': back, 'LOD2': back | tiny | some(bang, B1) | (lining & ~is_('Skirt')), 'LOD3': tiny | is_('Coins', 'Parting', 'PendantDrop', 'Drops') | some(bang, B2) | (lining & ~is_('Skirt')) | is_('BraidRings')}; sh = is_('Eye', 'Chain', 'Parting', 'Drops', 'Pendant', 'PendantDrop', 'NoseRing', 'Coins', 'Necklace', 'Belly', 'BraidRings') | bang | lining
LV = {'LOD1': (5200, False, GONE['LOD1']), 'LOD2': (2300, True, GONE['LOD2']), 'LOD3': (1200, True, GONE['LOD3']), 'S0': (1700, True, sh), 'S1': (1250, True, sh), 'S2': (800, True, sh), 'S3': (450, True, sh)}
CF = json.loads(os.environ.get('LOD_SET', '{}')); LV = {k: (CF.get(k, {}).get('n', v[0]), *v[1:]) for k, v in LV.items()}      # trials of the reduction: {level: {n: triangles, parts: {family: weight factor}, gone: [labels]}}
FL = {'LOD2': ['--nouv', '--flip', '.2', '--wuv', '0', '--wn', '.01'], 'LOD3': ['--nouv', '--flip', '.1', '--wuv', '0', '--wn', '.004'], **{k: ['--nouv', '--flip', '-.2', '--wuv', '0', '--wn', '0'] for k in ('S0', 'S1', 'S2', 'S3')}}
redo = [k for k in LV if k in sys.argv[1:] or not (W / f'{k}.npz').exists()]; job = {}
ringin = np.zeros(len(lab), bool)                      # the side of bangles and anklets that lies against the skin
for n in np.unique(lab[bang]):
    i = np.nonzero(lab == n)[0]; q_ = _t[i].reshape(-1, 3); c_ = q_.mean(0); ax = np.linalg.svd(q_ - c_, full_matrices=False)[2][2]; r_ = cen[i] - c_; r_ -= np.outer(r_ @ ax, ax); ringin[i] = (_n[i] * r_).sum(1) < -.8 * np.linalg.norm(_n[i], axis=1) * np.linalg.norm(r_, axis=1)
def boosted(k, far):
    w = weights(far); c = CF.get(k, {})
    for f, m in c.get('parts', {}).items(): w[{'CORNER': corner, 'FACE': face, 'HAND': hand, 'RIM': rim & ~inner, 'PLEAT': is_('Skirt') & (y < -.02) & (z > .72), 'WRAP': is_('Skirt') & (y < -.03) & (np.abs(x) < .12), 'HAIRRIM': is_('Hair') & (z > 1.45)}.get(f, is_(f))] *= m
    return w
corner = is_('Skirt') & ~inner & (y < -.05) & (z < .45) & (np.abs(x - .05) < .10)      # the free corner of the wrap
for k in redo: n, far, gone = LV[k]; gone = gone | np.isin(lab, CF.get(k, {}).get('gone', [])) | (ringin if 'RINGIN' in CF.get(k, {}).get('gone', []) else False); np.savez(W / f'{k}_w.npz', w=boosted(k, far), lock=np.zeros(len(lab), bool), drop=(hidden if far else np.zeros(len(lab), bool)) | gone, free=np.zeros(len(lab), bool)); job[k] = subprocess.Popen([sys.executable, '-W', 'ignore', '-B', str(P / 'scripts/qem.py'), str(SRC), NODE, str(W / f'{k}.npz'), str(n), '--weights', str(W / f'{k}_w.npz'), *FL.get(k, [])], env={**os.environ, 'OPENBLAS_NUM_THREADS': '1'})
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
def tube(n):
    """the plait of a far level: one closed four-sided tube over n widest places of the braid instead of loose lumps (which fell apart), corners are vertices of LOD0"""
    p = base['primitives'][0]; V = a.acc(p['attributes']['POSITION']); N = a.acc(p['attributes']['NORMAL']); F = a.acc(p['indices']).reshape(-1, 3).astype(int); f0 = int(np.nonzero(lab[:nB] == 'Braid')[0][0]); u = np.unique(F[lab[:nB] == 'Braid']); v = V[u].astype(float)
    hs = np.linspace(v[:, 1].min() + .022, v[:, 1].max() - .012, n); cl = np.array([v[np.abs(v[:, 1] - h) < .028].mean(0) for h in hs]); tg = np.gradient(cl, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]; rows = []; X_ = np.array([1., 0, 0])
    for c, t in zip(cl, tg):
        best = None
        for sh in np.linspace(-.018, .018, 13):              # the widest ring near the wanted place
            d = v - (c + t * sh); m = np.abs(d @ t) < .007
            if m.sum() < 5: continue
            w_ = np.cross(t, X_); w_ /= np.linalg.norm(w_); q = np.array([np.where(m, d @ e, -9).argmax() for e in (X_, w_, -X_, -w_)]); size = sum((d[j] @ e) for j, e in zip(q, (X_, w_, -X_, -w_)))
            if best is None or size > best[0]: best = (size, q)
        rows.append(u[best[1]])
    T = []; tip = u[v[:, 1].argmin()]
    for i in range(n - 1):
        for j in range(4): A, B, C_, D = rows[i][j], rows[i][(j + 1) % 4], rows[i + 1][(j + 1) % 4], rows[i + 1][j]; T += [(A, B, C_), (A, C_, D)]
    T += [(rows[0][(j + 1) % 4], rows[0][j], tip) for j in range(4)] + [(rows[-1][0], rows[-1][1], rows[-1][2]), (rows[-1][0], rows[-1][2], rows[-1][3])]; T = np.array(T); T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]
    fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); o = V[T].mean(1) - cl[np.abs(V[T].mean(1)[:, None, 1] - cl[None, :, 1]).argmin(1)]; T = T[:, ::-1] if (fn * o).sum() < 0 else T; return np.c_[np.zeros(len(T), int), T, np.full(len(T), f0)]
def tr(k): T = np.load(W / f'{k}.npz')[f'tris_{LV[k][0]}']; n = CF.get(k, {}).get('tube'); return T if not n else (lambda t: t[np.argsort(t[:, 0], kind='stable')])(np.concatenate([T, tube(n)]))
LIFT = {'LOD2': .002, 'LOD3': .008}                        # m outwards: the coarse sash must not cut through the bust
UND = {'LOD2': .0015}                                      # m inwards: the under layer of the wrap, whose coarse chords stood in front of the outer layer
def under(k):
    """places of the under layer (last columns of the skirt's bones) pushed in against their outside, fading out over the fold; saved for reduce/layers.py"""
    sys.path.insert(0, str(P / 'scripts')); import skel; p = base['primitives'][0]; V, N = a.acc(p['attributes']['POSITION']).astype(float), a.acc(p['attributes']['NORMAL']).astype(float); J, w = a.acc(p['attributes']['JOINTS_0']).astype(int), a.acc(p['attributes']['WEIGHTS_0']).astype(float); jn_ = [a.d['nodes'][j]['name'] for j in a.d['skins'][0]['joints']]; uc = np.array([skel.UC['ABCDEFGHIJKL'.index(n[7])] if n.startswith('B_Skirt') else np.nan for n in jn_]); q = np.where(np.isnan(uc[J]), 0, w); U = (q * np.nan_to_num(uc[J])).sum(1) / np.maximum(q.sum(1), 1e-9)
    F = a.acc(p['indices']).reshape(-1, 3).astype(int); s_ = np.zeros(len(V), bool); s_[F[fam[:nB] == 'Skirt']] = True; o = np.zeros_like(V); f_ = F[(fam[:nB] == 'Skirt') & ~inner[:nB]]; fn = np.cross(V[f_[:, 1]] - V[f_[:, 0]], V[f_[:, 2]] - V[f_[:, 0]]); c_ = V[f_].mean(1); fu = U[f_].mean(1); d = np.zeros_like(V)
    for v in np.nonzero(s_ & (U > 5.2))[0]: g_ = np.exp(-((V[v] - c_) ** 2).sum(1) / .025 ** 2) * (np.abs(fu - U[v]) < .9); n = g_ @ fn; d[v] = -n / max(np.linalg.norm(n), 1e-12) * UND[k] * np.clip((U[v] - 5.2) / .5, 0, 1) * np.clip((.95 - V[v, 1]) / .05, 0, 1)
    np.savez(W / f'{k}_under.npz', d=d); return d
UD = {k: under(k) for k in UND} if CF else {}
def lifted(k, i, p, u, F, L):
    V = a.acc(p['attributes']['POSITION'])[u].copy()
    if k in UD and i == 0: V += UD[k][u].astype(V.dtype)
    if k in LIFT:
        sa = np.unique(F[fam[L + nB * (i == 1)] == 'Sash']); on = np.isin(u, sa); e = V[on] * [1, 0, 1] - [0, 0, .031]; V[on] += (e / np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None] * LIFT[k]).astype(V.dtype)
    return V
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
fam2 = np.unique(np.array([f'{n}|{int(i)}' for n, i in zip(np.where((fam == 'BraidRings') & bool(CF), 'Braid', fam), inner)]), return_inverse=True)[1].ravel(); cut = [slice(0, nB), slice(nB, None)]; LB = {f'l0_{i}': fam2[cut[i]] for i in (0, 1)} | {f'lit_{i}': lit[cut[i]] for i in (0, 1)} | {'sari': (is_('Skirt', 'Sash', 'Waistband') & ~inner)[:nB], 'neck': is_('Necklace')[:nB], 'under': (is_('Skirt') & inner)[:nB], 'edge': (lab == 'Skirt.edge')[:nB]}      # part and side of every triangle, for transfer_own.py
for n_, k in ((1, 'LOD1'), (2, 'LOD2'), (3, 'LOD3')): T = tr(k); LB |= {f'l{n_}_{i}': fam2[cut[i]][T[T[:, 0] == i][:, 4]] for i in (0, 1)}
np.savez(W / 'labels.npz', **LB)
base.setdefault('extras', {}).update(openyamm_lods=lods, openyamm_shadow_lods=sm); B = compact(a.d, B); built = W / 'built.glb'; write_glb(built, a.d, bytes(B)); F = P.parent / 'lod_repair_claude'; py = F / 'venv/bin/python'; bake = W / 'bake'; tmp = W / 'baked.glb'
for c in (['unwrap_lods.py', built, NODE, bake, '2:1024,3:512'], ['transfer_textures.py', built, NODE, bake], ['apply_bake.py', built, NODE, bake, tmp, '2,3']): subprocess.run([py, P / 'scripts/transfer_own.py' if c[0].startswith('transfer') else F / 'scripts' / c[0], *c[1:]], check=True, env={**os.environ, 'LOD_PARAM_TOLERANCE': '0', 'OPENBLAS_NUM_THREADS': '4'})
subprocess.run([sys.executable, '-W', 'ignore', '-B', str(P.parent / 'opus_wave/merge_shadow_doubles.py'), str(tmp), str(OUT)], check=True); print('WROTE', OUT)
