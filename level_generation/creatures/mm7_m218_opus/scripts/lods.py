"""lods.py [level ...]: work/frozen + work/maps -> export/mm7_m218.glb with LOD1 to LOD3, four shadow meshes and the three tiers (run with lod_repair_claude/venv/bin/python, it has xatlas).
Bodies: collapse of LOD0 by qem.py (cost over poses of all clips). LOD1 keeps LOD0's UVs and maps (the ring where head and body meet is locked). LOD2 and LOD3 are collapsed as one mesh without regard to UVs, take normals of their
own and get two small atlases (body; head with leaves), every texel read from the nearest LOD0 texel of the SAME part that faces the same way and is not covered; the front of the face is one flat chart read from the front.
Leaves: never collapsed; a chosen share of the LOD0 leaves, each made larger about its middle, so the bush keeps its outline. Given level names are collapsed again (else those that are missing)."""
import os, subprocess, sys; from pathlib import Path
import numpy as np, xatlas
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import bvh, raster
from export import *
W = P / os.environ.get('LODW', 'work/lod'); W.mkdir(parents=True, exist_ok=True); VPY = P.parent / 'claude_shared/gltf_venv/bin/python'; g = np.load(P / 'work/frozen/rig.npz'); PN = [str(x) for x in g['parts']]; Q = {s: dict(np.load(P / f'work/frozen/geo_{s}.npz')) for s in ('Body', 'Head')}; V, WT = g['V'], g['W']; TW = PN.index('twigs')
# ---- all faces of LOD0 but the leaves, body first
sets = [(s, np.flatnonzero(Q[s]['part'] != TW)) for s in ('Body', 'Head')]; F = np.vstack([Q[s]['f'][m] for s, m in sets]); N = np.vstack([Q[s]['n'][m] for s, m in sets]); UV = np.vstack([Q[s]['uv'][m] * [1, -1] + [0, 1] for s, m in sets]); PT = np.concatenate([Q[s]['part'][m] for s, m in sets]); HEADF = np.concatenate([np.full(len(m), s == 'Head') for s, m in sets]); lab = np.array(PN)[PT]; cen = V[F].mean(1); x, y, z = cen.T; is_ = lambda *n: np.isin(lab, n)
fn = nrm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])); sky = bvh.Tree(V, F).open(cen + .0004 * fn, fn, .25, 128)
eye = is_('skin') & HEADF & (np.linalg.norm(np.stack([np.abs(x) - .031, z - 1.573], -1) / [.017, .011], axis=1) < 1.25) & (y < -.05); face = is_('skin') & HEADF & (y < -.045) & (z > 1.455) & (z < 1.62) & (np.abs(x) < .058); hand = is_('skin') & (np.abs(x) > .47) & (z < 1.0); foot = is_('skin') & (z < .10); ear = is_('skin') & HEADF & (np.abs(x) > .07)
def vines():
    """skin faces of LOD0 with green or yellow paint on them, read at seven places of the finished map"""
    o = np.zeros(len(F), bool)
    for w, m in (('Body', ~HEADF), ('Head', HEADF)): c = np.load(P / f'work/repaint/final_{w}.npz')['col']; n = c.shape[0]; b = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4], [1, 1, .1], [1, .1, 1], [.1, 1, 1]], float); b /= b.sum(1)[:, None]; u = np.clip(np.einsum('sk,fkc->fsc', b, UV[m]) * n, 0, n - 1).astype(int); q = c[u[..., 1], u[..., 0]]; o[m] = (q[..., 1] > q[..., 0] * 1.02).any(1)
    return o & is_('skin')
def weights(k):
    far = k in ('LOD2', 'LOD3', 'S2', 'S3'); w = np.ones(len(F)); w[face] = 6; w[eye] = 16 if not far else 10; w[hand] = 4; w[foot] = 2; w[ear] = 5; w[is_('hair')] = 3; w[is_('band')] = 12; w[is_('hair') & (np.abs(z - 1.62) < .02) & (y < -.03)] = 9; w[is_('belt')] = 2; w[is_('cloth')] = 2.5; w[is_('strap', 'stick')] = 3; w[is_('stalks')] = .6
    if far: w[ear] = 14; w[is_('hair')] = 5; w[is_('stick')] = 12; w[is_('strap')] = 6; w[is_('sheath')] = 5; w[is_('cloth')] = 3.5; w[is_('belt', 'band')] = 4; w[is_('mount', 'gem')] = 1.5; w[hand] = 5
    if k == 'LOD1' and 'LODVINES' in os.environ: w[vines()] *= float(os.environ['LODVINES'])      # painted vines may not slide on the skin (work/reduce)
    if k in os.environ.get('LODHOLD', '').split(','): w[is_('hair', 'band', 'gem') | face | eye | ear | hand] *= 4      # small parts that show first keep their triangles
    w[sky < .06] *= .12; return w
LV = {'LOD1': (5000, ()), 'LOD2': (2030, ('stalks', 'mount', 'knife')), 'LOD3': (1130, ('stalks', 'mount', 'knife')), 'S0': (1500, ('stalks', 'mount', 'knife', 'gem', 'band')), 'S2': (800, ('stalks', 'mount', 'knife', 'gem', 'band')), 'S3': (460, ('stalks', 'mount', 'knife', 'gem', 'band', 'strap'))}
OPT = {'LOD1': ['--wuv', '.35'], 'LOD2': ['--nouv', '--flip', '.2', '--wuv', '0', '--wn', '.01'], 'LOD3': ['--nouv', '--flip', '.1', '--wuv', '0', '--wn', '.004'], **{k: ['--nouv', '--flip', '-.2', '--wuv', '0', '--wn', '0'] for k in ('S0', 'S2', 'S3')}}; LEAVES = {'LOD1': (440, 1.24), 'LOD2': (232, 1.70), 'LOD3': (128, 2.15), 'S0': (120, 2.2), 'S2': (80, 2.5), 'S3': (52, 3.0)}
if 'LODSET' in os.environ:                               # other budgets: {level: [faces without leaves, leaf triangles, their size]} (work/reduce)
    import json; [(LV.__setitem__(k, (n, LV[k][1])), LEAVES.__setitem__(k, (l, s))) for k, (n, l, s) in json.loads(os.environ['LODSET']).items()]
def collapse(names):
    """two inputs: near.glb with LOD0's two primitives, one.glb with everything in one primitive (no seam at the neck)"""
    d0 = skeleton_glb(); near = [d0.prim(V, F[~HEADF], N[~HEADF], UV[~HEADF], 0, WT), d0.prim(V, F[HEADF], N[HEADF], UV[HEADF], 0, WT)]; d0.d['meshes'][0]['primitives'] = near; d0.write(W / 'near.glb'); d1 = skeleton_glb(); d1.d['meshes'][0]['primitives'] = [d1.prim(V, F, N, UV, 0, WT)]; d1.write(W / 'one.glb'); job = []
    nb, nh = V[np.unique(F[~HEADF])], V[np.unique(F[HEADF])]; ring = nb[cKDTree(nh).query(nb)[0] < 1e-6]; at = cKDTree(ring).query(V[F])[0] < 1e-6; lock = at.sum(1) >= 2; print('neck ring', len(ring), 'vertices, faces held', int(lock.sum()))
    for k in names: n, gone = LV[k]; np.savez(W / f'{k}_w.npz', w=weights(k), lock=lock if k == 'LOD1' else np.zeros(len(F), bool), drop=is_(*gone), free=np.zeros(len(F), bool), **(dict(stay=HEADF | is_('hair', 'band') | hand, stayat=2030) if k == 'LOD2' and 'LODSTAY' in os.environ else {})); job.append(subprocess.Popen([VPY, '-W', 'ignore', '-B', P / 'scripts/qem.py', W / ('near.glb' if k == 'LOD1' else 'one.glb'), 'Elf', W / f'{k}.npz', f'2030,{n}' if k == 'LOD2' and 'LODSTAY' in os.environ else str(n), '--weights', W / f'{k}_w.npz', *OPT[k]], env={**os.environ, 'OPENBLAS_NUM_THREADS': '1', 'OMP_NUM_THREADS': '1'}))
    assert not any([j.wait() for j in job])
    if 'LOD1' in names and 'LODHEAD' in os.environ:       # LOD1's head as in that folder (same near.glb, the neck ring is locked in both), only the body collapsed again
        a = np.load(P / os.environ['LODHEAD'] / 'LOD1.npz')['tris_5000']; n = f"tris_{LV['LOD1'][0]}"; b = np.load(W / 'LOD1.npz')[n]; np.savez(W / 'LOD1.npz', **{n: np.vstack([b[b[:, 0] == 0], a[a[:, 0] == 1]])}); print('LOD1 body', int((b[:, 0] == 0).sum()), 'head kept', int((a[:, 0] == 1).sum()))
def leaves(k):
    """(V, F, uv, n, W, slot): the k-th level's leaves; two triangles each, rows of V are new"""
    n, s = LEAVES[k]; h = Q['Head']; m = np.flatnonzero(h['part'] == TW); f, u, nn = h['f'][m].reshape(-1, 6), h['uv'][m].reshape(-1, 6, 2) * [1, -1] + [0, 1], h['n'][m].reshape(-1, 6, 3); c = V[f].mean(1); L = len(f); n //= 2; pick = []
    for sg in (-1, 1):                                     # evenly spread: farthest points first, but start at the tip of the bush
        a = np.flatnonzero(np.sign(c[:, 0]) == sg); p = [a[c[a, 2].argmax()]]; d = np.linalg.norm(c[a] - c[p[0]], axis=1)
        while len(p) < n // 2: j = d.argmax(); p.append(a[j]); d = np.minimum(d, np.linalg.norm(c[a] - c[a[j]], axis=1))
        pick += p
    v = V[f[pick]]; mid = v.mean(1, keepdims=True); core = np.stack([np.sign(mid[..., 0]) * .093, 0 * mid[..., 0], mid[..., 2]], -1); at = core + (mid - core) * (1 - .10 * (s - 1)); at[..., 2] -= .006 * (s - 1); v = at + (v - mid) * s; q = u[pick]; first = u[:16].reshape(16, -1); slot = cKDTree(first).query(q.reshape(len(q), -1)); assert slot[0].max() < 1e-6; w = WT[f[pick]].reshape(-1, WT.shape[1]); return v.reshape(-1, 3), np.arange(6 * len(pick)).reshape(-1, 3), q.reshape(-1, 3, 2), nn[pick].reshape(-1, 3, 3), w, np.repeat(slot[1], 2)
def got(k):
    """the collapsed level: vertices of the source GLB (V, W), faces, normals, uv, LOD0 face of each"""
    T = np.load(W / f'{k}.npz')[f'tris_{LV[k][0]}']; from skin import load, acc; d, B = load(W / ('near.glb' if k == 'LOD1' else 'one.glb')); o = []
    for i, p in enumerate(d['meshes'][0]['primitives']): a = p['attributes']; w = np.zeros((d['accessors'][a['POSITION']]['count'], WT.shape[1])); np.add.at(w, (np.arange(len(w))[:, None], acc(d, B, a['JOINTS_0']).astype(int)), acc(d, B, a['WEIGHTS_0']).astype(float)); t = T[T[:, 0] == i]; o.append((acc(d, B, a['POSITION']).astype(float) @ C, t[:, 1:4], acc(d, B, a['NORMAL']).astype(float) @ C, acc(d, B, a['TEXCOORD_0']).astype(float), w, t[:, 4]))
    return o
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
            r = raster.load(w); a = np.load(P / f'work/repaint/final_{w}.npz'); m = r['face'] >= 0; m &= r['part'] != TW; zz = a['z'][m].astype(float); wn = nrm(r['tu'][m] * zz[:, :1] - r['tv'][m] * zz[:, 1:2] + r['nor'][m] * zz[:, 2:]); m2 = np.indices(m.shape).sum(0)[m] % 2 == 0      # every second texel is plenty
            for k, e in zip('pnfcoma', (r['pos'][m], r['nor'][m], wn, a['col'][m], a['orm'][m], a['mask'][m], r['part'][m])): o[k].append(e[m2])
        s.o = {k: np.concatenate(e).astype('f4') for k, e in o.items()}; op = bvh.Tree(V, F).open(s.o['p'] + .0004 * s.o['n'], s.o['n'], .25, 48); s.see = op > .10
    def read(s, part, p, n):
        o = s.o
        if part not in s.t: i = np.flatnonzero(o['a'] == part); j = i[s.see[i]]; i = j if len(j) > .2 * len(i) else i; s.t[part] = (i, cKDTree(np.c_[o['p'][i], o['n'][i] * .012]))
        i, t = s.t[part]; d, k = t.query(np.c_[p, n * .012], workers=6); return i[k], d
def unwrap(v, f, size, front, big, leaf=None):
    """front: faces of the face, laid flat from the front and `big` times larger; leaf: (16 triangles pairs) flat kites -> uv (F,3,2) v down"""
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
def bake(k, name, size, v, f, n, uv, part, cloud, front, leaf_uv, folder, flat=0.):
    """fills <folder>/<name>_{basecolor,normal,orm,region_mask}.png; part < 0: a painted leaf, read by its LOD0 uv"""
    ss = 4 if size <= 512 else 2; S = size * ss; col, orm, nz = (np.zeros((S, S, 3), 'f4') for _ in range(3)); mask = np.zeros((S, S), 'f4'); own = np.zeros((S, S), bool); R_, C_, T_, B_ = [], [], [], []
    for i, r, c, b in raster.tris2d(uv * S, S, S, .02): b = np.clip(b, 0, 1); R_.append(r); C_.append(c); T_.append(np.full(len(r), i)); B_.append(b / b.sum(1)[:, None])
    r, c, t, b = map(np.concatenate, (R_, C_, T_, B_)); X = (b[..., None] * v[f[t]]).sum(1); M = nrm((b[..., None] * n[t]).sum(1)); own[r, c] = 1; want = M.copy(); o = cloud.o; far = np.zeros(len(t))
    for p in np.unique(part[t]):
        m = part[t] == p
        if p < 0:
            u = (b[m][..., None] * leaf_uv[t[m]]).sum(1) * 2048; q = np.load(P / 'work/repaint/final_Head.npz'); a = tuple(np.clip(u[:, ::-1], 0, 2047).astype(int).T); col[r[m], c[m]] = q['col'][a]; orm[r[m], c[m]] = q['orm'][a]; continue
        i, d = cloud.read(p, X[m], M[m]); far[m] = d; col[r[m], c[m]] = o['c'][i]; orm[r[m], c[m]] = o['o'][i]; mask[r[m], c[m]] = o['m'][i].reshape(len(i), -1)[:, 0]; want[m] = o['f'][i]
    if front is not None and front.any():                  # the face: straight from the front, frontmost skin first
        tr = bvh.Tree(V, F[is_('skin') & HEADF]); m = np.flatnonzero(front[t]); d, h, w_ = tr.trace(np.c_[X[m, 0], np.full(len(m), -.4), X[m, 2]], np.tile([0, 1., 0], (len(m), 1)), 1., 0); g_ = h >= 0; m = m[g_]; hit = np.c_[X[m, 0], -.4 + d[g_], X[m, 2]]; ii = np.flatnonzero(o['a'] == PN.index('skin')); ii = ii[(o['p'][ii, 2] > 1.42) & (o['p'][ii, 1] < 0)]; e, j = cKDTree(o['p'][ii]).query(hit, workers=6); j = ii[j]; col[r[m], c[m]] = o['c'][j]; orm[r[m], c[m]] = o['o'][j]; want[m] = o['f'][j]; print('face from the front', len(m), 'texels, away', round(float(np.percentile(e, 95) * 1000), 2), 'mm')
    d3 = np.zeros((S, S, 3)); order = np.argsort(t, kind='stable'); r, c, t, X, M, want = (a[order] for a in (r, c, t, X, M, want)); cut = np.flatnonzero(np.diff(t)) + 1
    for j in np.split(np.arange(len(t)), cut):
        i = t[j[0]]; tu, tv = raster.frame(v[f[i]], uv[i], M[j]); A = np.stack([tu, -tv, M[j]], -1).astype(float); bad = np.abs(np.linalg.det(A)) < 1e-6; A[bad] = np.eye(3); q = np.linalg.solve(A, want[j][..., None])[..., 0]; q[bad] = [0, 0, 1]; q[:, 2] = np.maximum(q[:, 2], .25); q = nrm(q); fl = np.where(part[i] < 0, 1, flat); d3[r[j], c[j]] = nrm(q * (1 - fl) + np.array([0, 0, 1.]) * fl)
    near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); box = lambda a: a[near].reshape(size, ss, size, ss, -1).mean((1, 3)); out = lambda a, s: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(folder / f'{name}_{s}.png'); out(box(col), 'basecolor'); out(box(orm), 'orm'); out(nrm(box(d3)) * .5 + .5, 'normal'); mk = box(mask)[..., 0]; Image.merge('RGBA', [Image.fromarray((np.clip(mk, 0, 1) * 255 + .5).astype('u1')), *[Image.new('L', (size, size))] * 3]).save(folder / f'{name}_region_mask.png')
    print(k, name, size, 'px, used', round(float(own.mean()), 2), 'read from', round(float(np.median(far) * 1000), 1), 'mm, 99 %', round(float(np.percentile(far, 99) * 1000), 1), 'mm')
def main():
    names = [k for k in LV if k in sys.argv[1:] or not (W / f'{k}.npz').exists()]
    if names: collapse(names)
    G = build(None); maps = P / 'work/maps'; mt = [p['material'] for p in G.d['meshes'][0]['primitives']]; made = {}; cloud = Cloud(); (W / 'maps').mkdir(exist_ok=True); say = lambda k, pr: print(k, sum(G.d['accessors'][p['indices']]['count'] // 3 for p in pr), 'triangles', sum(G.d['accessors'][p['attributes']['POSITION']]['count'] for p in pr), 'vertices')
    pr = []
    for i, (v, f, n, u, w, _) in enumerate(got('LOD1')): c, b = upright(n[f], v, f); print('LOD1 normals turned', b); pr.append(G.prim(v, f, c, u[f], mt[i], w))
    v, f, u, n, w, _ = leaves('LOD1'); pr.append(G.prim(v, f, n, u, mt[2], w)); made['LOD1'] = pr; say('LOD1', pr)
    for k, sb, sh, big in (('LOD2', 1024, 512, 1.7), ('LOD3', 256, 256, 1.9)):
        (v, f, _, _, w, src), = got(k); pt = PT[src]; hd = np.isin(np.array(PN)[pt], ['hair', 'band']) | HEADF[src] & (v[f].mean(1)[:, 2] > 1.44); n = own_normals(v, f, pt); mid = v[f].mean(1); fu = nrm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])); lv, lf, lu, ln, lw, slot = leaves(k); pr = []; l = k[-1]
        a = ~hd; uv = unwrap(v, f[a], sb, None, 1); bake(k, f'm218_far{l}', sb, v, f[a], n[a], uv, pt[a], cloud, None, None, W / 'maps', .25 if k == 'LOD3' else 0.); m0 = G.mat('M218Far' + l, W / 'maps', f'm218_far{l}'); pr.append(G.prim(v, f[a], n[a], uv, m0, w))
        a = hd; ff = f[a]; front = (pt[a] == PN.index('skin')) & (fu[a][:, 1] < -.30) & (np.abs(mid[a][:, 0]) < .068) & (mid[a][:, 2] > 1.452)
        first = [np.flatnonzero(slot == s)[:2] for s in np.unique(slot)]; kites = np.concatenate(first); base = len(v); allv = np.vstack([v, lv + np.array([0, 5., 0])]); allf = np.vstack([ff, lf[kites] + base]); alln = np.vstack([n[a], ln[kites]]); allp = np.r_[pt[a], np.full(len(kites), -1)]; luv = np.vstack([np.zeros((len(ff), 3, 2)), lu[kites]]); vv = allv.copy(); K_ = lf[kites] + base
        for s in range(0, len(K_), 2): q = np.unique(K_[s:s + 2]); vv[q] += [0, 1. * s, 0]; vv[q] = vv[q].mean(0) + (vv[q] - vv[q].mean(0)) * .8 / LEAVES[k][1]
        uv = unwrap(vv, allf, sh, np.r_[front, np.zeros(len(kites), bool)], big); bake(k, f'm218_head_far{l}', sh, allv, allf, alln, uv, allp, cloud, np.r_[front, np.zeros(len(kites), bool)], luv, W / 'maps', .5 if k == 'LOD3' else 0.); m1 = G.mat('M218HeadFar' + l, W / 'maps', f'm218_head_far{l}'); m2 = G.mat('M218LeavesFar' + l, W / 'maps', f'm218_head_far{l}', two=True); pr.append(G.prim(v, ff, n[a], uv[:len(ff)], m1, w)); at = {s: len(ff) + 2 * i for i, s in enumerate(np.unique(slot))}; pr.append(G.prim(lv, lf, ln, np.stack([uv[at[s] + i % 2] for i, s in enumerate(slot)]), m2, lw)); made[k] = pr; say(k, pr)
    M = G.d['meshes']; lods = []
    for k in ('LOD1', 'LOD2', 'LOD3'): lods.append(len(M)); M.append(dict(name=f'Elf_{k}', primitives=made[k]))
    shadow = []
    for k, nm in (('S0', 'Elf_Shadow'), ('S0', 'Elf_LOD1_Shadow'), ('S2', 'Elf_LOD2_Shadow'), ('S3', 'Elf_LOD3_Shadow')):      # position and weights only, one two-sided primitive
        (v, f, _, _, w, _), = got(k); lv, lf, _, _, lw, _ = leaves(k); vv = np.vstack([v, lv]); ww = np.vstack([w, lw]); ff = np.vstack([f, lf + len(v)]); p = G.prim(vv, ff, np.tile([0, 0, 1.], (len(ff), 3, 1)), np.zeros((len(ff), 3, 2)), mt[2], ww); [p['attributes'].pop(x) for x in ('NORMAL', 'TEXCOORD_0')]; shadow.append(len(M)); M.append(dict(name=nm, primitives=[p])); say(nm, [p])
    M[0]['extras'] = dict(openyamm_lods=lods, openyamm_shadow_lods=shadow); G.write(W / 'built.glb'); import json; r = json.load(open(maps / 'ramps.json')); r['materials'][0]['mask'] = str(maps / 'm218_region_mask.png'); r['materials'] += [{**r['materials'][0], 'base': f'M218Far{l}', 'prefix': f'M218Far{l}', 'mask': str(W / f'maps/m218_far{l}_region_mask.png')} for l in '23']; (W / 'ramps.json').write_text(json.dumps(r)); (P / 'export').mkdir(exist_ok=True); subprocess.run(['python3', '-B', P.parent / 'claude_shared/region_variants.py', W / 'built.glb', os.environ.get('LODOUT', P / 'export/mm7_m218.glb'), W / 'ramps.json'], check=True)
if __name__ == '__main__': main()
