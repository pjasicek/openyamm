"""Claude round, step 3b: the detailed skin (never the game mesh): wounds with torn, lifted edges and a fibrous floor, veins, dry cracks, folds. Reads Astra's high skin and feet, writes work/c/skin_hi.npz (mm, bind) with mat 0 = wound, 3 = skin."""
from meshops import *
#         x, z, half width, half height, tilt deg, depth, side of the body (-1 front, 1 back)
WOUNDS = [(-82, 1352, 34, 21, -14, 7, -1), (-54, 1402, 9, 26, 12, 4, -1), (60, 1326, 31, 20, 16, 7, -1), (-6, 1238, 6, 12, 8, 3, -1), (-38, 1290, 11, 5, -20, 2.6, -1), (101, 1352, 9, 32, -12, 5, 1), (-70, 1348, 25, 21, 25, 6.5, 1), (-30, 1190, 7, 4, 30, 2.2, -1)]
def wound(v, n):
    e = np.full(len(v), 9.); dp = np.zeros(len(v)); a = noise(v, 1 / 21, 201, 2); b = noise(v, 1 / 7, 202, 2)
    for x, z, w, h, t, d, s in WOUNDS:
        t = np.radians(t); u = v[:, 0] - x; q = v[:, 2] - z; u, q = u * np.cos(t) + q * np.sin(t), q * np.cos(t) - u * np.sin(t); r = np.hypot(u / w, q / h) + .62 * a + .24 * b; r = np.where((n[:, 1] * s > .12) & (abs(v[:, 0]) < 175), r, 9); k = r < e; e[k] = r[k]; dp[k] = d
    return e, dp
def cavity(v, f, it=60):
    """mm that a point lies under the smoothed surface: finds the scalp wound, the cheek holes and the nose without naming their places."""
    u, _, _ = edges(f); n = len(v); A = sp.coo_matrix((np.ones(2 * len(u)), (np.r_[u[:, 0], u[:, 1]], np.r_[u[:, 1], u[:, 0]])), (n, n)).tocsr(); d = np.maximum(np.asarray(A.sum(1)), 1); w = v.copy()
    for _ in range(it): w = A @ w / d
    return ((w - v) * vnormals(v, f)).sum(1)
def head_detail(v, n, cav):
    x, y, z = v.T; w = ss(1470, 1528, z); big = noise(v, 1 / 40, 241, 2); pore = .13 * noise(v, 1 / 2.3, 242, 2) + .10 * noise(v, 1 / 1.3, 243, 1) - .22 * ss(.35, .6, noise(v, 1 / 2.6, 244, 1))
    cr = np.minimum(np.abs(noise(v, 1 / 9, 245, 2)), np.abs(noise(v, 1 / 12, 246, 2))); dry = ss(-.15, .35, big); d = pore - .22 * bell(cr, 0, .022) * dry
    d += .42 * bell(noise(v, (1 / 24, 1 / 24, 1 / 30), 247, 2), 0, .04) * ss(35, 60, np.abs(x)) * ss(1570, 1600, z)          # veins at the temples and over the skull
    d += .5 * noise(v, (1 / 40, 1 / 40, 1 / 4.5), 248, 2) * (bell(z, 1655, 12) * ss(-50, -80, y) + bell(z, 1520, 25))              # brow and neck creases
    d += .45 * noise(v, (1 / 4.5, 1 / 4.5, 1 / 26), 249, 2) * bell(z, 1578, 22) * ss(-55, -80, y) * (1 - ss(2., 5., np.abs(cav)))    # dry upright lines round the mouth
    hole = ss(1.2, 3.2, cav); fib = noise(v, (1 / 3., 1 / 9., 1 / 3.), 250, 2); d = d * (1 - .7 * hole) + hole * (.9 * np.abs(fib) - .5) + .55 * bell(cav, -.9, .5) * np.abs(noise(v, 1 / 5, 251, 2)); return d * w, hole * w
def head_mat(v):
    """Where the remodelled head is flesh (0), bone (4), the black depth of the socket (7) or skin (3)."""
    import headform as sc
    w = noise(v, 1 / 15, 501, 2); w2 = noise(v, 1 / 5, 502, 2); m = np.full(len(v), 3); x, y, z = v.T
    m[(sc.ell(v, sc.NOSE, (21, 30, 23)) + 3 * w + 1.5 * w2 < 0) & (y < -84)] = 0; m[(sc.ell(v, (0, -100, 1554.), (27, 14, 17)) < 0)] = 0
    m[(sc.chain(v, sc.RIM, 3) + 1.5 * w2 < 3.5)] = 0; so = sc.ell(v, sc.SOCK, (22, 46, 14.5), sc.SROT) + 1.6 * w + .8 * w2; m[(so < 1.5) & (sc.chain(v, sc.RIM, 3) + 1.5 * w2 > 1)] = 7
    m[((sc.ell(v, (-6.5, -112, 1595), (5.6, 16, 8.5)) < 1.2) | (sc.ell(v, (7.5, -113, 1593), (3.6, 13, 5.5)) < 1.2)) & (y > -111)] = 7; m[(np.abs(x) < 21) & (y > -103) & (y < -20) & (z > 1540) & (z < 1613)] = 7      # what one sees through nostrils and mouth is dark
    e, e2 = sc.patch(v, w, w2), sc.cheek(v, w, w2); m[e < 1.10] = 0; m[e < .95] = 4; m[e2 < 1.12] = 0; m[(e2 < .62) & (sc.teeth(v) < 2)] = 4; return m
def nails(v, n, tips):
    """tips: (centre, way to the tip, outwards, half width, half length): a plate with a groove round it and a broken edge."""
    d = np.zeros(len(v)); m = np.zeros(len(v))
    for c, t, o, a, b in tips:
        s = np.cross(t, o); q = v - c; u, w, h = q @ s, q @ t, q @ o; e = (np.abs(u / a) ** 3 + np.abs((w - .5 * np.sin(1.7 * u)) / b) ** 3) ** (1 / 3); on = (np.linalg.norm(q, axis=1) < 3 * b) & (n @ o > .15); e = np.where(on, e, 9); d += .55 * ss(1.03, .90, e) - .75 * bell(e, 1.12, .09) + .12 * ss(1., .9, e) * np.sin(3.1 * u); m = np.maximum(m, ss(1.04, .96, e))
    return d, m
def hand_detail(v, n):
    """His left fist (bind space): tendons from the wrist to the knuckles, creases at every joint, nails, veins."""
    w = ss(985, 930, v[:, 2]) * ss(395, 408, v[:, 0]); rad = unit((v - [457, 0, 874]) * [1, 0, 1]); out = ss(.1, .6, (n * rad).sum(1)); d = .12 * noise(v, 1 / 2.0, 260, 2) - .4 * bell(np.abs(noise(v, 1 / 7, 261, 2)), 0, .035) * ss(-.2, .3, noise(v, 1 / 25, 262, 2)); tips = []
    for f in range(5):
        J3 = [JP(f'L_Finger{f}' + s)[0] for s in ('', '1', '2')]; a, b = JP('L_Hand')[0] + [0, (f - 2.2) * 6 if f else -16, 0], J3[0]; u = b - a; t = np.clip(((v - a) @ u) / (u @ u), 0, 1); r = np.linalg.norm(np.cross(v - a, unit(u)), axis=1)
        lane = np.abs((v - a - t[:, None] * u) @ unit(np.cross(u, [457 - b[0], 0, 874 - b[2]]))); d += 1.5 * bell(lane, 0, 2.6) * ss(.05, .3, t) * ss(1.0, .85, t) * out
        for k, q in enumerate(J3):
            g = unit((J3[min(k + 1, 2)] - J3[k]) if k < 2 else (J3[2] - J3[1])); near = ss(17, 11, np.linalg.norm(v - q, axis=1)) * out; d += near * (1.1 * bell(np.linalg.norm(v - q, axis=1), 11, 5) - .5 * bell(np.abs(noise(v * (1 - np.abs(g)) * .25 + g * ((v - q) @ g)[:, None], 1 / 4.4, 263 + f, 2)), 0, .10) * bell((v - q) @ g, 0, 6.5))
        q = J3[2]; g = unit(J3[2] - J3[1]); g = unit(unit([-.25, 0, 1.]) if f else g); near = v[(np.linalg.norm(v - q, axis=1) < 42) & (((v - q) @ g) > 0) & (np.abs(v[:, 1] - q[1]) < 10)]
        if len(near): L_ = np.percentile((near - q) @ g, 99.5); o = unit(q + g * L_ * .66 - [457, q[1], 874]); o = unit(o - g * (o @ g)); s = near[np.abs((near - q) @ g - L_ * .66) < 1.5]; h = np.percentile((s - q) @ o, 98); tips.append((q + g * L_ * .66 + o * h, g, o, 5.4 if f else 6.6, 6.4 if f else 7.6))
    e, m = nails(v, n, tips); return (d * (1 - m) + e) * w, m * w
def curved(v, n, f, k):
    """Curved subdivision from the point normals (PN triangles): goes through the old points, so thin fingers do not shrink."""
    for _ in range(k):
        u, inv, _ = edges(f); a, b = v[u[:, 0]], v[u[:, 1]]; na, nb = n[u[:, 0]], n[u[:, 1]]; mid = (a + b) / 2 - (((b - a) * na).sum(1)[:, None] * na + ((a - b) * nb).sum(1)[:, None] * nb) / 8; o = len(v); m = len(f); e = inv.reshape(3, m) + o; A, B, C_ = f.T; v = np.vstack([v, mid]); n = np.vstack([n, unit(na + nb)]); f = np.vstack([np.c_[A, e[2], e[1]], np.c_[B, e[0], e[2]], np.c_[C_, e[1], e[0]], np.c_[e[0], e[1], e[2]]])
    return v, n, f
def loose_hand(v, n, f):
    """The hand of the torn forearm: open fingers, their backs look up and away from the palm. Nails, creases, tendons, cracks."""
    v, n, f = curved(v, n, f, 5); u, inv = np.unique(np.round(v, 3), axis=0, return_inverse=True); inv = inv.ravel(); d = .12 * noise(v, 1 / 2., 270, 2) - .4 * bell(np.abs(noise(v, 1 / 7, 271, 2)), 0, .035) * ss(-.2, .3, noise(v, 1 / 25, 272, 2)); x, y, z = v.T; tips = []
    far = f[(v[f][:, :, 1] > 190).all(1)]; lab = sp.csgraph.connected_components(sp.coo_matrix((np.ones(3 * len(far)), (inv[far].ravel(), inv[far[:, [1, 2, 0]]].ravel())), (len(u),) * 2), directed=False)[1]
    for l in np.unique(lab[inv[far[:, 0]]]):
        q = u[lab == l]
        if len(q) < 60: continue
        t = q[q[:, 1].argmax()]; base = q[q[:, 1] < 194].mean(0) if (q[:, 1] < 194).any() else q.mean(0); g = unit(t - base); o = unit(np.array([0, .5, .87])); o = unit(o - g * (o @ g)); c = t - g * 8.5; s = q[(np.abs((q - c) @ g) < 1.2)]
        if len(s): tips.append((c + o * np.percentile((s - c) @ o, 98), g, o, 4.8, 5.8))
    e, m = nails(v, n, tips); up = ss(.1, .6, n @ unit(np.array([0, .5, .87]))); d += up * -.5 * bell(np.abs(noise(v * [.25, 1, .25], 1 / 4.4, 273, 2)), 0, .10) * (bell(y, 172, 7) + bell(y, 192, 6)) * (1 - m); print('loose hand', len(tips), 'nails'); return v + n * (d * (1 - m) + e)[:, None], f, np.full(len(v), 3)
CALM = [('L_Forearm', (0, 0, 0), 92, 52), ('L_UpperArm', (0, -58, -46), 66, 30)]
def calm_places(v, f):
    """Astra's body has a ring round the left elbow (a glove edge, and a step in the outline when the arm bends) and a sharp notch in front of the armpit (a dark slit when the arm swings across). Both are smoothed in the bind shape, thickness kept."""
    from scipy.sparse.linalg import splu
    m = np.zeros(len(v))
    for n, o, a, b in CALM: m = np.maximum(m, ss(a, b, np.linalg.norm(v - JP(n)[0] - np.array(o), axis=1)))
    k = np.flatnonzero(m > 0); loc = np.full(len(v), -1); loc[k] = np.arange(len(k)); g = loc[f[(m[f] > 0).all(1)]]; p = v[k]; L = sp.csr_matrix((len(k),) * 2); ar = np.zeros(len(k))
    for a, b, c in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
        x, y = p[g[:, a]] - p[g[:, c]], p[g[:, b]] - p[g[:, c]]; cr = np.linalg.norm(np.cross(x, y), axis=1); w = np.clip((x * y).sum(1) / np.maximum(cr, 1e-6), .02, 8) / 2; L = L + sp.coo_matrix((np.r_[w, w], (np.r_[g[:, a], g[:, b]], np.r_[g[:, b], g[:, a]])), L.shape).tocsr(); np.add.at(ar, g[:, a], cr / 6)
    L = sp.diags(np.asarray(L.sum(1)).ravel()) - L; M_ = sp.diags(np.maximum(ar, 1e-6)); lu = splu((M_ + 160. * L).tocsc()); s1 = lu.solve(M_ @ p); s2 = lu.solve(M_ @ s1); q = v.copy(); q[k] += (2 * s1 - s2 - p) * m[k][:, None]; print('calmed', len(k), 'points, moved at most', np.linalg.norm(q - v, axis=1).max().round(2)); return q, m
def main():
    d = np.load(W / 'astra/skin_high.npz'); V = [d['v'] * 1000]; F = [d['f'].astype(int)]
    for s in 'LR': k = np.load(W / f'astra/foot{s}_high.npz'); F.append(k['f'].astype(int) + sum(map(len, V))); V.append(k['v'] * 1000)
    v = np.vstack(V); f = np.vstack(F)
    # only the body below the neck gets one more subdivision, the head is fine enough
    cz = v[f][:, :, 2].mean(1); body = cz < 1497; ids = np.flatnonzero(body); M, g = loop(f[ids], len(v)); vb = M @ v; u, g = np.unique(g, return_inverse=True); vb = vb[u]; g = g.reshape(-1, 3); M, g = loop(g, len(vb)); vb = M @ vb; vb, cm = calm_places(vb, g); k_ = (cm[g] > 0).any(1); wv = np.where((np.abs(vb[:, 0]) > 150)[:, None], warp(vb, 'arm'), warp(vb, 'body')); np.savez(N / 'calm.npz', v=wv, f=g[k_]); n = vnormals(vb, g); print('body', len(vb), 'points', len(g))
    e, dp = wound(vb, n); fib = noise(vb @ np.array([[.8, 0, .6], [0, 1, 0], [-.6, 0, .8]]), (1 / 13, 1 / 4, 1 / 2.4), 210, 2); floor = ss(1.10, .55, e); disp = -.40 * dp * ss(1.25, .45, e) * (1 - .35 * ss(.6, 0, e)) + floor * (1.1 * np.abs(fib) + .7 * noise(vb, 1 / 5, 211, 2)); lip = .35 * bell(e, 1.16, .18) * (.5 + .8 * np.abs(noise(vb, 1 / 9, 212, 2))); disp += lip
    skin = 1 - floor; foot = ss(260, 200, vb[:, 2]); z = vb[:, 2]; lowb = noise(vb, 1 / 90, 219, 2)
    vein = noise(vb, (1 / 33, 1 / 33, 1 / 52), 220, 2); v2 = noise(vb, (1 / 19, 1 / 19, 1 / 30), 221, 2); arm = ss(150, 190, abs(vb[:, 0])); disp += skin * (1 - foot) * (.50 * bell(vein, 0, .035) * (.35 + .65 * arm) * ss(-.3, .2, lowb) + .22 * bell(v2, .05, .035) * ss(0, .4, -lowb))
    cr = np.minimum(np.abs(noise(vb, 1 / 13, 230, 2)), np.abs(noise(vb, 1 / 11, 231, 2))); dry = ss(.0, .5, noise(vb, 1 / 46, 232, 2)); disp -= skin * .14 * bell(cr, 0, .02) * dry                                   # dry cracks in patches
    disp += skin * (.08 * noise(vb, 1 / 2.4, 233, 2) + .07 * noise(vb, 1 / 1.4, 234, 1)); fold = noise(vb, (1 / 70, 1 / 70, 1 / 9), 235, 2); disp += skin * .55 * fold * (bell(z, 1130, 60) + .5 * bell(z, 1480, 40)) * (abs(vb[:, 0]) < 170)
    hd, hm = head_detail(vb, n, np.zeros(len(vb))); disp = disp * ss(1528, 1470, vb[:, 2]) + hd; fist = ss(985, 940, vb[:, 2]) * ss(390, 405, vb[:, 0]); h2, nail = hand_detail(vb, n); disp = disp * (1 - .8 * fist) + h2; print('nail points', int((nail > .5).sum()))
    arm = np.abs(vb[:, 0]) > 150; vb = vb + n * disp[:, None]; vb = np.where((arm & (vb[:, 2] < 1480))[:, None], warp(vb, 'arm'), warp(vb, 'body'))
    import solids; ga = arm & (z < 1480); body_ = ~ga[g].any(1); ut, ft = np.unique(g[body_], return_inverse=True); ft = ft.reshape(-1, 3); solids.flank_map(vb[ut], ft)
    def relief(p): return .50 * bell(noise(p, (1 / 33, 1 / 33, 1 / 52), 220, 2), 0, .035) * .35 + .08 * noise(p, 1 / 2.4, 233, 2) + .07 * noise(p, 1 / 1.4, 234, 1) + .55 * noise(p, (1 / 70, 1 / 70, 1 / 9), 235, 2) * bell(p[:, 2], 1130, 60)
    pv, pf, pe, new_ = solids.fine_patch(vb[ut], ft, relief, 18.); vb = np.vstack([vb[np.unique(g[~body_])], pv]); ua = np.unique(g[~body_]); g = np.vstack([np.searchsorted(ua, g[~body_]), pf + len(ua)]); e = np.r_[e[ua], np.where(pe < 1.10, 0., np.where(new_, 9., np.r_[e[ut], np.full(new_.sum(), 9.)]))]; _, i0, i1 = np.unique(np.round(vb, 4), axis=0, return_index=True, return_inverse=True); vb = vb[i0]; e = e[i0]; g = i1.reshape(-1)[g]
    c = vb[:, 0] < -150; h_ = np.where(c, arm_cut(vb), 99.); M, g = clip(g, h_); vb = M @ vb; e = M @ e
    H = np.load(N / 'head_raw.npz'); vh, h = H['v'], H['f'].astype(int); nh = vnormals(vh, h); mt = head_mat(vh); inn = (abs(vh[:, 0]) < 34) & (vh[:, 2] > 1543) & (vh[:, 2] < 1580) & (vh[:, 1] > -108) & (vh[:, 1] < -10) & ((nh * (vh - [0, -60, vh[0, 2]]) * [1, 1, 0]).sum(1) < 0) & ~np.isin(mt, [4, 5, 6]); mt[inn] = 7; print('inside of the mouth', inn.sum()); cav = np.where(np.isin(mt, [0, 7]), 3.5, 0); dh, hole = head_detail(vh, nh, cav); vh = vh + nh * (dh * np.where(mt == 4, .25, .7) + (mt == 4) * .25 * noise(vh, 1 / 6, 260, 2))[:, None]; print('head', len(vh), 'points; materials', np.bincount(mt))
    o = len(vb); np.savez(N / 'skin_hi.npz', v=np.vstack([vb, vh]), f=np.vstack([g, h.reshape(-1, 3) + o]).astype('i4'), mat=np.r_[np.where(e < 1, 0, 3), mt])
if __name__ == '__main__': main()
