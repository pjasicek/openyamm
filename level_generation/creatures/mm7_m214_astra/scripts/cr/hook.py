"""The drawing hand on the string: place of the hand (up to 16 mm) and curls of thumb, index and middle finger, solved against the string (a V with its corner in the nock), shaft and feathers at five
stages of the draw. Two fingers hold the string on their pads, one above and one below the arrow. hook.py -> work/cr/hook.json; check: hook.py check -> cuts per frame in the finished clip"""
import json, sys
from shot import *
import geom as G
from scipy.optimize import least_squares
r = Rig(); g = r.g; ix, A, pos = r.ix, r.A, r.pos; PT, MT = tags(g); H = ix['B_R_Hand']; hf = g['f'][(PT[g['f'][:, 0]] == 'Hand.R') & (MT == 'Skin')]; hv, hi = np.unique(hf, return_inverse=True); hi = hi.reshape(-1, 3); HV, HW = g['v'][hv], g['w'][hv]; FG = [[ix[f'B_R_Finger{k}{i}'] for i in ('', '1', '2')] for k in range(5)]
dom = np.array([max(range(6), key=lambda q: HW[t][:, (FG[q] if q < 5 else [H])].sum()) for t in hi]); fl = g['f'][(PT[g['f'][:, 0]] == 'Arrow.live')]; av, ai = np.unique(fl, return_inverse=True); AV = (g['v'][av] - pos[ix['Arrow']]) @ A[ix['Arrow']]; ai = ai.reshape(-1, 3)
def tri_pts(T, k=5): return np.concatenate([(i * T[:, 0] + j * T[:, 1] + (k - i - j) * T[:, 2]) / k for i in range(k + 1) for j in range(k + 1 - i)])
AP = np.unique(tri_pts(AV[ai], 3).round(5), axis=0); AP = AP[AP[:, 2] < -.28]      # rear 10 cm of the arrow
def signed(q, v):
    """distance of points q to the skin v, below 0 inside; and the finger that is nearest"""
    from scipy.spatial import cKDTree
    a, b, c = (v[hi[:, i]] for i in range(3)); n = np.cross(b - a, c - a); n = n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; dd, m = cKDTree((a + b + c) / 3).query(q, 14); best = np.full(len(q), 9.); sg = np.zeros(len(q)); mg = np.zeros(len(q)); fi = np.zeros(len(q), int)
    for k in range(14):
        t = m[:, k]; Q, _ = G.closest(q, a[t], b[t], c[t]); d = np.linalg.norm(q - Q, axis=1); s = ((q - Q) * n[t]).sum(1); al = np.abs(s) / np.maximum(d, 1e-9); w = (d < best - 1e-6) | ((d < best + 1e-6) & (al > mg)); best[w] = d[w]; sg[w] = s[w]; mg[w] = al[w]; fi[w] = dom[t[w]]
    return np.where(sg < 0, -best, best), fi
def skin(R, p): Q = R @ A.transpose(0, 2, 1); t = p - np.einsum('jab,jb->ja', Q, pos); return np.einsum('vj,jab,vb->va', HW, Q, HV) + HW @ t
def fing(R, p, cu, base):
    """fingers of the right hand from curls (5,3) deg and base swings (5,3) rad"""
    for k in range(5):
        for i in range(3): j = FG[k][i]; q = r.par[j]; R[j] = R[q] @ A[q].T @ (rv(base[k])[0] if i == 0 else np.eye(3)) @ A[j] @ rv([0, np.radians(cu[k][i]), 0])[0]; p[j] = p[q] + R[q] @ A[q].T @ (pos[j] - pos[q])
def lines(R, p, l=.045):
    n = p[ix['BowNock']]; o = []
    for S in ('Top', 'Bottom'): j = ix['Bow' + S]; x = p[j] + R[j] @ A[j].T @ (STR['Bow' + S] - pos[j]); u = (x - n) / np.linalg.norm(x - n); o.append(n + np.linspace(0, l, 24)[:, None] * u)
    return o
HOOK = np.array([[18, 12, 20], [22, 62, 30], [20, 66, 30], [24, 64, 30], [46, 60, 30]], float)
def full(x): cu = HOOK.copy(); cu[1] = x[6:9]; cu[2] = x[9:12]; cu[3] = np.r_[x[9] + 8, x[10], x[11]]; cu[0] = HOOK[0] + x[14:17]; b = np.zeros((5, 3)); PN = A[H][:, 2]; b[1] = PN * x[12]; b[2] = PN * x[13]; b[3] = PN * x[13]; b[0] = x[17:20]; return cu, b
X0 = np.r_[np.zeros(6), HOOK[1], HOOK[2], np.zeros(8)]
def pose(R0, p0, x):
    R, p = R0.copy(), p0.copy(); R[H] = R0[H] @ rv(x[3:6])[0]; p[H] = p0[H] + R0[H] @ x[:3]; cu, b = full(x); fing(R, p, cu, b); return R, p
def terms(R0, p0, x):
    R, p = pose(R0, p0, x); v = skin(R, p); up, dn = lines(R0, p0); q = np.vstack([up, dn]); d, fi = signed(q, v); d = d - .0017; a = p0[ix['Arrow']] + AP @ R0[ix['Arrow']].T; da, _ = signed(a, v); pad = []
    for k in (1, 2): j = FG[k][2]; pad.append(p[j] - R[j][:, 0] * .003 + R[j][:, 2] * .0085)
    return d, fi, da, pad, up, dn, p
def cost(x, R0, p0):
    d, fi, da, pad, up, dn, p = terms(R0, p0, x); o = [1700 * np.minimum(d - .0002, 0), 700 * np.minimum(da - .0004, 0), 30 * x[:3], 1.7 * x[3:6], .014 * (x[6:12] - X0[6:12]), 2.4 * x[12:14], .017 * x[14:17], 1.4 * x[17:20], .14 * np.maximum(2 - x[6:12], 0), .14 * np.maximum(x[6:12] - 95, 0)]
    for q, s in zip(pad, (up, dn)): o.append([350 * max(np.linalg.norm(s[4:] - q, axis=1).min() - .0017, 0)])
    o.append([450 * max(d[:24].min() - .0006, 0), 450 * max(d[24:].min() - .0006, 0)]); return np.concatenate([np.ravel(q) for q in o])
SC = np.r_[np.full(3, .003), np.full(3, .05), np.full(6, 4.), np.full(2, .04), np.full(3, 4.), np.full(3, .06)]
PJ = json.load(open(P / 'work/cr/pinch.json')); PP = np.array(PJ['point']); PC, PB = np.array(PJ['curl']), np.array(PJ['base'])
def pinch(x): cu, b = PC.copy(), PB.copy(); cu[0] += x[:3]; b[0] = b[0] + x[3:6]; cu[1] += x[6:9]; cu[2] += x[9:12]; b[1] = b[1] + A[H][:, 2] * x[12]; b[2] = b[2] + A[H][:, 2] * x[13]; return cu, b
def solve_pinch(R0, p0, f=14):
    import steps
    ks = [(t, np.array(v, float) / np.linalg.norm(v)) for t, v in steps.WAY if v is not None]; D = [np.array(R0[int(t), H].T @ v) for t, v in ks if t < 19] + [R0[12, H].T @ R0[12, ix['Arrow']][:, 2]]; Ro_, po = R0[f].copy(), p0[f].copy(); V = []
    for d in D: d = d / np.linalg.norm(d); u = np.cross(d, [0, 1., 0] if abs(d[1]) < .9 else [1., 0, 0]); u /= np.linalg.norm(u); V.append(PP - d * .006 + d * .386 + AP[AP[:, 2] < -.33] @ np.stack([u, np.cross(d, u), d]))
    V = np.vstack(V)
    def ev(x):
        R, p = Ro_.copy(), po.copy(); fing(R, p, *pinch(x)); v = (skin(R, p) - p[H]) @ R[H]; s, fi = signed(V, v); c, _ = signed(PP[None], v); a = p[FG[0][2]] - R[FG[0][2]][:, 0] * .010 + R[FG[0][2]][:, 2] * .0075; b = .5 * sum(p[FG[k][2]] - R[FG[k][2]][:, 0] * .010 + R[FG[k][2]][:, 2] * .0075 for k in (1, 2)); H_ = lambda q: np.linalg.norm((q - p[H]) @ R[H] - PP); return s, fi, H_(a), H_(b)
    def res(x): s, fi, a, b = ev(x); return np.r_[640 * np.minimum(s - .0002, 0), 700 * max(a - .0060, 0), 450 * max(b - .0055, 0), .08 * np.maximum((PC[1:3, 2] + x[[8, 11]]) - .75 * (PC[1:3, 1] + x[[7, 10]]) - 8, 0), .02 * x[:3], .02 * x[6:12], 1.4 * x[3:6], 2 * x[12:]]
    S = np.r_[np.full(3, 12.), np.full(3, .2), np.full(6, 12.), np.full(2, .12)]; best = None
    for y0 in (np.ones(14), 1 + np.r_[-.6, -.6, -.4, 0, 0, 0, -.6, -.5, 0, -.6, -.5, 0, 0, 0], 1 + np.r_[-1, -.6, 0, 0, -.5, 0, -.3, -.8, 0, -.3, -.8, 0, .4, -.4]):
        q = least_squares(lambda y: res((y - 1) * S), y0, diff_step=.02, max_nfev=80); best = q if best is None or q.cost < best.cost else best
    q = best; q.x = (q.x - 1) * S; q.fun = q.cost; s, fi, a, b = ev(q.x); s0 = ev(np.zeros(14)); print('pinch cost %.2f' % q.fun, 'deepest mm %.1f before, %.1f now' % (1000 * s0[0].min(), 1000 * s.min()), 'points inside', int((s < -.0005).sum()), 'of', len(s), 'thumb and index pad to the point mm %.1f %.1f' % (1000 * a, 1000 * b), q.x.round(2)); (P / 'work/cr/pinch2.json').write_text(json.dumps(q.x.tolist()))
if __name__ == '__main__':
    string(r, A[None], pos[None].copy(), 0); c = np.load(P / 'work/cr/clips.npz'); R, p = c['Attack|R'], c['Attack|p']
    if sys.argv[1:] == ['pinch']: solve_pinch(R, p); sys.exit()
    if sys.argv[1:] == ['check']:
        import steps
        for f in range(10, 38):
            v = skin(R[f], p[f]); up, dn = lines(R[f], p[f]); d, fi = signed(np.vstack([up, dn]), v); a = p[f, ix['Arrow']] + AP @ R[f, ix['Arrow']].T; da, fa = signed(a, v); print(f, 'string to skin mm above %.1f below %.1f' % tuple(1000 * (q.min() - .0017) for q in (d[:24], d[24:])), 'at', fi[d.argmin()], '| arrow %.1f at %d, points inside %d' % (1000 * da.min(), fa[da.argmin()], (da < -.0005).sum()) if c['Attack|s'][f] > .5 else '| no arrow')
        sys.exit()
    out = {}; x = X0.copy()
    for f in (33, 30, 27, 24, 21):
        best = None
        for s in ([x, X0] if f != 33 else [X0, X0 + np.r_[-.012, 0, 0, np.zeros(17)], X0 + np.r_[-.010, 0, -.004, 0, 0, 0, -8, 0, 5, -8, 0, 5, .1, -.1, np.zeros(6)]]):
            q = least_squares(cost, s, args=(R[f], p[f]), x_scale=SC, max_nfev=80, diff_step=1e-3); q.fun = q.cost; best = q if best is None or q.fun < best.fun else best
        x = best.x; d, fi, da, pad, up, dn, _ = terms(R[f], p[f], x); print(f, 'cost %.2f' % best.fun, 'string above/below mm', (1000 * d[:24].min()).round(2), (1000 * d[24:].min()).round(2), 'arrow', (1000 * da.min()).round(2), 'pads to string', [round(1000 * float(np.linalg.norm(s - q, axis=1).min()), 1) for q, s in zip(pad, (up, dn))], 'hand mm', (1000 * x[:3]).round(1), 'deg', np.degrees(x[3:6]).round(0), 'curls', x[6:12].round(0), 'spread', np.degrees(x[12:14]).round(0), 'thumb', x[14:17].round(0), np.degrees(x[17:20]).round(0), flush=True); out[f] = x.tolist()
    (P / 'work/cr/hook.json').write_text(json.dumps(out))
