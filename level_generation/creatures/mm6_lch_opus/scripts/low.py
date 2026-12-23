"""Step 2b: the game mesh: every visible part thinned to its triangle budget (MeshLab quadric collapse), sheets of cloth thinned and given a
back side. Openings get a closing cap (parts Plug.*). Writes work/s_low.npz and s_high.npz. Run with claude_shared/meshlab_venv."""
import sys, json, math, hashlib
from pathlib import Path
import numpy as np, pymeshlab as ml
from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); import skel, forms; B = json.loads((P / 'scripts/budget.json').read_text()); OUT = {}; HI = {}
def clean(v, f):
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; u, i = np.unique(f, return_inverse=True); return v[u], i.reshape(-1, 3)
def tri(q): q = np.asarray(q); return q if q.shape[1] == 3 else np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
def comps(v, f, drop=40):
    """Drops tiny loose islands left by the visibility cut."""
    p = np.arange(len(v))
    while True:
        m = np.minimum.reduce([p[f[:, 0]], p[f[:, 1]], p[f[:, 2]]]); q = p.copy()
        for i in range(3): np.minimum.at(q, f[:, i], m)
        q = q[q]
        if (q == p).all(): break
        p = q
    l = p[f[:, 0]]; u, c = np.unique(l, return_counts=True); return f[np.isin(l, u[c >= drop])]
def thin(v, f, n, qual=None, bw=1.0, planar=True):
    if len(f) <= n: return v, f
    kw = {} if qual is None else {'v_scalar_array': np.asarray(qual, float)}; ms = ml.MeshSet(verbose=False); ms.add_mesh(ml.Mesh(v, f.astype(np.int32), **kw)); ms.meshing_decimation_quadric_edge_collapse(targetfacenum=int(n), qualitythr=.35, preserveboundary=True, boundaryweight=bw, preservenormal=True, optimalplacement=True, planarquadric=planar, planarweight=.0008, qualityweight=qual is not None, autoclean=True); m = ms.current_mesh(); return clean(m.vertex_matrix().copy(), m.face_matrix().copy())
def dens(n, v):
    """More triangles where the eye rests: quality 0..1 per vertex."""
    if n == 'Skull': o = np.array([0, .004, 1.688]); p = (v - o) / 1.07; return .10 + .9 * ((p[:, 1] < -.045) & (p[:, 2] < .045)) + .4 * ((p[:, 1] < -.075) & (p[:, 2] < .04)) + .55 * ((p[:, 2] < -.004) & (p[:, 1] > -.045))
    if n == 'Jaw': return .60 + .40 * (v[:, 1] < -.055)
    return None
RIM = np.load(P / 'work/neck_rim.npy')
def rule(n, v, f):
    """Hand-written cuts of surface that is never seen; same rule for the high and the low mesh."""
    cut = B.get('cut', {}).get(n)
    if not cut: return np.ones(len(f), bool)
    c = v[f].mean(1); nn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-15; h = (c - [0, .018, 0])[:, :2]; h /= np.linalg.norm(h, axis=1)[:, None] + 1e-15
    return eval(cut, {'c': c, 'np': np, 'inward': (nn[:, :2] * h).sum(1) < -.25, 'rim': lambda: np.sqrt(((c[:, None, :] - RIM[None, ::3]) ** 2).sum(2)).min(1)})
W = np.array([[1/3, 1/3, 1/3], [.8, .1, .1], [.1, .8, .1], [.1, .1, .8], [.45, .45, .1], [.1, .45, .45], [.45, .1, .45]])
def shown(v, f, hv, hn, tree):
    """A low face stays when any sample on it lies on seen surface that faces the same way."""
    if not len(f): return np.zeros(0, bool)
    q = np.einsum('kj,fjd->fkd', W, v[f]); n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-15
    d, i = tree.query(q.reshape(-1, 3), k=8); near = d <= d[:, :1] + .003; ok = (near & ((hn[i] * np.repeat(n, len(W), 0)[:, None]).sum(2) > .2)).any(1).reshape(len(f), -1).any(1)
    ed = {}                                                # only whole hidden areas go; a lone face in a fold would leave a slit
    for a, t in enumerate(f):
        for x in range(3): ed.setdefault(tuple(sorted((t[x], t[(x + 1) % 3]))), []).append(a)
    nb = [set() for _ in f]
    for q_ in ed.values():
        for a in q_: nb[a].update(q_)
    left = set(np.nonzero(~ok)[0].tolist())
    while left:
        st = [left.pop()]; co = []
        while st:
            a = st.pop(); co.append(a)
            for b in nb[a]:
                if b in left: left.discard(b); st.append(b)
        if len(co) < max(8, .02 * len(f)): ok[co] = True
    return ok
PATH = {}
for x in ('skull', 'arm', 'leg', 'hand', 'neck', 'crown', 'boot', 'wing'): PATH.update(json.loads((P / f'work/p_{x}.json').read_text()))
def facing(v, f):
    """Turns a closed strip so that its faces look outwards (signed volume)."""
    q = v[f]; return f if np.einsum('ij,ij->', q[:, 0], np.cross(q[:, 1], q[:, 2])) > 0 else f[:, ::-1]
def swept(n):
    """Cords, tines and teeth: a few sides along their own curve."""
    d = PATH[n]
    if isinstance(d, (list, tuple)) and isinstance(d[0], list): v, f = np.array(d[0]), np.array(d[1]); return v, (f if n == 'Crown.band' or n.startswith(('Cuff', 'Neck.v', 'Sole')) else facing(v, f))
    V_, F_, o = [], [], 0
    for x in d:
        c, w = np.array(x['p']), np.array(x['w']); teeth, tine = 't' in x, n.startswith('Tine'); m, k = (4, 7) if tine else (3, 3) if teeth else (3, 3 if n in ('Sinew.hand.L', 'Sinew.jaw', 'Sinew.forearm.L', 'Sinew.upperarm.L') else 4)
        if not teeth: q = CubicSpline(np.linspace(0, 1, len(c)), np.c_[c, w])(np.linspace(0, 1, k)); c, w = q[:, :3], np.maximum(q[:, 3], .0004)
        t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; r = np.array(x['n']) if teeth else np.array([0, -1., 0]); r = r - t * (t @ r)[:, None]; r /= np.linalg.norm(r, axis=1)[:, None]; s = np.cross(t, r); fl = x.get('t', 1.); g_ = 1.22 if m == 3 else 1.1; v = []
        for i in range(k):
            for a in np.linspace(0, 2 * math.pi, m, endpoint=False): v.append(c[i] + w[i] * (.72 if n == 'Sinew.hand.L' else 1) * g_ * (r[i] * math.cos(a) * fl + s[i] * math.sin(a)))
        f = [q for i in range(k - 1) for j in range(m) for q in ((i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m), (i * m + j, (i + 1) * m + (j + 1) % m, (i + 1) * m + j))] + [((k - 1) * m, (k - 1) * m + 1, (k - 1) * m + 2)] * (m == 3) + [(0, 2, 1)] * (m == 3); v, f = np.array(v), np.array(f); f = facing(v - v.mean(0), f); V_.append(v); F_.append(f + o); o += len(v)
    v, f = np.concatenate(V_), np.concatenate(F_); return v, f
HJ = np.load(P / 'work/hand_joints.npz')
def loft(n, v, m=4, st=(.0, .13, .50, .86, 1.)):
    """A finger bone keeps its knuckles: a few sections measured on the sculpt along the bone."""
    f, i = int(n[6]), int(n[7]); a, b = HJ[str(f)][i], HJ[str(f)][i + 1]; d = (b - a) / np.linalg.norm(b - a); t = (v - a) @ d; lo, hi = np.percentile(t, (.5, 99.5)); x = np.cross(d, [0, 1., .3]); x /= np.linalg.norm(x); y = np.cross(d, x); V_ = []; last = i == 3 or (f == 1 and i == 2)
    for q in st:
        e = lo + (hi - lo) * q; w = np.abs(t - e) < (hi - lo) * .07; p = v[w]; c = (p.min(0) + p.max(0)) / 2; c += d * (e - (c - a) @ d); h = p - c
        for k in range(m):
            z_ = x * math.cos((k + .5) / m * 2 * math.pi) + y * math.sin((k + .5) / m * 2 * math.pi); g_ = h @ z_; V_.append(c + z_ * g_.max() * (1.16 if .1 < q < .9 else .30 if (q == 1. and last) else .72))
    k = len(st); F_ = [q for i_ in range(k - 1) for j in range(m) for q in ((i_ * m + j, i_ * m + (j + 1) % m, (i_ + 1) * m + (j + 1) % m), (i_ * m + j, (i_ + 1) * m + (j + 1) % m, (i_ + 1) * m + j))] + [(0, j + 1, j) for j in range(1, m - 1)] + [((k - 1) * m, (k - 1) * m + j, (k - 1) * m + j + 1) for j in range(1, m - 1)]; V_, F_ = np.array(V_), np.array(F_); return V_, facing(V_ - V_.mean(0), F_)
RING = ('Rim', 'Buckle')
def ring(n, T):
    """Rings stay round at a small budget when they are swept along their own centre line instead of collapsed."""
    if n == 'Rim': c = RIM; r = .0088; m = 5; k = T // (2 * m); q = np.linspace(0, len(c), k, endpoint=False); c = np.array([np.interp(q, np.arange(len(c) + 1), np.r_[c[:, i], c[0, i]]) for i in range(3)]).T; sec = [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, m, endpoint=False) + .3]
    else:
        h = HI['Buckle'][0]; o = (h.min(0) + h.max(0)) / 2; d = np.linalg.norm((h - o)[:, [0, 2]], axis=1); R0, R1 = np.percentile(d, (.5, 99.5)); y0, y1 = h[:, 1].min(), h[:, 1].max(); cR = (R0 + R1) / 2; w = (R1 - R0) / 2; m = 4; k = T // 8; c = np.array([(o[0] + cR * math.sin(a), y1, o[2] + cR * math.cos(a)) for a in np.linspace(0, 2 * math.pi, k, endpoint=False)]); sec = [(w, 0), (w * .75, y1 - y0 - .001), (-w * .7, y1 - y0 - .001), (-w, 0)]
    t = np.roll(c, -1, 0) - np.roll(c, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]; mid = c.mean(0); out = c - mid; out -= t * (out * t).sum(1)[:, None]; out /= np.linalg.norm(out, axis=1)[:, None]
    up = np.cross(t, out) if n == 'Rim' else np.tile([0, -1., 0], (len(c), 1)); v = np.concatenate([c + out * a + up * b for a, b in sec]); k = len(c); f = []
    for i in range(m if n == 'Rim' else m):
        for j in range(k): a, b, e, g_ = i * k + j, i * k + (j + 1) % k, (i + 1) % m * k + (j + 1) % k, (i + 1) % m * k + j; f += [(a, b, e), (a, e, g_)]
    f = np.array(f); nn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); q = np.tile(c, (m, 1))[f].mean(1) if n == 'Rim' else None; d = v[f].mean(1) - (c[f % k].mean(1) + (0 if n == 'Rim' else up[0] * (sec[1][1] * .4))); return v, (f if (nn * d).sum() > 0 else f[:, ::-1])
for g in B['groups']:
    z = np.load(P / f'work/v_{g}.npz')
    for n in map(str, z['names']):
        if n.startswith('Lace'): HI[n] = clean(z[n + '_v'], tri(z[n + '_f'])); continue      # painted on the boot from the sculpt
        if n not in B['tris']: print('skip', n); continue
        v, f, s = z[n + '_v'], tri(z[n + '_f']), z[n + '_s']; vn = np.zeros_like(v); fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
        for i in range(3): np.add.at(vn, f[:, i], fn)
        vn /= np.linalg.norm(vn, axis=1)[:, None] + 1e-15; HI[n] = clean(v, f[s[f].any(1) & rule(n, v, f)]); bv, bf = clean(v, f); tree = cKDTree(v[s]); T = B['tris'][n]; want = T
        if n.startswith('Hand.f'): HI[n] = clean(v, f)
        if n in ('Cuirass', 'Inner'): continue             # fitted below
        cf = P / 'work/cache' / f"{n}_{hashlib.md5(v.tobytes() + s.tobytes() + repr((3, T, B.get('cut', {}).get(n))).encode()).hexdigest()[:12]}.npz"; cf.parent.mkdir(exist_ok=True)
        if cf.exists() and n not in PATH and n not in RING and not n.startswith('Hand.f'): c_ = np.load(cf); OUT[n] = c_['v'], c_['f']; print(f'{n:18s} cached {len(c_["f"])}'); continue
        for it in range(5 if n not in PATH and n not in RING and not n.startswith('Hand.f') else 0):                                # thin the closed part, drop the hidden low faces, adjust to the budget
            lv, lf = thin(bv, bf, want, dens(n, bv)); k = shown(lv, lf, v[s], vn[s], tree) & rule(n, lv, lf); got = int(k.sum())
            if abs(got - T) < .06 * T or len(bf) <= want: break
            want = int(np.clip(want * T / max(got, 1), T, 4 * T))
        if n in PATH: lv, lf = swept(n); k = np.ones(len(lf), bool); got = len(lf)
        if n.startswith('Hand.f'): lv, lf = loft(n, v); k = np.ones(len(lf), bool); got = len(lf)
        if n in RING: lv, lf = ring(n, B['tris'][n]); k = np.ones(len(lf), bool); got = len(lf)
        if not (n in PATH or n in RING or n.startswith('Hand.f')): np.savez(cf, v=clean(lv, lf[k])[0], f=clean(lv, lf[k])[1])
        OUT[n] = clean(lv, lf[k]); print(f'{n:18s} budget {T:5d} closed {len(lf):5d} kept {got:5d}')
def lining(v, f, th=.0030):
    """Cloth: the same sheet again on the inside, sharing the torn edge and the gathered top, so that the game never sees through its back."""
    vn = np.zeros_like(v); fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    for i in range(3): np.add.at(vn, f[:, i], fn)
    vn /= np.linalg.norm(vn, axis=1)[:, None] + 1e-12; e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); s = set(map(tuple, e.tolist())); b = np.array([x for x in s if (x[1], x[0]) not in s]); edge = np.zeros(len(v), bool); edge[b.ravel()] = True; t = np.where(edge, 0, th / 2)[:, None]; m = np.full(len(v), -1); m[~edge] = np.arange((~edge).sum()) + len(v); m[edge] = np.nonzero(edge)[0]
    return np.concatenate([v + vn * t, (v - vn * t)[~edge]]), np.concatenate([f, m[f][:, ::-1]])
for k in ('strips', 'sleeve.L', 'sleeve.R'):
    z = np.load(P / f'work/k_{k}.npz')
    for n in map(str, z['names']): nm = n + k[6:] if k.startswith('sleeve') else n; OUT[nm] = lining(z[n + '_lv'], tri(z[n + '_lf'])); HI[nm] = z[n + '_v'], tri(z[n + '_f'])
# --- openings are closed behind their lining (the game draws front faces only)
def wall(n, o, d, t, m, half=.004):
    """Ring of m points in the middle of a shell's wall, at distance t along the axis d from o."""
    d = d / np.linalg.norm(d); h = HIF[n]; q = h - o; s = q @ d; q = q[np.abs(s - t) < half]; x = np.cross(d, [0, -1., 0]) if abs(d[1]) < .9 else np.cross(d, [0, 0, 1.]); x /= np.linalg.norm(x); y = np.cross(d, x); c = np.array([(q @ x).max() + (q @ x).min(), (q @ y).max() + (q @ y).min()]) / 2; a = np.arctan2(q @ y - c[1], q @ x - c[0]); r = np.hypot(q @ x - c[0], q @ y - c[1]); A = np.linspace(-math.pi, math.pi, m, endpoint=False); R = []
    for b in A: w = np.abs((a - b + math.pi) % (2 * math.pi) - math.pi) < math.pi / m; R.append((r[w].min() + r[w].max()) / 2 if w.any() else np.nan)
    R = np.array(R); bad = np.isnan(R); R[bad] = np.interp(np.nonzero(bad)[0], np.nonzero(~bad)[0], R[~bad]); C = o + d * t + x * c[0] + y * c[1]; return C + np.outer(np.cos(A) * R, x) + np.outer(np.sin(A) * R, y), C, d
def cap(ring, tip, out, mid=None):
    """Fan from a ring to a point, optionally over a second ring, facing `out`."""
    m = len(ring); rs = [ring] + ([mid] if mid is not None else []); v = np.concatenate(rs + [np.asarray(tip)[None]]); f = []
    for i in range(len(rs) - 1): f += [q for j in range(m) for q in ((i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m), (i * m + j, (i + 1) * m + (j + 1) % m, (i + 1) * m + j))]
    k = (len(rs) - 1) * m; f += [(k + j, k + (j + 1) % m, len(v) - 1) for j in range(m)]; f = np.array(f); n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); return v, f if (n @ out).sum() > 0 else f[:, ::-1]
def join(*q): o = np.cumsum([0] + [len(v) for v, f in q]); return np.concatenate([v for v, f in q]), np.concatenate([f + a for (v, f), a in zip(q, o)])
HIF = {}
for a, b in (('boot', 'Boot.L'), ('bracer', 'Bracer.L'), ('belt', 'Belt'), ('cuirass', 'Cuirass')): HIF[b] = np.load(P / f'work/s_{a}.npz')[b + '_v']
kn, an, el, wr = (skel.J[x] for x in ('knee', 'ankle', 'elbow', 'wrist')); up = (kn - an) / np.linalg.norm(kn - an); Z = np.array([0, 0, 1.]); t = (.352 - an[2]) / up[2]
def lip(n, o, d, end, m, depth):
    """Ring just inside an uneven lip: for each direction around the axis, `depth` behind the shell's own edge (end 1: far edge, -1: near edge)."""
    x = np.cross(d, [0, -1., 0]); x /= np.linalg.norm(x); y = np.cross(d, x); q = HIF[n] - o; t = q @ d; s_ = (t > np.median(t)) if end > 0 else (t < np.median(t)); q, t = q[s_], t[s_]; c = np.array([q @ x, q @ y]).mean(1); X, Y = q @ x - c[0], q @ y - c[1]; a = np.arctan2(Y, X); r = np.hypot(X, Y); out = []
    for b in np.linspace(-math.pi, math.pi, m, endpoint=False):
        w = np.abs((a - b + math.pi) % (2 * math.pi) - math.pi) < .20; e = (t[w] * end).max() * end - depth * end; k = np.abs(t[w] - e) < .003; rr = r[w][k]; rr = rr.min() + .35 * (rr.max() - rr.min()); out.append(o + d * e + x * (c[0] + rr * math.cos(b)) + y * (c[1] + rr * math.sin(b)))
    return np.array(out)
r = np.array(PATH['Cuff.L'][0][:14]); OUT['Plug.boot.L'] = cap(r, r.mean(0) - up * .012, up)      # on the cuff's own inner edge
def edge(n, o, d, end, m, wide):
    """The lip itself (outer radius there), for a clean swept shell."""
    x = np.cross(d, [0, -1., 0]); x /= np.linalg.norm(x); y = np.cross(d, x); q = HIF[n] - o; t = q @ d; out = []
    for b in np.linspace(-math.pi, math.pi, m, endpoint=False):
        c = CTR(o, d, t, q); a = np.arctan2(q @ y - c @ y, q @ x - c @ x); w = np.abs((a - b + math.pi) % (2 * math.pi) - math.pi) < .16; lo, hi = np.percentile(t[w], (.4, 99.6)); e = lo + (hi - lo) * end; k = w & (np.abs(t - e) < (hi - lo) * .05); r = np.hypot(q @ x - c @ x, q @ y - c @ y)[k]; r = np.percentile(r, 97 if wide else 4); out.append(o + d * e + c - d * (c @ d) + (x * math.cos(b) + y * math.sin(b)) * r)
    return np.array(out)
_c = {}
def CTR(o, d, t, q):
    if 'c' not in _c: h = q - np.outer(t, d); _c['c'] = h.mean(0)
    return _c['c']
fa = (wr - el) / np.linalg.norm(wr - el); m = 16; E = [edge('Bracer.L', el, fa, *a) for a in ((.07, m, False), (.0, m, True), (.12, m, True), (.5, m, True), (.9, m, True), (1., m, True), (.93, m, False))]; v = np.concatenate(E); f = np.array([q for r in range(len(E) - 1) for j in range(m) for q in ((r * m + j, r * m + (j + 1) % m, (r + 1) * m + (j + 1) % m), (r * m + j, (r + 1) * m + (j + 1) % m, (r + 1) * m + j))]); n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); mid = (f[:, 0] // m >= 2) & (f[:, 0] // m <= 3); ce = v[f].mean(1) - el; ce -= np.outer(ce @ fa, fa) + _c['c']; f = f if (n * ce)[mid].sum() > 0 else f[:, ::-1]; OUT['Bracer.L'] = v, f
OUT['Plug.bracer.L'] = join(cap(E[0], E[0].mean(0) + fa * .010, -fa), cap(E[-1], E[-1].mean(0) - fa * .006, fa))
h = HI['Disc'][0]; o_ = (h.min(0) + h.max(0)) / 2; rr = (h[:, 0].max() - h[:, 0].min()) / 2 + .003; a = np.linspace(0, 2 * math.pi, 16, endpoint=False); dv = np.concatenate([np.c_[o_[0] + rr * k_ * np.cos(a), 0 * a, o_[2] + rr * k_ * np.sin(a)] for k_ in (1, .55)] + [[[o_[0], 0, o_[2]]]])
for q_ in dv: w = np.hypot(h[:, 0] - q_[0], h[:, 2] - q_[2]) < .010; q_[1] = (h[w, 1].min() if w.any() else h[:, 1].min()) - .0006
OUT['Disc'] = cap(dv[:16], dv[32], np.array([0, -1., 0]), dv[16:32])
C0 = np.array([0, .018, 0]); r0, _, _ = wall('Belt', C0, Z, .993, 18); r1, _, _ = wall('Belt', C0, Z, 1.108, 18); OUT['Plug.belt'] = join(cap(r0, [0, .018, .998], -Z), cap(r1, [0, .018, 1.100], Z))
def loops(v, f):
    """Open edges of a sheet as rings of points."""
    u, i = np.unique(np.round(v, 6), axis=0, return_inverse=True); f = i.reshape(-1)[f]; e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); h = set(map(tuple, e.tolist())); nx = {}; L = []
    for a, c in [x for x in h if (x[1], x[0]) not in h]: nx.setdefault(a, []).append(c)
    while nx:
        a = next(iter(nx)); q = [a]
        while a in nx:
            c = nx[a].pop()
            if not nx[a]: del nx[a]
            a = c
            if a == q[0]: break
            q.append(a)
        L.append(u[q])
    return L
# The breastplate is fitted to the sculpt; its neck lining starts on its own open edge
cv, cf_, gr = forms.cuirass(B['tris']['Cuirass'], RIM); OUT['Cuirass'] = clean(cv, cf_)
for q in loops(*OUT['Cuirass']):
    if q.mean(0)[2] > 1.47: m = q.mean(0); c = np.array([0, .030, 1.400]); OUT['Plug.neck'] = cap(q, c, Z, m + (q - m) * [.80, .80, .30] - [0, 0, .030])
sc = np.load(P / 'work/s_cuirass.npz')
for n in ('Hem.L', 'Niche.L', 'Inner'): HI[n] = clean(sc[n + '_v'], tri(sc[n + '_f']))
OUT['Hem.L'] = forms.hem(); OUT['Niche.L'] = forms.niche(sc['Niche.L_v']); OUT['Lip'], OUT['Inner'], OUT['Rib'] = forms.wound(gr, None); HI['Lip'] = OUT['Lip']; HI['Rib'] = HI['Inner']
sk = np.load(P / 'work/s_skull.npz'); HI['Arch'] = clean(sk['Arch_v'], tri(sk['Arch_f'])); OUT['Arch'] = swept('Arch')
j_ = [q for q in loops(*OUT['Belt'])]; OUT['Plug.belt'] = join(*[cap(q, q.mean(0) + [0, 0, .010 if q.mean(0)[2] < 1.05 else -.010], Z * (1 if q.mean(0)[2] > 1.05 else -1)) for q in j_])
tot = {n: len(f) * (2 if n.endswith('.L') and not n.startswith('Sleeve') else 1) for n, (v, f) in OUT.items()}; print('TOTAL', sum(tot.values()))
for n in list(OUT):
    if n.startswith(('Wing.', 'Sole.', 'Hem.', 'Arch', 'Jaw')): o = forms.coherent(*OUT[n]); print(n, 'turned', int((o[1][:, 0] != np.array(OUT[n][1])[:, 0]).sum())); OUT[n] = o
g = {}
for n, c in tot.items(): g[n.split('.')[0]] = g.get(n.split('.')[0], 0) + c
print(g); json.dump(tot, open(P / 'work/low_counts.json', 'w')); np.savez_compressed(P / 'work/s_low.npz', names=np.array(list(OUT)), **{n + '_v': v for n, (v, f) in OUT.items()}, **{n + '_f': np.c_[f, -np.ones(len(f), int)] for n, (v, f) in OUT.items()}); np.savez_compressed(P / 'work/s_high.npz', names=np.array(list(HI)), **{n + '_v': v for n, (v, f) in HI.items()}, **{n + '_f': np.c_[f, -np.ones(len(f), int)] for n, (v, f) in HI.items()})
