"""The mail skirt and the rag: two sheets hung under the belt, simulated against the posed skin and carried by a net of joints.
Back sheet: from hip to hip round the seat, open in front of the thighs. Front sheet: a short mail flap with the torn rag over it, one motion for both.
cloth.py rig -> adds the joints to work/c/rig.json; cloth.py sim [clips] -> work/c/cloth.npz (joint positions and turns in the pelvis frame)."""
import sys
from geo import *
import geo
A0 = np.radians(20.)                                                                # the skirt covers the front of both thighs, its edges lie under the loincloth (nd0, wg0)
FA, FB = -45., 43.                                                                  # the loincloth: from his right hip across the front to the left thigh
class Sheet: pass
def ang(sh, t): return A0 + t * (2 * np.pi - 2 * A0) if sh == 'B' else np.radians(FA + (FB - FA) * t)
TOP = 902.
def hem(sh, t):
    a = ang(sh, t)
    if sh == 'B': d = np.degrees(np.arccos(np.clip(np.cos(a), -1, 1))); return HEMB(d) + 5 * np.sin(5 * a + .6)
    return 664 + 0 * a
HEMB = c1([(20, 650), (37, 640), (60, 626), (90, 622), (125, 600), (160, 578), (180, 576)])
# the loincloth's upper edge has joints of its own: it slides under the buckle when a thigh comes up
ROWS = {'B': np.array([0, .30, .64, 1.]), 'F': np.array([-.25, 0, .33, .66, 1.])}; COLS = {'B': np.linspace(0, 1, 10), 'F': np.linspace(0, 1, 5)}
def names(sh): return [[f'Skirt_{sh}{i}_{j}' for j in range(len(COLS[sh]))] for i in range(1, len(ROWS[sh]))]
_rad = {}
def _hull(q, j, y, r):
    while len(q) > 1 and (r[q[-1]] - r[q[-2]]) * (y[q[-2]] - y[j]) <= (r[j] - r[q[-2]]) * (y[q[-2]] - y[q[-1]]): q.pop()
    q.append(j); return False
def _profile():
    """how far the cloth hangs out: the widest skin above each point, hips and seat included (rest pose)"""
    if 'r' not in _rad:
        an = np.arange(72) * np.pi / 36; ys = np.arange(540, 900, 10.)[::-1]; tri = ST[(S['arm'][ST] < .3).all(1)]; d = np.c_[np.sin(an), 0 * an, np.cos(an)]; R = np.array([rays(np.tile([0, y, 0.], (72, 1)), d, tri) for y in ys]); R = np.where(np.isnan(R), 0, R); own = R.copy(); R = np.maximum.accumulate(R, 0); dg = np.degrees(np.arccos(np.cos(an))); m_ = (smooth(14, 28, dg) * smooth(132, 104, dg))[None]; R = R * (1 - m_) + np.maximum(own, R - 60) * m_       # at the sides the mail follows the thigh, round the seat it hangs from the widest place
        from scipy.ndimage import gaussian_filter as gf2
        R = np.maximum(gf2(R, (1.5, 2.2), mode=('nearest', 'wrap')), R * .985)
        k = (ys <= 885) & (ys >= 600); yk = ys[k]; H = R.copy()                      # from the belt to the hem one curve without a hollow: the upper hull of the outline at every angle
        for i in range(72): q = [0]; [None for j in range(1, k.sum()) if _hull(q, j, yk, R[k, i])]; H[np.nonzero(k)[0], i] = np.interp(-yk, -yk[q], R[k, i][q])
        w = smooth(48, 75, dg)[None]; R = R * (1 - w) + np.maximum(gf2(H, (1.2, 1.), mode=('nearest', 'wrap')), R) * w; _rad['r'] = (ys[::-1], an, R[::-1])
    return _rad['r']
def rest(sh, t, f, lift=0.):
    """rest position of a cloth point: t across, f down"""
    t, f = np.broadcast_arrays(np.asarray(t, float), np.asarray(f, float)); a = ang(sh, t); y = TOP - f * (TOP - hem(sh, t)); ys, an, R = _profile(); from scipy.interpolate import RegularGridInterpolator as RG
    I = RG((ys, np.r_[an, 2 * np.pi]), np.c_[R, R[:, 0]]); r = I(np.stack([np.clip(y, ys[0], ys[-1]), np.mod(a, 2 * np.pi)], -1)).reshape(np.shape(a)) + (2 + 8 * smooth(.03, .3, f) + 4 * smooth(.1, .4, f) if sh == 'F' else -3 + 5 * smooth(.03, .3, f) + 6 * f) + lift * smooth(-.02, .22, f) - (78 * smooth(.38, 1, f) * smooth(60, 150, np.degrees(np.arccos(np.cos(a)))) if sh == 'B' else 0)
    return np.stack([r * np.sin(a), y, r * np.cos(a)], -1)
def weights(sh, t, f):
    """four influences: the net of joints, the top row is the pelvis"""
    t, f = np.asarray(t, float).ravel(), np.asarray(f, float).ravel(); W = np.zeros((len(t), geo.NJ)); C, R = COLS[sh], ROWS[sh]; j = np.clip(np.searchsorted(C, t, 'right') - 1, 0, len(C) - 2); u = np.clip((t - C[j]) / (C[j + 1] - C[j]), 0, 1); i = np.clip(np.searchsorted(R, f, 'right') - 1, 0, len(R) - 2); v = np.clip((f - R[i]) / (R[i + 1] - R[i]), 0, 1); q = np.arange(len(t)); nm = names(sh)
    for a, wa in ((0, 1 - v), (1, v)):
        for b, wb in ((0, 1 - u), (1, u)):
            idx = np.array([geo.ix['B_Pelvis'] if i[k] + a == 0 else geo.ix[nm[i[k] + a - 1][j[k] + b]] for k in q]); np.add.at(W, (q, idx), wa * wb)
    return W
NC, NR = {'B': 28, 'F': 15}, {'B': 11, 'F': 7}
def add_joints():
    f = P / 'work/c/rig.json'; r = json.loads(f.read_text()); r = {k: v for k, v in r.items() if not k.startswith('Skirt_')}
    for sh in 'BF':
        for i, row in enumerate(names(sh)):
            for j, k in enumerate(row): r[k] = ['B_Pelvis', (rest(sh, COLS[sh][j], ROWS[sh][i + 1]) / 1000).tolist()]
    f.write_text(json.dumps(r)); print('joints', len(r))
def frames_of(X):
    """turn of the sheet at every node (n, r, c, 3, 3): down, across, out"""
    dn = np.gradient(X, axis=1); ac = np.gradient(X, axis=2); dn = unit(dn); ac = unit(ac - dn * (ac * dn).sum(-1, keepdims=True)); return np.stack([dn, ac, np.cross(dn, ac)], -1)
def simulate(role):
    from posed import clip, REST; import fit
    p, r = clip(role, False); loop = role in ('Standing', 'Walking', 'Running', 'Jog', 'Sprint'); n = len(p); body = (S['arm'] < .2) & (SV[:, 1] > 200) & (SV[:, 1] < 1010); bv, bj, bw = SV[body], SJ[body], SW[body]; bf = np.full(len(SV), -1); bf[np.nonzero(body)[0]] = np.arange(body.sum()); tr = bf[ST]; tr = tr[(tr >= 0).all(1)]
    def bodyat(i, u=0.):
        def one(k): return fit.skinned(bv / 1000, bj, bw, p[k], r[k]) * 1000
        a = cache.get(i); a = one(i) if a is None else a; cache[i] = a
        if u == 0: return a
        b = cache.get(i + 1); b = one(i + 1) if b is None else b; cache[i + 1] = b; return a * (1 - u) + b * u
    cache = {}; ncache = {}; pickv = np.arange(0, len(bv), 3); from scipy.spatial.transform import Rotation as Ro, Slerp
    pel = REST[0]; PR = Slerp(np.arange(n), Ro.from_matrix(r[:, 0])) if n > 1 else None; out = {}
    G = {sh: np.meshgrid(np.linspace(0, 1, NC[sh]), np.linspace(0, 1, NR[sh])) for sh in 'BF'}; X0 = {sh: rest(sh, *G[sh]) for sh in 'BF'}; sub = 8; dt = 1 / 60 / sub
    links = {}
    for sh in 'BF':
        R0, C0 = NR[sh], NC[sh]; id_ = np.arange(R0 * C0).reshape(R0, C0); x0 = X0[sh].reshape(-1, 3); L = []
        for a, b, k in ((id_[:-1].ravel(), id_[1:].ravel(), 1.), (id_[:, :-1].ravel(), id_[:, 1:].ravel(), .55), (id_[:-1, :-1].ravel(), id_[1:, 1:].ravel(), .15), (id_[:-1, 1:].ravel(), id_[1:, :-1].ravel(), .15), (id_[:-2].ravel(), id_[2:].ravel(), .22), (id_[:, :-2].ravel(), id_[:, 2:].ravel(), .16)): L.append((a, b, np.linalg.norm(x0[a] - x0[b], axis=1), k))
        links[sh] = L
    def place(sh, i, u):
        R_ = PR(min(i + u, n - 1)).as_matrix() if n > 1 else r[0, 0]; o = (p[i, 0] * (1 - u) + p[min(i + 1, n - 1), 0] * u) * 1000; return (X0[sh].reshape(-1, 3) - pel) @ R_.T + o
    fr = {sh: G[sh][1].ravel() for sh in 'BF'}
    def push(sh, x, bp, tree, bn, off, wt=1.):
        d, q = tree.query(x, 5); w = 1 / np.maximum(d, 3) ** 2; w /= w.sum(1, keepdims=True); s = np.einsum('ij,ijk->ik', w, bp[q]); m = unit(np.einsum('ij,ijk->ik', w, bn[q])); h = ((x - s) * m).sum(1); need = np.where((d[:, 0] < 75) & (h > -70), np.maximum(off - h, 0), 0); touch = need > 0; return x + m * (need * wt)[:, None], touch, m
    state = {}
    for sh in 'BF': x = place(sh, 0, 0); state[sh] = [x, x * 0]
    rounds = 3 if loop and role != 'Standing' else 1; warm = 90 * sub
    def step(i, u, dtv=dt, damp=.0):
        bp = bodyat(i, u) if u else bodyat(i)
        for k in ((i, i + 1) if u else (i,)):
            if k not in ncache: ncache[k] = vnormals(bodyat(k), tr)[pickv]
        bn = unit(ncache[i] * (1 - u) + ncache[i + 1] * u) if u else ncache[i]; bp = bp[pickv]; tree = cKDTree(bp)
        R_ = PR(min(i + u, n - 1)).as_matrix() if n > 1 else r[0, 0]; o_ = (p[i, 0] * (1 - u) + p[min(i + 1, n - 1), 0] * u) * 1000
        for sh in 'BF':
            x, v = state[sh]; pin = place(sh, i, u); pr = np.zeros(len(x)); C0 = NC[sh]; pr[:C0] = 1; pr[C0:2 * C0] = .35; old = x.copy(); v = v * (1 - 5. * dtv) * (1 - damp); v[:, 1] -= 9800 * dtv; x = x + v * dtv; off = 13. if sh == 'B' else 18.
            for it in range(7):
                for a, b, l0, k in links[sh]:
                    e = x[b] - x[a]; l = np.maximum(np.linalg.norm(e, axis=1), 1e-6); c = ((l - l0) / l * k * .5)[:, None] * e; w0 = np.zeros((len(x), 3)); cnt = np.zeros(len(x)); np.add.at(w0, a, c); np.add.at(w0, b, -c); np.add.at(cnt, a, k); np.add.at(cnt, b, k); x = x + w0 / np.maximum(cnt * .62, 1)[:, None]
                x = x + (pin - x) * (pr ** 1)[:, None]
                if it in (2, 5):                                                    # the cloth hangs from under the belt: it may lie level on a raised thigh, never fold up over the belt
                    z = (x - o_) @ R_ + pel; up = np.maximum(z[:, 1] - (TOP - 3 - 14 * fr[sh]), 0); z[:, 1] -= up; x = (z - pel) @ R_.T + o_
                if it in (3, 6): x, touch, m = push(sh, x, bp, tree, bn, off); x[:, 1] = np.maximum(x[:, 1], 7)
            v = (x - old) / dtv; sp = np.linalg.norm(v, axis=1, keepdims=True); v *= np.minimum(1, 5200 / np.maximum(sp, 1)); v[touch] *= .985; fl = x[:, 1] < 9; v[fl] *= .4; state[sh] = [x, v]
    for k in range(warm): step(0, 0, dt, .01)
    rec = {sh: [] for sh in 'BF'}
    for rd in range(rounds):
        for i in range(n - 1 if n > 1 else 1):
            if rd == rounds - 1: [rec[sh].append(state[sh][0].copy()) for sh in 'BF']
            for q in range(sub): step(i, q / sub if n > 1 else 0)
    [rec[sh].append(state[sh][0].copy()) for sh in 'BF']
    for sh in 'BF':
        X = np.array(rec[sh][:n] if n > 1 else rec[sh][-1:]); X = np.einsum('nki,nij->nkj', X - p[:len(X), None, 0] * 1000, r[:len(X), 0]) + pel      # into the pelvis frame
        out[sh] = X
    return out
def carried(x0, p, r, n):
    """the sheet at rest, bent over the hip joint with the thigh below it (swing only, no twist): follows more the lower it hangs"""
    from scipy.spatial.transform import Rotation as Ro
    k = (smooth(TOP - 40, 655, x0[..., 1]) * .96)[..., None]; out = np.zeros((n,) + x0.shape)
    for s_, side in ((1, 'L'), (-1, 'R')):
        h, c = (geo.J.index(f'B_{side}_{q}') for q in ('Thigh', 'Calf')); H_ = B[f'B_{side}_Thigh']; ax0 = unit(B[f'B_{side}_Calf'] - H_); m = x0[..., 0] * s_ >= 0
        for i in range(n):
            ax = unit((p[i, c] - p[i, h]) @ r[i, 0]); w = np.cross(ax0, ax); ang_ = np.arctan2(np.linalg.norm(w), ax0 @ ax); w = unit(w); R = Ro.from_rotvec((k * ang_ * w).reshape(-1, 3)).as_matrix(); v = (np.einsum('nab,nb->na', R, (x0 - H_).reshape(-1, 3)) + H_).reshape(x0.shape); out[i][m] = ((v - B['B_Pelvis']) @ r[i, 0].T + p[i, 0] * 1000)[m]
    return out
def strands(role):
    """Every column of the sheet hangs as a strand from the belt. Each link turns up from its hanging direction just as far as the body under it demands, falls back late
    (at most FALL degrees per second) and never stands off without support. No free simulation: nothing is flung, nothing crumples."""
    from posed import clip, REST; import fit; from scipy.ndimage import gaussian_filter1d as gf, grey_dilation
    p, r = clip(role, False); loop = role in ('Standing', 'Walking', 'Running', 'Jog', 'Sprint'); n = len(p); body = (S['arm'] < .2) & (SV[:, 1] > 200) & (SV[:, 1] < 960); bv, bj, bw = SV[body], SJ[body], SW[body]; bf = np.full(len(SV), -1); bf[np.nonzero(body)[0]] = np.arange(body.sum()); tr = bf[ST]; tr = tr[(tr >= 0).all(1)]; pel = REST[0]; pk = np.arange(0, len(bv), 2); TR = []
    for i in range(n): v = fit.skinned(bv / 1000, bj, bw, p[i], r[i]) * 1000; m = vnormals(v, tr); TR.append((cKDTree(v[pk]), v[pk], m[pk]))
    out = {}; TH = np.radians(np.arange(0, 144, 4.)); FALL = np.radians(480. if role == 'Attack' else 300.)
    for sh in 'BF':
        nr, nc = NR[sh], NC[sh]; t, f = np.meshgrid(np.linspace(0, 1, nc), np.linspace(0, 1, nr)); x0 = rest(sh, t, f); seg = np.diff(x0, axis=0); L = np.linalg.norm(seg, axis=2); d0 = unit(seg); a = ang(sh, np.linspace(0, 1, nc)); off = 15. if sh == 'B' else 21.
        D0, OUT, TOPS = [], [], []
        for i in range(n):
            f_ = r[i, 0] @ Z; yaw = np.arctan2(f_[0], f_[2]); Ry = A([[np.cos(yaw), 0, np.sin(yaw)], [0, 1, 0], [-np.sin(yaw), 0, np.cos(yaw)]]); D0.append(unit(.4 * d0 @ r[i, 0].T + .6 * d0 @ Ry.T)); OUT.append(np.c_[np.sin(a), 0 * a, np.cos(a)] @ Ry.T); TOPS.append((x0[0] - pel) @ r[i, 0].T + p[i, 0] * 1000)
        def turn(d, o, th): s = unit(o - d * (o * d).sum(-1, keepdims=True)); return d * np.cos(th)[..., None] + s * np.sin(th)[..., None]                  # from hanging towards outwards and up
        def clear(i, x): T, v, m = TR[i]; dd, k = T.query(x, 3); w = 1 / np.maximum(dd, 3) ** 2; w /= w.sum(-1, keepdims=True); h = (np.einsum('...j,...jk->...k', w, x[..., None, :] * 0 + x[..., None, :] - v[k]) * unit(np.einsum('...j,...jk->...k', w, m[k]))).sum(-1); return np.where((dd[..., 0] > 95) & (h > 0), 99., h)
        def needed(low):
            """smallest turn of every link that keeps it clear, not less than low"""
            N_ = np.zeros((n, nr - 1, nc))
            for i in range(n):
                x = TOPS[i].copy()
                for k in range(nr - 1):
                    cand = turn(D0[i][k][None], OUT[i][None], np.repeat(TH[:, None], nc, 1)) * L[k][None, :, None]; c_ = np.minimum(clear(i, x[None] + cand), clear(i, x[None] + cand * .5) + 6); c_ = np.where((cand[..., 1] > (.40 if sh == 'B' else .10) * L[k][None]) & (TH[:, None] > 0), -99., c_); best = c_.max(0); ok = c_ >= np.minimum(off * min(1., .2 + .25 * k), best - 3); up = np.where(cand[..., 1] < (.8 if sh == 'B' else .3) * L[k][None], np.arange(len(TH))[:, None], 0).max(0); th = np.maximum(TH[np.where(best < (-6 if role == 'Attack' else -40), up, ok.argmax(0))], low[i, k]); N_[i, k] = th; x = x + turn(D0[i][k], OUT[i], th) * L[k][:, None]
            return N_
        th = np.zeros((n, nr - 1, nc))
        for it in range(2):
            q = needed(.92 * th); q = np.maximum(q, .85 * grey_dilation(q, (5, 1, 3), mode='nearest')); q = np.concatenate([q[:-1]] * 3) if loop else q
            for i in range(1, len(q)): q[i] = np.maximum(q[i], q[i - 1] - FALL / 60)
            q = gf(gf(gf(q, 2.4 if not loop else 2.4, axis=0, mode='nearest'), 1.0, axis=2, mode='nearest'), .7, axis=1, mode='nearest'); th = np.concatenate([q[n - 1:2 * n - 2], q[n - 1:n]]) if loop else q
        X = np.zeros((n, nr, nc, 3)); lag = np.array([np.arctan2((r[i, 0] @ Z)[0], (r[i, 0] @ Z)[2]) for i in range(n)]); vel = np.gradient(np.concatenate([lag[:-1]] * 3) if loop else lag) * 60; vel = gf(vel, 4); vel = np.concatenate([vel[n - 1:2 * n - 2], vel[n - 1:n]]) if loop else vel
        for i in range(n):
            x = TOPS[i].copy(); X[i, 0] = x
            for k in range(nr - 1): d = turn(D0[i][k], OUT[i], th[i, k]); side = np.cross(Y, OUT[i]); d = unit(d - side * np.clip(.055 * vel[i], -.22, .22) * (k + 1) / nr); x = x + d * L[k][:, None]; X[i, k + 1] = x
        if sh == 'B':                                                               # the side panels are carried by the thigh: they lie on it at any lift and never stand out as a board
            dg = np.degrees(np.arccos(np.clip(np.cos(a), -1, 1))); on = smooth(142, 96, dg)[None, None, :, None]; X = X * (1 - on) + carried(x0, p, r, n) * on
        else:                                                                       # and the ends of the loincloth lie on the skirt and go with it
            on = smooth(10, 32, abs(np.degrees(a)))[None, None, :, None]; X = X * (1 - on) + carried(x0, p, r, n) * on
        X = gf(X, .8 if sh == 'B' else 1.5, axis=2, mode='nearest'); X = X.reshape(n, -1, 3); out[sh] = np.einsum('nki,nij->nkj', X - p[:, None, 0] * 1000, r[:, 0]) + pel
    return out
def drape(role): return simulate(role) if role == 'Death' else strands(role)
def finish(role, out, stand):
    """seams of the clips: loops close, one-shots leave and reach the standing drape"""
    from scipy.ndimage import gaussian_filter1d as gf
    loop = role in ('Standing', 'Walking', 'Running', 'Jog', 'Sprint'); o = {}
    for sh, X in out.items():
        n = len(X)
        if role == 'Standing': X = X + (X[0] - X[-1]) * np.linspace(0, 1, n)[:, None, None]; X = X + (stand[sh] - X[0]) * 0
        elif loop: w = smooth(.72, 1, np.linspace(0, 1, n))[:, None, None]; X = X + (X[0] - X[-1]) * w; Y_ = np.concatenate([X[:-1]] * 3); Y_ = gf(Y_, 2.6, axis=0)[n - 1:2 * n - 2]; X = np.concatenate([Y_, Y_[:1]])
        else:
            X = gf(X, 2.4, axis=0, mode='nearest'); t = np.arange(n) / 60; a = smooth(0, .12, t)[:, None, None]; b = smooth(t[-1] - (.30 if role != 'Hit' else .16), t[-1], t)[:, None, None] * (role != 'Death'); X = stand[sh] * (1 - a) + X * a; X = X * (1 - b) + stand[sh] * b
        o[sh] = X
    return o
def net(sh):
    R0, C0 = NR[sh], NC[sh]; G = np.meshgrid(np.linspace(0, 1, C0), np.linspace(0, 1, R0)); x0 = rest(sh, *G); W = weights(sh, G[0], G[1]); nm = [k for q in names(sh) for k in q]; W0 = W[:, geo.ix['B_Pelvis']]; W = W[:, [geo.ix[k] for k in nm]]; c = np.array([B[k] for k in nm])
    ci = [int(round(ROWS[sh][i + 1] * (R0 - 1))) for i in range(len(ROWS[sh]) - 1)]; cj = [int(round(q * (C0 - 1))) for q in COLS[sh]]; return dict(x0=x0, F0=frames_of(x0[None])[0], W=W, W0=W0, nm=nm, c=c, ci=ci, cj=cj, R0=R0, C0=C0)
def best_turn(X, x0, i, j, a=2, b=3, hold=.12):
    """turn of a patch of the sheet round one node, by least squares over 5 x 7 points; a little of the pelvis' own turn keeps it steady where the sheet is folded sharp (edges alone gave half turns there)"""
    q = np.ix_(range(max(i - a, 0), min(i + a + 1, X.shape[1])), range(max(j - b, 0), min(j + b + 1, X.shape[2]))); p0 = x0[q].reshape(-1, 3); p0 = p0 - p0.mean(0); p1 = X[:, q[0], q[1]].reshape(len(X), -1, 3); p1 = p1 - p1.mean(1, keepdims=True)
    M = np.einsum('nka,kb->nab', p1, p0) + np.eye(3) * hold * (p0 ** 2).sum(); U, _, Vt = np.linalg.svd(M); d = np.sign(np.linalg.det(U @ Vt)); U[:, :, 2] *= d[:, None]; return U @ Vt
def solve_joints(sh, X, N):
    """joint turns from the sheet, joint places by least squares, all in the pelvis frame; also what the game will draw"""
    x0, F0, W, W0, c = N['x0'], N['F0'], N['W'], N['W0'], N['c']; X4 = X.reshape(len(X), N['R0'], N['C0'], 3); T = np.stack([best_turn(X4, x0.reshape(N['R0'], N['C0'], 3), i, j) for i in N['ci'] for j in N['cj']], 1)
    turned_ = np.einsum('ij,njab,ijb->nia', W, T, x0.reshape(-1, 1, 3) - c[None]); target = X - turned_ - W0[:, None] * x0.reshape(-1, 3); reg = .02; M = np.linalg.inv(W.T @ W + reg * np.eye(W.shape[1])); guess = np.stack([X4[:, i, j] for i in N['ci'] for j in N['cj']], 1); q = np.einsum('jk,nka->nja', M, np.einsum('ik,nia->nka', W, target) + reg * guess)
    return q, T, np.einsum('ij,nja->nia', W, q) + turned_ + W0[:, None] * x0.reshape(-1, 3)
PULL = .5
def repair(a):
    """the net is coarser than the sheet: what it draws may cut the thigh. Push the wanted sheet out where the DRAWN sheet comes nearer than NEED, solve again."""
    role, o = a; from posed import clip, REST; import fit; p, r = clip(role, False); body = (S['arm'] < .2) & (SV[:, 1] > 300) & (SV[:, 1] < 960); bv, bj, bw = SV[body], SJ[body], SW[body]; bf = np.full(len(SV), -1); bf[np.nonzero(body)[0]] = np.arange(body.sum()); tr = bf[ST]; tr = tr[(tr >= 0).all(1)]; n = len(o['B']); pk = np.arange(0, len(bv), 2); T_ = []
    for i in range(n): v = fit.skinned(bv / 1000, bj, bw, p[i], r[i]) * 1000; v = (v - p[i, 0] * 1000) @ r[i, 0] + REST[0]; m = vnormals(v, tr); T_.append((cKDTree(v[pk]), v[pk], m[pk]))
    from scipy.ndimage import gaussian_filter1d as gf
    loop = role in ('Standing', 'Walking', 'Running', 'Jog', 'Sprint'); res = {}
    for sh, need in (('B', 16.), ('F', 22.)):
        N = net(sh); X = o[sh].copy(); f = N['W0'] < .6      # the push goes half along the skin, half straight out: in the fold between belly and thigh the skin's own direction jumps from frame to frame
        hip = smooth(122, 98, 180 - abs(np.degrees(ang('B', np.tile(np.linspace(0, 1, NC['B']), NR['B']))) - 180)) if sh == 'B' else 0     # at the hips the push also goes back: what stood off after an earlier push returns to the thigh
        for it in range(25):
            if it == 24: X = o[sh] + (gf(np.concatenate([(X - o[sh])[:-1]] * 3), 1.8, axis=0)[n - 1:2 * n - 1] if loop else gf(X - o[sh], 1.8, axis=0, mode='nearest'))          # the last push must not leave a jump of one frame
            q, T, D = solve_joints(sh, X, N); add = np.zeros_like(X); low = np.zeros(n)
            for i in range(n):
                t, v, m = T_[i]; d, k = t.query(D[i], 5); w = 1 / np.maximum(d, 3) ** 2; w /= w.sum(1, keepdims=True); s_ = np.einsum('ij,ijk->ik', w, v[k]); mm = unit(np.einsum('ij,ijk->ik', w, m[k])); h = ((D[i] - s_) * mm).sum(1); ok = (d[:, 0] < 80) & (h > -75) & f; mm = unit(mm + .45 * unit(D[i] * [1, 0, 1])) if sh == 'B' else mm; add[i] = mm * (np.where(ok, np.clip(need - 4 * hip - h, 0, 26) - PULL * np.clip(h - need, 0, 14) * hip, 0))[:, None]; low[i] = h[ok].min() if ok.any() else 99
            if it == 0: first = low.min()
            if it == 24: break
            if it in (10, 17): X = o[sh] + (gf(np.concatenate([(X - o[sh])[:-1]] * 3), 2.2, axis=0)[n - 1:2 * n - 1] if loop else gf(X - o[sh], 2.2, axis=0, mode='nearest'))
            add = gf(add[:-1], 2.4, axis=0, mode='wrap') if loop else gf(add, 2.4, axis=0, mode='nearest'); add = np.concatenate([add, add[:1]]) if loop else add; X += add * 1.15
            if sh == 'F':                                                           # the rag lies on a raised thigh, its corner never climbs above the lower edge of the belt; what it may not rise it goes out
                fr = np.repeat(np.linspace(0, 1, N['R0']), N['C0']); up = np.maximum(X[..., 1] - (TOP + 30), 0) * .75; X[..., 1] -= up; X[..., 2] += .4 * up
        res[sh] = (N['nm'], q, T, D, first, low.min(), np.linalg.norm(D - o[sh], axis=2).max())
    return role, res
if __name__ == '__main__':
    if sys.argv[1] == 'rig': add_joints()
    else:
        import multiprocessing as mp; roles = sys.argv[2:] or ['Standing', 'Walking', 'Running', 'Jog', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death']
        if roles == ['repair']: res = {}                                            # keep the stored simulation, fit the joints again
        else:
            with mp.Pool(min(9, len(roles))) as pool: res = dict(zip(roles, pool.map(drape, roles)))
        f = P / 'work/c/cloth_raw.npz'; old = dict(np.load(f)) if f.exists() and sys.argv[2:] else {}
        for k, o in res.items():
            for sh in 'BF': old[f'{k}|{sh}'] = o[sh]
        np.savez(f, **old); stand = {sh: old[f'Standing|{sh}'][0] for sh in 'BF'}; save = {}
        jobs = [(k, finish(k, {sh: old[f'{k}|{sh}'] for sh in 'BF'}, stand)) for k in sorted({q.split('|')[0] for q in old})]
        with mp.Pool(min(9, len(jobs))) as pool: fixed = pool.map(repair, jobs)
        for k, rs in fixed:
            for sh, (nm, q, T, D, a_, b_, mv) in rs.items(): save[f'{k}|{sh}|p'] = q; save[f'{k}|{sh}|r'] = T; save[f'{k}|{sh}|x'] = D; print(k, sh, 'frames', len(q), 'nearest to the skin %.1f -> %.1f mm' % (a_, b_), 'moved at most %.0f' % mv)
        np.savez(P / 'work/c/cloth.npz', **save); np.savez(P / 'work/c/cloth_fit.npz', **save)
