#!/usr/bin/env python3
"""rd.py <config.json> <source.glb> <level 1|2|3> <total>[,<total>...] [--old]: finds how many triangles each part of a creature is worth at one level.
1. Every part of LOD0 is reduced alone over a ladder of counts (qem.py: error summed over poses of all clips, vertices stay LOD0 vertices).
2. Each step is drawn with a small rasteriser at the largest size of that level (88, 220, 550 px), in the film poses, from 8 sides, between LOD0's other parts. A pixel that changes its part counts 1 (2 at the outline), a pixel
   of the same part whose surface point moved counts up to .5 (that is how far the texture moves). Face, crescent and hands count more (config "weight").
3. The totals are shared out so that the summed error is smallest (convex hull of each part's curve). Prints the error of the installed level by the same measure.
Writes work/reduce/rd/L<level>.npz (all candidates) and L<level>_<total>.json (part -> count), read by build_rd.py."""
import argparse, ctypes, json, sys, time
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parents[2] / 'lod_repair_claude/scripts'), str(H.parents[4] / 'tools')]
from glb import Glb; import qem
LIB = ctypes.CDLL(str(H / 'raster.so')); LIB.part_error.restype = ctypes.c_double; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)


def raster(v, f, w, h):
    v = np.ascontiguousarray(v, np.float32); f = np.ascontiguousarray(f, np.int32); z = np.full(w * h, 1e9, np.float32); i = np.full(w * h, -1, np.int32); b = np.zeros(2 * w * h, np.float32); p = lambda x, t: x.ctypes.data_as(ctypes.POINTER(t))
    if len(f): LIB.raster(p(v, ctypes.c_float), p(f, ctypes.c_int), len(f), w, h, p(z, ctypes.c_float), p(i, ctypes.c_int), p(b, ctypes.c_float))
    return z, i, b.reshape(-1, 2)


def group_of(cfg, name):
    for k, v in cfg['groups'].items():
        if any(name == x or (x.endswith('*') and name.startswith(x[:-1])) for x in v): return k
    return name


def welded(g, mesh, k):
    """points, faces, joints, weights of primitive k, welded exactly as build_lods.py decimate_primitive() does."""
    from build_lods import rows, SKIN
    p = g.d['meshes'][mesh]['primitives'][k]; q = p['attributes']; P = g.acc(q['POSITION']); F = g.acc(p['indices']).reshape(-1, 3).astype(int); skin = np.hstack([rows(g.d, bytes(g.b), q[s]) for s in SKIN if s in q])
    key = np.hstack([P.astype(np.float32).view(np.uint8).reshape(len(P), -1), skin]); _, w = np.unique(key, axis=0, return_inverse=True); w = w.reshape(-1); X = np.zeros((w.max() + 1, 3)); X[w] = P; J = np.zeros((len(X), 4), int); J[w] = g.acc(q['JOINTS_0'])[:, :4]; W = np.zeros((len(X), 4))
    x = g.acc(q['WEIGHTS_0']).astype(float); x /= x.sum(1, keepdims=True); W[w] = x; f = w[F]; ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); return X, f[ok], J, W, w, F[ok]


def seam_edges(g, mesh, k, f, fo):
    """Welded edges at which the two triangles have other texture coordinates."""
    U = g.acc(g.d['meshes'][mesh]['primitives'][k]['attributes']['TEXCOORD_0']).round(5); at = {}; cut = set()
    for t, q in zip(f.tolist(), fo.tolist()):
        for i in range(3):
            a, b, c, d = t[i], t[(i + 1) % 3], q[i], q[(i + 1) % 3]; a, b, c, d = (a, b, c, d) if a < b else (b, a, d, c); u = (*U[c].tolist(), *U[d].tolist())
            if at.setdefault((a, b), u) != u: cut.add((a, b))
    return sorted(cut)


class Rig:
    def __init__(self, cfg, path):
        self.cfg = cfg; self.g = Glb(path); d = self.g.d; self.node = next(x for x in d['nodes'] if x.get('name') == cfg['node'] and 'mesh' in x); r = np.load(Path(cfg['project']) / 'work/rig.npz'); self.names = np.array([str(x) for x in r['parts']]); self.rv = (r['v'] + (np.load(Path(cfg['project']) / cfg['rig_offset']) if 'rig_offset' in cfg else 0)) @ C.T; self.tree = cKDTree(self.rv); self.rp = self.names[r['part']]
        X, F, J, W, L, o = [], [], [], [], [], 0; self.off = []; self.seams = []; self.FO = []; self.weld = []; self.UV = []
        for k in range(len(d['meshes'][self.node['mesh']]['primitives'])):
            x, f, j, w, wd, fo = welded(self.g, self.node['mesh'], k); self.FO.append(fo); self.weld.append(wd); self.UV.append(self.g.acc(self.g.d['meshes'][self.node['mesh']]['primitives'][k]['attributes']['TEXCOORD_0']).astype(float)); self.seams += [(a + o, b + o) for a, b in seam_edges(self.g, self.node['mesh'], k, f, fo)]; X.append(x); F.append(f + o); J.append(j); W.append(w); L.append(self.label(x, f)); self.off.append(o); o += len(x)
        self.FO = np.concatenate(self.FO); self.X, self.F, self.J, self.W, self.L = map(np.concatenate, (X, F, J, W, L)); self.prim = np.concatenate([np.full(len(f), k) for k, f in enumerate(F)])

    def label(self, x, f):
        i = np.array(self.tree.query(x, k=1)); far = i[0] > 1e-4; i = i[1].astype(int); lab = np.array([self.rp[t[0]] if self.rp[t[0]] in (self.rp[t[1]], self.rp[t[2]]) else self.rp[t[1]] for t in i[f]], dtype='U24')
        plug = far[f].any(1); lab[plug] = 'plug'; lab[plug & (x[f][:, :, 1].max(1) < .3)] = 'floor'; return np.array([group_of(self.cfg, n) for n in lab], dtype='U24')

    def pose(self, X, J, W, clip, t):
        s = self.g.d['skins'][self.node['skin']]; IB = self.g.acc(s['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); M = self.g.world(self.g.local(clip, t)); S = np.array([M[j] for j in s['joints']]) @ IB
        return np.einsum('vk,vkab,vb->va', W, S[J][:, :, :3], np.c_[X, np.ones(len(X))])


def views(rig, X, J, W, size, ss, frames=None, sun=False):
    """Screen coordinates of the vertices per (pose, side); the corpse has its own size."""
    out = []; cfg = rig.cfg
    for name, clip, t in (frames or [tuple(p) for p in cfg['poses']]):
        lo, hi = rig.g.box(rig.lod0, rig.g.local(clip, t), rig.node['skin']); s = size * (1.5 if name == 'Dead' else 1) * ss / np.linalg.norm(hi - lo); p = rig.pose(X, J, W, clip, t); mid = (lo + hi) / 2; R = np.linalg.norm(hi - lo) / 2 * s
        for a in range(8):
            z = np.pi / 4 * a; e = np.radians((25, 55)[a % 2] if sun else 6 if name[0] != 'D' else 20); D = np.array([np.sin(z) * np.cos(e), np.sin(e), np.cos(z) * np.cos(e)]); u = np.cross([0, 1, 0], D); u /= np.linalg.norm(u); w = np.cross(D, u); q = p - mid; h = int(2 * R + 4); out.append((np.c_[q @ u * s + R + 2, -(q @ w) * s + R + 2, -(q @ D) * s], h, s))
    return out


def shape(rig, group, f):
    """The triangles drawn for the reduced triangles f of a group at a far level: plus the lining, the outer triangles turned over."""
    lin = None if rig.top else rig.cfg['lining'].get(group)
    if not lin or not len(f): return f
    if lin == 'all' and not hasattr(rig, 'turn'): return np.r_[f, f[:, ::-1]]
    if hasattr(rig, 'turn'): return np.r_[f, rig.turn[f'{group}|{len(f)}']]
    k = rig.lined[group][f].any(1); b = f[k][:, ::-1]; shut = [q for q in (rig.cfg.get('closing', {}).get(p) for p in rig.cfg['lining_parts'][group]) if q]
    if not shut: return np.r_[f, b]
    v = np.unique(rig.F[rig.L == shut[0]]); apex = int(v[np.linalg.norm(rig.X[v] - rig.X[v].mean(0), axis=1).argmin()]); e = {tuple(x) for x in np.r_[b[:, :2], b[:, 1:], b[:, [2, 0]]].tolist()}; hem = rig.X[np.unique(rig.F[rig.L == rig.cfg['lining_parts'][group][0]])][:, 1].min() + .02      # the hem's lining is closed by a fan (build_rd.py)
    fan = [(d, c, apex) for c, d in e if (d, c) not in e and (rig.X[c, 1] > hem or rig.X[d, 1] > hem)]; return np.r_[f, b, np.array(fan, f.dtype).reshape(-1, 3)]


def turned(rig, lad, pool):
    """Config "turned": a lining is the reduced cloth itself turned over, without the triangles that no clip shows (poses of collapse_poses, 46 directions, before LOD0's other parts)."""
    cfg = rig.cfg; owner = {p: k for k, v in cfg['lining_parts'].items() for p in v}; own = np.array([owner.get(x, x) for x in rig.L]); D = [(e, a) for e, n in ((-45, 8), (-15, 12), (10, 12), (40, 8), (70, 6)) for a in np.arange(n) * 2 * np.pi / n + e]; todo = [(x, n) for x in cfg['lining'] for n in lad[x]]; out = {}; V = []
    for c, t in [(None, 0)] + [(c, t) for _, c, t in cfg['collapse_poses']]:
        p = rig.X if c is None else rig.pose(rig.X, rig.J, rig.W, c, t); lo, hi = p.min(0), p.max(0); q = p - (lo + hi) / 2; s = 350 / (2 * np.linalg.norm(q, axis=1).max())
        for e, a in D: e = np.radians(e); v = np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)]); u = np.cross([0, 1, 0], v); u /= np.linalg.norm(u); V.append(np.c_[q @ u * s + 177, -(q @ np.cross(v, u)) * s + 177, -(q @ v) * s])
    def one(xn):
        x, n = xn; f = lad[x][n]; b = f if cfg['lining'][x] == 'all' else f[rig.lined[x][f].all(1)]; b = b[:, ::-1]; m = np.r_[f, b, rig.F[own != x]]; t = np.zeros(len(m), int)
        for v in V: i = raster(v, m, 354, 354)[1]; t += np.bincount(i[i >= 0], minlength=len(m))
        z = t[len(f):len(f) + len(b)]; lost = np.sort(z); cut = lost[min(np.searchsorted(np.cumsum(lost), cfg.get('unseen_lining', .003) * z.sum()), len(z) - 1)] if len(z) else 0; return f'{x}|{n}', b[z > cut]
    for k, b in pool.map(one, todo): out[k] = b
    return out


def main():
    a = argparse.ArgumentParser(); a.add_argument('config', type=Path); a.add_argument('source'); a.add_argument('level', type=int); a.add_argument('totals'); a.add_argument('--fresh', action='store_true'); a.add_argument('--shadow', action='store_true', help='budgets of a shadow mesh: outline only, at the largest size in the shadow map'); a = a.parse_args(); cfg = json.loads(a.config.read_text())
    if a.shadow: cfg['lining'] = cfg['shadow_lining']; cfg['weight'] = {}; cfg['min'] = {}
    if a.level < 2 and not a.shadow: cfg.update(cfg.get('near', {}))
    rig = Rig(cfg, a.source); lod0 = rig.lod0 = rig.g.mesh(rig.node['mesh']); size = ({0: 420, 1: 282, 2: 211, 3: 70} if a.shadow else {0: 900, 1: 550, 2: 220, 3: 88})[a.level]; ss = {0: 1, 1: 1, 2: 2, 3: 3}[a.level]; out = Path(cfg['project']) / 'work/reduce/rd'; out.mkdir(exist_ok=True); t0 = time.time()
    groups = [x for x in dict.fromkeys(rig.L.tolist())]; inner = {x for v in cfg['lining_parts'].values() for x in v}; rig.lined = {}
    for k, parts in cfg['lining_parts'].items():
        if cfg['lining'].get(k) != 'all': v = np.unique(rig.F[np.isin(rig.L, parts)]); rig.lined[k] = cKDTree(rig.X[v] if not cfg.get('turned') else np.r_[rig.X[v], *(np.einsum('c,fcd->fd', w, rig.X[rig.F[np.isin(rig.L, parts)]]) for w in np.array([[1, 1, 1], [1.5, 1.5, 0], [0, 1.5, 1.5], [1.5, 0, 1.5], [2, .5, .5], [.5, 2, .5], [.5, .5, 2]]) / 3)]).query(rig.X)[0] < cfg.get('lined_dist', 1e-3)
    owner = {p: k for k, v in cfg['lining_parts'].items() for p in v}; gid = {x: i for i, x in enumerate(groups)}; own = np.array([gid[owner.get(x, x)] for x in rig.L])
    # ---- ladders
    near = a.level < 2 and not a.shadow; seen = np.load(out / 'seen.npy'); top = near and a.level == 0; whole = {x for x in groups if x not in cfg['reduce0']} if top else set(cfg['whole1']) if near else set(); drawn = seen > (cfg.get('unseen', 10) if top else -1); cache = out / ('ladders_uv0.npz' if top else 'ladders_uv.npz' if near else 'ladders.npz'); frames = [(n, c, t) for n, c, t in cfg['collapse_poses']]
    if a.fresh or not cache.exists():
        Q = [rig.X] + [rig.pose(rig.X, rig.J, rig.W, c, t) for _, c, t in frames]; jobs = {}
        with ProcessPoolExecutor(6) as ex:
            for x in groups:
                if x in inner or (top and x in whole): continue
                m_ = np.flatnonzero((rig.L == x) & (seen > cfg.get('unseen', 10))); f = rig.F[m_]; u, w = np.unique(f, return_inverse=True); n = len(f); t = sorted({max(2, int(round(n * .87 ** k))) for k in range(60)}); pk = int(rig.prim[m_[0]]); assert (rig.prim[m_] == pk).all(), x
                jobs[x] = (u, m_, ex.submit(qem.ladder, np.array([q[u] for q in Q]), w.reshape(-1, 3), t, cfg.get('border', 2.0), np.where(rig.lined[x][u], cfg.get('lined', 1), 1.) if x in rig.lined and x != 'Skirt' else None, (), [int(i) for i in np.flatnonzero(rig.lined[x][u])] if top and x in rig.lined else (), rig.FO[m_] if near else None, rig.UV[pk] if near else None, (2 if top else 5) / 2048))
            C_, ids = {}, {}
            for x, (u, m_, j) in jobs.items():
                for n, (f, _, i) in j.result().items():
                    k = f'{x}|{n}'; pk = int(rig.prim[m_[0]]); C_[k] = rig.off[pk] + rig.weld[pk][f] if near else u[f]; ids[k] = f if near else m_[i]      # near: texture vertices per corner
        np.savez(cache, **C_); np.savez(cache.with_name(cache.stem + '_ids.npz'), **ids); print('ladders', len(C_), f'{time.time() - t0:.0f} s', flush=True)
    rig.top = top; C_ = dict(np.load(cache)); lad = {}
    for k, f in C_.items():
        x, n = k.rsplit('|', 1)
        if x not in whole: lad.setdefault(x, {})[int(n)] = f
    if cfg.get('turned') and not near and cfg['lining']:
        t_ = out / 'turned.npz'
        if a.fresh or not t_.exists():
            with ThreadPoolExecutor(6) as ex: np.savez(t_, **turned(rig, lad, ex))
            print('turned', f'{time.time() - t0:.0f} s', flush=True)
        rig.turn = dict(np.load(t_)); [rig.turn.setdefault(f'{x}|0', np.zeros((0, 3), int)) for x in cfg['lining']]
    stay = (np.isin(rig.L, sorted(whole)) if top else np.isin(own, [gid[x] for x in whole])) & drawn; keep = rig.F[stay]; keep_own = own[stay]      # LOD1 takes these from LOD0 (lining_fit.py)
    # ---- errors
    V = views(rig, rig.X, rig.J, rig.W, size, ss, sun=a.shadow); wt = np.array([cfg['weight'].get(x, 1.) for x in groups]); full = []
    def base(v):
        s, h, sc = v; z, i, b = raster(s, rig.F, h, h); p = np.where(i >= 0, own[i], -1); f = rig.F[i]; B = (rig.X[f[:, 0]] * b[:, :1] + rig.X[f[:, 1]] * b[:, 1:] + rig.X[f[:, 2]] * (1 - b.sum(1, keepdims=True))).astype(np.float32); return z, p, B
    with ThreadPoolExecutor(8) as ex: full = list(ex.map(base, V))
    area = sum(int((p >= 0).sum()) for _, p, _ in full)
    def score(z, p, B, z2, p2, B2, sc):
        if a.shadow: return float(((p < 0) != (p2 < 0)).sum())
        w = np.maximum(np.where(p >= 0, wt[p], 1), np.where(p2 >= 0, wt[p2], 1)); d = np.where(p != p2, np.where((p < 0) | (p2 < 0), 2., 1.), np.where(p >= 0, .5 * np.minimum(np.linalg.norm(B - B2, axis=1) * sc / (1.5 * ss), 1), 0)); return float((d * w).sum())
    def draw(s, h, f): z, i, b = raster(s, f, h, h); t = f[i] if len(f) else np.zeros((h * h, 3), int); return z, i, (rig.X[t[:, 0]] * b[:, :1] + rig.X[t[:, 1]] * b[:, 1:] + rig.X[t[:, 2]] * (1 - b.sum(1, keepdims=True))).astype(np.float32)
    def part(x):
        me = gid[x]; rest = rig.F[own != me]; ro = own[own != me]; ns = sorted(lad[x]); e = np.zeros(len(ns) + 1); sh = [np.zeros((0, 3), int)] + [shape(rig, x, lad[x][n]) for n in ns]
        sh = [np.ascontiguousarray(f, np.int32) for f in sh]; w32 = np.ascontiguousarray(wt, np.float32); X32 = np.ascontiguousarray(rig.X, np.float32); fp = lambda y: y.ctypes.data_as(ctypes.POINTER(ctypes.c_float)); ip = lambda y: y.ctypes.data_as(ctypes.POINTER(ctypes.c_int))
        for (s, h, sc), (z, p, B) in zip(V, full):
            z1, i1, B1 = draw(s, h, rest); p1 = np.where(i1 >= 0, ro[i1], -1).astype(np.int32); s = np.ascontiguousarray(s, np.float32); p = p.astype(np.int32); B = np.ascontiguousarray(B, np.float32); B1 = np.ascontiguousarray(B1, np.float32); zb, idb, bc = np.zeros(h * h, np.float32), np.zeros(h * h, np.int32), np.zeros(2 * h * h, np.float32)
            for k, f in enumerate(sh): e[k] += LIB.part_error(fp(s), ip(f), len(f), h, h, fp(X32), fp(z1), ip(p1), fp(B1), ip(p), fp(B), fp(w32), me, ctypes.c_float(-1 if a.shadow else sc / (1.5 * ss)), fp(zb), ip(idb), fp(bc))
        return x, [len(f) for f in sh], [0] + ns, e
    with ThreadPoolExecutor(8) as ex: curve = {x: (n, k, e) for x, n, k, e in ex.map(part, lad)}
    print(f'errors {time.time() - t0:.0f} s, drawn area {area}', flush=True)
    # ---- the installed level by the same measure
    m = rig.g.mesh(lod0 and rig.g.d['meshes'][rig.node['mesh']]['extras']['openyamm_shadow_lods' if a.shadow else 'openyamm_lods'][a.level if a.shadow else max(a.level - 1, 0)]); lab = np.array([group_of(cfg, n) for n in rig.rp[rig.tree.query(m['P'][m['F']].mean(1))[1]]], dtype='U24') if cfg.get('lofted') else rig.label(m['P'], m['F']); own2 = np.array([gid.get(owner.get(x, x), 0) for x in lab]); full_w = np.zeros((len(m['P']), 4)); order = np.argsort(-m['W'], 1)[:, :4]; full_w = np.take_along_axis(m['W'], order, 1); full_w /= full_w.sum(1, keepdims=True)
    V2 = views(rig, m['P'], np.take_along_axis(m['J'], order, 1), full_w, size, ss, sun=a.shadow); per = np.zeros(len(groups)); tot = 0
    for (s, h, sc), (z, p, B) in zip(V2, full):
        z2, i2, b = raster(s, m['F'], h, h); f = m['F'][i2]; B2 = m['P'][f[:, 0]] * b[:, :1] + m['P'][f[:, 1]] * b[:, 1:] + m['P'][f[:, 2]] * (1 - b.sum(1, keepdims=True)); tot += score(z, p, B, z2, np.where(i2 >= 0, own2[i2], -1), B2, sc)
    print(f'installed LOD{a.level}: {len(m["F"])} triangles, error {100 * tot / area:.2f} % of the drawn area'); have = {x: int((own2 == gid[x]).sum()) for x in lad}
    # ---- sharing out
    hull = {}
    for x, (n, k, e) in curve.items():
        p = sorted(zip(n, e, k)); h = []
        for q in p:
            if h and q[1] >= h[-1][1]: continue
            while len(h) > 1 and (h[-1][1] - h[-2][1]) * (q[0] - h[-1][0]) >= (q[1] - h[-1][1]) * (h[-1][0] - h[-2][0]): h.pop()
            h.append(q)
        hull[x] = h
    steps = sorted(((h[i][1] - h[i - 1][1]) / (h[i][0] - h[i - 1][0]), x, i) for x, h in hull.items() for i in range(1, len(h)))
    for T in map(int, a.totals.split(',')):
        low = cfg.get('min', {}).get(str(a.level), {}); at = {x: next((i for i, q in enumerate(h) if q[2] >= low.get(x, int(near and x not in cfg.get("may_go", ()))) ), len(h) - 1) for x, h in hull.items()}; n = sum(hull[x][i][0] for x, i in at.items())
        for g_, x, i in steps:
            d = hull[x][i][0] - hull[x][i - 1][0]
            if n + d > T or at[x] != i - 1: continue
            at[x] = i; n += d
        pick = {x: hull[x][i][2] for x, i in at.items()}; fs = [shape(rig, x, lad[x][k]) for x, k in pick.items() if k]; ow = np.concatenate([np.full(len(shape(rig, x, lad[x][k])), gid[x]) for x, k in pick.items() if k]); f = np.concatenate(fs + [keep]); ow = np.r_[ow, keep_own]; e = 0
        for (s, h, sc), (z, p, B) in zip(V, full): z2, i2, B2 = draw(s, h, f); e += score(z, p, B, z2, np.where(i2 >= 0, ow[i2], -1), B2, sc)
        print(f'total {T}: {len(f)} triangles, error {100 * e / area:.2f} %   ' + ' '.join(f'{x}:{hull[x][i][0]}({have[x]})' for x, i in sorted(at.items()))); print('   whole:', len(keep)) if len(keep) else None; (out / f"{'S' if a.shadow else 'L'}{a.level}_{T}.json").write_text(json.dumps(pick))


if __name__ == '__main__': main()
