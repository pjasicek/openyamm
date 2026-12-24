"""lod.py <lod0.glb> <out.glb>: triangle budgets that differ from the tables B and I below come from far_budget.json (or the file in LODSET), the cache goes to work/lod (or LODW). LOD1 = the triangles work/lod/tris.npz (qem.py: every corner a vertex of LOD0); LOD2 and LOD3 = a triangle budget per part, the inner
shells of thin parts left out, vertices moved back onto LOD0's surface (fit.py), reversed twins where one looks under a flap or into a boot top, own UVs and own textures read from LOD0 part by part.
Shadow meshes: positions and weights only. Run with lod_repair_claude/venv."""
import copy, io, json, os, sys; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]
import plug, pymeshlab, xatlas, transfer_textures as tt, fit; from PIL import Image; from scipy.ndimage import distance_transform_edt; from scipy.spatial import cKDTree; from glblib import Glb; from splice_lods import compact; from build_actor_lods import write_glb
f_ = Path(os.environ.get('LODSET', P / 'scripts/far_budget.json')); SET = json.loads(f_.read_text()) if f_.exists() else {}; LW = Path(os.environ.get('LODW', P / 'work/lod')); LW.mkdir(parents=True, exist_ok=True)
un = lambda x: x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
# part (prefix): triangles at LOD2, at LOD3, millimetres it is lifted at LOD2, at LOD3 (parts that lie on others, or the coarser cloth below comes through)
B = {'Skin': (310, 310, 0, 0), 'Plug': (12, 7, 0, 0), 'Eye': (10, 8, 0, 0), 'HairBurn': (8, 0, 0, 0), 'Hair': (140, 116, 1, 4), 'Lock0': (30, 16, 1, 2), 'Lock1': (20, 0, 1, 0), 'Tail': (26, 14, 0, 0), 'Tie': (12, 0, 0, 0), 'Hand': (74, 34, 0, 0), 'Jerkin': (330, 160, 0, 0), 'Trousers': (236, 110, 0, 0), 'Cowl': (64, 44, 1, 3),
     'Yoke': (128, 62, 2, 4), 'Rim': (170, 104, 1, 2), 'Flap': (22, 12, 3, 5), 'Spike': (6, 4, 0, 0), 'Ystud': (4, 0, 1, 0), 'Belt': (40, 22, 3, 6), 'Buckle': (28, 14, 3, 5), 'Horn': (18, 10, 3, 5), 'Bracer': (40, 22, 2, 4), 'Sheath_grip': (12, 8, 0, 0), 'Sheath_guard': (6, 4, 0, 0), 'Sheath_pommel': (12, 6, 0, 0), 'Sheath': (28, 16, 0, 0),
     'Knife_grip': (12, 6, 0, 0), 'Knife_sheath': (12, 6, 0, 0), 'Hangbelt': (26, 14, 3, 7), 'Thighstrap': (18, 10, 2, 5), 'Boot_cuff': (28, 18, 2, 4), 'Boot_sole': (16, 10, 0, 0), 'Boot_heel': (4, 4, 0, 0), 'Boot_ball': (4, 0, 0, 0), 'Boot_buckle': (2, 0, -4, 0), 'Boot': (66, 34, 0, 0)}
# the inner side of parts one looks under or into: triangles at LOD2, at LOD3
I = {'Yoke': (34, 16), 'Bracer': (16, 8), 'Cowl': (22, 12), 'Rim': (14, 8), 'Boot_cuff': (30, 30), 'Belt': (8, 0)}
def key(n):
    if n.startswith('Boot'): t = n.partition('_')[2]; return 'Boot' + ('_buckle' if t.startswith('buckle') else '_' + t if t else '')
    return next(k for k in sorted(B, key=len, reverse=True) if n.startswith(k))
src, out = sys.argv[1:3]; g = Glb(src); M0 = next(m for m in g.d['meshes'] if m['name'] == 'M226'); r = np.load(P / 'work/frozen/rig.npz'); PN = [str(x) for x in r['parts']]; J = [str(x) for x in r['names']]; pos = r['pos'] @ C.T
class Prim: pass
S0 = []
for q, w in zip(M0['primitives'], ('Body', 'Head')):
    o = Prim(); a = q['attributes']; o.q = q; o.X = g.acc(a['POSITION']).astype(float); o.N = g.acc(a['NORMAL']).astype(float); o.U = g.acc(a['TEXCOORD_0']).astype(float); o.J = g.acc(a['JOINTS_0']); o.W = g.acc(a['WEIGHTS_0']); o.F = g.acc(q['indices']).reshape(-1, 3).astype(int); h = plug.body(np.load(P / f'work/geo_{w}.npz'), w); o.part = np.array(PN)[h['part']].astype(object); o.part[h['fid'] < 0] = 'Plug'; assert len(o.part) == len(o.F) and np.abs(h['v'][h['f'][:, 0]] @ C.T - o.X[o.F[:, 0]]).max() < 1e-4
    t = o.X[o.F]; o.cn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); o.fn = un(o.cn); o.c = t.mean(1); ao = np.asarray(Image.open(P / f'work/{w}_ao.png').convert('L'), float) / 255; s = len(ao); k4 = np.array([[4, 1, 1], [1, 4, 1], [1, 1, 4], [2, 2, 2]]) / 6; uv = np.einsum('ak,fkc->fac', k4, o.U[o.F]) % 1; o.ao = ao[np.clip((uv[..., 1] * s).astype(int), 0, s - 1), np.clip((uv[..., 0] * s).astype(int), 0, s - 1)].mean(1)
    def away(k, i, j):                                      # does the face look away from the bone line i-j
        p_, e = pos[i], pos[j] - pos[i]; x = o.c[k] - p_; x = x - np.clip((x @ e) / (e @ e), 0, 1)[:, None] * e; return (un(x) * o.fn[k]).sum(1)
    o.inner = np.zeros(len(o.F), bool); jn = lambda n: J.index(n)
    for n in np.unique(o.part.astype(str)):
        k = np.flatnonzero(o.part == n); s_ = 'L' if ('.L' in n or '_L' in n) else 'R'; m = key(n)
        if m == 'Boot_cuff': i = away(k, jn(f'B_{s_}_Calf'), jn(f'B_{s_}_Foot')) < .1
        elif m == 'Bracer': i = away(k, jn(f'B_{s_}_Forearm'), jn(f'B_{s_}_Hand')) < .1
        elif m == 'Thighstrap': i = away(k, jn('B_R_Thigh'), jn('B_R_Calf')) < .1
        elif m in ('Belt', 'Hangbelt'): x = o.c[k] - o.c[k].mean(0); x[:, 1] = 0; i = (un(x) * o.fn[k]).sum(1) < .1
        elif m == 'Flap': i = (o.fn[k] * un(o.cn[k][o.fn[k][:, 1] > .2].sum(0))).sum(1) < -.1
        elif m in ('Yoke', 'Cowl', 'Rim', 'Buckle', 'Boot_buckle'): i = o.ao[k] < .10
        elif m in ('Skin', 'Jerkin', 'Trousers', 'Hair', 'HairBurn', 'Boot'): i = o.ao[k] < (.06 if m != 'Trousers' else .10)
        else: continue
        if m in ('Skin', 'Hair', 'HairBurn', 'Jerkin', 'Trousers', 'Boot'):      # an overlap stays below the neighbour: a hidden face goes only when the faces round it are hidden too (three rings), and nothing of the neck goes
            wk = np.unique(o.X.round(5), axis=0, return_inverse=True)[1].reshape(-1)[o.F[k]]
            for _ in range(3): e = np.zeros(wk.max() + 1, bool); e[wk[~i]] = True; i = i & ~e[wk].any(1)
            if m == 'Skin': i &= o.c[k][:, 1] > 1.52
        o.inner[k[i]] = True; print(n, len(k), 'hidden', int(i.sum()), end='; ')
    o.dark = o.ao < np.where(np.isin(o.part.astype(str), ['Skin', 'Hair']), .35, .5); S0.append(o)
print()
def dec(X, F, target, w=None, edge=.6):
    if target >= len(F): return F
    u, l = np.unique(F, return_inverse=True); kw = {} if w is None else {'v_scalar_array': w(X[u])}; m = pymeshlab.MeshSet(); m.add_mesh(pymeshlab.Mesh(vertex_matrix=X[u], face_matrix=l.reshape(-1, 3).astype(np.int32), **kw)); m.meshing_decimation_quadric_edge_collapse(targetfacenum=int(target), qualitythr=.3, preserveboundary=False, boundaryweight=edge, optimalplacement=False, preservenormal=True, planarquadric=True, qualityweight=bool(kw)); z = m.current_mesh(); d, i = cKDTree(X[u]).query(z.vertex_matrix()); assert d.max() < 1e-9; return u[i][z.face_matrix().astype(np.int64)]
def decsym(X, F, target, w, edge):
    """a part that is its own mirror image: one half is reduced, the other is that half with the mirrored vertices of LOD0"""
    if target >= len(F): return F
    h = F[X[F][..., 0].mean(1) < 0]; q = dec(X, h, target // 2, w, max(edge, 12)); u = np.unique(F); d, i = cKDTree(X[u]).query(X[q].reshape(-1, 3) * [-1, 1, 1]); assert d.max() < 2e-3, d.max(); mid = np.abs(X[q]).reshape(-1, 3)[:, 0] < 2e-4; i = np.where(mid, q.ravel(), u[i]).reshape(-1, 3)
    e = np.sort(q[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), 1); b, c = np.unique(e, axis=0, return_counts=True); b = b[c == 1]; near = (np.abs(X[b][..., 0]) < .006).all(1) & (np.abs(X[b][..., 0]).max(1) > 2e-4)
    if near.any(): print('  middle line open at', int(near.sum()), 'edges')
    return np.r_[q, i[:, ::-1]]
def cuff(o, k, lv, inner, cols=12):
    """The boot top is a regular ring at LOD0 (12 columns, 6 rings), so the far levels take whole columns of it: outside from the lower edge to the flared top, inside down into the boot and a lid under the trousers."""
    u = np.unique(o.X[o.F[k]].reshape(-1, 3).round(6), axis=0); u = o.X[cKDTree(o.X).query(u)[1]]; c = u.mean(0); a = np.arctan2(u[:, 2] - c[2], u[:, 0] - c[0]); a0 = np.sort(a); cut = a0[np.argmax(np.diff(a0))] + np.diff(a0).max() / 2; a = (a - cut) % (2 * np.pi); s = np.argsort(a); assert len(s) == 72, len(s)
    C_ = np.array([q[np.argsort(u[q][:, 1])] for q in s.reshape(12, 6)]); id_ = cKDTree(o.X).query(u)[1]; G_ = id_[C_]; G_ = G_[::12 // cols]; lo, top, deep = G_[:, 1], G_[:, 5], G_[:, 0]; n = cols; q = []
    if not inner: q = [t for i in range(n) for t in ((lo[i], lo[(i + 1) % n], top[(i + 1) % n]), (lo[i], top[(i + 1) % n], top[i]))]
    else:
        st = 1 if lv == 2 or cols < 12 else 2; d = deep[::st]; m_ = len(d)
        for i in range(m_):
            j = (i + 1) % m_; e = [top[(i * st + z) % n] for z in range(st + 1)]; q += [(e[0], e[1], d[i])] + ([(e[1], d[j], d[i])] if st == 1 else [(e[1], d[j], d[i]), (e[1], e[2], d[j])])
        q += [(d[0], d[i], d[i + 1]) for i in range(1, m_ - 1)]      # the lid
    q = np.array(q); t = o.X[q]; nn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); out = t.mean(1) - o.X[G_].reshape(-1, 3).mean(0); w = nn[:, 0] * out[:, 0] + nn[:, 2] * out[:, 2]; side = np.where(np.abs(un(nn)[:, 1]) > .98, nn[:, 1] < 0, (w > 0) if inner else (w < 0)); q[side] = q[side][:, ::-1]; return q, np.isin(np.arange(len(o.X)), np.r_[lo, top]), o.X[G_].reshape(-1, 3).mean(0)
SHAFT = {}
def hit(T, o, d):
    """how far from o along d the triangles T (n,3,3) are met last"""
    a, e, f = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; h = np.cross(d, f); k = (e * h).sum(1); k = np.where(np.abs(k) < 1e-15, 1e-15, k); s = o - a; u = (s * h).sum(1) / k; q = np.cross(s, e); v = (q @ d) / k; t = (f * q).sum(1) / k; ok = (u > -1e-3) & (v > -1e-3) & (u + v < 1.001) & (t > .02) & (t < .12); assert ok.any(); return t[ok].max()
def wface(X):                                                # y up, he looks along +z: brow to chin most, then the ears
    w = np.where(X[:, 1] > 1.53, 2., .4); w[(X[:, 1] > 1.49) & (X[:, 2] > .06)] = 4; w[(X[:, 1] > 1.52) & (X[:, 1] < 1.65) & (X[:, 2] > .075)] = 9; w[(X[:, 1] > 1.515) & (X[:, 1] < 1.575) & (np.abs(X[:, 0]) < .035) & (X[:, 2] > .09)] = 16; return w
def wrim(X): return 1 + 5 * np.clip((X[:, 1] - 1.40) / .03, 0, 1)
def whand(X): lo = X[:, 1].min(); return 1 + 4 * np.clip((lo + .10 - X[:, 1]) / .04, 0, 1)
def far(lv, S_=None, shade=False):
    """lv: the way of LOD2 or LOD3 (lifts, sizes); S_: budgets B, I and cuff columns of far_budget.json; shade: a shadow mesh, B is complete, nothing inside, the outline counts evenly"""
    S_ = S_ or {}; bud = {k: S_.get('B', {}).get(k, 0 if shade else v[lv - 2]) for k, v in B.items()}; inn = {} if shade else {k: S_.get('I', {}).get(k, v[lv - 2]) for k, v in I.items()}
    prims = []; say = []
    for o in S0:
        X, W, JJ, PT, F = [], [], [], [], []; tw = []; n0 = 0
        for n, side in [(n, False) for n in np.unique(o.part.astype(str))] + [(n, True) for n in np.unique(o.part.astype(str)) if key(n) in I]:
            m = key(n); k = np.flatnonzero((o.part == n) & (o.inner == side)); t = inn.get(m, 0) if side else bud[m]
            if not t or not len(k): continue
            wd = np.unique(np.c_[o.X.round(6), o.J, o.W.round(4)], axis=0, return_index=True, return_inverse=True) if not hasattr(o, 'wd') else o.wd; o.wd = wd; rep = wd[1][wd[2].reshape(-1)]; f = rep[o.F[k]]
            f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; q = (decsym if m in ('Skin', 'Hair', 'Yoke', 'Rim') and not side else dec)(o.X, f, t, (wface if not shade else lambda X: np.where(X[:, 1] > 1.53, 2., 1.)) if m == 'Skin' else whand if m == 'Hand' else wrim if m == 'Rim' else None, 4 if m in ('Skin', 'Hair', 'HairBurn') else 8 if m in ('Boot_cuff', 'Bracer', 'Thighstrap', 'Hangbelt', 'Belt') else .6)
            if m == 'Boot_cuff': q, wide, mid_ = cuff(o, np.flatnonzero(o.part == n), lv, side, S_.get('cols', 12))
            if m == 'Boot_buckle': a_ = np.linalg.norm(np.cross(o.X[f[:, 1]] - o.X[f[:, 0]], o.X[f[:, 2]] - o.X[f[:, 0]]), axis=1) * (o.fn[k][:, 0] * (1 if '.L' in n else -1) > .3); q = f[np.argsort(-a_)[:t]]
            u, l = np.unique(q, return_inverse=True); l = l.reshape(-1, 3); x = o.X[u].copy(); hid = o.ao[k] < .12
            if m == 'Boot_cuff':
                r_ = un((x - mid_) * [1, 0, 1]); low = wide[u] & (x[:, 1] < .385); x += r_ * np.where(wide[u] & ~low, .0015 if lv == 2 else .003, 0)[:, None]      # the lower edge sits on the reduced shaft, half a millimetre in: no gap from below
                for i in np.flatnonzero(low):
                    x[i] = np.array([mid_[0], x[i, 1], mid_[2]]) + r_[i] * (hit(SHAFT[n.split('_')[0]], np.array([mid_[0], x[i, 1], mid_[2]]), r_[i]) - .0005)
            if m == 'Skin': nb = np.unique(np.sort(q[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), 1), axis=0, return_counts=True); bd = np.isin(u, nb[0][nb[1] == 1]) & (x[:, 1] < 1.48)
            if len(q) >= 10 and m not in ('Eye', 'Plug', 'Boot_cuff') and not side:
                x0, y, a_, b_ = fit.fit(o.X, q, o.X[o.F[k[~hid]]] if (~hid).sum() > 8 else o.X[o.F[k]], stiff=.15, cap=.02); y = y[cKDTree(x0).query(x)[1]]
                if n.endswith('_sole') or m in ('Boot', 'Trousers'): lo = x[:, 1] < .03; y[lo, 1] = x[lo, 1]
                x = y
            else: a_ = b_ = 0
            if m == 'Eye': c_ = x.mean(0); x = c_ + (x - c_) * ([1.12, 1.08, 1] if lv == 2 else [1.25, 1.2, 1])      # fills the coarser lids
            if m == 'Boot' and not side: s_ = x[:, 1] > .365; c_ = np.array([.1613 if '.L' in n else -.1613, 0, -.0152]); d_ = (x - c_) * [1, 0, 1]; r_ = np.linalg.norm(d_, axis=1); x[s_] -= (d_ * (1 - np.minimum(1, .073 / np.maximum(r_, 1e-6)))[:, None])[s_]      # the shaft's rim ends inside the cuff
            if m == 'Skin': x[bd, 1] -= .015             # the neck's lower ring goes down into the collar
            cn = np.cross(x[l[:, 1]] - x[l[:, 0]], x[l[:, 2]] - x[l[:, 0]]); up = 0 if side or m == 'Boot_cuff' else B[m][lv] / 1000
            if up: vn = np.zeros_like(x); wk = np.unique(x.round(6), axis=0, return_inverse=True)[1].reshape(-1); s = np.zeros((wk.max() + 1, 3)); [np.add.at(s, wk[l[:, c]], cn) for c in range(3)]; x = x + un(s)[wk] * up
            ra = np.linalg.norm(cn, axis=1).sum() / np.linalg.norm(o.cn[k], axis=1).sum(); say.append(f'{n} {len(k)}->{len(q)} {ra:.2f} {1000 * a_:.1f}->{1000 * b_:.1f}')
            if m == 'Trousers':      # the leg's end stays inside the boot top
                s_ = x[:, 1] < .40; d_ = (x - np.c_[np.sign(x[:, 0]) * .1613, x[:, 1], np.full(len(x), -.0152)]) * [1, 0, 1]; r_ = np.linalg.norm(d_, axis=1); x[s_] -= (d_ * (1 - np.minimum(1, .056 / np.maximum(r_, 1e-6)))[:, None])[s_]
            if m == 'Boot' and not side: SHAFT[n] = x[l]
            X.append(x); W.append(o.W[u]); JJ.append(o.J[u]); F.append(l + n0); PT += [n] * len(l); tw += [side] * len(l); n0 += len(x)
        X, W, JJ, F, PT = np.vstack(X), np.vstack(W), np.vstack(JJ), np.vstack(F), np.array(PT, object); t = X[F]; ok = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-10; F, PT = F[ok], PT[ok]; tw = np.array(tw)[ok]
        lin = np.array([key(n) == 'Flap' for n in PT]); F = np.r_[F, F[lin][:, ::-1]]; PT = np.r_[PT, PT[lin]]; twin = np.r_[tw, np.ones(lin.sum(), bool)]
        t = X[F]; e = un(t[:, [1, 2, 0]] - t); ang = np.arccos(np.clip(-(e * e[:, [2, 0, 1]]).sum(-1), -1, 1)); fn = un(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])); wk = np.unique(np.c_[X.round(5)], axis=0, return_inverse=True)[1].reshape(-1); ids = {n: i for i, n in enumerate(sorted(set(PT)))}; grp = np.array([ids[n] for n in PT]) * 2 + twin
        N = np.zeros((len(F), 3, 3)); at = {}                 # corner normals: the faces of the same part round the corner that do not turn more than 70 degrees
        for i in range(len(F)):
            for c in range(3): at.setdefault((wk[F[i, c]], grp[i]), []).append((i, c))
        for v in at.values():
            i, c = np.array(v).T; same = fn[i] @ fn[i].T > np.cos(np.radians(70)); N[i, c] = un((same[..., None] * (fn[i] * ang[i, c][:, None])[None]).sum(1))
        prims.append(dict(X=X, W=W, J=JJ, F=F, P=PT, N=N, twin=twin, src=o))
    print(f'LOD{lv}' + ' shadow' * shade, [len(p['F']) for p in prims], sum(len(p['F']) for p in prims), 'triangles;', '; '.join(say)); return prims
def unwrap(p, size):
    wk = np.unique(np.c_[p['X'].round(6), np.zeros(len(p['X']))], axis=0, return_inverse=True)[1].reshape(-1); ids = {n: i for i, n in enumerate(sorted(set(p['P'])))}; grp = np.array([ids[n] for n in p['P']]) * 2 + p['twin']; f = p['F']; k, inv = np.unique(np.c_[wk[f].ravel(), np.repeat(grp, 3)], axis=0, return_inverse=True); inv = inv.reshape(-1, 3); x = np.zeros((len(k), 3)); x[inv.ravel()] = p['X'][f.ravel()]
    for n, z in (('Eye.L', 2.6), ('Eye.R', 2.6), ('Skin', 1.0)):                # eyes laid out larger
        if n in ids: q = k[:, 1] // 2 == ids[n]; c = x[q].mean(0); x[q] = c + (x[q] - c) * z
    a = xatlas.Atlas(); a.add_mesh(x.astype('f4'), inv.astype('u4')); o = xatlas.PackOptions(); o.resolution = size; o.padding = 4 if size > 256 else 3; o.bilinear = True; o.rotate_charts = True; a.generate(pack_options=o); _, i, uv = a[0]; assert len(i) == len(f); return uv[i.reshape(-1, 3)].astype(float)
def image(t, mode='RGB'): s = g.d['images'][g.d['textures'][t]['source']]; v = g.d['bufferViews'][s['bufferView']]; i = v.get('byteOffset', 0); return np.asarray(Image.open(io.BytesIO(bytes(g.B[i:i + v['byteLength']]))).convert(mode), np.float32)
def transfer(p, uv, size, lv, SS=3):
    o = p['src']; mat = g.d['materials'][o.q['material']]; mp = tt.material_maps(mat); T = {k: image(i, 'RGBA' if k == 'mask' else 'RGB') for k, i in mp.items()}; big = size * SS; tri, x, y, b = tt.rasterize(uv, big); pt = (b[:, :, None] * p['X'][p['F'][tri]]).sum(1); nn = un((b[:, :, None] * p['N'][tri]).sum(1)); face = np.zeros(len(tri), int); w = np.zeros((len(tri), 3)); rng = np.random.default_rng(0); D = np.full((40, 3), 1 / 3); D[1:] = rng.dirichlet([.8, .8, .8], 39)
    for n in sorted(set(p['P'])):
        k = np.flatnonzero(p['P'][tri] == n); s = o.part == n; tw = p['twin'][tri[k]]; m = key(n)
        for side in (False, True):
            kk = k[tw == side]
            if not len(kk): continue
            if side: f_ = np.flatnonzero(s & o.inner); f_ = f_ if len(f_) else np.flatnonzero(s)
            else:
                f_ = np.flatnonzero(s & ~o.inner); d_ = o.dark[f_]
                if m not in ('Eye',) and d_.mean() < .6: f_ = f_[~d_]
            smp = np.einsum('ak,fkc->fac', D, o.X[o.F[f_]]).reshape(-1, 3); tree = cKDTree(np.c_[smp, np.repeat(o.fn[f_], 40, 0) * .015])
            for i in range(0, len(kk), 40000):
                j = kk[i:i + 40000]; c = f_[tree.query(np.c_[pt[j], (nn[j]) * .015], k=16)[1] // 40]; di, bc = tt.closest_on_triangles(pt[j], o.X[o.F[c, 0]], o.X[o.F[c, 1]], o.X[o.F[c, 2]]); di = di + np.where((o.fn[c] * nn[j][:, None]).sum(-1) < -.1, .05, 0); h = di.argmin(1); a = np.arange(len(j)); face[j] = c[a, h]; w[j] = bc[a, h]
    cor = o.F[face]; u0 = (w[:, :, None] * o.U[cor]).sum(1); res = {}; fill = np.zeros((big, big), bool); fill[y, x] = True; iy, ix = distance_transform_edt(~fill, return_distances=False, return_indices=True)
    for k, t in T.items():
        if k == 'normal':
            sh = un((w[:, :, None] * o.N[cor]).sum(1)); t0, b0 = tt.frame(o.X[cor[:, 1]] - o.X[cor[:, 0]], o.X[cor[:, 2]] - o.X[cor[:, 0]], o.U[cor[:, 1]] - o.U[cor[:, 0]], o.U[cor[:, 2]] - o.U[cor[:, 0]], sh); xy = tt.sample(t, u0)[:, :2] / 127.5 - 1; z = np.sqrt(np.maximum(1 - (xy ** 2).sum(-1), 0)); want = un(t0 * xy[:, :1] - b0 * xy[:, 1:] + sh * z[:, None]); q = p['X'][p['F'][tri]]; u = uv[tri]; t1, b1 = tt.frame(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0], u[:, 1] - u[:, 0], u[:, 2] - u[:, 0], nn); co = np.linalg.solve(np.stack([t1, -b1, nn], -1) + np.eye(3) * 1e-9, want[:, :, None])[:, :, 0]; co[p['P'][tri] == 'Skin', :2] *= .7 if lv == 2 else .5; co[:, 2] = np.maximum(co[:, 2], .25); v = un(co) * 127.5 + 127.5
        else: v = tt.sample(t, u0, nearest=k == 'mask')
        im = np.zeros((big, big, v.shape[1]), 'f4'); im[y, x] = v; im = im[iy, ix]
        if k == 'mask': im = im[SS // 2::SS, SS // 2::SS]
        else: im = im.reshape(size, SS, size, SS, -1).mean((1, 3)); im = un(im / 127.5 - 1) * 127.5 + 127.5 if k == 'normal' else im
        res[k] = Image.fromarray(np.clip(np.round(im), 0, 255).astype('u1'))
    pr = {n: round(float(1000 * np.linalg.norm((w[p['P'][tri] == n][:, :, None] * o.X[cor[p['P'][tri] == n]]).sum(1) - pt[p['P'][tri] == n], axis=1).mean()), 1) for n in sorted(set(p['P']))}; print(f'LOD{lv} baked', size, 'fill %.2f' % fill.mean(), 'mean distance mm', {k: v for k, v in pr.items() if v > 5}); return res
def add_tex(name, im): f = io.BytesIO(); im.save(f, 'PNG', optimize=True); g.B.extend(b'\0' * (-len(g.B) % 4)); x = f.getvalue(); g.d['bufferViews'].append(dict(buffer=0, byteOffset=len(g.B), byteLength=len(x))); g.B.extend(x); g.d['images'].append(dict(name=name, mimeType='image/png', bufferView=len(g.d['bufferViews']) - 1)); g.d['textures'].append(dict(source=len(g.d['images']) - 1, sampler=0)); return dict(index=len(g.d['textures']) - 1)
def matcopy(i, lv, tex):
    m = copy.deepcopy(g.d['materials'][i]); m['name'] += f'_LOD{lv}'; m['pbrMetallicRoughness'].update(baseColorTexture=tex['basecolor'], metallicRoughnessTexture=tex['mr']); m['normalTexture'] = tex['normal']
    if 'mask' in tex: m['extras']['openyamm_region_mask'] = tex['mask']
    g.d['materials'].append(m); return len(g.d['materials']) - 1
def attrs(X, W, J, N=None, U=None):
    a = dict(POSITION=g.add(X, 'VEC3', mm=True), JOINTS_0=g.add(J, 'VEC4', 5121), WEIGHTS_0=g.add(W, 'VEC4'))
    if N is not None: a.update(NORMAL=g.add(N, 'VEC3'), TEXCOORD_0=g.add(U, 'VEC2'))
    return a
idx = lambda f: g.add(f.reshape(-1, 1), 'SCALAR', 5123); meshes = []
T1 = np.load(P / SET.get('tris', 'work/lod/tris.npz')); T1 = T1[sorted(T1.files)[0]]; ps = []
for i, o in enumerate(S0): u, l = np.unique(T1[T1[:, 0] == i, 1:4], return_inverse=True); q = dict(attributes=attrs(o.X[u], o.W[u], o.J[u], o.N[u], o.U[u]), indices=idx(l), material=o.q['material']); q.update({k: copy.deepcopy(o.q[k]) for k in ('extensions',) if k in o.q}); ps.append(q)
meshes.append(dict(name='M226_LOD1', primitives=ps)); FAR = {lv: far(lv, SET.get(str(lv))) for lv in (2, 3)}; [FAR.update({k: far(3 if k == 'S3' else 2, SET[k], True)}) for k in ('S1', 'S2', 'S3') if k in SET]
for lv in (2, 3):
    ps = []
    for p, size, nm in zip(FAR[lv], (512, 256), ('m226', 'm226_head')):
        uv = unwrap(p, size); np.savez(LW / f'far{lv}_{nm}.npz', X=p['X'], F=p['F'], P=p['P'].astype(str), N=p['N'], uv=uv, twin=p['twin']); tex = {k: add_tex(f'{nm}_lod{lv}_{k}', v) for k, v in transfer(p, uv, size, lv).items()}; o = p['src']; K, inv = np.unique(np.c_[p['F'].ravel(), p['N'].reshape(-1, 3).round(4), uv.reshape(-1, 2).round(6)], axis=0, return_inverse=True); v = K[:, 0].astype(int)
        q = dict(attributes=attrs(p['X'][v], p['W'][v], p['J'][v], un(K[:, 1:4]), K[:, 4:]), indices=idx(inv), material=matcopy(o.q['material'], lv, tex))
        if 'extensions' in o.q: e = copy.deepcopy(o.q['extensions']); [z.update(material=q['material'] if z['material'] == o.q['material'] else matcopy(z['material'], lv, tex)) for z in e['KHR_materials_variants']['mappings']]; q['extensions'] = e
        ps.append(q)
    meshes.append(dict(name=f'M226_LOD{lv}', primitives=ps))
def shadow(lv, name):
    """merged, 3 mm inside the surface (thin and spiky parts stay), so that it does not shade the colour mesh"""
    X, W, J_, F = [], [], [], []; n = 0
    for p in FAR[lv]:
        f = p['F'][~p['twin']]; pt = p['P'][~p['twin']]; x = p['X']; cn = np.cross(x[f[:, 1]] - x[f[:, 0]], x[f[:, 2]] - x[f[:, 0]]); s = np.zeros_like(x); wk = np.unique(x.round(6), axis=0, return_inverse=True)[1].reshape(-1); [np.add.at(s, wk[f[:, c]], cn) for c in range(3)]; thin = np.zeros(len(x), bool); thin[np.unique(f[[key(a) in ('Spike', 'Horn', 'Rim', 'Lock0', 'Lock1', 'Ystud', 'Eye', 'Flap', 'Boot_buckle', 'Knife_grip', 'Knife_sheath', 'Sheath', 'Sheath_grip', 'Sheath_guard', 'Sheath_pommel', 'Hand') for a in pt]])] = True
        keep = np.array([key(a) not in ('Eye', 'Boot_buckle', 'Ystud', 'Tie', 'Boot_ball', 'Boot_heel') for a in pt]); X.append(x - un(s)[wk] * np.where(thin, .0005, dict(S1=.005, S2=.006, S3=.008).get(lv) or (.004 if lv == 2 else .006))[:, None]); W.append(p['W']); J_.append(p['J']); F.append(f[keep] + n); n += len(x)
    X, W, J_, F = np.vstack(X), np.vstack(W), np.vstack(J_), np.vstack(F); X[:, 1] = np.maximum(X[:, 1], 0); K, first, inv = np.unique(np.c_[X.astype('f4'), J_, W], axis=0, return_index=True, return_inverse=True); f = inv.reshape(-1)[F]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; u, l = np.unique(f, return_inverse=True); i = first[u]; b0 = S0[0].q; return dict(name=name, primitives=[dict(attributes=attrs(X[i], W[i], J_[i]), indices=idx(l), material=b0['material'], **({'extensions': copy.deepcopy(b0['extensions'])} if 'extensions' in b0 else {}))])
k_ = lambda a, b: a if a in FAR else b; meshes += [shadow(k_('S1', 2), 'M226_Shadow'), shadow(k_('S1', 2), 'M226_LOD1_Shadow'), shadow(k_('S2', 3), 'M226_LOD2_Shadow'), shadow(k_('S3', 3), 'M226_LOD3_Shadow')]; g.d['meshes'] += meshes; M0['extras'] = dict(openyamm_lods=[1, 2, 3], openyamm_shadow_lods=[4, 5, 6, 7])
tri = lambda m: sum(g.d['accessors'][p['indices']]['count'] // 3 for p in m['primitives']); vs = lambda m: sum(g.d['accessors'][p['attributes']['POSITION']]['count'] for p in m['primitives']); b = compact(g.d, g.B); write_glb(Path(out), g.d, bytes(b)); print('WROTE', out, [(m['name'], tri(m), vs(m)) for m in g.d['meshes']])
