"""Step 1g: the game mesh (LOD0) from the same functions as the detailed parts: quadric reduction for skin, tunic and leggings, set grids for boots, cape, hair and headband; every opening is lined. Writes work/low.npz."""
import subprocess, sys
import suit as G, boots as BO, cape as CP, hair as HR
from limb import *
from scipy.spatial import cKDTree
PI = math.pi; L = Mesh(); JOB = {}; SKN = (.83, .78, .77); VP = P.parent / 'claude_shared/meshlab_venv/bin/python'; H = Mesh.load(P / 'work/head.npz'); S_ = json.loads((P / 'scripts/face.json').read_text()); TIP_ = float(json.loads((P / 'work/face_tip.json').read_text()))
def job(n, v, f, target, q=None, bw=2.): JOB.update({n + '|v': np.asarray(v, float), n + '|f': np.asarray(tri(f), 'i4'), n + '|q': np.ones(len(v)) if q is None else q, n + '|n': np.array([target, bw])})
px = lambda x, y: np.array([(x - 640) * S_['k'], 0, S_['z0'] - (y - 556) * S_['k']])
class loops:
    """eyelids and lips as closed loops of quads laid on the detailed face, tied to the reduced skin round them"""
    def __init__(s):
        S = s.S = json.loads((P / 'scripts/face.json').read_text()); s.k = S['k']; s.tip = float(json.loads((P / 'work/face_tip.json').read_text())); W = {c.get('name'): np.array(c['to'], float) for c in S['wrap']}; v, f, _ = H.p['Skin']; s.T = Tree(v, tri(np.asarray(f))); g = S['globe']
        def globe(x, z): r = ((x - g['hw'] * s.k) / g['r'][0] * 1e3) ** 2 + ((z - s.z(g['py'])) / g['r'][2] * 1e3) ** 2; return s.tip + (g['front'] + g['r'][1] * (1 - np.sqrt(np.clip(1 - r, 0, 1)))) * 1e-3
        up, lo, fold = spline(W['upper lid'], 11), spline(W['lower lid'], 11), spline(np.array(S['lidfold'][0], float), 11); sn = np.sin(np.linspace(0, PI, 11)); oc, ic = up[0], up[-1]
        def ring(u, l, a, b): return np.vstack([[[oc[0] - a, oc[1] - .25 * a]], u[1:-1], [[ic[0] + b, ic[1] + .1 * b]], l[1:-1][::-1]])
        dn = lambda d: lo + np.c_[0 * sn, d * sn ** .6]; uu = lambda d: fold + np.c_[0 * sn, -d * sn ** .5]; E = [ring(up + [0, 2.5], lo - [0, 2.5], -2.5, -2.5), ring(up, lo, 0, 0), ring(up * .5 + fold * .5, dn(4), 5, 3), ring(fold + [0, 1.], dn(11), 11, 6), ring(uu(4), dn(20), 15, 9), ring(uu(15), dn(32), 25, 14)]
        s.eye = []
        for i, r in enumerate(E):
            x, z = (640 - r[:, 0]) * s.k, s.z(r[:, 1]); y = globe(x, z) + (.0010 if i == 0 else -.0009) if i < 2 else s.ray(x, z); s.eye.append(np.c_[x, y, z])
        mt, ms, ml = (spline(W[n], 10) for n in ('mouth top', 'stomion', 'mouth low')); c = np.array([573.5, 669.6]); t = np.sin(np.linspace(0, PI / 2, 10)) ** .6
        def lring(u, l, a): u, l = u[1:], l[1:]; left = np.vstack([[[c[0] - a, c[1]]], u]); r = np.vstack([left, (left[:-1] * [-1, 1] + [1280, 0])[::-1], (l[:-1] * [-1, 1] + [1280, 0]), l[::-1]]); return r
        o = lambda q, d: q + np.c_[0 * t, d * t]; M = [lring(ms, ms, -2), lring(ms * .45 + mt * .55, ms * .5 + ml * .5, -.5), lring(mt, ml, 1.5), lring(o(mt, -4), o(ml, 5), 6), lring(o(mt, -14), o(ml, 16), 15)]; s.mouth = []
        for i, r in enumerate(M):
            x, z = (640 - r[:, 0]) * s.k, s.z(r[:, 1]); y = s.ray(x, z)
            if i: y[19:] = (y * .5 + (np.roll(y, 1) + np.roll(y, -1)) * .25)[19:]
            s.mouth.append(np.c_[x, y, z])
        a = s.mouth[1][:, 1]; m = np.r_[a[0], (a[1:18] + a[35:18:-1]) / 2, a[18]]; m = np.convolve(np.pad(m, 2, mode='edge'), [.1, .2, .4, .2, .1], 'valid') + .0030 * np.sin(np.linspace(0, PI, 19)) ** .5 + .0006; s.mouth[0][:, 1] = np.r_[m, m[17:0:-1]]     # the line between the lips: an even groove
        s.sets = [np.array(s.eye), np.array(s.eye) * [-1, 1, 1], np.array(s.mouth)]
    def z(s, py): return s.S['z0'] - (py - 556) * s.k
    def ray(s, x, z):
        r = np.stack([s.T.ray(np.c_[x + a, np.full(len(x), -.6), z + b], [0, 1, 0])[0] - .6 for a, b in ((.00001, .00001), (.0004, 0), (-.0004, 0), (0, .0004), (0, -.0004))]); r[~np.isfinite(r)] = np.nan; return np.nanmedian(r, 0)
    def cut(s, v, f, q):
        """takes the regions out of the detailed skin, a little outside their last loop"""
        d = np.full(len(v), .01); fr = v[:, 1] < s.tip + .085
        for R in s.sets:
            o = R[-1][:, [0, 2]]; c = o.mean(0); r = o - c; o = c + r * (1 + .0016 / np.linalg.norm(r, axis=1))[:, None]; p = v[:, [0, 2]]; a, b = o, np.roll(o, -1, 0); t = np.clip(((p[:, None] - a) * (b - a)).sum(2) / ((b - a) ** 2).sum(1), 0, 1); e = np.linalg.norm(p[:, None] - (a + t[..., None] * (b - a)), axis=2).min(1); e = np.where(Poly(o).has(p), -e, e); d = np.where(fr, np.minimum(d, e), d)
        n = len(v); qv = Tree(v, tri(np.asarray(f))); v2, f2 = clip(v, f, d); from scipy.spatial import cKDTree; q2 = q[cKDTree(v).query(v2)[1]]
        import scipy.sparse as sp; e = edges([list(x) for x in f2]); _, lb = sp.csgraph.connected_components(sp.coo_matrix((np.ones(len(e)), e.T), (len(v2),) * 2)); big = np.bincount(lb).argmax(); f2 = np.asarray(f2); v3, f3, q3 = compact(v2, f2[lb[f2[:, 0]] == big], q2); return v3, np.array(f3), q3
    def join(s, v, f):
        V, F = [np.asarray(v)], [list(map(int, x)) for x in f]; n = len(v); bl = border(np.asarray(f)); E_ = {(q[i], q[(i + 1) % 3]) for q in F for i in range(3)}
        for l in bl:                                         # a pinhole the reduction left
            if len(l) < 7: l = [int(i) for i in l]; l = l[::-1] if (l[0], l[1]) in E_ else l; F += [[l[0], l[i], l[i + 1]] for i in range(1, len(l) - 1)]; print('closed a hole of', len(l))
        for R in s.sets:
            K = R.shape[1]; o = n; V.append(R.reshape(-1, 3)); n += R.size // 3; c = R[-1].mean(0); l = min((l for l in bl if len(l) > 6), key=lambda l: np.linalg.norm(V[0][l].mean(0) - c)); an = lambda p: np.arctan2((p[:, 2] - c[2]) * 1.6, p[:, 0] - c[0]); l = np.array(l); vl = V[0][l]
            if np.sum(np.cross(np.c_[vl[:, [0, 2]] - c[[0, 2]], 0 * vl[:, 0]], np.c_[np.roll(vl, -1, 0)[:, [0, 2]] - c[[0, 2]], 0 * vl[:, 0]])[:, 2]) < 0: l = l[::-1]
            rr = np.arange(K); ol = R[-1]
            if np.sum(np.cross(np.c_[ol[:, [0, 2]] - c[[0, 2]], 0 * rr], np.c_[np.roll(ol, -1, 0)[:, [0, 2]] - c[[0, 2]], 0 * rr])[:, 2]) < 0: rr = rr[::-1]
            fs = [[o + r * K + rr[i], o + (r + 1) * K + rr[i], o + (r + 1) * K + rr[(i + 1) % K], o + r * K + rr[(i + 1) % K]] for r in range(len(R) - 1) for i in range(K)]
            A = V[0][l]; B = ol[rr]; j0 = int(np.linalg.norm(A - B[0], axis=1).argmin()); l = np.roll(l, -j0); A = V[0][l]; i = j = 0; ob = o + (len(R) - 1) * K      # zip the two borders
            while i < K or j < len(l):
                da = np.linalg.norm(B[(i + 1) % K] - A[j % len(l)]) if i < K else 9; db = np.linalg.norm(A[(j + 1) % len(l)] - B[i % K]) if j < len(l) else 9
                if da < db: fs.append([ob + rr[i % K], int(l[j % len(l)]), ob + rr[(i + 1) % K]]); i += 1
                else: fs.append([ob + rr[i % K], int(l[j % len(l)]), int(l[(j + 1) % len(l)])]); j += 1
            F += fs
        V = np.vstack(V); F = tri(F); _, i, inv = np.unique(np.round(V, 7), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); F = inv[F]; V = V[i]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; nr = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); print('loops: border', [(len(q)) for q in border(F)], 'faces', len(F)); return V, F
# --- skin
hv, hf, _ = H.p['Skin']; hf = tri(np.asarray(hf)); hv = hv.copy(); x_ = np.abs(hv[:, 0]); e_ = np.maximum(x_ - .066, 0) * .8 * ss(-.080, -.062, hv[:, 1]) * ss(1.49, 1.52, hv[:, 2]); hv[:, 0] -= np.sign(hv[:, 0]) * e_;      # the ears lie flat under the hair
a = np.degrees(np.abs(np.arctan2(hv[:, 0], -(hv[:, 1] + .052)))); top = np.interp(a, [0, 60, 90, 110, 130, 180], [1.640, 1.640, 1.632, 1.60, 1.575, 1.57]); d = np.minimum(top - hv[:, 2], hv[:, 2] - (1.437 + (hv[:, 1] + .06) * .10)); hv, hf = clip(hv, hf, d); hv[:, :2] += un(np.array([0, -.035]) - hv[:, :2]) * (.0042 * ss(1.474, 1.456, hv[:, 2] - (hv[:, 1] + .06) * .22))[:, None]      # inside the collar the neck is a little thinner, so it never comes through it
a = np.degrees(np.abs(np.arctan2(hv[:, 0], -(hv[:, 1] + .052)))); q = np.full(len(hv), .35); fr = hv[:, 1] < -.06; ax = np.abs(hv[:, 0])
for (x, y), r, w in (((537, 456), .0165, 6.), ((640, 668), .023, 6.), ((586, 670), .012, 4.5), ((640, 575), .017, 4.4), ((640, 500), .016, 2.2), ((586, 588), .016, 3.6), ((600, 535), .016, 3.0), ((535, 400), .022, 2.0), ((640, 780), .032, 2.0), ((560, 740), .030, 2.0), ((490, 600), .045, 1.7), ((470, 690), .032, 2.4)):
    c = px(x, y); dd = np.hypot(ax - abs(c[0]), hv[:, 2] - c[2]); q = np.where(fr, np.maximum(q, w * np.exp(-(dd / r) ** 2)), q)
q = np.where((ax > .035) & (hv[:, 2] < px(0, 660)[2]) & (hv[:, 2] > px(0, 820)[2]) & (hv[:, 1] < .01), np.maximum(q, 1.5), q); q = np.where(a > 100, .15, q); RG = loops(); hv, hf, q = RG.cut(hv, hf, q); job('Head', hv, hf, 1500, q, .5)
for k in 'LR':
    v, f, _ = H.p['Hand.' + k]; A = G.ARM[k]; x, _, _ = A.local(v); v, f = clip(v, tri(np.asarray(f)), x - (A.Lw - .022)); J = G.J; JT_ = G.JT; tip = np.min([np.linalg.norm(v - J[f'finger{i}-{j}.{k}'], axis=1) for i in range(1, 6) for j in (1, 2, 3)], axis=0); te = np.min([np.linalg.norm(v - JT_[f'finger{i}-3.{k}'], axis=1) for i in range(1, 6)], axis=0); x, _, _ = A.local(v); ax0 = A.at(x); v = v - un(v - ax0) * (.0035 * ss(.006, -.006, x - A.Lw + .008))[:, None]; job('Hand.' + k, v, f, 710, .5 + 1.0 * np.exp(-(tip / .012) ** 2) + 4.5 * np.exp(-(te / .010) ** 2), 1.)
# --- tunic: shell without the small relief
tv, tf = G.tunic(24); ta = G.ba[cKDTree(G.bv).query(tv)[1]][:, 0]; tn = vnorm(tv, tf); o = np.full(len(tv), .0008); q = np.full(len(tv), .8)
for k, sg in (('L', 1), ('R', -1)):
    A = G.ARM[k]; i = np.flatnonzero((ta > .5) & (tv[:, 0] * sg > 0)); x, _, _ = A.local(tv[i]); q[i] += 1.0 * np.exp(-((x - A.Le) / .035) ** 2); J = G.J; q += .9 * np.exp(-(np.linalg.norm(tv - J['upperarm01.' + k], axis=1) / .075) ** 2)
q += .8 * np.exp(-(((np.abs(tv[:, 0]) - .06) / .05) ** 2 + ((tv[:, 2] - 1.24) / .05) ** 2)) * (tv[:, 1] < -.03) + .7 * (tv[:, 2] > 1.43) + .5 * ((tv[:, 2] < .95) & (ta < .5)); job('Tunic', tv + tn * o[:, None], tf, 1640, q, 6.)
lv, lf = G.leggings(); cz = np.zeros(len(lv))
for k, b in BO.BTS.items(): d_ = lv - b.org(lv[:, 2]); i = lv[:, 0] * b.sx > 0; cz[i] = BO.chev(np.arctan2(d_[i] @ b.sd - .0, d_[i] @ b.fw))
lv, lf = clip(lv, lf, lv[:, 2] - cz + .012); job('Leggings', lv, lf, 450, .4 + .9 * ss(.84, .78, lv[:, 2]) * ss(.56, .62, lv[:, 2]), 4.)
np.savez(P / 'work/_job.npz', **JOB); print(subprocess.run([str(VP), str(P / 'scripts/reduce.py'), str(P / 'work/_job.npz')], capture_output=True, text=True).stdout); R = np.load(P / 'work/_job.npz'); red = lambda n: (R[n + '|rv'], R[n + '|rf'].astype('i4'))
L.add('Head', *RG.join(*red('Head')), SKN)
for k in 'LR': L.add('Hand.' + k, *red('Hand.' + k), SKN)
for k in 'LR':                                                # long pointed nails, dark plum
    V, F, o = [], [], 0; nt = Tree(*L.p['Hand.' + k][:2])
    for i in range(1, 6): v, f = G.nail(i, k, tree=nt); V.append(v); F += [[x + o for x in q_] for q_ in f]; o += len(v)
    L.add('Nails.' + k, np.vstack(V), F, (.20, .09, .20))
for k, sx in (('L', 1), ('R', -1)):                           # eyes: only the part the lids can show
    g_ = S_['globe']; ic, gc = px(640 - g_['iris'][0], g_['iris'][1]) * [-sx, 0, 1], px(640 - g_['hw'], g_['py']) * [-sx, 0, 1]; an = np.linspace(0, 2 * PI, 12, endpoint=False); dr = np.c_[np.cos(an), 0 * an, np.sin(an)]
    def on_globe(p): q_ = ((p[:, 0] - gc[0]) / g_['r'][0] * 1e3) ** 2 + ((p[:, 2] - gc[2]) / g_['r'][2] * 1e3) ** 2; p = p.copy(); p[:, 1] = TIP_ + (g_['front'] + g_['r'][1] * (1 - np.sqrt(np.clip(1 - q_, 0, 1)))) * 1e-3 - .0001; return p
    lim = gc + dr * [g_['r'][0] * .97e-3, 0, g_['r'][2] * .97e-3]; i1 = ic + dr * g_['iris'][2] * S_['k']; rows = [on_globe(lim), on_globe((lim + i1) / 2), on_globe(i1), on_globe(ic + dr * g_['iris'][3] * S_['k'])]; v, f = grid(np.array(rows), cap1=True); v[-1] = on_globe(ic[None])[0]; t_ = tri(f); c_ = np.cross(v[t_[:, 1]] - v[t_[:, 0]], v[t_[:, 2]] - v[t_[:, 0]]).sum(0); L.add('Eye.' + k, v, [x[::-1] for x in f] if c_[1] > 0 else f, (.95, .94, .97))
tv, tf = red('Tunic'); L.add('Tunic', tv, tf, G.PURPLE); gv, gf = red('Leggings')
for k, b in BO.BTS.items(): i = gv[:, 0] * b.sx > 0; ax_ = G.J['upperleg01.' + k] + (G.J['lowerleg01.' + k] - G.J['upperleg01.' + k]) * ((G.J['upperleg01.' + k][2] - gv[i, 2]) / (G.J['upperleg01.' + k][2] - G.J['lowerleg01.' + k][2]))[:, None]; e_ = gv[i] - ax_; e_[:, 2] = 0; gv[i] = gv[i] - un(e_) * (.012 * ss(.755, .845, gv[i, 2]))[:, None]      # thinner where the skirt covers them
L.add('Leggings', gv, gf, G.LEG)
# --- linings: cuffs, collar, skirt
n_ = vnorm(tv, tf); HD = Tree(L.p['Head'][0], L.p['Head'][1])
for l in border(tf):
    l = np.array(l); p = tv[l]; c = p.mean(0); m_ = len(l); nn = n_[l]; rows = [p]
    if c[2] < .9:                                             # up inside the skirt until it meets the legs
        a = G.SK.ang(p); r1 = p - nn * .0035; r1[:, 2] += .0005; z2 = np.maximum(p[:, 2] + .03, .845); rows += [r1, G.SK.pt(a, z2, G.SKOFF(z2) - .0080), G.SK.pt(a, .875 + 0 * a, -.026)]; nm = 'Tunic.skirtlining'
    elif c[2] > 1.4: r1 = p - nn * .0030; r2 = c + (r1 - c) * [.94, .94, 1] - [0, 0, .010]; r3 = c + (p - c) * [.9, .9, 1] - [0, 0, .020]; d_, _, q_, _, m3 = HD.near(r3); r3 = q_ - m3 * .0015; rows += [r1, r2, r3]; nm = 'Tunic.collarlining'
    else: k = 'L' if c[0] > 0 else 'R'; A = G.ARM[k]; ax_ = un(A.at(np.array([A.Lw + .02]))[0] - A.at(np.array([A.Lw - .02]))[0]); r1 = p - nn * .0030; ct = c - ax_ * .022; r2 = ct + (r1 - c) * .80; rows += [r1, r2]; nm = 'Tunic.cufflining.' + k
    v, f = grid(np.array(rows)); t = tri(f); s_ = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); e = tf[(tf == l[0]).any(1) & (tf == l[1]).any(1)][0]; o_ = [(e[i], e[(i + 1) % 3]) for i in range(3)]; same = (l[0], l[1]) in o_; has = any((q_[i], q_[(i + 1) % 4]) == (0, 1) for q_ in f for i in range(4)); f = [x[::-1] for x in f] if has == same else f; L.add(nm, v, f, (.10, .09, .10))
# --- boots, gold bands, heels
for k, b in BO.BTS.items():
    ph = np.linspace(-PI, PI, 12, endpoint=False); u0 = b.u(.60); zz = np.array([.50, .445, .37, .29, .225, .185, .158]); us = np.r_[0, (b.u(zz) - u0) / (1 - u0), (b.U[24 + np.array([2, 4, 5, 6, 7, 8, 9, 10, 11, 12])] - u0) / (1 - u0)]; p = BO.shaft(b, us, ph, .0006, False); top = [BO.shaft(b, us[:1], ph, -.012, False)[0] + [0, 0, .001]]; v, f = grid(np.concatenate([top, p]), cap1=True); L.add('Boot.' + k, v, outward(v, f), BO.LEATHER)
    ph, c, h, th = BO.band(b, 12); rows = np.array([b.zf(c + h * y, ph, o_) for y, o_ in ((-1, -.0140), (-1, th * .7), (-.55, th), (.55, th), (1, th * .7), (1, -.0130), (-1, -.0140))]); v, f = grid(rows); L.add('Band.' + k, v, outward(v, f), BO.GOLD)
    v, f = grid(BO.heel(b, 7, 5), cap1=True); L.add('Heel.' + k, v, outward(v, f), BO.SOLE)
# --- shoulder piece: outer and inner side in one closed ring
a = CP.ANG[:-1]; a = np.r_[a, PI, (2 * PI - a[1:])[::-1]]; t = np.array([0, .16, .38, .66, 1.]); O = CP.capelet(a, t); TV = Tree(*L.p['Tunic'][:2])
def clear(R, gap, rounds=12):
    """a coarse sheet of quads kept clear of the tunic, also in the middle of its faces"""
    m, n = R.shape[:2]
    for _ in range(rounds):
        N_ = np.zeros_like(R); w_ = np.zeros((m, n, 1))
        for u in (.0, .33, .67):
            for x in (0., .33, .67):
                q_ = (R[:-1] * (1 - u) + R[1:] * u) * (1 - x) + (np.roll(R, -1, 1)[:-1] * (1 - u) + np.roll(R, -1, 1)[1:] * u) * x; q2 = q_.reshape(-1, 3); ds_, _, c_, _, m_ = TV.near(q2); so_ = ((q2 - c_) * m_).sum(1); h_ = np.where((so_ > -.014) & (np.abs(q2[:, 0]) > .105) & (ds_ < .016), np.maximum(gap - so_, 0), 0); dv = (m_ * h_[:, None]).reshape(q_.shape)
                for a_, b_, c in ((0, 0, (1 - u) * (1 - x)), (1, 0, u * (1 - x)), (0, 1, (1 - u) * x), (1, 1, u * x)): t_ = np.roll(dv, b_, 1) * c; N_[a_:m - 1 + a_] = np.where(np.abs(t_) > np.abs(N_[a_:m - 1 + a_]), t_, N_[a_:m - 1 + a_])
        R = R + gaussian_filter(N_, (.7, .8, 0), mode=('nearest', 'wrap', 'nearest')) * 1.1
        if np.abs(N_).max() < 3e-4: break
    return R
O = clear(O, .0100); O[0] = CP.neck(a, TV); O[1] = CP.neck(a, TV, -.0095) - [0, 0, .0035]
_in = np.stack([-np.sin(a), np.cos(a), 0 * a], -1); _, _, _q2, _, _n2 = TV.near(O[2]); _in = un(_in - _n2 * (_in * _n2).sum(1)[:, None]); _w = 1.
_, _, _q1, _, _n1 = TV.near(_q2 + _in * .0085); _, _, _q0, _, _n0 = TV.near(_q2 + _in * .0125); O[1] = O[1] * (1 - _w) + (_q1 + _n1 * .0060) * _w; O[0] = O[0] * (1 - _w) + (_q0 - _n0 * .0085) * _w      # over the shoulder muscle the cloth lies flat: there the edge drops steeply through it, so the line where they meet is clean
_g, _fg = grid(O); _fg = outward(_g, _fg); from rast import vnorm; _n = vnorm(_g, tri(_fg)); _n = _n * np.sign((_n * (_g - [0, 0, 1.25])).sum(1).mean()); _t = tri(_fg); _fn = np.cross(_g[_t[:, 1]] - _g[_t[:, 0]], _g[_t[:, 2]] - _g[_t[:, 0]]); _t = _t if (_fn * _n[_t[:, 0]]).sum() > 0 else _t[:, ::-1]; _k = len(_g); _m = O.shape[1]
_ed = np.concatenate([_t[:, [0, 1]], _t[:, [1, 2]], _t[:, [2, 0]]]); _has = set(map(tuple, _ed.tolist())); _rim = np.array([(a_, b_) for a_, b_ in _has if (b_, a_) not in _has])      # the lining has the same diagonals, so it never crosses the outside
v = np.vstack([_g, _g - _n * np.interp(np.arange(_k) // _m, [0, 1, 2], [.0008, .0026, .0045])[:, None]]); f = np.vstack([_t, _t[:, ::-1] + _k, np.c_[_rim[:, 1], _rim[:, 0], _rim[:, 0] + _k], np.c_[_rim[:, 1], _rim[:, 0] + _k, _rim[:, 1] + _k]])
O2_ = _g.reshape(O.shape); hem_ = {}; rt_ = CP.TEETH; f = f.tolist(); m0 = (len(O) - 1) * _m
for j in range(_m):                                           # torn points along the hem: one per column where the table has one, the rest stays cut
    ln, wh = rt_[j % len(rt_)]
    if ln <= 0: continue
    a0, a1 = m0 + j, m0 + (j + 1) % _m; dn = un(O2_[-1, j] - O2_[-2, j]) + un(O2_[-1, (j + 1) % _m] - O2_[-2, (j + 1) % _m]); dn = un(dn * [.55, .55, 1.]); tp = O2_[-1, j] * (1 - wh) + O2_[-1, (j + 1) % _m] * wh + dn * ln - _n[a0] * .0015; k_ = len(v); v = np.vstack([v, tp]); fw = any((x[i], x[(i + 1) % 3]) == (a0, a1) for x in _t.tolist() for i in range(3)); T1 = [a1, a0, k_] if fw else [a0, a1, k_]; f = [x for x in f if not ({a0, a1} <= set(x) and (a0 + _k in x or a1 + _k in x)) and not ({a0 + _k, a1 + _k} <= set(x) and (a0 in x or a1 in x))]; f += [T1, [x + _k if x != k_ else x for x in T1[::-1]], [a0, a0 + _k, k_] if fw else [a0 + _k, a0, k_], [a1 + _k, a1, k_] if fw else [a1, a1 + _k, k_]]
f = np.array(f, 'i4'); L.add('Capelet', v, f, CP.CLOTH)
tv_, tf_, tc_ = L.p['Tunic']; tv_ = np.asarray(tv_, float); rim_ = np.vstack([np.linspace(O[r_], np.roll(O[r_], -1, 0), 6)[:-1].reshape(-1, 3) for r_ in (0, -1)]); near_ = cKDTree(grid_pts := np.vstack([O[a_] * (1 - u) + O[a_ + 1] * u for a_ in range(len(O) - 1) for u in np.linspace(0, 1, 8)])).query(tv_)[0]
sink = (.006 + .005 * ss(.13, .16, np.abs(tv_[:, 0])) * (1 + 1.2 * ss(-.01, .02, tv_[:, 1]))) * ss(.055, .035, near_) * ss(.012, .035, cKDTree(rim_).query(tv_)[0]) * ss(1.442, 1.418, tv_[:, 2]); nn_ = vnorm(tv_, tri(np.asarray(tf_))); _tk = P / 'work/tuck.npz'; tk_ = np.load(_tk)['s'] if _tk.exists() and 'notuck' not in sys.argv else 0; sink = sink + (tk_ if np.size(tk_) == len(tv_) else 0); L.p['Tunic'] = (tv_ - nn_ * sink[:, None], tf_, tc_); print('under the shoulder piece the tunic sinks', int((sink > .001).sum()), 'verts')
# --- cape
# the first row goes up under the shoulder piece, so that no edge shows when the arms rise
ZR = CP.ROWS; V, F = [], []; nv = 0; TH = .0022
def add(p): global nv; V.append(np.asarray(p, float).reshape(-1, 3)); nv += len(V[-1]); return np.arange(nv - len(V[-1]), nv)
W3 = np.array([-1., 0, 1.]); ids = {}; SV, SI = [], []
def shared(b, z):
    """rows at which the strips on both sides of border b are one"""
    return (z >= CP.GAP[b] - 1e-6) & ~np.array([any(abs(q - c_[0]) < 1e-6 for c_ in CP.HOLE.get(b, ())) for q in z])
for i in range(CP.N):
    z = ZR[ZR > max(CP.ENDZ[i], CP.FORK.get(i, (0, 0))[0]) + .045]; TZ = TH + .0024 * ss(.75, .55, z)[:, None]; O = CP.strip(i, W3[None], z[:, None], TZ); I = CP.strip(i, W3[None], z[:, None], -TZ)
    for S_, d_ in ((O, .001), (I, -.001)): x_ = S_[0, :, 0] * .73; S_[0] = np.c_[x_, np.interp(np.abs(x_), [0, .07, .12, .15], [.044, .050, .038, .026]) + d_, 0 * x_ + 1.36]
    if i: g = np.flatnonzero(shared(i - 1, z)); O[g, 0], I[g, 0] = ids[i - 1][2][g], ids[i - 1][3][g]      # one border above the gap
    if i in CP.FORK: w2 = CP.fork(i, True)[0]; up = CP.strip(i, np.array([w2 * .15]), np.array([z[-1] + .045]), 0.)[0]; O[-1, 1] = up + (O[-1, 1] - I[-1, 1]) / 2; I[-1, 1] = up * 2 - O[-1, 1]      # the notch between the two points
    io, ii = add(O).reshape(-1, 3), add(I).reshape(-1, 3); tips = [add(CP.strip(i, np.zeros(1), np.array([CP.ENDZ[i]]), 0.))[0]]; R_ = len(z)
    if i in CP.FORK:
        V.pop(); nv -= 1; w1, e1 = CP.fork(i); w2, e2 = CP.fork(i, True); base = CP.strip(i, W3, np.full(3, e1 + .05), 0.); q1 = CP.strip(i, np.zeros(1), np.array([e1]), 0.)[0]; hw = (ids[i - 1][4] if 0 else CP.half(e1) * CP.WID[i] / CP.WID.sum()) * .55; tn_ = un((O[-1, 2] - O[-1, 0]) * [1, 1, 0]); sg = np.sign(w1); q1 = q1 + tn_ * hw * w1; q2 = (O[-1, 1 + int(np.sign(w2))] * .6 + O[-1, 1] * .4) * [1, 1, 0] + (q1 - O[-1, 1]) * [.35, .35, 0] + [0, 0, e2]; tips = [add(q1)[0], add(q2)[0]]; tips = tips if w1 < 0 else tips[::-1]
    SV += [O.reshape(-1, 3), I.reshape(-1, 3), np.vstack(V[-len(tips):])]; SI += [i] * (len(O) * 6 + len(tips))
    sh = {0: shared(i - 1, z) if i else np.zeros(R_, bool), 2: shared(i, z) if i < CP.N - 1 else np.zeros(R_, bool)}
    for r in range(R_ - 1):
        for c in (0, 1): F += [[io[r, c], io[r + 1, c], io[r + 1, c + 1], io[r, c + 1]], [ii[r, c], ii[r, c + 1], ii[r + 1, c + 1], ii[r + 1, c]]]
        for c in (0, 2):
            if not (sh[c][r] and sh[c][r + 1]): q_ = [io[r, c], ii[r, c], ii[r + 1, c], io[r + 1, c]]; F.append(q_ if c == 0 else q_[::-1])
    r = R_ - 1; T1, T2 = tips[0], tips[-1]; F += [[io[r, 0], T1, io[r, 1]], [io[r, 1], T2, io[r, 2]], [ii[r, 1], T1, ii[r, 0]], [ii[r, 2], T2, ii[r, 1]], [io[r, 0], ii[r, 0], T1], [ii[r, 2], io[r, 2], T2]]
    if len(tips) > 1: F += [[io[r, 1], T1, ii[r, 1]], [io[r, 1], ii[r, 1], T2]]
    F += [[io[0, c], io[0, c + 1], ii[0, c + 1], ii[0, c]] for c in (0, 1)]; ids[i] = (io, ii, O[:, 2].copy(), I[:, 2].copy())
def weld(V, F, r=6):
    V = np.vstack(V); F = tri(F); _, i, inv = np.unique(np.round(V, r), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); F = inv[F]; V = V[i]; return V, F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
def facing(v, f, ref):
    """all faces turned so that the outer sheet looks along ref"""
    t = tri(f); n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); return f if (n * ref).sum() > 0 else [list(x)[::-1] for x in f]
np.savez(P / 'work/cape_strip.npz', v=np.vstack(SV), i=np.array(SI)); v = np.vstack(V); s0 = F[0]; n = np.cross(v[s0[1]] - v[s0[0]], v[s0[2]] - v[s0[0]]); F = F if n[1] > 0 else [x[::-1] for x in F]; v, f = weld([v], F); L.add('Cape', v, f, CP.CLOTH2)
# --- hair
V, F, nv = [], [], 0; EC = [1.36, 1.14, .92, .70, .47, .24]; ZH = np.array([1.622, 1.590, 1.545, 1.495, 1.445, 1.39, 1.31, 1.23, 1.14, 1.05, .96]); pole = add(HR.cap(np.zeros(1), np.array([PI / 2 - .015])))[0]; prev = None; first = None
gz_ = lambda i, sg: (HR.HGAP[i - 1] if i else 9.) if sg < 0 else (HR.HGAP[i] if i < HR.NL - 1 else 9.)
for i in range(HR.NL):
    z = ZH[ZH > HR.HEND[i] + .035]; O = np.concatenate([HR.lockcap(i, W3[None], np.array(EC)[:, None]), HR.lock(i, W3[None], z[:, None])]); I = HR.lock(i, W3[[0, 2]][None], z[1:, None], -HR.HT_); io, ii = add(O).reshape(-1, 3), add(I).reshape(-1, 2); tip = add(HR.lock(i, np.zeros(1), np.array([HR.HEND[i]])))[0]; nc = len(EC); R_ = len(io); zz = np.r_[np.full(nc, 9.), z]
    F += [[pole, io[0, c + 1], io[0, c]] for c in (0, 1)]
    for r in range(R_ - 1):
        F += [[io[r, c], io[r, c + 1], io[r + 1, c + 1], io[r + 1, c]] for c in (0, 1)]
        if r >= nc + 1: q_ = r - nc - 1; F.append([ii[q_, 0], ii[q_ + 1, 0], ii[q_ + 1, 1], ii[q_, 1]])
        for c, sg in ((0, -1), (2, 1)):
            if zz[r + 1] < gz_(i, sg) - 1e-6 and r >= nc + 1: q_ = r - nc - 1; x = [io[r, c], io[r + 1, c], ii[q_ + 1, c // 2], ii[q_, c // 2]]; F.append(x if c == 0 else x[::-1])
            if zz[r + 1] < gz_(i, sg) - 1e-6 and r == nc: x = [io[r, c], io[r + 1, c], ii[0, c // 2]]; F.append(x if c == 0 else x[::-1])
    r, q_ = R_ - 1, len(ii) - 1; F += [[io[r, 0], io[r, 1], tip], [io[r, 1], io[r, 2], tip], [ii[q_, 1], ii[q_, 0], tip], [ii[q_, 0], io[r, 0], tip], [io[r, 2], ii[q_, 1], tip]]; F.append([io[nc, 0], ii[0, 0], ii[0, 1], io[nc, 2]])      # the lining hangs from the row under the band
    if prev is not None:
        a0, zz0, i0 = prev; F.append([pole, io[0, 0], a0[0, 2]])
        for r in range(min(R_, len(a0)) - 1):
            if min(zz[r + 1], zz0[r + 1]) >= HR.HGAP[i - 1] - 1e-6: F.append([a0[r, 2], io[r, 0], io[r + 1, 0], a0[r + 1, 2]])
        for r in range(nc + 1, min(R_, len(a0)) - 1):
            if min(zz[r + 1], zz0[r + 1]) >= HR.HGAP[i - 1] - 1e-6: q_ = r - nc - 1; F.append([i0[q_, 1], i0[q_ + 1, 1], ii[q_ + 1, 0], ii[q_, 0]])
        F.append([a0[nc, 2], i0[0, 1], ii[0, 0], io[nc, 0]])
    else: first = io
    prev = (io, zz, ii)
F.append([pole, first[0, 0], prev[0][0, 2]])
for r in range(len(EC)): F.append([prev[0][r, 2], first[r, 0], first[r + 1, 0], prev[0][r + 1, 2]])
HR_O = first; v = np.vstack(V); s0 = F[2]; n = np.cross(v[s0[1]] - v[s0[0]], v[s0[2]] - v[s0[0]]); F = F if n @ (v[s0[0]] - HR.C) > 0 else [x[::-1] for x in F]; v, f = weld([v], F); L.add('Hair', v, f, HR.HAIR)
def tri_out(v, f, c): t = tri(f)[:len(c)]; n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); m_ = (t < len(c)).all(1); return (n * (v[t[:, 0]] - c[np.minimum(t[:, 0], len(c) - 1)]))[m_].sum() > 0      # faces of a tube look away from its middle line
V, F, nv = [], [], 0
TC = Tree(np.vstack([L.p['Capelet'][0], L.p['Tunic'][0]]), np.vstack([tri(np.asarray(L.p['Capelet'][1])), tri(np.asarray(L.p['Tunic'][1])) + len(L.p['Capelet'][0])]))
def off_cape(p, gap=.0095):
    """points of a lock kept over the shoulder piece"""
    for _ in range(4): d, _i, q, _w, m = TC.near(p, .04); so = ((p - q) * m).sum(1); p = p + m * np.where(_i >= 0, np.maximum(gap - so, 0), 0)[:, None]
    return p
def lens(fn, z, e, rest=False):
    """a free lock: ridge and two edges, behind it one face with its own corners, so that the front keeps soft shading; a point at the end"""
    O = fn(W3[None], z[:, None], 0.); B_ = fn(np.zeros((1, 1)), z[:, None], -.0055); O[0] = O[0] * .5 + B_[0] * .5; T_ = fn(np.zeros(1), np.array([e]), 0.)
    if rest: O = off_cape(O.reshape(-1, 3)).reshape(O.shape); T_ = off_cape(T_, .004); up1 = un(fn(np.zeros((1, 1)), z[:, None], .004)[:, 0] - fn(np.zeros((1, 1)), z[:, None], 0.)[:, 0]); lo_ = ((O[:, 1] - (O[:, 0] + O[:, 2]) / 2) * up1).sum(1); O[:, 1] += up1 * np.maximum(.0040 - lo_, 0)[:, None]      # the ridge stays in front of its edges
    io = add(O).reshape(-1, 3); tip = add(T_)[0]; ib = add(O[:, [0, 2]]).reshape(-1, 2); tb = add(T_)[0]; G_ = []
    for r in range(len(z) - 1): G_ += [[io[r, c], io[r, c + 1], io[r + 1, c + 1], io[r + 1, c]] for c in (0, 1)] + [[ib[r, 0], ib[r + 1, 0], ib[r + 1, 1], ib[r, 1]]]
    r = len(z) - 1; G_ += [[io[r, 0], io[r, 1], tip], [io[r, 1], io[r, 2], tip], [ib[r, 1], ib[r, 0], tb], [io[0, 1], io[0, 0], io[0, 2]]]; up_ = fn(np.zeros((1, 1)), z[2:3, None], .004)[0, 0] - fn(np.zeros((1, 1)), z[2:3, None], 0.)[0, 0]; F.extend(G_ if np.cross(O[2, 1] - O[2, 0], O[3, 0] - O[2, 0]) @ up_ > 0 else [list(x)[::-1] for x in G_])
lens(lambda *a: HR.forelock(-1, 0, *a), np.array([1.6215, 1.590, 1.550, 1.510, 1.466]), HR.FEND[0]); m_ = nv; F += [[x + m_ for x in q_][::-1] for q_ in F]; add(np.vstack(V) * [-1, 1, 1])      # the same on her left side
s0_ = nv
for k_, n_ in ((-1, 12), (1, 10)): u_ = HR.strand_rows(k_, n_); v, f = grid(HR.strand(k_, u_, 6), cap0=True, cap1=True); v[-1] = HR.strand(k_, [1.], 6)[0].mean(0); q_ = v[tri(f)[0]]; f = f if tri_out(v, f, np.repeat(HR.strand(k_, u_, 6).mean(1), 6, 0)) else [x[::-1] for x in f]; F += [[x + nv for x in q_] for q_ in f]; add(v)
np.save(P / 'work/strand_ids.npy', [s0_, nv])      # the two front strands within Locks, for their weights
for n in range(len(HR.OVER)): z0, e = HR.OVER[n][0][0], HR.OVER[n][2]; lens(lambda *a: HR.over(n, *a), z0 - (z0 - e) * np.array([0, .10, .24, .40, .57, .74, .89]), e)
L.add('Locks', np.vstack(V), tri(F), HR.HAIR)
# --- headband and jewel
a = np.linspace(0, 2 * PI, 20, endpoint=False); v, f = grid(np.array([HR.band(a, h, o_) for h, o_ in ((-.0077, -.007), (-.0077, .0016), (.0077, .0016), (.0077, -.007))])); L.add('Strap', v, outward(v, f), HR.STRAP)
v, f = grid(np.array(HR.jewel(20, False)), cap0=True); L.add('Jewel.gold', v, outward(v, f), HR.GOLD); v, f = grid(HR.stone(10, 2), cap1=True); v[-1] = HR.JC - [0, .0088, 0]; L.add('Jewel.stone', v, outward(v, f), HR.STONE)
cnt = {}
for n, (v, f, c) in L.p.items(): L.p[n] = (v, tri(np.asarray(f) if isinstance(f, np.ndarray) else f), c); cnt[n.split('.')[0]] = cnt.get(n.split('.')[0], 0) + len(L.p[n][1])
L.save(P / 'work/low.npz'); print('LOW', sum(cnt.values()), cnt)
