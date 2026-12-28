"""Step F4: the game skin (whole body) from the sculpted one: quadric reduction with the triangles where the face, hands and toes need them, then eyelids and lips as closed loops of quads. Writes work/skin_low.npz (Skin, eyes)."""
import subprocess, sys
from geo import *
PI = math.pi; H = Mesh.load(P / 'work/head.npz'); S_ = json.loads((P / 'scripts/face.json').read_text()); PL = json.loads((P / 'work/face_place.json').read_text()); SC, EY = PL['sc'], PL['ey']; VP = P.parent / 'claude_shared/meshlab_venv/bin/python'; NB, NH = (int(x) for x in sys.argv[1:3]) if len(sys.argv) > 2 else (1318, 630); SPLIT = 1.425   # triangles of half the body and half the head, under the collar the two meet
pxx = lambda x: (640 - np.asarray(x, float)) * S_['k'] * SC; pxz = lambda y: EY[2] - (np.asarray(y, float) - S_['globe']['py']) * S_['k'] * SC
tipy = EY[1] - .0173 - PL['front'] * 1e-3 * SC            # the nose tip
g_ = S_['globe']
def globe(x, z): r = ((np.abs(x) - g_['hw'] * S_['k'] * SC) / g_['r'][0] / SC * 1e3) ** 2 + ((z - EY[2]) / g_['r'][2] / SC * 1e3) ** 2; return tipy + (g_['front'] + g_['r'][1] * (1 - np.sqrt(np.clip(1 - r, 0, 1)))) * 1e-3 * SC
class Poly:
    def __init__(s, q): s.q = np.asarray(q)
    def has(s, p):
        a, b = s.q, np.roll(s.q, -1, 0); y = p[:, None, 1]; c = (a[:, 1] > y) != (b[:, 1] > y); x = a[:, 0] + (y - a[:, 1]) / (b[:, 1] - a[:, 1] + 1e-15) * (b[:, 0] - a[:, 0]); return ((p[:, None, 0] < x) & c).sum(1) % 2 == 1
def border(f):
    """loops of the open edges"""
    f = np.asarray(f); a = np.stack([f, np.roll(f, -1, 1)], 2).reshape(-1, 2); s_ = {tuple(x) for x in a.tolist()}; nx = {x: y for x, y in s_ if (y, x) not in s_}; out = []
    while nx:
        a0 = next(iter(nx)); l = [a0]; b = nx.pop(a0)
        while b != a0 and b in nx: l.append(b); b = nx.pop(b)
        out.append(l)
    return out
class loops:
    def __init__(s, ne=9, nm=8):
        W = {c.get('name'): np.array(c['to'], float) for c in S_['wrap']}; v, f, _ = H.p['Skin']; s.T = Tree(v, tri(np.asarray(f))); up, lo, fold = spline(W['upper lid'], ne), spline(W['lower lid'], ne), spline(np.array(S_['lidfold'][0], float), ne); sn = np.sin(np.linspace(0, PI, ne)); oc, ic = up[0], up[-1]
        def ring(u, l, a, b): return np.vstack([[[oc[0] - a, oc[1] - .25 * a]], u[1:-1], [[ic[0] + b, ic[1] + .1 * b]], l[1:-1][::-1]])
        dn = lambda d: lo + np.c_[0 * sn, d * sn ** .6]; uu = lambda d: fold + np.c_[0 * sn, -d * sn ** .5]; E = [ring(up + [0, 2.5], lo - [0, 2.5], -2.5, -2.5), ring(up, lo, 0, 0), ring(up * .5 + fold * .5, dn(4), 6, 3), ring(fold + [0, 1.], dn(11), 13, 6), ring(uu(5), dn(21), 18, 10), ring(uu(16), dn(33), 27, 15)]; s.eye = []
        for i, r in enumerate(E):
            x, z = pxx(r[:, 0]), pxz(r[:, 1]); y = globe(x, z) + (.0010 if i == 0 else -.0010) if i < 2 else s.ray(x, z)
            if i == 2: y = np.minimum(y, globe(x, z) - .0014); 
            if i == 3: y[1:ne - 1] = np.minimum(y[1:ne - 1], globe(x, z)[1:ne - 1] - .0020)
            s.eye.append(np.c_[x, y, z])
        a, b = s.eye[1], s.eye[5]; r_ = np.linspace(0, 1, 5)
        for i in (2, 3, 4):                                   # where the ray falls through the corner of the sculpted opening, the lid spans it
            y = a[:, 1] + (b[:, 1] - a[:, 1]) * r_[i - 1]; q = s.eye[i][:, 1]; bad = q > np.maximum(np.maximum(a[:, 1], b[:, 1]) + .0012, y + .004); q[bad] = y[bad]
        for i in (3, 4): lin = s.eye[2][ne:, 1] + (b[ne:, 1] - s.eye[2][ne:, 1]) * (i - 2) / 3; s.eye[i][ne:, 1] = np.minimum(s.eye[i][ne:, 1], lin * .8 + s.eye[i][ne:, 1] * .2)      # no hollow under the eye: a rested look
        mt, ms, ml = (spline(W[n], nm) for n in ('mouth top', 'stomion', 'mouth low')); c = mt[0]; t = np.sin(np.linspace(0, PI / 2, nm)) ** .6; mm = np.array([-1, 1.])
        def lring(u, l, a): u, l = u[1:], l[1:]; left = np.vstack([[[c[0] - a, c[1]]], u]); return np.vstack([left, (left[:-1] * mm + [1280, 0])[::-1], (l[:-1] * mm + [1280, 0]), l[::-1]])
        o = lambda q, d: q + np.c_[0 * t, d * t]; M = [lring(ms, ms, -2), lring(ms * .72 + mt * .28, ms * .66 + ml * .34, -.5), lring(mt, ml, .3), lring(o(mt, -4), o(ml, 5), 1.6), lring(o(mt, -14), o(ml, 16), 7)]; s.mouth = []; n1 = 2 * nm - 1
        for i, r in enumerate(M): x, z = pxx(r[:, 0]), pxz(r[:, 1]); y = s.ray(x, z); s.mouth.append(np.c_[x, y, z])
        for i in (4,): q = s.mouth[i][:, 1]; q[:] = q * .6 + (np.roll(q, 1) + np.roll(q, -1)) * .2      # only the outermost ring: smoothed lips pull the mouth's corners out
        for k in (0, n1 - 1):                                 # the corners run out flat into the cheek, a fold there makes the mouth look wider than it is
            for d, w in ((0, 1.), (1, .6), (-1, .6), (2, .25), (-2, .25)):
                j = (k + d) % len(s.mouth[0]); p, q = s.mouth[1][j], s.mouth[4][j]
                for i, t_ in ((2, .3), (3, .6)): s.mouth[i][j] += w * (p + (q - p) * t_ - s.mouth[i][j]) * [.5, 1, .5]
        a = s.mouth[1][:, 1]; K = len(a); m = np.r_[a[0], (a[1:n1 - 1] + a[K - 1:n1 - 1:-1]) / 2, a[n1 - 1]]; m = np.convolve(np.pad(m, 2, mode='edge'), [.1, .2, .4, .2, .1], 'valid') + .0030 * np.sin(np.linspace(0, PI, n1)) ** .5 + .0006; s.mouth[0][:, 1] = np.r_[m, m[n1 - 2:0:-1]]      # the line between the lips: an even groove
        s.sets = [np.array(s.eye), np.array(s.eye) * [-1, 1, 1], np.array(s.mouth)]
    def ray(s, x, z):
        r = np.stack([s.T.ray(np.c_[x + a, np.full(len(x), -.6), z + b], [0, 1, 0])[0] - .6 for a, b in ((.00001, .00001), (.0004, 0), (-.0004, 0), (0, .0004), (0, -.0004))]); r[~np.isfinite(r)] = np.nan; return np.nanmedian(r, 0)
    def cut(s, v, f, q):
        """drops the faces of the detailed skin inside the last loops, and with them the pockets of eyes and mouth"""
        f = np.asarray(f); c = v[f].mean(1); dead = np.zeros(len(f), bool)
        for R in s.sets:
            o = R[-1][:, [0, 2]]; m = o.mean(0); r = o - m; o = m + r * (1 + .0012 / np.linalg.norm(r, axis=1))[:, None]; dead |= Poly(o).has(c[:, [0, 2]]) & (c[:, 1] < tipy + .10)
        f = f[~dead]; import scipy.sparse as sp; e = edges(f); _, lb = sp.csgraph.connected_components(sp.coo_matrix((np.ones(len(e)), e.T), (len(v),) * 2)); big = np.bincount(lb[f[:, 0]]).argmax(); f = f[lb[f[:, 0]] == big]
        for _ in range(20):                                   # a corner where the edge touches itself goes, so that each opening has one plain edge
            a = np.stack([f, np.roll(f, -1, 1)], 2).reshape(-1, 2); N = len(v); k = a[:, 0].astype('i8') * N + a[:, 1]; op = ~np.isin(a[:, 1].astype('i8') * N + a[:, 0], k); c = np.bincount(a[op, 0], minlength=N) > 1
            if not c.any(): break
            f = f[~c[f].any(1)]
        v3, f3, q3 = compact(v, f, q); return v3, np.array(f3), q3
    def join(s, v, f):
        V, F = [np.asarray(v)], [list(map(int, x)) for x in f]; n = len(v); bl = border(np.asarray(f)); print('borders', [len(l) for l in bl])
        for R in s.sets:
            K = R.shape[1]; o = n; V.append(R.reshape(-1, 3)); n += R.size // 3; c = R[-1].mean(0); l = np.array(min((l for l in bl if len(l) > 6), key=lambda l: np.linalg.norm(V[0][l].mean(0) - c)))
            area = lambda p: np.sum(p[:, 0] * np.roll(p[:, 2], -1) - np.roll(p[:, 0], -1) * p[:, 2])
            if area(V[0][l]) < 0: l = l[::-1]
            rr = np.arange(K); ol = R[-1]
            if area(ol) < 0: rr = rr[::-1]
            fs = [[o + r * K + rr[i], o + (r + 1) * K + rr[i], o + (r + 1) * K + rr[(i + 1) % K], o + r * K + rr[(i + 1) % K]] for r in range(len(R) - 1) for i in range(K)]
            B = ol[rr]; best = None                       # joins the two borders with the least total length
            A = V[0][l]; j0 = int(np.linalg.norm(A - B[0], axis=1).argmin()); l = np.roll(l, -j0); A = V[0][l]; na = len(l); D_ = lambda i, j: np.linalg.norm(B[i % K] - A[j % na]); cost = np.full((K + 1, na + 1), np.inf); cost[0, 0] = 0; pr = {}
            for i in range(K + 1):
                for j in range(na + 1):
                    if i < K and cost[i, j] + D_(i + 1, j) ** 2 < cost[i + 1, j]: cost[i + 1, j] = cost[i, j] + D_(i + 1, j) ** 2; pr[i + 1, j] = (i, j)
                    if j < na and cost[i, j] + D_(i, j + 1) ** 2 < cost[i, j + 1]: cost[i, j + 1] = cost[i, j] + D_(i, j + 1) ** 2; pr[i, j + 1] = (i, j)
            ob = o + (len(R) - 1) * K; at = (K, na)
            while at != (0, 0):
                i, j = pr[at]; fs.append([ob + rr[i % K], int(l[j % na]), ob + rr[(i + 1) % K]] if at[0] > i else [ob + rr[i % K], int(l[j % na]), int(l[(j + 1) % na])]); at = (i, j)
            F += fs
        V = np.vstack(V); F = tri(F); _, i, inv = np.unique(np.round(V, 7), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); F = inv[F]; V = V[i]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; bd = border(F); print('after joining: open borders', [len(q) for q in bd], 'faces', len(F)); return V, F
def halve(v, f, q):
    """the half with x >= 0, faces cut cleanly at the middle"""
    v = v.copy(); v[np.abs(v[:, 0]) < 2e-4, 0] = 0; x = v[f][:, :, 0]; keep = f[(x >= 0).all(1) & (x > 0).any(1)]; V, Q, F = [v], [q], [keep]; n = len(v)
    for t in f[(x < 0).any(1) & (x > 0).any(1)]:
        p, w = [], []
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            if v[a, 0] >= 0: p.append(v[a]); w.append(q[a])
            if v[a, 0] * v[b, 0] < 0: k = v[a, 0] / (v[a, 0] - v[b, 0]); c = v[a] * (1 - k) + v[b] * k; c[0] = 0; p.append(c); w.append(q[a] * (1 - k) + q[b] * k)
        V.append(np.array(p)); Q.append(np.array(w)); F.append(np.array([[n, n + i, n + i + 1] for i in range(1, len(p) - 1)])); n += len(p)
    V, Q, F = np.vstack(V), np.concatenate(Q), np.vstack(F); _, i, inv = np.unique(np.round(V, 7), axis=0, return_index=True, return_inverse=True); F = inv.ravel()[F]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; a, b, c = compact(V[i], F, Q[i]); return a, np.array(b), c
def double(v, f):
    """the half and its mirror image, one skin"""
    a = np.stack([f, np.roll(f, -1, 1)], 2).reshape(-1, 2); N = len(v); k = a[:, 0].astype('i8') * N + a[:, 1]; op = a[~np.isin(a[:, 1].astype('i8') * N + a[:, 0], k)]; mid = op[(np.abs(v[op][:, :, 0]) < .004).all(1)]; v = v.copy(); v[np.unique(mid), 0] = 0
    f = f[(np.abs(v[f][:, :, 0]) > 1e-9).any(1)]; V = np.vstack([v, v * [-1, 1, 1]]); F = np.vstack([f, f[:, ::-1] + len(v)]); _, i, inv = np.unique(np.round(V, 7), axis=0, return_index=True, return_inverse=True); F = inv.ravel()[F]; V = V[i]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
    for turn in range(4):                                 # slits and doubled edges at the middle: open them to a plain hole and close it with a fan
        a = np.stack([F, np.roll(F, -1, 1)], 2).reshape(-1, 2); k = a[:, 0].astype('i8') * len(V) + a[:, 1]; u, c = np.unique(k, return_counts=True); bad = np.isin(k, u[c > 1]).reshape(-1, 3).any(1)
        op = ~np.isin(a[:, 1].astype('i8') * len(V) + a[:, 0], k); n = np.bincount(a[op, 0], minlength=len(V)) > 1; bad |= n[F].any(1); print('middle: doubled or pinched faces', bad.sum()); F = F[~bad]
        for l in border(F):
            if 2 < len(l) < 14: c = V[l].mean(0); V = np.vstack([V, c]); F = np.vstack([F, [[l[(i + 1) % len(l)], l[i], len(V) - 1] for i in range(len(l))]])
        if not bad.any(): break
    return V, F
if __name__ == '__main__':
    from anatomy import limb_fit
    v, f, _ = H.p['Skin']; v = limb_fit(v); H.p['Skin'] = (v, f, _); f = tri(np.asarray(f)); d = np.load(P / 'work/body_rig.npz'); B0 = Mesh.load(P / 'work/body.npz').p['Body']; T0 = Tree(B0[0], tri(B0[1])); bn = [str(n) for n in d['bn']]
    ws = lambda *st: d['W'][:, [n.startswith(st) for n in bn]].sum(1); _, ti, _, bw, _ = T0.near(v); at = lambda w: (w[T0.f[ti]] * bw).sum(1); hand = at(ws('finger', 'metacarpal', 'wrist')); fing = at(ws('finger')); arm = at(ws('shoulder', 'lowerarm', 'upperarm')) + hand
    x, y, z = v.T; ax = np.abs(x); q = np.ones(len(v)); q[z < .085] = 2.2; q[(z > .83) & (z < 1.06) & (arm < .3)] = .45; q[(z > 1.44)] = .5; q[hand > .2] = 6.; q[fing > .35] = 14
    q[(ax < .055) & (z > .76) & (z < .875)] = 5.
    J = {n: p for n, p in zip(bn, d['J'])}; JT = {n: p for n, p in zip(bn, d['JT'])}
    J, JT = (dict(zip(k, limb_fit(np.array(list(k.values())).copy()))) for k in (J, JT))      # the joints go where the limbs went
    for s in 'LR':
        for i in range(1, 6): q += 60 * np.exp(-(np.linalg.norm(v - JT[f'finger{i}-3.{s}'], axis=1) / .013) ** 2)      # a round tip, not a point
        for i in range(1, 6): q += 6 * np.exp(-(np.linalg.norm(v - JT[f'toe{i}-{3 if i > 1 else 2}.{s}'], axis=1) / .013) ** 2)
        q += 1.2 * np.exp(-(np.linalg.norm(v - J['lowerarm01.' + s], axis=1) / .05) ** 2) + 1.2 * np.exp(-(np.linalg.norm(v - J['lowerleg01.' + s], axis=1) / .07) ** 2)
    fr = y < tipy + .085; h_ = fr & (z > 1.44) & (z < 1.645); q[h_] = 2.5
    for (px, py), r, w in (((640, 540), .020, 40), ((640, 585), .012, 40), ((585, 572), .016, 34), ((604, 588), .010, 36), ((592, 552), .012, 34), ((572, 548), .010, 26), ((640, 470), .018, 14), ((616, 470), .012, 24), ((614, 510), .012, 24), ((600, 520), .018, 16), ((535, 385), .026, 12), ((640, 400), .020, 10), ((640, 612), .012, 16), ((640, 730), .014, 14), ((640, 780), .024, 14), ((590, 780), .022, 10), ((480, 520), .030, 9), ((500, 630), .030, 7), ((470, 700), .034, 8), ((560, 620), .016, 12), ((540, 540), .017, 16), ((500, 530), .014, 12)):
        dd = np.hypot(ax - pxx(px), z - pxz(py)); q = np.where(h_, np.maximum(q, .8 * w * np.exp(-(dd / r) ** 2)), q)
    for cx, cz, r, w in ((.0195, 1.545, .0095, 90), (.0165, 1.5345, .008, 90), (.0085, 1.5345, .007, 70), (.0, 1.545, .010, 40), (.024, 1.553, .007, 40), (.0, 1.531, .006, 40)): q = np.where(h_, np.maximum(q, w * np.exp(-(np.hypot(ax - cx, z - cz) / r) ** 2)), q)
    ear = (z > 1.49) & (z < 1.61) & (ax > .066) & (y > -.075) & (y < .02); q[ear] = .03; q[(z > 1.648)] = .05; q[(z > 1.50) & (y > -.03)] = .05
    L = loops(); from scipy.spatial import cKDTree
    for R in L.sets: dd, _ = cKDTree(np.vstack([R[-1] * (1 - t) + np.roll(R[-1], -1, 0) * t for t in (0, .5)])).query(v); q = np.maximum(q, 9 * np.exp(-(dd / .0030) ** 2))
    hv, hf, hq = L.cut(v, f, q); hv, hf, hq = halve(hv, hf, hq); print('cut', len(f), '->', len(hf), 'half'); qh = hq.copy(); body = hv[:, 2] <= SPLIT; qh[body] = np.clip(hq[body], .3, 75) ; np.savez(P / 'work/_job.npz', v=hv, f=hf.astype('i4'), q=qh, split=SPLIT, nb=NB, nh=NH); print(subprocess.run([str(VP), str(P / 'scripts/reduce_two.py'), str(P / 'work/_job.npz')], capture_output=True, text=True)); R = np.load(P / 'work/_job.npz'); V, F = L.join(*double(R['rv'], R['rf'].astype('i4')))
    m = Mesh(); m.add('Skin', V, F, (.578, .353, .229)); EYE_RING = {}
    for n, i in (('L', 0), ('R', 1)): r = L.sets[i][1]; c = r.mean(0); r = c + (r - c) * np.c_[np.where(np.abs(r[:, 0]) < abs(c[0]), 1.24, 1.03), 0 * r[:, 0], np.where(np.abs(r[:, 0]) < abs(c[0]), 1.34, 1.14)]; EYE_RING[n] = r[np.round(np.linspace(0, len(r), 12, endpoint=False)).astype(int)]
    for n, sg in (('L', 1), ('R', -1)):                     # eyes: only what the lids can show
        gc = np.array([g_['hw'] * S_['k'] * SC, 0, EY[2]]); ic = np.array([g_['iris'][0] * S_['k'] * SC, 0, float(pxz(g_['iris'][1]))]); an = np.linspace(0, 2 * PI, 12, endpoint=False); dr = np.c_[np.cos(an), 0 * an, np.sin(an)]; lim = EYE_RING[n] * [sg, 1, 1]; ir = ic + dr * g_['iris'][2] * S_['k'] * SC; pu = ic + dr * g_['iris'][3] * S_['k'] * SC
        def on(p): p = p.copy(); p[:, 1] = globe(p[:, 0], p[:, 2]); return p * [sg, 1, 1]
        for nm, rows, cap, col in (('Pupil.', [pu], True, (.05, .037, .03)), ('Iris.', [ir, pu], False, (.30, .16, .075)), ('Eye.', [lim, ir], False, (.813, .762, .682))):
            if cap: a = np.vstack([on(rows[0]), on(ic[None])]); fc = np.array([[i, (i + 1) % 12, 12] for i in range(12)])
            else: a, fc = grid(np.array([on(r) for r in rows])); fc = tri(fc)
            nr = np.cross(a[fc[:, 1]] - a[fc[:, 0]], a[fc[:, 2]] - a[fc[:, 0]]).sum(0); m.add(nm + n, a, fc if nr[1] < 0 else fc[:, ::-1], col)
    m.save(P / 'work/skin_low.npz'); t = F; hz = V[t].mean(1); print('SKIN LOW', len(F), 'head', (hz[:, 2] > 1.43).sum(), 'crown', V[:, 2].max().round(4))
