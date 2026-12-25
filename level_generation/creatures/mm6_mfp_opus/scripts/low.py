"""Step 1h: the game mesh (LOD0) from the same functions as the detailed parts: quadric reduction for skin and blouse, set grids for sari, hair, braid, jewellery and sandals; every opening is lined. Writes work/low.npz."""
import subprocess, sys
import blouse as BL, sari as SA, hair as HR, jewel as JW, skin as SK
from base import *
L = Mesh(); JOB = {}; VP = P.parent / 'claude_shared/meshlab_venv/bin/python'; H = Mesh.load(P / 'work/head.npz'); S_ = json.loads((P / 'scripts/face.json').read_text()); TIP_ = float(json.loads((P / 'work/face_tip.json').read_text())); TW = 2 * PI
def job(n, v, f, target, q=None, bw=2.): JOB.update({n + '|v': np.asarray(v, float), n + '|f': np.asarray(tri(f), 'i4'), n + '|q': np.ones(len(v)) if q is None else q, n + '|n': np.array([target, bw])})
px = lambda x, y: np.array([(x - 640) * S_['k'], 0, S_['z0'] - (y - 556) * S_['k']])
def join_parts(parts):
    V, F, o = [], [], 0
    for v, f in parts: V.append(np.asarray(v)); F += [[int(x) + o for x in q] for q in (f if not isinstance(f, np.ndarray) else f.tolist())]; o += len(v)
    return np.vstack(V), F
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
        mt, ms, ml = (spline(W[n], 10) for n in ('mouth top', 'stomion', 'mouth low')); c = np.array([562, 658.0]); t = np.sin(np.linspace(0, PI / 2, 10)) ** .6
        def lring(u, l, a): u, l = u[1:], l[1:]; left = np.vstack([[[c[0] - a, c[1]]], u]); r = np.vstack([left, (left[:-1] * [-1, 1] + [1280, 0])[::-1], (l[:-1] * [-1, 1] + [1280, 0]), l[::-1]]); return r
        o = lambda q, d: q + np.c_[0 * t, d * t]; M = [lring(ms, ms, -2), lring(ms * .45 + mt * .55, ms * .5 + ml * .5, -.5), lring(mt, ml, 1.5), lring(o(mt, -4), o(ml, 5), 6), lring(o(mt, -14), o(ml, 16), 15)]; s.mouth = []
        for i, r in enumerate(M):
            x, z = (640 - r[:, 0]) * s.k, s.z(r[:, 1]); y = s.ray(x, z)
            if i: y[19:] = (y * .5 + (np.roll(y, 1) + np.roll(y, -1)) * .25)[19:]
            s.mouth.append(np.c_[x, y, z])
        a = s.mouth[1][:, 1]; m = np.r_[a[0], (a[1:18] + a[35:18:-1]) / 2, a[18]]; m = np.convolve(np.pad(m, 2, mode='edge'), [.1, .2, .4, .2, .1], 'valid') + .0026 * np.sin(np.linspace(0, PI, 19)) ** .5 + .0005; s.mouth[0][:, 1] = np.r_[m, m[17:0:-1]]     # the line between the lips: an even groove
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
# --- head, neck and what the neckline shows
hv, hf, _ = H.p['Skin']; hf = tri(np.asarray(hf)); a, e, r = HR.angles(hv); ld = HR.ldist(a, e); ear = (r > HR._look(HR.RS, a, e) + .006) & (np.degrees(np.abs(a)) > 80) & (np.degrees(np.abs(a)) < 140); under = np.where(ear | (e < np.radians(-60)), .05, .009 - ld)
q2 = hv[:, [0, 2]]; w = ss(-.045, -.015, hv[:, 1]); nk = seg_dist(q2, BL.NECK['f']) * (1 - w) + seg_dist(q2, BL.NECK['b']) * w; hv, hf, nk = clip(hv, hf, np.minimum(under, np.where(hv[:, 2] > 1.345, .05, nk + .009)), np.where(hv[:, 2] > 1.345, .05, nk)); hv = hv - vnorm(hv, hf) * (.0050 * ss(.002, -.006, nk[:, 0]))[:, None]      # under the bead rope the skin dips below the blouse
q = np.full(len(hv), .30); fr = hv[:, 1] < -.055; ax = np.abs(hv[:, 0]); a, e, r = HR.angles(hv)
for (x, y), r_, w in (((533, 444), .0165, 6.), ((640, 663), .023, 6.), ((574, 664), .012, 4.5), ((640, 570), .017, 4.4), ((640, 490), .016, 2.0), ((582, 580), .016, 3.6), ((600, 528), .016, 2.8), ((535, 390), .022, 1.8), ((640, 785), .032, 2.0), ((560, 745), .030, 2.0), ((480, 590), .045, 1.7), ((460, 690), .032, 2.2)):
    c = px(x, y); dd = np.hypot(ax - abs(c[0]), hv[:, 2] - c[2]); q = np.where(fr, np.maximum(q, w * np.exp(-(dd / r_) ** 2)), q)
q = np.where((ax > .035) & (hv[:, 2] < px(0, 650)[2]) & (hv[:, 2] > px(0, 825)[2]) & (hv[:, 1] < .0), np.maximum(q, 1.4), q); ea = np.degrees(np.abs(a)); q = np.where((ax > .064) & (ea > 88) & (ea < 135) & (hv[:, 2] > px(0, 620)[2]), np.maximum(q, 1.3), q); RG = loops(); hv, hf, q = RG.cut(hv, hf, q); job('Head', hv, hf, 1170, q, 1.5)
for k in 'LR':
    v, f, _ = H.p['Arm.' + k]; A = ARM[k]; x, _, _ = A.local(v); v, f = clip(v, tri(np.asarray(f)), x - (A.Le * BL.SLV - .030)); f = f[np.isfinite(v[f]).all((1, 2))]; tip = np.min([np.linalg.norm(v - J[f'finger{i}-{j}.{k}'], axis=1) for i in range(1, 6) for j in (1, 2, 3)], axis=0); te = np.min([np.linalg.norm(v - JT[f'finger{i}-3.{k}'], axis=1) for i in range(1, 6)], axis=0); x, _, _ = A.local(v); hand = ss(A.Lw - .01, A.Lw + .02, x)
    job('Arm.' + k, v, f, 780, .10 + .45 * hand + .22 * np.exp(-((x - A.Le) / .035) ** 2) + 1.0 * np.exp(-(tip / .012) ** 2) + 4.2 * np.exp(-(te / .010) ** 2), 2.)
sk = Mesh.load(P / 'work/skin.npz').p
for k in 'LR':
    v, f, _ = sk['Leg.' + k]; f = tri(np.asarray(f)); toe = np.min([np.linalg.norm(v - JT[f'toe{i}-{3 if i > 1 else 2}.{k}'], axis=1) for i in range(1, 6)], axis=0); tz = np.min([np.linalg.norm(v - J[f'toe{i}-1.{k}'], axis=1) for i in range(1, 6)], axis=0); job('Leg.' + k, v, f, 392, .10 + .5 * ss(.09, .05, v[:, 2]) * (v[:, 2] > .02) + 1.6 * np.exp(-(tz / .016) ** 2) + 3.5 * np.exp(-(toe / .014) ** 2) + .10 * np.exp(-((v[:, 2] - .47) / .05) ** 2), 2.)
tv, tf, ta = BL.shell(); n_ = vnorm(tv, tf); rl = BL.relief(tv, ta); tv2 = smooth(tv + n_ * (.4 * np.maximum(rl, 0) + .0010)[:, None], edges(tf), 6, .5, np.ones(len(tv)) * ss(.012, .03, BL.edge(tv, ta))); tv2 = smooth(tv2, edges(tf), 80, .5, np.exp(-(((np.abs(tv[:, 0]) - .100) / .022) ** 2 + ((tv[:, 2] - 1.143) / .022) ** 2) ** 2) * (tv[:, 1] < -.05)); q = np.full(len(tv), .7)
for k in 'LR': q += .9 * np.exp(-(np.linalg.norm(tv - J['upperarm01.' + k], axis=1) / .070) ** 2)
q += 3.6 * np.exp(-(((np.abs(tv[:, 0]) - .080) / .05) ** 2 + ((tv[:, 2] - 1.155) / .045) ** 2)) * (tv[:, 1] < -.05); q2 = tv2[:, [0, 2]]; w = ss(-.045, -.015, tv2[:, 1]); nk = seg_dist(q2, BL.NECK['f']) * (1 - w) + seg_dist(q2, BL.NECK['b']) * w; q += 6 * np.exp(-(nk / .008) ** 2) * (tv2[:, 2] > 1.2); job('Blouse', tv2, tf, 1026, q, 12.)
np.savez(P / 'work/_job.npz', **JOB); print(subprocess.run([str(VP), str(P / 'scripts/reduce.py'), str(P / 'work/_job.npz')], capture_output=True, text=True).stdout); R = np.load(P / 'work/_job.npz'); red = lambda n: (R[n + '|rv'], R[n + '|rf'].astype('i4'))
L.add('Head', *RG.join(*red('Head')), SKN)
for k, sx in (('L', 1), ('R', -1)):                           # eyes: only the part the lids can show
    g_ = S_['globe']; ic, gc = px(640 - g_['iris'][0], g_['iris'][1]) * [-sx, 0, 1], px(640 - g_['hw'], g_['py']) * [-sx, 0, 1]; an = np.linspace(0, 2 * PI, 12, endpoint=False); dr = np.c_[np.cos(an), 0 * an, np.sin(an)]
    def on_globe(p): q_ = ((p[:, 0] - gc[0]) / g_['r'][0] * 1e3) ** 2 + ((p[:, 2] - gc[2]) / g_['r'][2] * 1e3) ** 2; p = p.copy(); p[:, 1] = TIP_ + (g_['front'] + g_['r'][1] * (1 - np.sqrt(np.clip(1 - q_, 0, 1)))) * 1e-3 - .0001; return p
    lim = gc + dr * [g_['r'][0] * .97e-3, 0, g_['r'][2] * .97e-3]; i1 = ic + dr * g_['iris'][2] * S_['k']; rows = [on_globe(lim), on_globe((lim + i1) / 2), on_globe(i1), on_globe(ic + dr * g_['iris'][3] * S_['k'])]; v, f = grid(np.array(rows), cap1=True); v[-1] = on_globe(ic[None])[0]; t_ = tri(f); c_ = np.cross(v[t_[:, 1]] - v[t_[:, 0]], v[t_[:, 2]] - v[t_[:, 0]]).sum(0); L.add('Eye.' + k, v, [x[::-1] for x in f] if c_[1] > 0 else f, (.92, .90, .87))
for k in 'LR': L.add('Arm.' + k, *red('Arm.' + k), SKN); v, f = red('Leg.' + k); v[:, 2] = np.where(v[:, 2] < .021, .0125, v[:, 2]); L.add('Leg.' + k, v, f, SKN)
BA = np.radians([0, 22, 44, 66, 90, 114, 136, 158, 180, 202, 224, 246, 270, 294, 316, 338]); zz = np.array([.935, .975, 1.015, 1.055, 1.088, 1.114]); d = np.stack([np.sin(BA), -np.cos(BA), 0 * BA], 1); _o = lambda z: np.c_[0 * BA + 3.1e-4, 0 * BA - .0503, 0 * BA + z + 1.7e-4]; rows = [_o(z) + d * (BODY.ray(_o(z), d, .4)[0] - (.0040 if z > 1.1 else 0))[:, None] for z in zz]; assert np.isfinite(rows).all(); v, f = grid(np.array(rows)); L.add('Belly', v, outward(v, f), SKN)      # as rings; the arms stand clear of these rays
tv, tf = red('Blouse'); _T = Tree(tv2, JOB['Blouse|f']); _c = tv[tf].mean(1); _n = _T.near(_c)[4]; _g = np.cross(tv[tf[:, 1]] - tv[tf[:, 0]], tv[tf[:, 2]] - tv[tf[:, 0]]); _bad = (un(_g) * un(_n)).sum(1) < 0; print('blouse: folded faces taken out', _bad.sum()); tv, tf = compact(tv, tf[~_bad])[:2]; tf = np.asarray(tf)
L.add('Blouse', tv, tf, BL.GREEN)
# --- linings of the blouse: neckline lies under the bead rope, sleeves and lower edge turn in to the skin
n_ = vnorm(tv, tf)
for l in border(tf):
    l = np.array(l); p = tv[l]; c = p.mean(0); nn = n_[l]
    if c[2] > 1.24: T_ = Tree(*L.p['Head'][:2]); d_, _, q_, _, m3 = T_.near(p); m3 = un(m3); rows = [p, p - nn * .0030, q_ - m3 * .0015]; nm = 'Blouse.necklining'
    elif abs(c[0]) < .05: p1 = p - nn * .0030 + [0, 0, .001]; d_, _, q_, _, m3 = BODY.near(p + [0, 0, .012]); rows = [p, p1, q_ + m3 * .0004]; nm = 'Blouse.hemlining'
    else: k = 'L' if c[0] > 0 else 'R'; A = ARM[k]; x_ = A.Le * BL.SLV; ax_ = un(A.at(np.array([x_ + .02]))[0] - A.at(np.array([x_ - .02]))[0]); d_, _, q_, _, m3 = BODY.near(p - ax_ * .014); rows = [p, p - nn * .0028, q_ + m3 * .0004]; nm = 'Blouse.cufflining.' + k
    v, f = grid(np.array(rows)); ed = {(int(x), int(y)) for t in tf for x, y in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))}; same = (l[0], l[1]) in ed; has = any((g[i], g[(i + 1) % 4]) == (0, 1) for g in f for i in range(4)); L.add(nm, v, [x[::-1] for x in f] if has == same else f, tuple(np.array(BL.GREEN) * .55))
# --- skirt: columns on crests and troughs, denser in front; inside lined up to the thighs
_q = [0.]; [_q.extend((c, c + st)) for c, st, *_ in SA.PLEAT]; QC = np.array(_q + [6.24, 6.52, 6.95, 7.43]); T = np.array([0, .11, .24, .37, .50, .62, .73, .83, .92, 1.]); ZH = SA.hem(QC); ZZ = ZH[:, None] + (SA.ZT - ZH)[:, None] * T[None]; UU = np.where(QC[:, None] < 2.1, SA.along(QC[:, None], ZZ), QC[:, None]); U = QC      # one column on every crest and in every trough: the columns run with the pleats
np.save(P / 'work/low_u.npy', U); G = SA.skirt(UU, ZZ, .0010); L.add('Skirt', *SA.sheet_(G), SA.VIOLET)
k_ = list(range(len(U))); ui = U[k_]; h_ = SA.hem(ui); lz = lambda z: SA.along(ui, z) if 0 else np.where(ui < 2.1, SA.along(ui, z), ui); rows = [SA.skirt(ui, h_, .0010), SA.skirt(ui, h_ + .0020, -.0045), SA.skirt(lz(.44), 0 * ui + .44, -.0110), SA.skirt(lz(.60), 0 * ui + .60, -.014), SA.skirt(lz(.74), 0 * ui + .74, -.014)]; v, f = SA.sheet_(np.array(rows).transpose(1, 0, 2)); L.add('Skirt.lining', v, np.asarray(f)[:, ::-1], tuple(np.array(SA.VIOLET) * .5))
e0 = np.stack([G[0], SA.skirt(np.zeros(len(T)) + .012, ZZ[0], np.where(ZZ[0] > .31, -.0120, -.0045))], 0); v, f = grid(e0, close_u=False); f = tri(np.array(f)); nr = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]).sum(0); out = G[0].mean(0) - G[1].mean(0); f0, v0 = (f if nr @ out > 0 else f[:, ::-1]), v
e1 = np.stack([G[-1], SA.skirt(np.zeros(len(T)) + U[-1] - .012, ZZ[-1], -.0030)], 0); v, f = grid(e1, close_u=False); f = tri(np.array(f)); nr = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]).sum(0); out = G[-1].mean(0) - G[-2].mean(0); L.add('Skirt.edge', np.concatenate([v0, v]), np.concatenate([f0, (f if nr @ out > 0 else f[:, ::-1]) + len(v0)]), (.80, .33, .08))      # the outer and the inner edge of the wrap
a = np.linspace(0, TW, 23)[:-1] + .05; rows = [SA.band(a, t) for t in (0 * a, SA.lay(a, 1) - .022, SA.lay(a, 1) + .012, SA.lay(a, 2) - .022, SA.lay(a, 2) + .012, 1. + 0 * a)]; p = rows[0]; c = np.array([0, -.03, 0]); rows = [p + un((c - p) * [1, 1, 0]) * .010 + [0, 0, .002]] + rows; p = rows[-1]; d_, _, q_, _, m3 = BODY.near(p - [0, 0, .004]); rows.append(q_ - m3 * .002); v, f = grid(np.array(rows)); L.add('Waistband', v, outward(v, f), (.80, .42, .20))
def over(g, T_, off=.0032, zmin=-9., wrap=False, side=9., way=None):
    """a coarse band lifted until its corners and the middles between them clear the coarse layer under it"""
    g = np.concatenate([g, g[:1]]) if wrap else g.copy(); n, m = g.shape[:2]; a_, b_ = np.meshgrid(np.linspace(0, n - 1, 6 * (n - 1) + 1), np.linspace(0, m - 1, 5), indexing='ij'); a_, b_ = a_.ravel(), b_.ravel(); i0 = np.minimum(a_.astype(int), n - 2); j0 = np.minimum(b_.astype(int), m - 2); fa, fb = a_ - i0, b_ - j0; w = [((1 - fa) * (1 - fb), 0, 0), (fa * (1 - fb), 1, 0), ((1 - fa) * fb, 0, 1), (fa * fb, 1, 1)]
    for _ in range(12):
        p = sum(c[:, None] * g[i0 + x, j0 + y] for c, x, y in w); d, _, q, _, nr = T_.near(p); nr = nr if way is None else np.broadcast_to(way, nr.shape); h_ = ((p - q) * nr).sum(1); lt = np.linalg.norm(p - q - h_[:, None] * nr, axis=1); lack = np.where(off - h_ > .03, 0, np.maximum(off - h_, 0)) * (p[:, 2] > zmin) * ss(side, side * .4, lt); add = np.zeros_like(g); ww = np.zeros((n, m))
        for c, x, y in w: np.add.at(add, (i0 + x, j0 + y), (c * lack)[:, None] * nr * 1.0); np.add.at(ww, (i0 + x, j0 + y), c * (lack > 0))
        g += add / np.maximum(ww, 1e-9)[..., None] * (ww > 0)[..., None] * 1.1
        if wrap: g[0] = g[-1] = (g[0] + g[-1]) / 2
    return g[:-1] if wrap else g
# --- sash: outside with its folds, inside plain
ua = np.sort(np.r_[np.linspace(.02, .98, 25), .16, .20, .40, .44, .47, .50, .53, .56, .60, .64, .0]); ua = ua[np.r_[True, np.diff(ua) > .008]]; vv = np.array([-1, -.72, -.46, -.10, .22, .52, .79, 1.]); O = SA.sash(ua[:, None], vv[None], 1.15); I = SA.sash(ua[:, None], np.array([-.95, .95])[None], 0, -.0075); _v, _f = join_parts([(L.p[k][0], tri(L.p[k][1])) for k in ('Blouse', 'Belly', 'Waistband', 'Skirt')]); O2 = over(O, Tree(_v, _f), .0024, wrap=True)
if (P / 'work/tuck.npz').exists():                                      # the blade goes under the sash: only its outer side lifts the cloth, and only where it lies
    _v, _f = join_parts([(q[0], tri(q[1])) for k, q in Mesh.load(P / 'work/tuck.npz').p.items() if 'Pommel' not in k]); _f = tri(_f); nz = np.load(P / 'work/knife_place.npz')['R'][:, 2]; fn_ = np.cross(_v[_f[:, 1]] - _v[_f[:, 0]], _v[_f[:, 2]] - _v[_f[:, 0]]); O2 = over(O2, Tree(_v, _f[un(fn_) @ nz > .2]), .0035, wrap=True, side=.012, way=nz)
if 1:
     M_ = len(vv); I = I + (O2 - O)[:, [0, M_ - 1]]; print('sash lifted mm', (1e3 * np.linalg.norm(O2 - O, axis=2).max()).round(1)); O = O2; n_ = len(ua); K_ = M_ + 2; F = []
N_o = SA._at(SA.SN, ua, 0 * ua); ch = I[:, :1] + (I[:, 1:] - I[:, :1]) * ((vv[None, :, None] + 1) / 2); sink = np.maximum(.0045 - ((O - ch) * N_o[:, None]).sum(2)[:, 1:M_ - 1].min(1), 0); sink = np.maximum(sink, .6 * np.maximum(np.roll(sink, 1), np.roll(sink, -1))); I = I - N_o[:, None] * sink[:, None, None]; v = np.concatenate([O, I], 1).reshape(-1, 3); print('sash lining held behind the cloth, mm at most', (1e3 * sink.max()).round(1))
for r in range(n_): a_, b_ = r * K_, (r + 1) % n_ * K_; F += [[a_ + s_, a_ + s_ + 1, b_ + s_ + 1, b_ + s_] for s_ in range(M_ - 1)] + [[a_ + M_, a_, b_, b_ + M_], [a_ + M_ - 1, a_ + M_ + 1, b_ + M_ + 1, b_ + M_ - 1], [a_ + M_ + 1, a_ + M_, b_ + M_, b_ + M_ + 1]]
N0 = SA._at(SA.SN, ua, 0 * ua); g = sum(np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]]) @ N0[q[0] // K_] for q in F if max(x % K_ for x in q) < M_); L.add('Sash', v, F if g > 0 else [x[::-1] for x in F], (.80, .45, .15))
# --- hair
ca = np.radians([0, 14, 28, 42, 54, 65, 75, 84, 92, 100, 109, 118, 124, 129, 136, 146, 162]); ca = np.r_[ca, PI, TW - ca[1:][::-1]]; lo = np.interp(np.abs(wrap_(ca)), HR.LA, HR.LE); rows = [HR.cap(ca, lo + (PI / 2 - lo) * t, 0.) for t in (0., .04, .12, .185, .245, .32, .42, .525, .625, .72, .81, .91)]; _T = Tree(*L.p['Head'][:2])
def seated(p, off):
    """points of the cap brought to off over the coarse skin they lie on (the innermost skin on the way out, never the ear)"""
    d = un(p - HR.HC); t = _T.ray(np.repeat(HR.HC[None], len(p), 0) + 1e-5, d, .3)[0]; r = np.linalg.norm(p - HR.HC, axis=1); return HR.HC + d * np.where(np.isfinite(t) & (np.abs(t - r) < .03), t + off, r)[:, None]
rim = seated(rows[0], .0011); inn = seated(HR.cap(ca, lo - .022, 0.), -.0028); r1 = seated(rows[1], .0030); far = np.linalg.norm(rows[1] - HR.HC, axis=1) > np.linalg.norm(r1 - HR.HC, axis=1); rows[1] = np.where(far[:, None], rows[1], r1); rows = [inn, rim] + rows[1:]
v, f = grid(np.array(rows), cap1=True); v[-1] = HR.cap(np.zeros(1), np.array([PI / 2 - .003]), 0.)[0]; L.add('Hair', v, outward(v, f), HR.HAIR)      # the rim is set on the coarse skin and turns in under it all round, behind the ears too
z = [1.424]; col = [0]; rz = HR.RINGZ; B_ = 6; a = np.linspace(0, TW, B_, endpoint=False); rows = [HR.braid(np.full(B_, 1.422), a, 0.)]; kind = []
for i, zr in enumerate(rz):
    rows += [HR.braid(np.full(B_, zr + .0042), a, 0., .0024), HR.braid(np.full(B_, zr - .0042), a, 0., .0024)]; kind += [0, 1]; nx = rz[i + 1] if i + 1 < len(rz) else HR.BEND
    ts = (.22, .52, .80) if i + 1 < len(rz) else (.20, .55)
    rows += [HR.braid(np.full(B_, zr + (nx - zr) * t), a, 0., .0004) for t in ts]; kind += [0] * len(ts)
v, f = grid(np.array(rows), cap1=True); v[-1] = HR.mid(np.array(HR.BEND)); f = [list(q) for q in f] + [[0, i + 1, i] for i in range(1, B_ - 1)]; f = outward(v, f); rk = np.array([min(q) // B_ for q in f]); g_ = {2 * 0 + 1}; ringrow = [r for r in range(len(rows) - 1) if r < len(kind) and kind[r] == 1]
bd = [q for q, r in zip(f, rk) if not (r in ringrow and max(q) < len(rows) * B_)]; gd = [q for q, r in zip(f, rk) if r in ringrow and max(q) < len(rows) * B_]; L.add('Braid', *compact(v, bd)[:2], HR.HAIR); L.add('BraidRings', *compact(v, gd)[:2], HR.GOLD)
# --- jewellery
up = (0, 0, 1); _hv, _hf = join_parts([L.p['Hair'][:2], (L.p['Head'][0], np.asarray(L.p['Head'][1]))]); LT = Tree(_hv, tri(_hf))
def lie(p, off):
    """points brought onto the coarse hair and brow"""
    d = un(p + [2.3e-4, 0, 0] - HR.HC); o = HR.HC + d * .2; t = LT.ray(o, -d, .2)[0]; assert np.isfinite(t).all(); return HR.HC + d * (.2 - t + off)[:, None]
nc_ = JW.NCH; q = lie(JW.chain(nc_), .0018); L.add('Chain', *tube(q, np.tile([.0021, .0038], nc_ // 2), 3, up, closed=True), JW.PALE); nr = un((q - HR.HC) * [1, 1, .3])
L.add('Drops', *join_parts([(lambda c, n: tube(np.array([c + [0, 0, -.0030], c + n * .0010 + [0, 0, -.0110], c + n * .0004 + [0, 0, -.0165]]), np.array([.0006, .0052, .0005]), 3, (0, 1, 0), caps=False))(q[i], nr[i]) for i in JW.DROPS]), JW.ORANGE)
nb = 9; pt = lie(JW.parting(nb * 2 + 1), .0022); L.add('Parting', *tube(pt, np.r_[np.tile([.0016, .0040], nb), .0016], 4, (1, 0, 0), caps=False), JW.PALE); c, n = JW.pend(); L.add('Pendant', *JW.disc(c, n, .0100, .0040, 9, .0028, fine=False), JW.GOLD); L.add('PendantDrop', *JW.disc(c + [0, -.0022, -.0165], n, .0062, .0030, 6, .002, fine=False), JW.GREEN)
E = [(.001, .0024), (-.0095, .0012), (-.017, .0056), (-.0235, .0018), (-.031, .0060), (-.038, .0018), (-.0455, .0062), (-.0525, .0018), (-.060, .0056), (-.069, .0006)]
L.add('Earrings', *join_parts([tube(np.array([JW.lobe(k) + [.001 * (1 if k == 'L' else -1), 0, z] for z, _ in E]), np.array([r for _, r in E]), 4, (0, 1, 0), caps=False) for k in 'LR']), JW.GOLD)
c, n = JW.nose(); t = un(np.cross(n, [0, 0, 1.])); a = np.linspace(0, TW, 7, endpoint=False); L.add('NoseRing', *tube(c + n * .0004 + .0034 * (np.cos(a)[:, None] * n + np.sin(a)[:, None] * np.array([0, 0, 1.])), .0008, 3, t, closed=True), JW.GOLD)
back = lambda v, f: (v, [list(x) for x in f] + [[int(i) for i in ((6, 8, 7), (6, 9, 8), (6, 10, 9), (6, 11, 10))[j]][::1] for j in range(4)]); tv, tf, _ = L.p['Blouse']; nl = max((l for l in border(tf) if tv[l][:, 2].mean() > 1.24), key=len); p = tv[nl] + vnorm(tv, tf)[nl] * .0022; p2 = np.vstack([p, p[:1]]); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p2, axis=0), axis=1))]; t_ = np.linspace(0, s_[-1], 30, endpoint=False); L.add('Necklace', *tube(np.stack([np.interp(t_, s_, p2[:, i]) for i in range(3)], 1), .0052, 4, up, closed=True), JW.PALE)      # the bead rope sits on the blouse's own edge
L.add('Coins', *join_parts([back(*JW.disc(c, n, .0122, .0026, 6, .0004, fine=False)) for c, n in JW.coins()]), JW.GOLD)
for n, p, ax in [q for q in JW.bangles(8) if '4' not in q[0]]: L.add(n, *tube(p, .0029, 3, ax, closed=True), JW.GOLD)
# --- sandals
for k in 'LR':
    parts = [SK.sole(k, 16, fine=False)]; LT_ = Tree(*L.p['Leg.' + k][:2]); ff = np.array([J['foot.' + k][0], -.08, 0])
    for q in SK.STRAPS: g = over(SK.strap(k, q, 49, 3)[[1, 6, 12, 18, 24, 30, 36, 42, 47]][:, [0, 2]], LT_, zmin=SK.SOLEZ); g[[0, -1], :, 2] = SK.SOLEZ - .002; parts.append(SK.slab(g, .0042, ref=ff))
    g = over(SK.link(k, 9, 3)[[0, 4, 8]][:, [0, 2]], LT_, zmin=SK.SOLEZ); parts.append(SK.slab(g, .0042, ref=ff - [0, 0, .5])); L.add('Sandal.' + k, *join_parts(parts), SK.LEATHER)
cnt = {}
for n, (v, f, c) in L.p.items(): L.p[n] = (v, tri(np.asarray(f) if isinstance(f, np.ndarray) else f), c); cnt[n.split('.')[0]] = cnt.get(n.split('.')[0], 0) + len(L.p[n][1])
L.save(P / 'work/low.npz'); print('LOW', sum(cnt.values()), cnt)
