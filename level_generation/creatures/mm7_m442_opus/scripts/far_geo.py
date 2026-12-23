"""Far models, step 1: far_geo.py [levels]: LOD1 (half, keeps LOD0's UVs), LOD2 and LOD3 (own UVs later) from the frozen game mesh. Garments with a grid of their own (sleeves, pony tail, hair, sash, hems, border)
are rebuilt from chosen rows and columns of LOD0 vertices, so they stay closed and keep LOD0's weights; everything else is collapsed part by part after its hidden faces are gone.
Writes work/lod/far<level>.npz (v, f, w, fam, uv for LOD1) and work/lod/open.npy (how open every LOD0 triangle lies)."""
import bpy, bmesh, sys, json
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, str(Path(__file__).resolve().parent)); from geo import P, G, PT, NAMES
bpy.ops.wm.read_factory_settings(use_empty=True); V, F, W, PA = G['v'].astype(float), G['f'], G['w'].astype(float), G['part']; VP = PT[PA]; FP = VP[F[:, 0]]; D = P / 'work/lod'; D.mkdir(exist_ok=True); LV = [int(x) for x in sys.argv[sys.argv.index('--') + 1:]] or [1, 2, 3]; eye = np.array([V[VP == f'Eye.{s}'].mean(0) for s in 'LR'])
fams = ['Skin', 'Eye', 'Hair', 'Tail', 'Ribbon', 'Hand', 'Sleeve', 'Blouse', 'Vest', 'Trim', 'Collar', 'Sash', 'Toggle', 'Trousers', 'Hem', 'Boot', 'Sole']; fam = lambda n: 'Sole' if n.endswith(('_sole', '_ball', '_heel')) else 'Trim' if n == 'BlouseHem' else next(x for x in ('Toggle', 'Ribbon', 'Boot') + tuple(fams) if n.startswith(x))
T = json.loads((P / 'scripts/lods.json').read_text())
def openness():
    t = BVHTree.FromPolygons(V.tolist(), F.tolist()); r = np.random.default_rng(0).normal(size=(80, 3)); r /= np.linalg.norm(r, axis=1)[:, None]; X = V[F]; n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; out = np.ones(len(F)); B = [(1/3, 1/3, 1/3), (.7, .15, .15), (.15, .7, .15), (.15, .15, .7)]
    for i in range(len(F)): d = r[r @ n[i] > .15]; out[i] = np.mean([[t.ray_cast(Vector(np.array(b) @ X[i] + n[i] * 4e-4), Vector(x), .25)[0] is None for x in d[::2]] for b in B])
    return out
f_ = D / 'open.npy'; OP = np.load(f_) if f_.exists() and len(np.load(f_)) == len(F) and f_.stat().st_mtime > (P / 'work/rig.npz').stat().st_mtime else openness(); np.save(f_, OP); UV = np.zeros((len(F), 3, 2)); ST = np.zeros(len(F), int)
for k, s in enumerate(('Body', 'Head')): q = np.load(P / f'work/geo_{s}.npz'); UV[q['fid']] = q['uv']; ST[q['fid']] = k
VO = np.zeros(len(V)); k_ = np.zeros(len(V)); np.add.at(VO, F.ravel(), np.repeat(OP, 3)); np.add.at(k_, F.ravel(), 1); VO /= np.maximum(k_, 1); VN = np.zeros_like(V); fn_ = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); [np.add.at(VN, F[:, c], fn_) for c in range(3)]; VN /= np.maximum(np.linalg.norm(VN, axis=1), 1e-12)[:, None]
def sink(u, by, top=9):
    """layers under another garment go inwards, fading out where they are seen"""
    s = np.clip((VO[u] - .02) / .25, 0, 1); return V[u] - VN[u] * (by * (1 - s) * (V[u][:, 2] < top))[:, None]
TR = V[VP == 'Trim']; AH = np.concatenate([V[np.nonzero(VP == f'Sleeve.{s}')[0].min() + np.arange(30)] for s in 'LR'])
def least(q, n, keep=()):
    """n of the points along axis 0 of q (k, m, 3), closed or not, whose loss changes the shape least"""
    ix = list(range(len(q)))
    while len(ix) > n:
        best = None
        for j in range(1, len(ix) - 1):
            if ix[j] in keep: continue
            a, b, c = q[ix[j - 1]], q[ix[j]], q[ix[j + 1]]; t = c - a; l = (t * t).sum(-1) + 1e-12; u = np.clip(((b - a) * t).sum(-1) / l, 0, 1); e = (np.linalg.norm(a + t * u[..., None] - b, axis=-1) * np.sqrt(l) ** .5).mean()
            if best is None or e < best[0]: best = (e, j)
        ix.pop(best[1])
    return ix
def ring_cols(q, n, keep=()): r = least(np.concatenate([q, q[:1]]), n + 1, keep); return r[:-1]      # closed: (cols, rows, 3)
def grid(ids, closed=True, turn=False):
    f = []
    for a, b in zip(ids, ids[1:]):
        n = len(a)
        for s in range(n if closed else n - 1): t = (s + 1) % n; f += [(a[s], a[t], b[s]), (a[t], b[t], b[s])] if turn else [(a[s], a[t], b[t]), (a[s], b[t], b[s])]
    return f
def zip_rings(a, b):
    """two closed rings with different numbers of points, walked together by their share of the way round"""
    f = []; i = j = 0; A, B = len(a), len(b); q = lambda r: np.r_[0, np.cumsum(np.linalg.norm(V[np.roll(r, -1)] - V[r], axis=1))] / np.linalg.norm(V[np.roll(r, -1)] - V[r], axis=1).sum(); ua, ub = q(np.array(a)), q(np.array(b))
    while i < A or j < B:
        if j >= B or i < A and ua[i + 1] <= ub[j + 1]: f.append((a[i % A], a[(i + 1) % A], b[j % B])); i += 1
        else: f.append((a[i % A], b[(j + 1) % B], b[j % B])); j += 1
    return f
def fan(r, flip=False): return [(r[0], r[i], r[i + 1]) if not flip else (r[0], r[i + 1], r[i]) for i in range(1, len(r) - 1)]
def facing(f, part):
    """turn the whole piece the way LOD0's faces look there"""
    f = np.array([t for t in f if len(set(t)) == 3]); k = np.nonzero(FP == part)[0]; c = V[F[k]].mean(1); n = np.cross(V[F[k][:, 1]] - V[F[k][:, 0]], V[F[k][:, 2]] - V[F[k][:, 0]]); m = np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]]); g_ = V[f].mean(1); s = sum(float(m[i] @ n[np.linalg.norm(c - g_[i], axis=1).argmin()]) / (np.linalg.norm(m[i]) + 1e-12) for i in range(len(f))); return f if s > 0 else f[:, ::-1]
def base(n): return int(np.nonzero(VP == n)[0].min())
def built(level):
    B = T['built'][str(level)]; out = []
    for s in 'LR':                                         # sleeve: 5 rows of 15, 11 rows of 30 (6 = hem, 7 = lip, 8-10 lining), closing ring of 15
        n = f'Sleeve.{s}'; b = base(n); up = lambda r: b + r * 15 + np.arange(15); dn = lambda r: b + 75 + r * 30 + np.arange(30); q = V[np.stack([up(r) for r in range(5)], 1)]; cu = ring_cols(q, B['sleeve_up']); q = V[np.stack([dn(r) for r in range(1, 7)], 1)]; cd = ring_cols(q, B['sleeve_down']); R = [up(r)[cu] for r in B['rows_up']]; L_ = [dn(r)[cd] for r in B['rows_down']]; k_ = B['rows_down'].index(6) + 1; f = grid(R) + zip_rings(R[-1], L_[0]) + grid(L_[:k_]) + grid(L_[k_ - 1:], turn=True)      # rows 8, 9, 10 lie under 5, 4, 3: lining and cloth keep the same rows, columns and diagonals and cannot cross
        z = b + 405 + np.arange(15); zc = z[ring_cols(V[z][:, None], B['sleeve_close'])]; f += zip_rings(L_[-1], zc); out.append((n, np.array([t for t in f if len(set(t)) == 3])))
        n = f'Hem.{s}'; b = base(n); g_ = b + np.arange(78).reshape(6, 13); c = ring_cols(V[g_.T], B['hem'][1]); r = B['hem_rows']; out.append((n, facing(grid([g_[i][c] for i in r]), n)))
    b = base('Tail'); g_ = b + np.arange(234).reshape(13, 18); r = least(V[g_], B['tail'][0]); c = ring_cols(V[g_].transpose(1, 0, 2), B['tail'][1]); q = [g_[i][c] for i in r]; out.append(('Tail', facing(grid(q) + fan(q[0], True) + fan(q[-1]), 'Tail')))
    b = base('Hair'); g_ = b + np.arange(468).reshape(9, 52); rim = b + 468 + np.arange(52); low = V[g_[-1]]; o_ = np.array([np.linalg.norm(V[rim] - p, axis=1).argmin() for p in low]); r = least(V[g_], B['hair'][0]); w_ = V[g_].transpose(1, 0, 2).copy(); w_[:, -1] += (w_[:, -1] - w_[:, -1].mean(0)) * 1.5; c = ring_cols(w_, B['hair'][1]); q = [g_[i][c] for i in r]; out.append(('Hair', facing(grid(q) + grid([q[-1], rim[o_[c]]]) + fan(q[0], True), 'Hair')))
    b = base('Sash'); g_ = b + np.arange(240).reshape(12, 20); r = least(V[g_], B['sash'][0]); c = ring_cols(V[g_].transpose(1, 0, 2), B['sash'][1]); q = [g_[i][c] for i in r]; rim = b + 240 + np.arange(40); near = lambda ring, z: [int(rim[np.linalg.norm(V[rim] - V[i], axis=1).argmin()]) for i in ring]; out.append(('Sash', facing(grid([near(q[0], 0)] + q + [near(q[-1], 1)]), 'Sash')))
    if B['trim']:
        b = base('Trim'); X = V[b:b + 460]; cs = B['trim'][2]; p = 0; pieces = []
        d5 = lambda i: np.linalg.norm(X[(i + 1) * 5:(i + 1) * 5 + 5] - X[i * 5:i * 5 + 5], axis=1).mean() if (i + 2) * 5 <= 460 else 9
        size = [int(x) for x in T['trim_sizes']]
        for m, cl in zip(size, T['trim_closed']):
            g_ = b + p + np.arange(m * 5).reshape(m, 5); p += m * 5 + (0 if cl else 10); k = max(6, round(B['trim'][0 if cl else 1])); c = ring_cols(V[g_], k) if cl else least(V[g_], k); q = [g_[i][cs] for i in c]; f = []
            for i in range(len(q) if cl else len(q) - 1): a, e = q[i], q[(i + 1) % len(q)]; f += [t for x in range(len(cs) - 1) for t in ((a[x], e[x], e[x + 1]), (a[x], e[x + 1], a[x + 1]))]
            pieces.append(facing(f, 'Trim'))
        assert p == 460, p; out.append(('Trim', np.concatenate(pieces)))
    return out
def collapse(name, part, faces, n, dens=None, uv=False, move=None):
    """plain edge collapse of these LOD0 faces to n triangles; dens(point) 0..1 = how dense they should stay"""
    n = min(n, len(faces)); f = F[faces]; u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); X = V[u].copy()
    if move is not None: X = move(X, u)
    me.from_pydata(X.tolist(), [], i.reshape(-1, 3).tolist()); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o
    if uv: me.uv_layers.new(name='UVMap').data.foreach_set('uv', UV[faces].ravel())
    for j, nm in enumerate(NAMES):
        k = np.nonzero(W[u, j] > 1e-4)[0]
        if len(k): g_ = o.vertex_groups.new(name=f'j{j}'); [g_.add([int(x)], float(W[u[x], j]), 'REPLACE') for x in k]
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / len(faces); m.use_collapse_triangulate = True
    if dens: g_ = o.vertex_groups.new(name='dens'); [g_.add([a], float(np.clip(1 - dens(x), .04, 1)), 'REPLACE') for a, x in enumerate(X)]; m.vertex_group = 'dens'; m.vertex_group_factor = T['factor']
    bpy.ops.object.modifier_apply(modifier='d'); me = o.data; v = np.array([x.co[:] for x in me.vertices]); f = np.array([p.vertices[:] for p in me.polygons]); w = np.zeros((len(v), W.shape[1])); gi = {g_.index: int(g_.name[1:]) for g_ in o.vertex_groups if g_.name != 'dens'}
    for x in me.vertices:
        for e in x.groups:
            if e.group in gi: w[x.index, gi[e.group]] = e.weight
    uu = np.array([l.uv[:] for l in me.uv_layers[0].data]).reshape(-1, 3, 2) if uv else None; bpy.data.objects.remove(o); return v, f, w, uu
def rims(f):
    """open edges of a triangle list as lists of vertex numbers"""
    e = {}; [e.setdefault(tuple(sorted((t[i], t[(i + 1) % 3]))), []).append((t[i], t[(i + 1) % 3])) for t in f.tolist() for i in range(3)]; nx = {}; [nx.setdefault(x[0][0], []).append(x[0][1]) for x in e.values() if len(x) == 1]; out = []
    while nx:
        c = [next(iter(nx))]
        while c[-1] in nx:
            k = nx[c[-1]]; t = k.pop()
            if not k: del nx[c[-1]]
            if t == c[0]: break
            c.append(t)
        out.append(c)
    return out
def trim_line():
    """the outer top edge of the vest's light border, as dense points: there the far vest ends, so vest and border are one sheet with an even edge"""
    b = base('Trim'); p = 0; out = []
    for m, cl in zip(T['trim_sizes'], T['trim_closed']):
        q = V[b + p + np.arange(m * 5).reshape(m, 5)[:, 2]]; p += m * 5 + (0 if cl else 10); q = np.concatenate([q, q[:1]]) if cl else q; out.append(np.concatenate([q[:-1] + (q[1:] - q[:-1]) * t for t in np.linspace(0, 1, 9)[:-1]]))
    return np.concatenate(out)
def skirt(v, f, w, s, level):
    """one trouser leg sewn to the top ring of its cuff"""
    b = base(f'Hem.{s}'); g_ = b + np.arange(78).reshape(6, 13); h = g_[1][ring_cols(V[g_.T], T['built'][str(level)]['hem'][1])]; q = 1 if s == 'L' else -1; r = max((x for x in rims(f) if v[x][:, 2].mean() < .6 and v[x][:, 0].mean() * q > 0), key=len); c = V[h].mean(0); an = lambda X: np.arctan2(X[:, 1] - c[1], X[:, 0] - c[0]); A, B = v[r], V[h]; A_, B_ = A[np.argsort(an(A))], B[np.argsort(an(B))]; wa, wb = w[np.array(r)[np.argsort(an(A))]], W[h[np.argsort(an(B))]]; a, b_ = np.sort(an(A)), np.sort(an(B)); na, nb = len(a), len(b_); j0 = int(np.abs(np.angle(np.exp(1j * (b_ - a[0])))).argmin()); i = j = 0; F_ = []; A2 = np.r_[a, a[0] + 2 * np.pi]; B2 = np.unwrap(np.r_[b_[j0:], b_[:j0], b_[j0]]); B2 = B2 + 2 * np.pi * np.round((a[0] - B2[0]) / (2 * np.pi)); ib = np.r_[np.arange(j0, nb), np.arange(j0), j0]
    while i < na or j < nb:
        if j >= nb or i < na and A2[i + 1] <= B2[j + 1]: F_.append((i, (i + 1) % na, na + ib[j])); i += 1
        else: F_.append((i % na, na + ib[j + 1], na + ib[j])); j += 1
    X = np.concatenate([A_, B_]); F_ = np.array(F_); m = np.cross(X[F_[:, 1]] - X[F_[:, 0]], X[F_[:, 2]] - X[F_[:, 0]]); out = (m[:, :2] * (X[F_].mean(1)[:, :2] - c[:2])).sum(1).sum(); print('leg', s, na, 'to', nb); return X, F_ if out > 0 else F_[:, ::-1], np.concatenate([wa, wb])
def face_d(level):
    def d(c):
        z = c[2] - eye[0, 2]; e = np.linalg.norm((eye - c)[:, [0, 2]], axis=1).min(); fr = c[1] < -.06; ear = abs(c[0]) > .078
        return float(np.clip(.10 + .30 * (c[1] < -.05) * (c[2] > 1.38) + (.75 * np.exp(-(e / .018) ** 4) + .55 * np.exp(-((z + .062) / .018) ** 4) * (abs(c[0]) < .036) + .35 * np.exp(-((z + .030) / .02) ** 2) * (abs(c[0]) < .02)) * fr + .35 * ear, 0, 1))
    return d
def limit(w):
    t = np.argsort(-w, axis=1)[:, 4:]; w = w.copy(); np.put_along_axis(w, t, 0, 1); return w / np.maximum(w.sum(1), 1e-9)[:, None]
CL = np.load(P / 'work/clips.npz')
def twins(v, f, w, fa, n):
    """the n triangles whose back side one looks at most often (over the clips, from 14 directions, rays as in see_through.py) get a reversed copy 0.8 mm inside"""
    B, BR = G['pos'], G['R']; hit = np.zeros(len(f)); rays = holes = 0
    for cl, fr in (('Standing', (30,)), ('Walking', (8, 25)), ('Jog', (5, 15)), ('Fidget', (20, 50)), ('Attack', (10, 18, 27, 40)), ('Hit', (8, 15)), ('Death', (10, 20, 32)), ('Dead', (0,))):
        for i in fr:
            R, p = CL[cl + '|R'][i], CL[cl + '|p'][i]; A = R @ BR.transpose(0, 2, 1); X = np.einsum('vj,jab,vb->va', w, A, v, optimize=True) + w @ (p - np.einsum('jab,jb->ja', A, B)); m = np.cross(X[f[:, 1]] - X[f[:, 0]], X[f[:, 2]] - X[f[:, 0]]); tr = BVHTree.FromPolygons(X.tolist(), f.tolist())
            for az, el in [(a, e) for e in (-25, 15) for a in range(0, 360, 60)] + [(0, -60), (0, 60)]:
                z, e = np.radians([az + 7 * i, el]); D = -np.array([np.sin(z) * np.cos(e), -np.cos(z) * np.cos(e), np.sin(e)]); u = np.cross(D, [0, 0, 1]); u /= np.linalg.norm(u); q = np.cross(u, D); a, b, s = X @ u, X @ q, X @ D
                for x in np.arange(a.min(), a.max(), .02):
                    for y in np.arange(b.min(), b.max(), .02):
                        O = u * x + q * y + D * (s.min() - .1); h = tr.ray_cast(O, D); rays += 1
                        if h[2] is None or m[h[2]] @ D <= 0: continue
                        d0 = h[3]; dist = d0; f0 = h[2]; ok = False
                        for _ in range(8):
                            h = tr.ray_cast(O + D * (dist + 1e-4), D)
                            if h[2] is None: break
                            dist += h[3] + 1e-4
                            if m[h[2]] @ D <= 0: ok = dist - d0 < .025; break
                        if not ok: hit[f0] += 1
    k = np.argsort(-hit)[:n]; k = k[hit[k] > 0]; m = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); m /= np.maximum(np.linalg.norm(m, axis=1), 1e-12)[:, None]; T_ = f[k][:, ::-1]; nv = v[T_].reshape(-1, 3) - np.repeat(m[k], 3, 0) * .0008; print('TWINS', len(k), 'cover', int(hit[k].sum()), 'of', int(hit.sum()), 'holes in', rays, 'rays', {str(x): int((fa[k] == i).sum()) for i, x in enumerate(fams) if (fa[k] == i).any()})
    return np.concatenate([v, nv]), np.concatenate([f, len(v) + np.arange(len(nv)).reshape(-1, 3)]), np.concatenate([w, w[T_].reshape(-1, w.shape[1])]), np.concatenate([fa, fa[k]]), len(k)
for level in LV:
    VV, FF, WW, FA, UU, SS = [], [], [], [], [], []; got = {}; add_ = 0
    def put(v, f, w, name, uu=None, st=None):
        global add_
        VV.append(v); FF.append(f + add_); WW.append(limit(w)); FA.append(np.full(len(f), fams.index(name))); UU.append(uu if uu is not None else np.zeros((len(f), 3, 2))); SS.append(np.zeros(len(f), int) if st is None else st); add_ += len(v); got[name] = got.get(name, 0) + len(f)
    Q = T['collapse'][str(level)]; done = set()
    if level > 1:
        for n, f in built(level): u, i = np.unique(f, return_inverse=True); put(V[u], i.reshape(-1, 3), W[u], fam(n)); done.add(n)
    for i, n in enumerate(PT):
        if n in done or n in ('BlouseHem',) and level > 1 or n == 'Trim' and level > 1: continue
        b = n.split('.')[0]; k = Q.get(n, Q.get('Sole') if fam(n) == 'Sole' else Q.get(b, Q.get(b.split('_')[0], Q.get(fam(n)))))
        if not k: continue
        faces = np.nonzero(FP == n)[0]
        if level == 1:
            for st in (0, 1):                             # each texture set by itself keeps its UVs
                q = faces[ST[faces] == st]
                if len(q): r = collapse(n, n, q, max(4, round(k * len(q))), None if n != 'Skin' else face_d(1), True); put(*r[:3], fam(n), r[3], np.full(len(r[1]), st))
            continue
        seen = faces[OP[faces] >= T['hide'].get(fam(n), 0)]; mv = None
        if fam(n) == 'Sole': mv = lambda X, u: np.where((X[:, 2] < .018)[:, None], X * [1, 1, 0] + [0, 0, .001], X)
        if fam(n) == 'Vest':
            b = base('Trim'); p = 0; g5 = []                    # the vest's edge is turned in by 2 cm: that inner strip goes, or the collapse mixes it with the outside
            for m_, cl in zip(T['trim_sizes'], T['trim_closed']): g5.append(V[b + p + np.arange(m_ * 5).reshape(m_, 5)]); p += m_ * 5 + (0 if cl else 10)
            g5 = np.concatenate(g5); ce = V[F[faces]].mean(1); d = np.linalg.norm(ce[:, None] - (g5[:, 0] + g5[:, 4])[None] / 2, axis=2); j = d.argmin(1); up = g5[j, 3] - g5[j, 4]; up /= np.linalg.norm(up, axis=1)[:, None]; nn = fn_[faces] / np.linalg.norm(fn_[faces], axis=1)[:, None]; seen = faces[(d.min(1) > .035) | ((nn * up).sum(1) > .15)]; TL = trim_line(); lo_ = rims(F[seen]); ri = np.unique(np.concatenate(lo_)); print('vest without its turned-in edge', len(seen), 'of', len(faces), 'edges', [len(x) for x in lo_])
            def mv(X, u): X = X.copy(); k = np.nonzero(np.isin(u, ri) & ~((X[:, 2] > 1.29) & (np.abs(X[:, 0]) < .075)))[0]; d = np.linalg.norm(X[k][:, None] - TL[None], axis=2); j = d.argmin(1); ok = d.min(1) < .03; X[k[ok]] = TL[j[ok]]; print('vest edge on the border', int(ok.sum()), 'of', len(ri), 'moved mm', round(1000 * float(d.min(1)[ok].mean()), 1)); return X
        if fam(n) == 'Blouse': mv = lambda X, u: V[u] + (sink(u, .008 if level == 2 else .012) - V[u]) * (1 - np.exp(-(np.linalg.norm(V[u][:, None] - AH[None], axis=2).min(1) / .03) ** 4))[:, None]
        if fam(n) == 'Skin': ce = V[F[faces]].mean(1); mz = ce[:, 2] - eye[0, 2] + .062; mouth = faces[(OP[faces] < .03) & (np.abs(ce[:, 0]) < .03) & (np.abs(mz) < .02) & (ce[:, 1] < -.07)]
        if fam(n) == 'Skin': mv = lambda X, u: sink(u, .007, 1.33)
        if fam(n) == 'Hand': mv = lambda X, u: V[u] - VN[u] * (.012 + .004 * (level == 3)) * np.clip((V[u][:, 2:] - .845) / .04, 0, 1)      # the forearm keeps clear of the coarse sleeve
        if fam(n) == 'Trousers': z_ = V[F[faces]].mean(1)[:, 2]; seen = faces[((OP[faces] >= .03) | (z_ > .90) | (z_ < .64)) & (z_ > .515)]
        dens = dict(Skin=face_d(level), Hand=lambda c: .35 + .4 * (c[2] < V[VP == 'Hand.L'][:, 2].max() - .10), Trousers=lambda c: .3 + .5 * np.exp(-((c[2] - .81) / .08) ** 2) * (abs(c[0]) < .13) + .3 * (c[2] < .56), Boot=lambda c: 1. if c[2] > .435 else .3 + .35 * (c[2] < .12), Vest=lambda c: .15 + .85 * np.exp(-(np.linalg.norm(TR - c, axis=1).min() / .012) ** 4), Blouse=lambda c: max(.25 + .3 * (c[1] < -.05) * (c[2] < 1.2), np.exp(-(np.linalg.norm(AH - c, axis=1).min() / .02) ** 4))).get(fam(n)); r = collapse(n, n, seen, k, dens, False, mv)
        if fam(n) == 'Boot': r[0][:, 2] += .018 * np.clip((r[0][:, 2] - .40) / .03, 0, 1)      # the collapse eats the top edge: up into the cuff again
        put(*r[:3], fam(n))
        if fam(n) == 'Trousers': [put(*skirt(*r[:3], s, level), 'Trousers') for s in 'LR']
    if level > 1:                                          # closed where the coarse edges would let one look inside: a small wall behind the lips, a lid in each boot
        u = np.unique(F[mouth]); X = V[u]; lo, hi = np.percentile(X, 5, 0), np.percentile(X, 95, 0); y = np.median(X[:, 1]) + .003; q = np.array([[lo[0], y, lo[2]], [hi[0], y, lo[2]], [hi[0], y, hi[2]], [lo[0], y, hi[2]]]); w_ = W[u[[np.linalg.norm(X - p, axis=1).argmin() for p in q]]]; put(q, np.array([(0, 1, 2), (0, 2, 3)]), w_, 'Skin'); print('mouth wall', q.round(3).tolist())
        for s in 'LR':
            u = np.nonzero(VP == f'Boot.{s}')[0]; u = u[V[u][:, 2] > V[u][:, 2].max() - .012]; c = V[u].mean(0); a = np.arctan2(V[u][:, 1] - c[1], V[u][:, 0] - c[0]); u = u[[np.abs(np.angle(np.exp(1j * (a - z)))).argmin() for z in np.linspace(-np.pi, np.pi, 7 if level == 2 else 6)[:-1]]]; put(V[u] * .97 + c * .03 - [0, 0, .004], np.array(fan(range(len(u)))), W[u], 'Boot')
    v, f, w, fa = np.concatenate(VV), np.concatenate(FF), np.concatenate(WW), np.concatenate(FA)
    if level > 1: v, f, w, fa, n_ = twins(v, f, w, fa, T['limit'][str(level)] - len(f)); UU.append(np.zeros((n_, 3, 2))); SS.append(np.zeros(n_, int))
    np.savez(D / f'far{level}.npz', v=v, f=f, w=w, fam=fa, fams=np.array(fams), uv=np.concatenate(UU), set=np.concatenate(SS)); print('FAR', level, len(f), got)
