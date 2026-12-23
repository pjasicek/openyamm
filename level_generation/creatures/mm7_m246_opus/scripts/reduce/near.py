"""near.py <lods.glb> <out.npz> <counts,...> [border] [plan.json]: LOD0 or LOD1 again as a subset of the LOD0 vertices (weights, normals and UVs stay exact), after mm9_imp_reduce_claude/scripts/mpqem.py: half-edge
collapse whose error is summed over poses of every clip, with the chart guard and the texture guard. New here: one heap per material with a weight per part (plan.json: {"weights": {part prefix: factor}, "keep": [prefixes]}),
so triangles leave where they are least seen, and `border`: an open border may lose vertices along itself (LOD1; LOD0 keeps every border). counts: triangles of the whole mesh, one result each, one run."""
import heapq, io, json, os, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
H = Path(__file__).resolve().parent; P = Path(os.environ.get('REDUCE_PROJECT', H.parents[1])); sys.path[:0] = [str(H), str(P.parent / 'mm9_imp_reduce_claude/scripts')]
import glb
_argv = sys.argv; sys.argv = ['x']; import mpqem as mp; sys.argv = _argv
src, out, counts = sys.argv[1], sys.argv[2], sorted((int(x) for x in sys.argv[3].split(',')), reverse=True); border = 'border' in sys.argv; plan = next((json.loads(Path(a).read_text()) for a in sys.argv[4:] if a.endswith('.json')), {}); cfg = json.loads((P / 'work/reduce/config.json').read_text())


class Part(mp.Prim):
    def __init__(s, name, X, UV, T, J, W, posed, keep, fw, lockv, tex):
        s.fw_all = fw; super().__init__(name, X, UV, T, J, W, posed, keep, lockv, tex, bool(plan.get('seams')))
        E = {}
        for f, t in enumerate(s.TF):
            for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): E.setdefault((min(a, b), max(a, b)), []).append(f)
        s.bn = {}; multi = set()
        for (a, b), fs in E.items():
            if len(fs) == 1: s.bn.setdefault(a, set()).add(b); s.bn.setdefault(b, set()).add(a)
            elif len(fs) > 2: multi |= {a, b}
        kept = set(np.unique(s.TF[s.keep_face]).tolist()) | (set(s.topo[lockv].tolist()) if lockv is not None else set())
        if border:
            for v, n in s.bn.items():
                if len(n) == 2 and v not in multi and v not in kept and not s.seam[v]: s.locked[v] = False
            for (a, b), fs in E.items():      # the border keeps its line: a plane through each border edge, upright on its triangle, in every pose
                if len(fs) != 1: continue
                A, B = s.XS[:, a], s.XS[:, b]; t = s.TF[fs[0]]; fn = np.cross(s.XS[:, t[1]] - s.XS[:, t[0]], s.XS[:, t[2]] - s.XS[:, t[0]]); e = B - A; n = np.cross(e, fn); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-20); p = np.c_[n, -(n * A).sum(1)]; K = 2 * s.w[fs[0]] * (e ** 2).sum(1)[:, None, None] * p[:, :, None] * p[:, None, :]; s.Q[:, a] += K; s.Q[:, b] += K

    def _quadrics(s):
        s.w = s.fw_all[np.arange(len(s.fw_all))] if len(s.fw_all) == len(s.TF) else s.fw_all[s.keep_idx]; TF, XS = s.TF, s.XS; n = mp.tri_normals(XS, TF); A = np.linalg.norm(n, axis=-1, keepdims=True) / 2; nu = n / np.maximum(2 * A, 1e-20); p = np.concatenate([nu, -(nu * XS[:, TF[:, 0]]).sum(-1, keepdims=True)], -1); K = A[..., None] * p[..., :, None] * p[..., None, :] * s.w[None, :, None, None]; s.Q = np.zeros((XS.shape[0], s.nt, 4, 4))
        for k in range(3): np.add.at(s.Q, (slice(None), TF[:, k]), K)
        X, G, U = s.X, s.T, s.UV; a3 = np.linalg.norm(np.cross(X[TF[:, 1]] - X[TF[:, 0]], X[TF[:, 2]] - X[TF[:, 0]]), axis=1).sum(); s.s = np.sqrt(a3 / max(np.abs(mp.cross2(U[G[:, 1]] - U[G[:, 0]], U[G[:, 2]] - U[G[:, 0]])).sum(), 1e-20)); s.Q5 = np.zeros((s.nt, 6, 6))
        for f in range(len(TF)): s.Q5[TF[f]] += s.w[f] * s._q5([np.concatenate([X[TF[f, k]], s.s * U[G[f, k]]]) for k in range(3)])

    def against(s, u, v, c):
        """Would the collapse turn a face against its vertex normals (a dark speck) that is not so already?"""
        moved = [f for f in s.vfaces[u] if v not in s.TF[f]]
        if not moved: return False
        old = s.T[moved]; new = np.array([[c[1].get(int(g), int(g)) if t == u else g for g, t in zip(h, w)] for h, w in zip(old, s.TF[moved])]); d = lambda T: (np.cross(s.P[T[:, 1]] - s.P[T[:, 0]], s.P[T[:, 2]] - s.P[T[:, 0]]) * s.NV[T].sum(1)).sum(1)
        return bool(((d(new) <= 0) & (d(old) > 0)).any())

    def candidate(s, u, v):
        c = s.find(u, v)
        return None if c is None or s.against(u, v, c) or (s.samp is not None and s.moved_samples(u, v, c) is None) else c

    def guard(s, skip):
        """Points of the original surface (corners, edge middles, centres), each kept by the face now covering it: a collapse may move none of them further than plan guard d (metres, every pose), turn its shading by more than deg, or slide the texture by more than uv (metres)."""
        B = np.concatenate([np.eye(3), (1 - np.eye(3)) / 2, np.full((1, 3), 1 / 3)]); F = len(s.TF); s.sX = np.einsum('bk,fkc->fbc', B, s.X[s.TF]).reshape(-1, 3); s.sG = s.XS[::5]; s.sP = np.einsum('bk,pfkc->pfbc', B, s.sG[:, s.TF]).reshape(len(s.sG), -1, 3); n = np.einsum('bk,fkc->fbc', B, s.NV[s.T]).reshape(-1, 3); s.sN = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); s.sU = np.einsum('bk,fkc->fbc', B, s.UV[s.T]).reshape(-1, 2); s.samp = [[] if skip[f] else list(range(7 * f, 7 * f + 7)) for f in range(F)]

    def moved_samples(s, u, v, c):
        fu = list(s.vfaces[u]); ids = [i for f in fu for i in s.samp[f]]; mv = [f for f in fu if v not in s.TF[f]]
        if not ids: return {}
        if not mv: return None
        ids = np.array(ids); T = s.TF[mv]; G = np.array([[c[1].get(int(g), int(g)) if t == u else g for g, t in zip(s.T[f], s.TF[f])] for f in mv]); T = np.where(T == u, v, T); p = s.sX[ids]; best = np.full(len(ids), 1e9); who = np.zeros(len(ids), int); bar = np.zeros((len(ids), 3))
        for k, t in enumerate(T):
            a, b, q = s.X[t]; e0, e1 = b - a, q - a; w = p - a; d00, d01, d11, d20, d21 = e0 @ e0, e0 @ e1, e1 @ e1, w @ e0, w @ e1; D = d00 * d11 - d01 ** 2
            if D < 1e-24: return None
            y = (d11 * d20 - d01 * d21) / D; z = (d00 * d21 - d01 * d20) / D; m = np.stack([1 - y - z, y, z], 1); o = (m < 0).any(1)
            if o.any():
                E = []
                for i, j in ((0, 1), (1, 2), (2, 0)): g = s.X[t[j]] - s.X[t[i]]; r = np.clip((p[o] - s.X[t[i]]) @ g / (g @ g), 0, 1); x = np.zeros((len(r), 3)); x[:, i], x[:, j] = 1 - r, r; E.append(x)
                E = np.stack(E); z = np.linalg.norm(E @ s.X[t] - p[o], axis=-1).argmin(0); m[o] = E[z, np.arange(len(z))]
            dist = np.linalg.norm(m @ s.X[t] - p, axis=1); n = dist < best - 1e-9; best[n] = dist[n]; who[n] = k; bar[n] = m[n]
        L = plan['guard']
        if best.max() > L['d']: return None
        if np.linalg.norm(np.einsum('ik,pikc->pic', bar, s.sG[:, T[who]]) - s.sP[:, ids], axis=-1).max() > 1.5 * L['d']: return None
        n = np.einsum('ik,ikc->ic', bar, s.NV[G[who]]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        if (n * s.sN[ids]).sum(1).min() < np.cos(np.radians(L['deg'])) or s.s * np.linalg.norm(np.einsum('ik,ikc->ic', bar, s.UV[G[who]]) - s.sU[ids], axis=1).max() > L['uv']: return None
        return {f: ids[who == k].tolist() for k, f in enumerate(mv)}

    def find(s, u, v):
        if u not in s.bn: return super().candidate(u, v)
        if v not in s.bn[u]: return None
        fu = s.vfaces[u]; edge = fu & s.vfaces[v]
        if len(edge) != 1: return None
        e = next(iter(edge)); opp = {int(w) for w in s.TF[e] if w != u and w != v}
        if s.neighbours(u) & s.neighbours(v) != opp or len(s.bn[u]) != 2: return None
        o = next(iter(s.bn[u] - {v}))
        if o in s.neighbours(v): return None
        gu, gv = s.glb_at(e, u), s.glb_at(e, v); moved = [f for f in fu if f != e]
        if not moved or any(s.glb_at(f, u) != gu for f in moved): return None
        Tm = s.TF[moved].copy(); Tm[Tm == u] = v; Gm = s.T[moved].copy(); Gm[Gm == gu] = gv; X, U, old = s.X, s.UV, s.TF[moved]
        for f, t, g, h in zip(moved, Tm, Gm, s.T[moved]):
            n0 = np.cross(X[s.TF[f][1]] - X[s.TF[f][0]], X[s.TF[f][2]] - X[s.TF[f][0]]); n1 = np.cross(X[t[1]] - X[t[0]], X[t[2]] - X[t[0]]); l0, l1 = np.linalg.norm(n0), np.linalg.norm(n1)
            if l1 < 1e-12 or n0 @ n1 < .5 * l0 * l1 or mp.quality(X[t]) < min(.2, mp.quality(X[s.TF[f]])): return None
            a0 = mp.cross2(U[h[1]] - U[h[0]], U[h[2]] - U[h[0]]); a1 = mp.cross2(U[g[1]] - U[g[0]], U[g[2]] - U[g[0]])
            if a0 * a1 <= 0 or abs(a1) < 1e-12 or (s.chart is not None and not s.chart_ok(U[g])): return None
        XS = s.XS; n0 = np.cross(XS[:, old[:, 1]] - XS[:, old[:, 0]], XS[:, old[:, 2]] - XS[:, old[:, 0]]); n1 = np.cross(XS[:, Tm[:, 1]] - XS[:, Tm[:, 0]], XS[:, Tm[:, 2]] - XS[:, Tm[:, 0]]); l0, l1 = np.linalg.norm(n0, axis=-1), np.linalg.norm(n1, axis=-1)
        if not np.all(((n0 * n1).sum(-1) >= .2 * l0 * l1) | (l0 < 1e-10)) or (s.tex is not None and not s.tex_ok(Tm, Gm)): return None
        h = np.c_[XS[:, v], np.ones(len(XS))]; c = np.einsum('si,sij,sj->s', h, s.Q[:, u], h); h5 = np.concatenate([X[v], s.s * U[gv], [1.]]); return max(float(c.mean() + mp.MAXW * c.max() + mp.W5 * h5 @ s.Q5[u] @ h5), 0.), {gu: gv}

    def start(s):
        s.heap = []; s.ver = np.zeros(s.nt, int); s.n = int(s.alive.sum()); s.worst = 0.; [s.push(u) for u in range(s.nt)]

    def push(s, u):
        if s.locked[u] or not s.vfaces[u]: return
        best = None
        for v in s.neighbours(u):
            c = s.candidate(u, v)
            if c is not None and (best is None or c[0] < best[0]): best = (c[0], v, c[1])
        if best: heapq.heappush(s.heap, (best[0], int(u), best[1], best[2], int(s.ver[u])))

    def step(s):
        """One collapse; False when nothing is left."""
        while s.heap:
            cost, u, v, gv, k = heapq.heappop(s.heap)
            if k != s.ver[u] or not s.vfaces[u]: continue
            c = s.candidate(u, v)
            if c is None or abs(c[0] - cost) > 1e-12 + 1e-6 * cost: s.ver[u] += 1; s.push(u); continue
            if s.samp is not None: [s.samp.__setitem__(f, i) for f, i in s.moved_samples(u, v, c).items()]
            ring = s.neighbours(u); fu = set(s.vfaces[u]); edge = fu & s.vfaces[v]
            for f in edge:
                s.alive[f] = False; s.n -= 1
                for w in s.TF[f]: s.vfaces[w].discard(f)
            for f in fu - edge: i = int(np.flatnonzero(s.TF[f] == u)[0]); s.TF[f, i] = v; s.T[f, i] = gv[int(s.T[f, i])]; s.vfaces[v].add(f)
            s.vfaces[u] = set(); s.Q[:, v] += s.Q[:, u]; s.Q5[v] += s.Q5[u]; s.worst = max(s.worst, cost)
            if u in s.bn:
                o = next(iter(s.bn[u] - {v})); s.bn[v].discard(u); s.bn[v].add(o); s.bn[o].discard(u); s.bn[o].add(v); del s.bn[u]
            for w in ring | {v}: s.ver[w] += 1; s.push(w)
            return True
        return False


d, B = glb.load(src); mesh = next(m for m in d['meshes'] if m['name'] == cfg['node'])
sys.path.insert(0, str(P / 'scripts/reduce'))
if plan.get('parts', True): from parts import part_of
else: part_of = lambda c: (np.full(len(c), 'x'), np.zeros(len(c), bool))      # no part names, nothing known as hidden (limit_test.sh)
poses = []
for a in d['animations']:
    end = glb.Pose(d, B, a['name'], 0).length
    for t in np.linspace(0, end, max(3, round(end * cfg.get('hz', 4)))): poses.append(glb.Pose(d, B, a['name'], t))
print('poses', len(poses), flush=True); ch, prims = [], []
for p in mesh['primitives']:
    at = p['attributes']; X = glb.acc(d, B, at['POSITION']).astype(float); T = glb.acc(d, B, p['indices']).reshape(-1, 3).astype(np.int64); ch.append(dict(TEXCOORD_0=glb.acc(d, B, at['TEXCOORD_0']), T=T, material=str(len(prims)))); prims.append((p, X, T))
mp.CHART.update(mp.chart_masks(ch)); image = lambda i: Image.open(io.BytesIO(bytes(B[(v := d['bufferViews'][d['images'][d['textures'][i]['source']]['bufferView']]).get('byteOffset', 0):][:v['byteLength']]))).convert('RGB'); S = []
# two open borders on the same line (body and head at the neck, parts with different weights) have to keep the same points, or a slit opens between them
def rim(X, T, J, W):
    q = np.unique(np.concatenate([X.round(6), J, W.round(4)], 1), axis=0, return_inverse=True)[1].reshape(-1)[T]; e = np.sort(np.concatenate([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 0]]]), 1); g = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); u, i, n = np.unique(e, axis=0, return_inverse=True, return_counts=True); f = np.unique(g[n[i.reshape(-1)] == 1]); return f, q
RIM = []
for k, (p, X, T) in enumerate(prims):
    J, W = glb.weights(d, B, p); f, q = rim(X, T, J, W); tid = np.zeros(len(X), int); tid[T.ravel()] = q.ravel(); RIM += [(tuple(x), (k, t)) for x, t in zip(X[f].round(5).tolist(), tid[f].tolist())]
own = {}; [own.setdefault(x, set()).add(o) for x, o in RIM]; SHARED = {x for x, o in own.items() if len(o) > 1}; print('border points shared by two borders', len(SHARED), flush=True)
for k, (p, X, T) in enumerate(prims):
    m = d['materials'][p['material']]; tex = [ndimage.gaussian_filter(np.asarray(image(m['pbrMetallicRoughness']['baseColorTexture']['index']).resize((1024, 1024)), np.float32), (plan.get('blur', 1.5), plan.get('blur', 1.5), 0))]
    if 'openyamm_region_mask' in m.get('extras', {}): tex.append(ndimage.gaussian_filter(np.asarray(image(m['extras']['openyamm_region_mask']['index']).resize((1024, 1024)), np.float32), (plan.get('blur', 1.5), plan.get('blur', 1.5), 0)))
    lab, hidden = part_of(X[T].mean(1)); fw = np.full(len(T), float(plan.get('prims', [1] * 9)[k])); keep = np.zeros(len(T), bool)
    for pre, w in plan.get('weights', {}).items(): fw[[x.startswith(pre) for x in lab]] *= w
    keep |= k in plan.get('keep_prims', [])
    for pre in plan.get('keep', []): keep |= np.array([x.startswith(pre) for x in lab])
    exact = np.zeros(len(T), bool); ce = X[T].mean(1)      # "exact": places that stay byte for byte, unseen triangles too: a whole primitive, or a part inside a box (x0, x1, y0, y1)
    for e in plan.get('exact', []): exact |= (k == e['prim']) & np.array([x.startswith(e.get('part', '')) for x in lab]) & (ce[:, 0] > e.get('box', [-9] * 4)[0]) & (ce[:, 0] < e.get('box', [9] * 4)[1]) & (ce[:, 1] > e.get('box', [-9] * 4)[2]) & (ce[:, 1] < e.get('box', [9] * 4)[3])
    if plan.get('exact'): print('exact', k, int(exact.sum()), dict(zip(*[z.tolist() for z in np.unique(lab[exact], return_counts=True)])), flush=True)
    fw[hidden] *= plan.get('hidden', .1); keep &= ~hidden if plan.get('hidden') else True; keep |= exact; J, W = glb.weights(d, B, p); posed = np.stack([glb.skin(d, B, p, q) for q in poses])
    S.append(Part(f'{k}/x', X, ch[k]['TEXCOORD_0'].astype(float), T, J, W, posed, keep, fw, np.array([i for i, x in enumerate(X.round(5).tolist()) if tuple(x) in SHARED], int), tex)); S[-1].NV = glb.acc(d, B, p['attributes']['NORMAL']).astype(float); S[-1].samp = None; S[-1].guard((hidden & ~exact)[S[-1].keep_idx] if len(hidden) != len(S[-1].TF) else hidden & ~exact) if plan.get('guard') else None; print('primitive', k, len(T), 'kept', int(keep.sum()), 'hidden', int(hidden.sum()), 'free vertices', int((~S[-1].locked).sum()), 'of', S[-1].nt, flush=True)
[s.start() for s in S]; print('heaps', [len(s.heap) for s in S], flush=True); R = {}; done = [False] * len(S)
for c in counts:
    while sum(s.n for s in S) > c:
        live = [i for i, s in enumerate(S) if s.heap]
        if not live: break
        i = min(live, key=lambda i: S[i].heap[0][0]); S[i].step()
    n = [s.n for s in S]; print('RESULT', c, '->', sum(n), n, 'worst', [round(1000 * s.worst ** .5, 3) for s in S], flush=True)
    for k, s in enumerate(S): R[f'{c}_{k}'] = s.T[s.alive].copy()
np.savez(out, **R)
