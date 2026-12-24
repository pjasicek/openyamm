"""Step 6: lods.py [shape]: LOD1, LOD2 and LOD3 made here, part by part. Run with lod_repair_claude/venv/bin/python. Reads work/rig.npz, clips.npz, geo_*.npz, maps/. Writes work/lod/lod<N>.npz
(v = rig vertex or own position, corners' uv and normals, part) and, for LOD2 and LOD3, one set of maps of their own (work/lod/far<N>_*.png: body and head share one material and one region mask).
Every part has its own triangle budget (BUDGET). A collapse is judged over poses of all clips (posed.py), so knees, elbows and the coat's hem keep their rows. LOD1 keeps LOD0's texture coordinates:
vertices on a cut of the layout only move along the cut. `shape` stops before the texture transfer."""
import json, os, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]
import posed
from transfer_textures import closest_on_triangles, frame, normalize, rasterize, sample
g = dict(np.load(P / 'work/rig.npz')); c = dict(np.load(P / 'work/clips.npz')); NM = [str(x) for x in g['parts']]; V, F, W, PT = g['v'].astype(float), g['f'], g['w'], g['part']; OUT = Path(os.environ.get('LOD_DIR', P / 'work/lod')); OUT.mkdir(exist_ok=True)      # LOD_DIR: another folder, for the reduction
EZ = float(np.load(P / 'work/rig.npz')['v'][np.isin(np.load(P / 'work/rig.npz')['part'], [i for i, n in enumerate(np.load(P / 'work/rig.npz')['parts']) if str(n).startswith('Eye')])][:, 2].mean())
# part: triangles in LOD1, LOD2, LOD3 (0: left out)
BUDGET = {'Skin': (800, 330, 162), 'Eye': (34, 14, 8), 'Tunic': (700, 330, 226), 'Boot': (360, 124, 70), 'Sole': (70, 30, 16), 'Thighs': (110, 48, 26), 'Gorget': (280, 110, 56), 'Hand': (270, 92, 46), 'Cuff': (120, 44, 22), 'Helmet': (260, 110, 60),
          'Mail': (160, 70, 36), 'Coif': (180, 80, 44), 'Pauldron': (140, 60, 36), 'Knobs': (60, 20, 0), 'Quiver': (130, 56, 30), 'Arrows': (72, 36, 18), 'Fletching': (72, 36, 36), 'Belt': (90, 44, 24), 'Buckle': (50, 20, 10), 'Strap': (70, 40, 24),
          'Horn': (72, 52, 34), 'Socket': (44, 16, 8), 'Spike': (36, 24, 14), 'SpikeBase': (36, 16, 8), 'Stud': (12, 6, 0), 'String': (12, 8, 6)}
LINED = {}; HEAD = ('Skin', 'Eye.L', 'Eye.R')
HOLD = {'Tunic': 6., 'Skin': 1.5, 'Boot': 2., 'Hand': .5, 'Coif': 4., 'Gorget': 4., 'Cuff': 3., 'Mail': 3.}      # weight of the open borders
fam = lambda n: n.split('.')[0]
for k_, v_ in json.loads(next((a[7:] for a in sys.argv if a.startswith('budget=')), '{}')).items(): BUDGET[k_] = tuple(v_)
def cross2(a, b): return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]


G = {}
for s in ('Body', 'Head'):
    q = np.load(P / f'work/geo_{s}.npz')
    for p in np.unique(q['part']): k = q['part'] == p; G[NM[p]] = dict(ri=q['ri'][k], uv=q['uv'][k] * [1, -1] + [0, 1], n=q['n'][k], set=s)


def poses(v, w):
    """positions of the vertices in poses of every clip, the rest pose first"""
    X = [v]
    for n, k in (('Standing', 1), ('Walking', 4), ('Running', 4), ('Attack', 9), ('Hit', 2), ('Fidget', 3), ('Death', 5)):
        R, p = c[n + '|R'], c[n + '|p']
        for f in np.linspace(0, len(R) - 1, k, endpoint=n in ('Death',)).astype(int): A = R[f] @ g['R'].transpose(0, 2, 1); t = p[f] - np.einsum('jab,jb->ja', A, g['pos']); X.append(np.einsum('vj,jab,vb->va', w, A, v) + w @ t)
    return np.array(X)


def build(a):
    """one part of one level: corner table of the kept triangles"""
    name, lv = a; q = G[name]; f0 = q['ri']; f = fam(name); want = BUDGET[f][lv]
    if not want: return name, None
    u, inv = np.unique(f0, return_inverse=True); v = V[u]; w = W[u].astype(float); weld, at = np.unique(np.round(v, 5), axis=0, return_inverse=True)[1:] if 0 else (None, None)
    key, idx, at = np.unique(np.round(v, 5), axis=0, return_index=True, return_inverse=True); at = at.reshape(-1); v, w = v[idx], w[idx]; fw = at[inv.reshape(-1, 3)]; ok = (fw[:, 0] != fw[:, 1]) & (fw[:, 1] != fw[:, 2]) & (fw[:, 0] != fw[:, 2]); fw = fw[ok]; uv, nn = q['uv'][ok], q['n'][ok]
    wt = np.ones(len(v))
    if f == 'Skin': fr = np.exp(-(v[:, 0] / .05) ** 2) * (v[:, 1] < -.03); wt += 6. * fr * (np.abs(v[:, 2] - EZ) < .03) + 5. * fr * (np.abs(v[:, 2] - EZ + .068) < .022) + 3. * fr * (np.abs(v[:, 2] - EZ + .035) < .03); wt *= np.where((v[:, 2] < EZ - .125) | (v[:, 1] > .0), .25, 1.)      # eyes, mouth, nose; what the mail hides counts little
    if f == 'Tunic': lo = v[:, 2].min(); wt += (6., 14., 30.)[lv] * (v[:, 2] < lo + .035)      # hem and slits: outer cloth and lining must go the same way, or the hem looks torn
    if f == 'Boot' and os.environ.get('FEET'): wt += float(os.environ['FEET']) * (v[:, 2] < .13)      # reduction of LOD1: a plain collapse blunts the toe
    X = poses(v, w); seams = []
    if lv == 0:
        e = {}
        for t in range(len(fw)):
            for k in range(3): a_, b_ = (k, (k + 1) % 3); s = sorted(((fw[t, a_], a_), (fw[t, b_], b_))); e.setdefault((int(s[0][0]), int(s[1][0])), []).append((uv[t, s[0][1]], uv[t, s[1][1]], nn[t, s[0][1]], nn[t, s[1][1]]))
        seams = [k for k, z in e.items() if len(z) != 2 or np.abs(z[0][0] - z[1][0]).max() > 1e-5 or np.abs(z[0][1] - z[1][1]).max() > 1e-5 or z[0][2] @ z[1][2] < .9 or z[0][3] @ z[1][3] < .9]; seams = [k for k in seams if len(e[k]) == 2]
    kept = fw if len(fw) <= want else posed.collapse(X, fw, want, HOLD.get(f, 1.), weight=wt, seams=seams); T = v[kept]; fn = normalize(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]))
    if lv and f == 'Skin':                                 # the kept vertices are LOD0's: so are their normals; those of the coarse faces drew bright lines over cheek and chin
        N0 = np.zeros_like(v); [np.add.at(N0, fw[:, k_], nn[:, k_]) for k_ in range(3)]; n = normalize(N0)[kept]; bad = (n * fn[:, None]).sum(2) < .05; n[bad] = np.repeat(fn[:, None], 3, 1)[bad]; return name, dict(X=v, W=w, f=kept, uv=None, n=n)
    if lv: return name, dict(X=v, W=w, f=kept, uv=None, n=smooth(v, kept, 62 if f in ('Belt', 'Cuff', 'Sole', 'Tunic', 'Gorget', 'Pauldron', 'Helmet', 'Socket') else 80))
    # texture coordinates and normals: from LOD0's corners at the same vertex, all three out of one chart
    lab = charts(uv, fw); at_ = {}
    for t in range(len(fw)):
        for k in range(3): at_.setdefault(int(fw[t, k]), {}).setdefault(int(lab[t]), []).append((uv[t, k], nn[t, k]))
    dens = np.sqrt(np.abs(cross2(uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0])).sum() / np.linalg.norm(np.cross(v[fw[:, 1]] - v[fw[:, 0]], v[fw[:, 2]] - v[fw[:, 0]]), axis=1).sum()); U, N, lost = np.zeros((len(kept), 3, 2)), np.zeros((len(kept), 3, 3)), 0; cen = cKDTree(v[fw].mean(1))
    for i, t in enumerate(kept):
        com = set.intersection(*[set(at_[int(x)]) for x in t]); best = None; L3 = np.linalg.norm(v[t] - v[np.roll(t, -1)], axis=1)
        for l in com:
            for z0 in at_[int(t[0])][l]:
                for z1 in at_[int(t[1])][l]:
                    for z2 in at_[int(t[2])][l]:
                        u3 = np.array([z0[0], z1[0], z2[0]]); a3 = cross2(u3[1] - u3[0], u3[2] - u3[0]); e = np.abs(np.linalg.norm(u3 - np.roll(u3, -1, 0), axis=1) / dens - L3).sum() / L3.sum() + (1. if a3 * SGN[q['set']] < 0 else 0) + .2 * sum(1 - z[1] @ fn[i] for z in (z0, z1, z2))
                        if best is None or e < best[0]: best = (e, u3, np.array([z0[1], z1[1], z2[1]]))
        if best is None or best[0] > 1.2:                  # no chart holds all three: the chart of the nearest triangle, stretched to the corners
            lost += 1; j = cen.query(v[t].mean(0), k=12)[1]; j = max(j, key=lambda y: fn[i] @ normalize(np.cross(v[fw[y, 1]] - v[fw[y, 0]], v[fw[y, 2]] - v[fw[y, 0]])) - .0 * y); m = np.flatnonzero(lab == lab[j]); d, b = closest_on_triangles(v[t], *(np.repeat(v[fw[m]][None, :, k], 3, 0) for k in range(3))); y = d.argmin(1); b = b[np.arange(3), y]; best = (0, (b[:, :, None] * uv[m[y]]).sum(1), normalize((b[:, :, None] * nn[m[y]]).sum(1)))
        U[i], N[i] = best[1], best[2]
    flip = (N * fn[:, None]).sum(2) < .15; N[flip] = np.repeat(fn[:, None], 3, 1)[flip]
    return name, dict(X=v, W=w, f=kept, uv=U, n=N, lost=lost)


SGN = {}
for s in ('Body', 'Head'): SGN[s] = np.sign(np.median(np.concatenate([cross2(q['uv'][:, 1] - q['uv'][:, 0], q['uv'][:, 2] - q['uv'][:, 0]) for q in G.values() if q['set'] == s])))


def comp(f, n):
    import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
    return cc(sp.coo_matrix((np.ones(f.size), (f.ravel(), np.roll(f, 1, 1).ravel())), shape=(n, n)), directed=False)[1]


def charts(uv, f): k = np.unique(np.c_[f.ravel(), np.round(uv.reshape(-1, 2), 6)], axis=0, return_inverse=True)[1].reshape(-1, 3); return comp(k, k.max() + 1)[k[:, 0]]


def smooth(v, f, lim):
    T = v[f]; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); u = normalize(fn); at = {}; n = np.zeros((len(f), 3, 3)); co = np.cos(np.radians(lim))
    for i, t in enumerate(f):
        for x in t: at.setdefault(int(x), []).append(i)
    for i, t in enumerate(f):
        for k, x in enumerate(t): s = sum(fn[j] for j in at[int(x)] if u[j] @ u[i] > co); l = np.linalg.norm(s); n[i, k] = s / l if l > 1e-12 else u[i]
    return n


def unwrap(X, f, pid, size):
    import xatlas
    pos, idx, k = [], [], 0
    order = np.concatenate([np.flatnonzero(pid == p) for p in np.unique(pid)])
    for p in np.unique(pid): m = f[pid == p]; u, i = np.unique(m, return_inverse=True); s = 1.8 if NM[p] in HEAD else 1.3 if NM[p] in ('Buckle', 'Helmet', 'Coif', 'Pauldron.L', 'Pauldron.R', 'Horn.L', 'Horn.R') else 1.15 if NM[p] == 'Tunic' else .6 if NM[p] in ('Thighs', 'Sole.L', 'Sole.R') else 1.; y = X[u] * s; pos.append(y); idx.append(i.reshape(-1, 3) + k); k += len(u)
    a = xatlas.Atlas(); a.add_mesh(np.vstack(pos).astype('f4'), np.vstack(idx).astype('u4')); o = xatlas.PackOptions(); o.resolution = size; o.padding = 3; o.bilinear = True; o.create_image = False; co = xatlas.ChartOptions(); co.max_iterations = 4; a.generate(co, o); vm, ix, uv = a[0]; r = np.zeros((len(f), 3, 2)); r[order] = uv[ix]
    print('  atlas', a.width, a.height, 'charts', a.chart_count, 'use', round(float(a.utilization), 3)); return r


def bake(X, f, pid, uv, nrm, size):
    S = size * 2; t, tx, ty, w = rasterize(uv, S); K = {'basecolor': 3, 'orm': 3, 'mask': 4, 'normal': 3}; A = {k: np.zeros((S, S, n), 'f4') for k, n in K.items()}; full = np.zeros((S, S), bool); far = []; Mp = {}
    for s, stem in (('Body', 'm154'), ('Head', 'm154_head')):
        Mp[s] = {k: np.asarray(Image.open(P / f'work/maps/{stem}_{dict(mask="region_mask").get(k, k)}.png').convert('RGBA' if k == 'mask' else 'RGB'), 'f4') if (s, k) != ('Head', 'mask') else np.zeros((8, 8, 4), 'f4') for k in K}
    for p in np.unique(pid):
        q = G[NM[p]]; T0 = V[q['ri']]; fn0 = normalize(np.cross(T0[:, 1] - T0[:, 0], T0[:, 2] - T0[:, 0])); tr = cKDTree(T0.mean(1)); at = np.flatnonzero(pid[t] == p); M = Mp[q['set']]; kk = min(40, len(T0))
        for b0 in range(0, len(at), 20000):
            r = at[b0:b0 + 20000]; tt, x, y, wb = t[r], tx[r], ty[r], w[r]; pt = (wb[:, :, None] * X[f[tt]]).sum(1); nl = normalize((wb[:, :, None] * nrm[tt]).sum(1)); near = tr.query(pt, k=kk)[1].reshape(len(pt), kk); d, ba = closest_on_triangles(pt, *(T0[near][:, :, e] for e in range(3))); dot = (fn0[near] * nl[:, None]).sum(2); lift = 0
            j = (d + .02 * (dot < .2)).argmin(1); i = near[np.arange(len(pt)), j]; b = ba[np.arange(len(pt)), j]; far.append(d[np.arange(len(pt)), j]); u0 = (b[:, :, None] * q['uv'][i]).sum(1); full[y, x] = True
            A['basecolor'][y, x] = sample(M['basecolor'], u0); A['orm'][y, x] = sample(M['orm'], u0); A['mask'][y, x] = sample(M['mask'], u0)
            m = sample(M['normal'], u0) / 127.5 - 1; n0 = normalize((b[:, :, None] * q['n'][i]).sum(1)); v3, u3 = T0[i], q['uv'][i]; t0, bt0 = frame(v3[:, 1] - v3[:, 0], v3[:, 2] - v3[:, 0], u3[:, 1] - u3[:, 0], u3[:, 2] - u3[:, 0], n0); sh = normalize(t0 * m[:, :1] + bt0 * m[:, 1:2] + n0 * m[:, 2:]); Y = X[f[tt]]; lu = uv[tt]
            t1, bt1 = frame(Y[:, 1] - Y[:, 0], Y[:, 2] - Y[:, 0], lu[:, 1] - lu[:, 0], lu[:, 2] - lu[:, 0], nl); e = np.linalg.solve(np.stack([t1, bt1, nl], -1) + 1e-9 * np.eye(3), sh[:, :, None])[:, :, 0]; e[:, 2] = np.maximum(e[:, 2], .25)
            if q['set'] == 'Head': e = normalize(e); e[:, :2] *= .45; e[:, 2] = np.maximum(e[:, 2], .85)      # coarse faces under a full relief gave blotches round mouth and nose
            if NM[p] in ('Skin', 'String'): e[:] = [0, 0, 1]
            A['normal'][y, x] = (normalize(e) * .5 + .5) * 255
    iy, ix = distance_transform_edt(~full, return_distances=False, return_indices=True); far = np.concatenate(far) * 1000; print('  read from', far.mean().round(1), 'mm away, worst', far.max().round(1)); return {k: a[iy, ix].reshape(size, 2, size, 2, -1).mean((1, 3)) for k, a in A.items()}


def over(X, f, pid, W, cap):
    """Belt, buckle and strap stay on top of the coarser tunic: every point of them moves out as far as the tunic's large triangles cover it, in the rest pose and in poses of every clip, plus 1.5 mm; at most cap. Where the strap runs under the collar it stays. After the texture transfer."""
    tu = f[pid == NM.index('Tunic')]; ax = np.array([0, -.036]); Y = X.copy(); PX = poses(X, W)
    for grp in (('Belt', 'Buckle'), ('Strap',)):
        k = np.isin(pid, [NM.index(n) for n in grp]); ft = f[k]; vs = np.unique(ft); need = np.zeros(len(X)); B = np.array([(a, b, 6 - a - b) for a in range(7) for b in range(7 - a)]) / 6.
        for x in PX[::2]:
            # outward at a point: away from the spine line of this pose (the strap's own surface is too narrow to give a direction)
            T = x[tu]; e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; n = np.cross(e1, e2); q = x[ft]; pt = np.einsum('kb,fbc->fkc', B, q); fn = normalize(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])); r0 = np.c_[X[ft].mean(1)[:, :2] - ax, np.zeros(len(ft))]; r0 = normalize(r0); fr = normalize(np.cross(X[ft][:, 1] - X[ft][:, 0], X[ft][:, 2] - X[ft][:, 0])); out = np.flatnonzero((fr * r0).sum(1) > .4)
            for i in out:
                d = fn[i]; h = np.cross(d, e2); a = (e1 * h).sum(1); a = np.where(np.abs(a) < 1e-14, 1e-14, a)
                for p in pt[i]:
                    s = p - T[:, 0]; u = (s * h).sum(1) / a; c_ = np.cross(s, e1); v = (c_ @ d) / a; z = (e2 * c_).sum(1) / a; m = (u >= 0) & (v >= 0) & (u + v <= 1) & (z > 0) & (z < .02) & (n @ d > 0)
                    if m.any(): need[ft[i]] = np.maximum(need[ft[i]], z[m].max() + .0015)
        # the same place moves together, and neighbours follow, so that no edge kinks
        kd = cKDTree(X[vs]); near = kd.query_ball_point(X[vs], .035); z = np.array([max(need[vs[j]] * np.exp(-(np.linalg.norm(X[vs[j]] - X[a]) / .028) ** 2) for j in b) for a, b in zip(vs, near)]); z = np.minimum(z, cap); bk = np.isin(vs, f[pid == NM.index('Buckle')]); z[bk] = z[bk].max() if bk.any() else 0; z *= np.clip((1.225 - X[vs][:, 2]) / .035, 0, 1) if grp[0] == 'Strap' else 1.; dr = X[vs] - np.c_[np.zeros(len(vs)), np.full(len(vs), ax[1]), X[vs][:, 2]]; dr = normalize(dr); dr[bk] = [0, -1, 0]; Y[vs] += dr * z[:, None]; print('  out', grp, 'mm', (np.percentile(z, [50, 90, 100]) * 1000).round(1))
    return Y


if __name__ == '__main__':
    lv_ = [int(a[2:]) - 1 for a in sys.argv if a.startswith('l=')] or [0, 1, 2]
    with Pool(6) as pool: res = pool.map(build, [(n, l) for l in lv_ for n in G], chunksize=1)
    for z, l in enumerate(lv_):
        R = [(n, r) for n, r in res[z * len(G):(z + 1) * len(G)] if r]; X, WW, f, pid, uv, nr, o = [], [], [], [], [], [], 0
        for n, r in R: X.append(r['X']); WW.append(r['W']); f.append(r['f'] + o); o += len(r['X']); pid.append(np.full(len(r['f']), NM.index(n))); nr.append(r['n']); uv.append(r['uv'] if r['uv'] is not None else np.zeros((len(r['f']), 3, 2)))
        X, WW, f, pid, uv, nr = map(np.concatenate, (X, WW, f, pid, uv, nr)); print(f'LOD{l + 1}', len(f), {n: len(r['f']) for n, r in R}, 'corners off their chart', sum(r.get('lost', 0) for _, r in R), flush=True)
        if l and 'shape' not in sys.argv:
            size = (None, 1024, 512)[l]; uv = unwrap(X, f, pid, size); tex = bake(X, f, pid, uv, nr, size)
            for k, a in tex.items(): Image.fromarray(a.clip(0, 255).round().astype('u1')).save(OUT / f'far{l + 1}_{k}.png')
        X = over(X, f, pid, WW, (.004, .012, .016)[l]); np.savez(OUT / f'lod{l + 1}.npz', X=X, W=WW, f=f, part=pid, uv=uv, n=nr)
