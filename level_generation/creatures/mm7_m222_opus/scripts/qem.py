#!/usr/bin/env python3
"""qem.py <glb> <mesh name> <out.npz> <target,target,...> [--weights w.npz] [--tol m]: half-edge collapse of one skinned mesh for LOD0 and LOD1. No new vertices: every corner of the result is a vertex
of the source (position, UV, normal, weights exact). A vertex on a UV seam or an open border slides only along that seam or border, so charts and borders stay; every new UV triangle must
lie on its own chart. Cost: plane quadrics summed over poses of all clips (cloth flat at rest but bent in motion keeps its rows), a position + UV quadric against texture drift, and
the change of the vertex normal. w.npz: 'w' weight per face, 'lock' faces whose corners never move, 'drop' faces left out from the start (never seen).
Writes tris_<target> (primitive, a, b, c: vertex numbers inside the primitive). Written after mm9_imp_reduce_claude/scripts/mpqem.py; unlike it, a normal split alone does not lock a vertex."""
import argparse, heapq, sys, time; from pathlib import Path; import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent)); from skin import load, acc, pose, posed
from PIL import Image, ImageDraw
ap = argparse.ArgumentParser(); ap.add_argument('glb'); ap.add_argument('mesh'); ap.add_argument('out'); ap.add_argument('targets'); ap.add_argument('--weights'); ap.add_argument('--wuv', type=float, default=.5); ap.add_argument('--wn', type=float, default=.02); ap.add_argument('--nouv', action='store_true', help='shadow meshes: UVs do not matter, charts may collapse'); ap.add_argument('--res', type=int, default=2048); ap.add_argument('--flip', type=float, default=.35); ap.add_argument('--maxerr', type=float, default=0.); ap.add_argument('--guard', help='mm,degrees,uv mm: no point of the source surface may move further, turn its shading more or slide its texture more; faces with free in w.npz are not guarded'); a = ap.parse_args()
t0 = time.time(); d, B = load(a.glb); M = next(m for m in d['meshes'] if m['name'] == a.mesh); L = lambda x: np.linalg.norm(x, axis=-1)
poses = [None]
for an in d['animations']:
    if an['name'].startswith('P_'): continue
    end = max(float(acc(d, B, s['input'])[-1, 0]) for s in an['samplers'][:1]); poses += [pose(d, B, an['name'], end * k) for k in ((.5,) if an['name'] in ('Standing', 'Dead') else (.0, .25, .5, .75) if an['name'] in ('Walking', 'Running', 'Jog') else (.2, .4, .55, .8))]
PS = [posed(d, B, M, Q) for Q in poses]; W = np.load(a.weights) if a.weights else {}; start = 0; prims = []
for k, p in enumerate(M['primitives']):
    X, N, U, T, _ = PS[0][k]; nf = len(T); J = np.hstack([acc(d, B, p['attributes'][x]).astype(float).round(4) for x in ('JOINTS_0', 'WEIGHTS_0')]); topo = np.unique(np.hstack([X.round(6), J]), axis=0, return_inverse=True)[1].ravel(); uvid = np.unique(np.hstack([topo[:, None], U.round(6)]), axis=0, return_inverse=True)[1].ravel()
    if a.nouv: uvid = topo.copy()
    w = W['w'][start:start + nf] if 'w' in W else np.ones(nf); lock = W['lock'][start:start + nf] if 'lock' in W else np.zeros(nf, bool); drop = W['drop'][start:start + nf] if 'drop' in W else np.zeros(nf, bool); free = W['free'][start:start + nf] if 'free' in W else np.zeros(nf, bool); start += nf
    prims.append(dict(X=X, N=N, U=U, T=T, topo=topo, uvid=uvid, w=w, lock=lock, drop=drop, free=free, XS=np.stack([q[k][0] for q in PS])))
class Prim:
    def __init__(s, q):
        s.__dict__.update(q); TF = s.topo[s.T]; ok = (TF[:, 0] != TF[:, 1]) & (TF[:, 1] != TF[:, 2]) & (TF[:, 0] != TF[:, 2]) & ~s.drop; s.F = s.T.copy(); s.TF = TF; s.GF = s.uvid[s.T]; s.alive = ok.copy(); s.nt = TF.max() + 1; rep = np.zeros(s.nt, int); rep[s.topo] = np.arange(len(s.X)); s.P = s.X[rep]; s.PS = s.XS[:, rep]
        s.vf = [set() for _ in range(s.nt)]
        for f in np.flatnonzero(ok):
            for v in TF[f]: s.vf[v].add(f)
        s.gu = np.zeros((s.uvid.max() + 1, 2)); s.gu[s.uvid] = s.U; s.normals = {}                     # per uv vertex: the source vertices that differ in the normal only
        for i, g in enumerate(s.uvid): s.normals.setdefault(g, []).append(i)
        s.locked = np.zeros(s.nt, bool); s.locked[np.unique(TF[s.lock & ok])] = True
        e = {}
        for f in np.flatnonzero(ok):
            for i in range(3): x, y = TF[f, i], TF[f, (i + 1) % 3]; e.setdefault((min(x, y), max(x, y)), []).append(f)
        s.border = np.zeros(s.nt, bool)
        for (x, y), fs in e.items():
            if len(fs) == 1: s.border[[x, y]] = True
            elif len(fs) > 2: s.locked[[x, y]] = True
        # charts: faces joined over edges with the same uv vertices; a raster of chart numbers per primitive
        par = np.arange(len(TF))
        def find(x):
            while par[x] != x: par[x] = par[par[x]]; x = par[x]
            return x
        ge = {}
        for f in range(len(TF)):
            for i in range(3): x, y = s.GF[f, i], s.GF[f, (i + 1) % 3]; k = (min(x, y), max(x, y)); (par.__setitem__(find(f), find(ge[k])) if k in ge else ge.__setitem__(k, f))
        s.chart = np.array([find(f) for f in range(len(TF))]); im = Image.new('I', (a.res, a.res), -1); dr = ImageDraw.Draw(im)
        for f in range(len(TF)): dr.polygon([tuple(x) for x in s.U[s.T[f]] * a.res], fill=int(s.chart[f]), outline=int(s.chart[f]))
        s.map = np.asarray(im)
        n = np.cross(s.PS[:, TF[:, 1]] - s.PS[:, TF[:, 0]], s.PS[:, TF[:, 2]] - s.PS[:, TF[:, 0]]); A = L(n)[..., None] / 2; nu = n / np.maximum(2 * A, 1e-20); s.A = A[0, :, 0]; dd = -(nu * s.PS[:, TF[:, 0]]).sum(-1, keepdims=True); pl = np.concatenate([nu, dd], -1); K = (A * s.w[None, :, None])[..., None] * pl[..., :, None] * pl[..., None, :]; K[:, ~ok] = 0
        s.Q = np.zeros((len(s.PS), s.nt, 4, 4)); [np.add.at(s.Q, (slice(None), TF[:, i]), K) for i in range(3)]
        for (x, y), fs in e.items():                                     # open borders: a plane through the edge, upright on the face
            if len(fs) == 1:
                f = fs[0]; ed = s.PS[:, y] - s.PS[:, x]; m = np.cross(ed, nu[:, f]); m /= L(m)[:, None] + 1e-20; pp = np.concatenate([m, -(m * s.PS[:, x]).sum(-1, keepdims=True)], -1); k = 2 * s.w[f] * (L(ed) ** 2)[:, None, None] * pp[:, :, None] * pp[:, None, :]; s.Q[:, x] += k; s.Q[:, y] += k
        e1, e2 = s.gu[s.GF[:, 1]] - s.gu[s.GF[:, 0]], s.gu[s.GF[:, 2]] - s.gu[s.GF[:, 0]]; auv = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / 2; s.s = np.sqrt(s.A[ok].sum() / auv[ok].sum()); s.drift = np.zeros(s.nt); s.ver = np.zeros(s.nt, int); s.mass = np.zeros(s.nt); [np.add.at(s.mass, TF[:, i], s.A * s.w * ok) for i in range(3)]
        g = np.zeros((len(s.gu), 3)); np.add.at(g, s.uvid, s.N); s.gn = g / (L(g)[:, None] + 1e-20)
    def guard(s):
        """after mm7_m246_opus/scripts/reduce/near.py: corners, edge middles and centre of every source face, each kept by the face that covers it now."""
        B = np.concatenate([np.eye(3), (1 - np.eye(3)) / 2, np.full((1, 3), 1 / 3)]); s.sp = s.PS[::4]; s.sX = np.einsum('bk,fkc->fbc', B, s.P[s.TF]).reshape(-1, 3); s.sP = np.einsum('bk,pfkc->pfbc', B, s.sp[:, s.TF]).reshape(len(s.sp), -1, 3)
        n = np.einsum('bk,fkc->fbc', B, s.N[s.T]).reshape(-1, 3); s.sN = n / np.maximum(L(n)[:, None], 1e-12); s.sU = np.einsum('bk,fkc->fbc', B, s.U[s.T]).reshape(-1, 2); s.samp = [[] if s.free[f] or not s.alive[f] else list(range(7 * f, 7 * f + 7)) for f in range(len(s.TF))]
    def kept(s, u, mv, t1, g1):
        """source points of the faces round u on the new faces: face -> points, or None when one leaves the limits."""
        ids = np.array([i for f in s.vf[u] for i in s.samp[f]], int)
        if not len(ids): return {}
        d_, deg, uv = GUARD; p = s.sX[ids]; best = np.full(len(ids), 1e9); who = np.zeros(len(ids), int); bar = np.zeros((len(ids), 3))
        for k, t in enumerate(t1):
            q = s.P[t]; e0, e1, w = q[1] - q[0], q[2] - q[0], p - q[0]; d00, d01, d11, d20, d21 = e0 @ e0, e0 @ e1, e1 @ e1, w @ e0, w @ e1; D = d00 * d11 - d01 ** 2
            if D < 1e-24: return None
            y = (d11 * d20 - d01 * d21) / D; z = (d00 * d21 - d01 * d20) / D; m = np.stack([1 - y - z, y, z], 1); o = (m < 0).any(1)
            if o.any():
                E = []
                for i, j in ((0, 1), (1, 2), (2, 0)): g = q[j] - q[i]; r = np.clip((p[o] - q[i]) @ g / (g @ g), 0, 1); x = np.zeros((len(r), 3)); x[:, i], x[:, j] = 1 - r, r; E.append(x)
                E = np.stack(E); z = L(E @ q - p[o]).argmin(0); m[o] = E[z, np.arange(len(z))]
            dist = L(m @ q - p); n = dist < best - 1e-9; best[n] = dist[n]; who[n] = k; bar[n] = m[n]
        if best.max() > d_ or L(np.einsum('ik,pikc->pic', bar, s.sp[:, t1[who]]) - s.sP[:, ids]).max() > 1.5 * d_ or s.s * L(np.einsum('ik,ikc->ic', bar, s.gu[g1[who]]) - s.sU[ids]).max() > uv: return None
        fn = np.cross(s.P[t1[:, 1]] - s.P[t1[:, 0]], s.P[t1[:, 2]] - s.P[t1[:, 0]]); NC = np.zeros((len(mv), 3, 3))
        for i, f in enumerate(mv):
            for k in range(3): c = s.normals[g1[i, k]]; x = s.T[f, k]; NC[i, k] = s.N[x] if x in c and s.topo[x] == t1[i, k] else s.N[c[int(np.argmax(s.N[c] @ fn[i]))]]
        n = np.einsum('ik,ikc->ic', bar, NC[who]); n /= np.maximum(L(n)[:, None], 1e-12)
        if (n * s.sN[ids]).sum(1).min() < np.cos(np.radians(deg)): return None
        return {int(f): ids[who == k].tolist() for k, f in enumerate(mv)}
    def cand(s, u, v):
        fu = s.vf[u]; E = fu & s.vf[v]
        if len(E) != (1 if s.border[u] else 2) or (s.border[u] and not s.border[v]): return None
        nb = lambda x: {w for f in s.vf[x] for w in s.TF[f]} - {u, v}
        if nb(u) & nb(v) != {w for f in E for w in s.TF[f]} - {u, v}: return None
        mp = {}
        for f in E:
            t = s.TF[f]; g = s.GF[f]; x, y = g[t == u][0], g[t == v][0]
            if mp.setdefault(x, y) != y: return None
        if len(set(mp.values())) != len(mp): return None
        mv = [f for f in fu if f not in E]
        if not mv: return None
        mv = np.array(mv); t0 = s.TF[mv]; g0 = s.GF[mv]; at = t0 == u; gu = g0[at]
        if any(x not in mp for x in gu): return None
        t1 = np.where(at, v, t0); g1 = g0.copy(); g1[at] = [mp[x] for x in gu]; PS = s.PS
        n0 = np.cross(PS[:, t0[:, 1]] - PS[:, t0[:, 0]], PS[:, t0[:, 2]] - PS[:, t0[:, 0]]); n1 = np.cross(PS[:, t1[:, 1]] - PS[:, t1[:, 0]], PS[:, t1[:, 2]] - PS[:, t1[:, 0]]); l0, l1 = L(n0), L(n1)
        if (l1[0] < 1e-10).any() or ((n0 * n1).sum(-1) < a.flip * l0 * l1)[l0 > 1e-10].any(): return None
        e = [L(s.P[t1[:, i]] - s.P[t1[:, (i + 1) % 3]]) for i in range(3)]; q1 = 3.46 * l1[0] / (e[0] ** 2 + e[1] ** 2 + e[2] ** 2); e = [L(s.P[t0[:, i]] - s.P[t0[:, (i + 1) % 3]]) for i in range(3)]; q0 = 3.46 * l0[0] / (e[0] ** 2 + e[1] ** 2 + e[2] ** 2)
        if (q1 < np.minimum(.08, q0 * .9)).any(): return None
        UV = s.gu[g1]; c = lambda z: (z[:, 1, 0] - z[:, 0, 0]) * (z[:, 2, 1] - z[:, 0, 1]) - (z[:, 1, 1] - z[:, 0, 1]) * (z[:, 2, 0] - z[:, 0, 0]); c1, c0 = c(UV), c(s.gu[g0])
        if not a.nouv and (c1 * c0 <= 0).any(): return None
        S = np.einsum('sk,fkc->fsc', BARY, UV); ix = np.clip((S * a.res).astype(int), 0, a.res - 1); on = s.map[ix[..., 1], ix[..., 0]]; bad = on != s.chart[mv][:, None]
        if bad.any() and not a.nouv:
            b2 = np.ones_like(bad)
            for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)): b2 &= s.map[np.clip(ix[..., 1] + dy, 0, a.res - 1), np.clip(ix[..., 0] + dx, 0, a.res - 1)] != s.chart[mv][:, None]
            if b2.any(): return None
        h = np.concatenate([PS[:, v], np.ones((len(PS), 1))], 1); e = np.einsum('si,sij,sj->s', h, s.Q[:, u], h); cost = max(0., e.mean() + .1 * e.max()); w = s.mass[u]
        if GUARD and s.kept(u, mv, t1, g1) is None: return None
        # texture: where the old place of u lands on the new faces of its own chart, and which UV it shows there
        dr = 0.; nd = 0.
        for x, y in mp.items():
            k = np.flatnonzero((g1 == y).any(1)); 
            if not len(k): continue
            A_, B_, C_ = s.P[t1[k, 0]], s.P[t1[k, 1]], s.P[t1[k, 2]]; e1, e2, r = B_ - A_, C_ - A_, s.P[u] - A_; a11, a12, a22 = (e1 * e1).sum(1), (e1 * e2).sum(1), (e2 * e2).sum(1); b1, b2_ = (e1 * r).sum(1), (e2 * r).sum(1); de = a11 * a22 - a12 ** 2 + 1e-24; m1 = np.clip((a22 * b1 - a12 * b2_) / de, 0, 1); m2 = np.clip((a11 * b2_ - a12 * b1) / de, 0, 1); z = np.maximum(m1 + m2, 1); m1, m2 = m1 / z, m2 / z; bary = np.stack([1 - m1 - m2, m1, m2], 1); q = (bary[..., None] * s.P[t1[k]]).sum(1); i = L(q - s.P[u]).argmin(); uv = bary[i] @ s.gu[g1[k[i]]]; dr = max(dr, s.s * L(uv - s.gu[x])); nn = bary[i] @ s.gn[g1[k[i]]]; nd = max(nd, 1 - nn @ s.gn[x] / (L(nn) + 1e-12))
        dr2 = dr + s.drift[u]; return cost + a.wuv * w * dr2 ** 2 * .25 + (a.wn ** 2) * w * nd, mp, dr2
    def push(s, u, heap, i):
        if s.locked[u] or not s.vf[u]: return
        best = None
        for v in {int(w) for f in s.vf[u] for w in s.TF[f]} - {u}:
            c = s.cand(u, v)
            if c and (best is None or c[0] < best[0]): best = (c[0], v, c[1], c[2])
        if best: heapq.heappush(heap, (best[0], i, int(u), best[1], best[3], sorted(best[2].items()), int(s.ver[u])))
    def do(s, u, v, mp, dr):
        mp = dict(mp); E = s.vf[u] & s.vf[v]
        if GUARD:
            mv = np.array([f for f in s.vf[u] if f not in E]); t0 = s.TF[mv]; g1 = s.GF[mv].copy(); at = t0 == u; g1[at] = [mp[x] for x in g1[at]]; [s.samp.__setitem__(f, i) for f, i in s.kept(u, mv, np.where(at, v, t0), g1).items()]
        for f in E: s.alive[f] = False; [s.vf[w].discard(f) for w in s.TF[f]]
        for f in list(s.vf[u]):
            k = int(np.flatnonzero(s.TF[f] == u)[0]); s.TF[f, k] = v; s.GF[f, k] = mp[s.GF[f, k]]; s.vf[v].add(f)
        s.vf[u] = set(); s.Q[:, v] += s.Q[:, u]; s.mass[v] += s.mass[u]; s.drift[v] = max(s.drift[v], dr); return len(E)
    def corners(s):
        """vertex per corner: of the uv vertex's copies, the one whose normal fits the face (LOD0 splits edges over 60 degrees)."""
        f = np.flatnonzero(s.alive); out = np.zeros((len(f), 3), int); n = np.cross(s.P[s.TF[f, 1]] - s.P[s.TF[f, 0]], s.P[s.TF[f, 2]] - s.P[s.TF[f, 0]]); src = s.TF[f] == s.topo[s.T[f]]
        for i, x in enumerate(f):
            for k in range(3): c = s.normals[s.GF[x, k]]; out[i, k] = s.T[x, k] if src[i, k] and s.T[x, k] in c else c[int(np.argmax(s.N[c] @ n[i]))]
        return f, out
BARY = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4], [1, 1, 0], [0, 1, 1], [1, 0, 1], [3, 1, 0], [1, 3, 0], [0, 3, 1], [0, 1, 3], [3, 0, 1], [1, 0, 3]], float); BARY /= BARY.sum(1, keepdims=True)
GUARD = [float(x) * k for x, k in zip(a.guard.split(','), (.001, 1, .001))] if a.guard else None; Ps = [Prim(q) for q in prims]; heap = []; [p.guard() for p in Ps if GUARD]; [p.push(u, heap, i) for i, p in enumerate(Ps) for u in range(p.nt)]; n = sum(int(p.alive.sum()) for p in Ps); print('start', n, 'dropped', sum(int(p.drop.sum()) for p in Ps), 'poses', len(poses), 'seams etc.', f'{time.time() - t0:.0f} s', flush=True); out = {}; cost = 0
for target in sorted(map(int, a.targets.split(',')), reverse=True):
    while n > target and heap:
        c, i, u, v, dr, mp, ver = heapq.heappop(heap); p = Ps[i]
        if ver != p.ver[u] or not p.vf[u] or p.locked[u]: continue
        if not p.vf[v]: continue
        again = p.cand(u, v)
        if again is None or again[0] > c * 1.0001 + 1e-15: p.ver[u] += 1; p.push(u, heap, i); continue
        ring = {int(w) for f in p.vf[u] for w in p.TF[f]} | {int(w) for f in p.vf[v] for w in p.TF[f]}; n -= p.do(u, v, again[1], again[2]); cost = c
        for w in ring - {u}: p.ver[w] += 1; p.push(w, heap, i)
    if 'stay' in W and target == int(W['stayat']):         # from here on these faces and the ring round them (their normals) stay as they are
        for i, p in enumerate(Ps): h = np.zeros(p.nt, bool); h[p.TF[p.alive & W['stay']]] = True; r = p.alive & h[p.TF].any(1); p.locked[p.TF[r]] = True; print('stay', int((p.alive & W['stay']).sum()), 'faces, with their ring', int(r.sum()))
    rows = []
    for i, p in enumerate(Ps): f, c = p.corners(); rows.append(np.c_[np.full(len(f), i), c, f])
    out[f'tris_{target}'] = np.vstack(rows); print('target', target, 'have', n, 'heap', len(heap), 'last cost', f'{cost:.2e}', 'max drift mm', round(max(p.drift.max() for p in Ps) * 1000, 1), f'{time.time() - t0:.0f} s', flush=True)
np.savez_compressed(a.out, **out)
