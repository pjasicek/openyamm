"""lods.py [level ...]: work/frozen + work/maps -> export/mm7_m222.glb with LOD1 to LOD3, four shadow meshes and the three tiers (run with lod_repair_claude/venv/bin/python, it has xatlas).
Collapse of LOD0 by qem.py (cost over poses of all clips). LOD1 keeps LOD0's UVs and maps. LOD2 and LOD3 are collapsed as one mesh without regard to UVs, take normals of their own and get two small atlases (body; head), every texel read
from the nearest LOD0 texel of the SAME part that faces the same way and is not covered; the front of the face is one flat chart read from the front. Given level names are collapsed again (else those that are missing)."""
import json, os, subprocess, sys; from pathlib import Path
import numpy as np, xatlas
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import bvh, fit, raster
from export import *
W = P / os.environ.get('LODW', 'work/lod'); W.mkdir(parents=True, exist_ok=True); VPY = P.parent / 'claude_shared/gltf_venv/bin/python'; g = np.load(P / 'work/frozen/rig.npz'); PN = [str(x) for x in g['parts']]; Q = {s: dict(np.load(P / f'work/frozen/geo_{s}.npz')) for s in ('Body', 'Head')}; V, WT = g['V'], g['W']
# ---- all faces of LOD0, body first
sets = ('Body', 'Head'); F, N, PT = (np.vstack([Q[s][k] for s in sets]) if k != 'part' else np.concatenate([Q[s][k] for s in sets]) for k in ('f', 'n', 'part')); UV = np.vstack([Q[s]['uv'] * [1, -1] + [0, 1] for s in sets]); HEADF = np.concatenate([np.full(len(Q[s]['f']), s == 'Head') for s in sets]); EYE = g['eye'][np.concatenate([Q[s]['tri'] for s in sets])] == 1; lab = np.array(PN)[PT]; cen = V[F].mean(1); x, y, z = cen.T; is_ = lambda *n: np.isin(lab, n)
EC = V[np.unique(F[EYE & (x > 0)])].mean(0); face = is_('head') & (y < -.035) & (z > 1.40); eye = EYE | is_('head') & (np.linalg.norm((np.abs(cen) * [1, 0, 0] + cen * [0, 1, 1] - EC) * [.75, 1, 1.1], axis=1) < .020); ear = is_('head') & (np.abs(x) > .060) & (z > EC[2] - .050) & (y > -.04); hand = np.zeros(len(F), bool); JN = [str(n) for n in g['joints']]
fing = WT[:, [i for i, n in enumerate(JN) if 'Finger' in n or 'Hand' in n]].sum(1); hand = (fing[F].mean(1) > .5) & is_('glove')
def sky_(): op = bvh.Tree(V, F).open(cen + .001 * nrm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])), nrm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])), .4, 96); return op
sky = sky_()
def weights(k):
    """what must hold its outline: face, helmet with comb, hair ends, hands, tassets, plate; trunk, trousers and boots give"""
    far = k in ('LOD2', 'LOD3', 'S2', 'S3'); w = np.ones(len(F)); w[face] = 7; w[eye] = 18 if not far else 10; w[hand] = 5; w[ear] = 4; w[is_('hair')] = 4; w[is_('helmet')] = 6; w[is_('comb')] = 12; w[is_('tasset_L', 'tasset_R')] = 5; w[is_('plate')] = 6; w[is_('collar', 'sash', 'rag')] = 3; w[is_('belt')] = 2; w[is_('studs')] = 1.2; w[is_('buckle')] = 6; w[is_('straps')] = 3; w[is_('scabbard', 'rings')] = 3; w[is_('cuffs')] = 3; w[is_('bands')] = 1.5; w[is_('greave_L', 'greave_R', 'shoe_L', 'shoe_R')] = 2
    if far: w[is_('helmet')] = 8; w[is_('comb')] = 16; w[is_('hair')] = 6; w[is_('scabbard')] = 8; w[is_('belt')] = 1.2; w[is_('straps')] = 5; w[is_('under')] = .5; w[is_('tasset_L', 'tasset_R')] = 14
    hz = z[is_('helmet')].min(); w[is_('helmet') & (z < hz + .022)] = 22 if far else 10      # the brim
    if k in ('LOD1', 'LOD2'): w[is_('helmet') & (z < hz + .022)] = 45                       # fewer faces open a dark line under the brim behind
    if k == 'LOD1': w[is_('helmet') & (z >= hz + .022)] = 22; w[is_('hair')] = 7; w[is_('head') & ~face & ~eye & ~ear & (z > 1.36)] = 4; w[face & ~eye] = 9      # round helmet, neck and nose stay
    if k == 'LOD1': w[face & (z < EC[2] - .030) & (z > EC[2] - .095)] = 14                   # nose, mouth, chin
    if k == 'LOD1': w[is_('bands')] = 3.5                                                # whole bands round the legs
    if k == 'LOD2': w[is_('greave_L', 'greave_R')] = 3.5                                 # their upper rim
    if k == 'LOD3': w[is_('belt')] = 4; w[is_('helmet')] = 40; w[is_('comb')] = 24        # else the gap over the belt opens; a round helmet, with fewer faces it ends in a point
    w[sky < .06] *= .12; return w
S_ = ('studs', 'buckle', 'under', 'bands', 'rings')
# budgets of 2026-12-25 (before: 4900, 2050, 1260, 1500, 1150, 780, 460); lip() adds 40 faces to LOD3
LV = {'LOD1': (3400, ()), 'LOD2': (1350, ('studs',)), 'LOD3': (750, ('studs', 'buckle', 'bands', 'rings')), 'S0': (1200, S_), 'S1': (1000, S_), 'S2': (600, S_), 'S3': (350, S_ + ('belt',))}
PAINTED = {'LOD3': ('rings',)}                           # parts without triangles at that level: their colour is painted on what lies under them
OPT = {'LOD1': ['--wuv', '.35'], 'LOD2': ['--nouv', '--flip', '.2', '--wuv', '0', '--wn', '.01'], 'LOD3': ['--nouv', '--flip', '.1', '--wuv', '0', '--wn', '.004'], **{k: ['--nouv', '--flip', '-.2', '--wuv', '0', '--wn', '0'] for k in ('S0', 'S1', 'S2', 'S3')}}
if 'LODSET' in os.environ: [LV.__setitem__(k, (n, LV[k][1])) for k, n in json.loads(os.environ['LODSET']).items()]      # other budgets: {level: faces}
def ease(a, b, t): t = np.clip((t - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
LINING = np.zeros(len(F), bool)
for _p in ('sash', 'collar', 'rag'):                       # inner side of the thin cloth: at the far levels it mixes with the outer side
    _m = np.flatnonzero(is_(_p)); _v = V[np.unique(F[_m])]; _c = _v.mean(0); _u = nrm(np.cross(V[F[_m, 1]] - V[F[_m, 0]], V[F[_m, 2]] - V[F[_m, 0]])); _r = (cen[_m] - _c) * [1, 1, 0]; LINING[_m[(_u * nrm(_r)).sum(1) < -.25]] = _p == 'sash'
def sunk():
    """the skin under the sash 12 mm further in, so that the coarse cloth covers it"""
    b = np.unique(F[is_('belly')]); s = V[np.unique(F[is_('sash')])]; X = V.copy(); q = X[b]; a = np.arctan2(q[:, 0], -q[:, 1]); sa = np.arctan2(s[:, 0], -s[:, 1]); low_ = np.array([s[np.abs((sa - t + np.pi) % (2 * np.pi) - np.pi) < .22][:, 2].min(initial=s[:, 2].min()) for t in a]); k = ease(-.022, -.004, q[:, 2] - low_); c = s.mean(0); X[b] = q - nrm((q - c) * [1, 1, 0]) * (.012 * k)[:, None]; print('lining', int(LINING.sum()), 'faces, belly sunk', int((k > 0).sum())); return X
def collapse(names):
    """two inputs: near.glb with LOD0's two primitives, one.glb with everything in one primitive"""
    d0 = skeleton_glb(); d0.d['meshes'][0]['primitives'] = [d0.prim(V, F[m], N[m], UV[m], 0, WT) for m in (~HEADF, HEADF)]; d0.write(W / 'near.glb'); d1 = skeleton_glb(); d1.d['meshes'][0]['primitives'] = [d1.prim(sunk(), F, N, UV, 0, WT)]; d1.write(W / 'one.glb'); job = []; no = np.zeros(len(F), bool)
    for k in names: n, gone = LV[k]; np.savez(W / f'{k}_w.npz', w=weights(k), lock=no, drop=is_(*gone) | (LINING if k in ('LOD2', 'LOD3') else no), free=no); job.append(subprocess.Popen([VPY, '-W', 'ignore', '-B', P / 'scripts/qem.py', W / ('near.glb' if k == 'LOD1' else 'one.glb'), 'Soldier', W / f'{k}.npz', str(n), '--weights', W / f'{k}_w.npz', *OPT[k]], env={**os.environ, 'OPENBLAS_NUM_THREADS': '1', 'OMP_NUM_THREADS': '1'}))
    assert not any([j_.wait() for j_ in job])
def got(k):
    """the collapsed level: vertices of the source GLB (V, W), faces, normals, uv, LOD0 face of each"""
    T = np.load(W / f'{k}.npz')[f'tris_{LV[k][0]}']; from skin import load, acc; d, B = load(W / ('near.glb' if k == 'LOD1' else 'one.glb')); o = []
    for i, p in enumerate(d['meshes'][0]['primitives']): a = p['attributes']; w = np.zeros((d['accessors'][a['POSITION']]['count'], WT.shape[1])); np.add.at(w, (np.arange(len(w))[:, None], acc(d, B, a['JOINTS_0']).astype(int)), acc(d, B, a['WEIGHTS_0']).astype(float)); t = T[T[:, 0] == i]; o.append((acc(d, B, a['POSITION']).astype(float) @ C, t[:, 1:4], acc(d, B, a['NORMAL']).astype(float) @ C, acc(d, B, a['TEXCOORD_0']).astype(float), w, t[:, 4]))
    return o
FIT = set(os.environ.get('LODFIT', 'LOD1,LOD2,LOD3').split(',')); NOFIT = ('belly', 'under', 'studs', 'buckle')
LIFT = {'LOD1': dict(bands=.0015), 'LOD2': dict(bands=.0035)}; LIFT = json.loads(os.environ['LODLIFT']) if 'LODLIFT' in os.environ else LIFT
def lift(k, U, inv, f, part):
    """the bands round the legs lie a few mm on the cloth: they are raised, or the coarse cloth swallows them in places and they look broken"""
    m = is_('mail', 'wrap', 'thigh', 'trunks', 'scabbard', 'belly') & (sky >= .06); t = cKDTree(cen[m]); nn = nrm(np.cross(V[F[m, 1]] - V[F[m, 0]], V[F[m, 2]] - V[F[m, 0]])); O = U.copy()
    for q, h in LIFT.get(k, {}).items():
        a = f[part == PN.index(q)]
        if len(a): u = np.unique(inv[a]); O[u] += h * nrm(nn[t.query(U[u], k=8)[1]].mean(1))
    return O
def fitted(k, v, f, part):
    """levels 1 to 3 (at level 1 not the head and the hair, whose picture must not slide): every part's vertices are moved onto LOD0's surface of the same part (fit.py; what is hidden does not pull). A collapse alone keeps LOD0's vertices and cuts every corner, so the body shrinks. Vertices that lie together stay together, the soles stay on the ground."""
    if k not in FIT: return v
    U, inv = np.unique(np.round(v, 5), axis=0, return_inverse=True); inv = inv.ravel(); M = np.zeros_like(U); n = np.zeros(len(U)); say = []
    for q in np.unique(part[:len(f)]):
        m = f[part == q]; T = V[F[(PT == q) & (sky >= .06)]]
        if PN[q] in NOFIT + (('head', 'hair') if k == 'LOD1' else ()) or len(m) < 6 or len(T) < 6: continue
        x0, x, a, b = fit.fit(v, m, T); u = np.unique(inv[m]); dd, j = cKDTree(x0).query(U[u]); assert dd.max() < 2e-5; M[u] += (x - x0)[j]; n[u] += 1; say.append(f'{PN[q]} {1000 * a:.1f}>{1000 * b:.1f}')
    M /= np.maximum(n, 1)[:, None]; low = U[:, 2] < .012; M[low, 2] = 0; o = lift(k, U + M, inv, f, part)[inv]; z0 = V[:, 2].min(); o[:, 2] = np.maximum(o[:, 2], z0); print(k, 'fitted, mm to LOD0:', ', '.join(say)); return o
LIP = [('mail', 0, 1.13, -.020, .014, 1), ('mail', 1.13, 9, .020, .014, 0), ('trunks', .95, 9, .020, .014, 1)]; LIP = json.loads(os.environ['LODLIP']) if 'LODLIP' in os.environ else LIP      # part, open edges between these heights, length of the strip, how far it goes in, 1: straight up (+) or down (-), 0: on along the cloth
def lip(v, w, f, src):
    """level 3: the open rims of the mail (hem, sleeves, neck) and of the trousers (waist) run on behind the cloth beside them: a strip of two faces per rim edge. With so few points the rims no longer meet and the sky shows through. No other face changes."""
    U, inv = np.unique(np.round(v, 5), axis=0, return_inverse=True); inv = inv.ravel(); one = np.zeros(len(U), int); one[inv] = np.arange(len(v)); nv, nw, nf, ns = [v], [w], [f], [src]; pt = PT[src]; n = len(v)
    for q, lo, hi, far_, inn, way in LIP:
        i = np.flatnonzero(pt == PN.index(q)); t = inv[f[i]]; e = {(a, b): i[j] for j, r in enumerate(t) for a, b in zip(r, np.roll(r, -1)) if a != b}; rim = [(a, b, j) for (a, b), j in e.items() if (b, a) not in e and max(U[a, 2], U[b, 2]) < hi and min(U[a, 2], U[b, 2]) > lo]
        if not rim: continue
        u = np.unique([x[:2] for x in rim]); on = {a: 0. for a in u}; no = {a: 0. for a in u}
        for a, b, j in rim:                                # on: along the cloth over the rim, no: its outer side
            m = nrm(np.cross(U[inv[f[j]]][1] - U[inv[f[j]]][0], U[inv[f[j]]][2] - U[inv[f[j]]][0])); o = nrm(np.cross(U[b] - U[a], m)); [on.__setitem__(x, on[x] + o) or no.__setitem__(x, no[x] + m) for x in (a, b)]
        c = U[u].mean(0); d = U[u] - nrm((U[u] - c) * [1, 1, 0]) * inn + [0, 0, far_] if way else np.array([U[a] + far_ * nrm(on[a]) - inn * nrm(no[a]) for a in u]); at = {a: n + j for j, a in enumerate(u)}; n += len(u); nv.append(d); nw.append(w[one[u]]); ff = np.array([t for a, b, _ in rim for t in ((one[b], one[a], at[a]), (one[b], at[a], at[b]))]); nf.append(ff); ns.append(np.repeat([x[2] for x in rim], 2)); print('lip', q, len(ff), 'faces on', len(rim), 'edges')
        ns[-1] = src[ns[-1]]
    return np.vstack(nv), np.vstack(nw), np.vstack(nf).astype(int), np.concatenate(ns)
def own_normals(v, f, part, deg=75):
    """area-weighted over faces of the same part that meet at a place and turn less than deg"""
    c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); u = nrm(c); at = {}; [at.setdefault((part[i], *np.round(v[a], 5)), []).append((i, j)) for i, t in enumerate(f) for j, a in enumerate(t)]; o = np.empty((len(f), 3, 3)); cs = np.cos(np.radians(deg))
    for q in at.values():
        for i, j in q: s = sum(c[k] for k, _ in q if u[k] @ u[i] > cs or k == i); l = np.linalg.norm(s); o[i, j] = s / l if l > 1e-14 else u[i]
    return o
def upright(n, v, f, lim=.1):
    u = nrm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])); own = own_normals(v, f, np.zeros(len(f), int)); bad = (n * u[:, None]).sum(2) < lim; n = n.copy(); n[bad] = own[bad]; return n, int(bad.sum())
# ---- the far atlases
class Cloud:
    """every texel of LOD0's finished maps with place, wanted normal and part; per part one search tree over place and direction"""
    def __init__(s):
        s.t = {}; o = {k: [] for k in 'pnfcoma'}
        for w in ('Body', 'Head'):
            r = raster.load(w); a = np.load(P / f'work/repaint/final_{w}.npz'); m = r['face'] >= 0; zz = a['z'][m].astype(float); wn = nrm(r['tu'][m] * zz[:, :1] - r['tv'][m] * zz[:, 1:2] + r['nor'][m] * zz[:, 2:]); m2 = np.indices(m.shape).sum(0)[m] % 2 == 0      # every second texel is plenty
            for k, e in zip('pnfcoma', (r['pos'][m], r['nor'][m], wn, a['col'][m], a['orm'][m], a['mask'][m], r['part'][m])): o[k].append(e[m2])
        s.o = {k: np.concatenate(e).astype('f4') for k, e in o.items()}; op = bvh.Tree(V, F).open(s.o['p'] + .0004 * s.o['n'], s.o['n'], .25, 48); s.see = op > .10
    def read(s, part, p, n):
        o = s.o
        if part not in s.t: i = np.flatnonzero(o['a'] == part); j = i[s.see[i]]; i = j if len(j) > .2 * len(i) else i; s.t[part] = (i, cKDTree(np.c_[o['p'][i], o['n'][i] * .012]))
        i, t = s.t[part]; d, k = t.query(np.c_[p, n * .012], workers=6); return i[k], d
def unwrap(v, f, size, front, big):
    """front: faces of the face, laid flat from the front and `big` times larger -> uv (F,3,2) v down"""
    p = v[f].astype('f4').copy()
    p = p.reshape(-1, 3); idx = np.unique(np.round(p, 5), axis=0, return_inverse=True)[1].reshape(-1, 3); pos = np.unique(np.round(p, 5), axis=0)
    if front is not None and front.any(): q = np.stack([v[f[front]][..., 0] * big, 0 * v[f[front]][..., 0] - 3, v[f[front]][..., 2] * big], -1).reshape(-1, 3); u_, i_ = np.unique(np.round(q, 5), axis=0, return_inverse=True); idx[front] = i_.reshape(-1, 3) + len(pos); pos = np.vstack([pos, u_])
    A = xatlas.Atlas(); A.add_mesh(pos.astype('f4'), idx.astype('u4')); co = xatlas.ChartOptions(); co.max_cost = 9. if size > 300 else 18.; co.normal_deviation_weight = .8; co.max_iterations = 4; po = xatlas.PackOptions(); po.resolution = size; po.padding = 3 if size > 300 else 1; po.bruteForce = True; po.create_image = False
    lo, hi = 20., 8000.                                    # the largest scale that still fits one picture
    for _ in range(12):
        po.texels_per_unit = (lo * hi) ** .5; A = xatlas.Atlas(); A.add_mesh(pos.astype('f4'), idx.astype('u4')); A.generate(chart_options=co, pack_options=po); ok = A.atlas_count == 1 and max(A.width, A.height) <= size
        if ok: lo = po.texels_per_unit; best = (A[0], A.width, A.height, A.chart_count)
        else: hi = po.texels_per_unit
    (vm, ix, uv), w, h, n = best; print('charts', n, 'texels per m', round(lo), 'picture', w, h); assert (vm[ix] == idx).all() or len(ix) == len(idx); return uv[ix] * [w, h] / size
def bake(k, name, size, v, f, n, uv, part, cloud, front, folder, flat=0.):
    """fills <folder>/<name>_{basecolor,normal,orm,region_mask}.png"""
    ss = 4 if size <= 512 else 2; S = size * ss; col, orm, nz = (np.zeros((S, S, 3), 'f4') for _ in range(3)); mask = np.zeros((S, S), 'f4'); own = np.zeros((S, S), bool); R_, C_, T_, B_ = [], [], [], []
    for i, r, c, b in raster.tris2d(uv * S, S, S, .02): b = np.clip(b, 0, 1); R_.append(r); C_.append(c); T_.append(np.full(len(r), i)); B_.append(b / b.sum(1)[:, None])
    r, c, t, b = map(np.concatenate, (R_, C_, T_, B_)); X = (b[..., None] * v[f[t]]).sum(1); M = nrm((b[..., None] * n[t]).sum(1)); own[r, c] = 1; want = M.copy(); o = cloud.o; far = np.zeros(len(t))
    for p in np.unique(part[t]):
        m = part[t] == p
        i, d = cloud.read(p, X[m], M[m]); far[m] = d; col[r[m], c[m]] = o['c'][i]; orm[r[m], c[m]] = o['o'][i]; mask[r[m], c[m]] = o['m'][i].reshape(len(i), -1)[:, 0]; want[m] = o['f'][i]
    for q in PAINTED.get(k, ()):
        j = PN.index(q); T = bvh.Tree(V, F[PT == j]); d, h, _ = T.trace(X + .014 * M, -M, .022, 1); m = np.flatnonzero(h >= 0)
        if not len(m): continue
        i, _ = cloud.read(j, X[m] + (.014 - d[m])[:, None] * M[m], M[m]); col[r[m], c[m]] = o['c'][i]; orm[r[m], c[m]] = o['o'][i]; mask[r[m], c[m]] = o['m'][i].reshape(len(i), -1)[:, 0]; print(k, name, q, 'painted on', len(m), 'texels')
    if front is not None and front.any():                  # the face: straight from the front, frontmost skin first
        tr = bvh.Tree(V, F[is_('head')]); m = np.flatnonzero(front[t]); d, h, w_ = tr.trace(np.c_[X[m, 0], np.full(len(m), -.4), X[m, 2]], np.tile([0, 1., 0], (len(m), 1)), 1., 0); g_ = h >= 0; m = m[g_]; hit = np.c_[X[m, 0], -.4 + d[g_], X[m, 2]]; ii = np.flatnonzero(o['a'] == PN.index('head')); ii = ii[(o['p'][ii, 2] > 1.38) & (o['p'][ii, 1] < 0)]; e, j = cKDTree(o['p'][ii]).query(hit, workers=6); j = ii[j]; col[r[m], c[m]] = o['c'][j]; orm[r[m], c[m]] = o['o'][j]; want[m] = o['f'][j]; print('face from the front', len(m), 'texels, away', round(float(np.percentile(e, 95) * 1000), 2), 'mm')
    d3 = np.zeros((S, S, 3)); order = np.argsort(t, kind='stable'); r, c, t, X, M, want = (a[order] for a in (r, c, t, X, M, want)); cut = np.flatnonzero(np.diff(t)) + 1
    for j in np.split(np.arange(len(t)), cut):
        i = t[j[0]]; tu, tv = raster.frame(v[f[i]], uv[i], M[j]); A = np.stack([tu, -tv, M[j]], -1).astype(float); bad = np.abs(np.linalg.det(A)) < 1e-6; A[bad] = np.eye(3); q = np.linalg.solve(A, want[j][..., None])[..., 0]; q[bad] = [0, 0, 1]; q[:, 2] = np.maximum(q[:, 2], .25); q = nrm(q); fl = flat; d3[r[j], c[j]] = nrm(q * (1 - fl) + np.array([0, 0, 1.]) * fl)
    near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); box = lambda a: a[near].reshape(size, ss, size, ss, -1).mean((1, 3)); out = lambda a, s: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(folder / f'{name}_{s}.png'); out(box(col), 'basecolor'); out(box(orm), 'orm'); out(nrm(box(d3)) * .5 + .5, 'normal'); mk = box(mask)[..., 0]; Image.merge('RGBA', [Image.fromarray((np.clip(mk, 0, 1) * 255 + .5).astype('u1')), *[Image.new('L', (size, size))] * 3]).save(folder / f'{name}_region_mask.png')
    print(k, name, size, 'px, used', round(float(own.mean()), 2), 'read from', round(float(np.median(far) * 1000), 1), 'mm, 99 %', round(float(np.percentile(far, 99) * 1000), 1), 'mm')
def main():
    names = [k for k in LV if k in sys.argv[1:] or not (W / f'{k}.npz').exists()]
    if names: collapse(names)
    G = build(None); maps = P / 'work/maps'; mt = [p['material'] for p in G.d['meshes'][0]['primitives']]; made = {}; cloud = Cloud(); (W / 'maps').mkdir(exist_ok=True); say = lambda k, pr: print(k, sum(G.d['accessors'][p['indices']]['count'] // 3 for p in pr), 'triangles', sum(G.d['accessors'][p['attributes']['POSITION']]['count'] for p in pr), 'vertices'); pr = []
    L1 = got('LOD1'); o = np.cumsum([0] + [len(x[0]) for x in L1]); vv = np.vstack([x[0] for x in L1]); ff = np.vstack([x[1] + a for x, a in zip(L1, o)]).astype(int); pp = PT[np.concatenate([x[5] + a for x, a in zip(L1, (0, int((~HEADF).sum())))])]; vv = fitted('LOD1', vv, ff, pp)
    for i, (v, f, n, u, w, _) in enumerate(L1): v = vv[o[i]:o[i + 1]]; c, b = upright(n[f], v, f); print('LOD1 normals turned', b); pr.append(G.prim(v, f, c, u[f], mt[i], w))
    made['LOD1'] = pr; say('LOD1', pr)
    for k, sb, sh, big in (('LOD2', 1024, 512, 1.8), ('LOD3', 256, 256, 2.0)):
        (v, f, _, _, w, src), = got(k); pt = PT[src]; v = fitted(k, v, f, pt); n0 = len(f); v, w, f, src = lip(v, w, f, src) if k == 'LOD3' else (v, w, f, src); pt = PT[src]; hd = HEADF[src]; mid = v[f].mean(1); n = own_normals(v, f, pt); n[:n0] = own_normals(v, f[:n0], pt[:n0]); fu = nrm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])); pr = []; l = k[-1]
        for a, size, stem, mat in ((~hd, sb, f'm222_far{l}', 'M222Far' + l), (hd, sh, f'm222_head_far{l}', 'M222HeadFar' + l)):
            front = (pt[a] == PN.index('head')) & (fu[a][:, 1] < -.30) & (np.abs(mid[a][:, 0]) < .066) & (mid[a][:, 2] > 1.425) if stem.startswith('m222_head') else None; uv = unwrap(v, f[a], size, front, big); bake(k, stem, size, v, f[a], n[a], uv, pt[a], cloud, front, W / 'maps', .25 if k == 'LOD3' else 0.); pr.append(G.prim(v, f[a], n[a], uv, G.mat(mat, W / 'maps', stem), w))
        made[k] = pr; say(k, pr)
    M = G.d['meshes']; lods = []; shadow = []
    for k in ('LOD1', 'LOD2', 'LOD3'): lods.append(len(M)); M.append(dict(name=f'Soldier_{k}', primitives=made[k]))
    ms = len(G.d['materials']); G.d['materials'].append(dict(name='M222Shadow', doubleSided=True, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=1)))
    for k, nm in (('S0', 'Soldier_Shadow'), ('S1', 'Soldier_LOD1_Shadow'), ('S2', 'Soldier_LOD2_Shadow'), ('S3', 'Soldier_LOD3_Shadow')):      # position and weights only
        (v, f, _, _, w, _), = got(k); p = G.prim(v, f, np.tile([0, 0, 1.], (len(f), 3, 1)), np.zeros((len(f), 3, 2)), ms, w); [p['attributes'].pop(x) for x in ('NORMAL', 'TEXCOORD_0')]; shadow.append(len(M)); M.append(dict(name=nm, primitives=[p])); say(nm, [p])
    M[0]['extras'] = dict(openyamm_lods=lods, openyamm_shadow_lods=shadow); G.write(W / 'built.glb'); r = None
    for s in ('Body', 'Head'):
        q = json.load(open(maps / f'ramps_{s}.json')); b = q['materials'][0]; stem = 'm222' if s == 'Body' else 'm222_head'; b['mask'] = str(maps / f'{stem}_region_mask.png'); q['materials'] += [{**b, 'base': b['base'] + f'Far{l}', 'prefix': b['base'] + f'Far{l}', 'mask': str(W / f'maps/{stem}_far{l}_region_mask.png')} for l in '23']
        if r is None: r = q
        else: r['materials'] += q['materials']
    (W / 'ramps.json').write_text(json.dumps(r)); (P / 'export').mkdir(exist_ok=True); subprocess.run(['python3', '-B', P.parent / 'claude_shared/region_variants.py', W / 'built.glb', os.environ.get('LODOUT', P / 'export/mm7_m222.glb'), W / 'ramps.json'], check=True)
if __name__ == '__main__': main()
