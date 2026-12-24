"""Step 6d: the loincloth falls and swings. Two pieces of three strips with two links each are simulated as particles (gravity, air, the cloth's own width) against thighs, hips and floor, then checked
and pushed clear on the real mesh. work/clips.npz -> the same file, joints Loin*. python cloth.py [clip,..]"""
import sys
import fast
from motion import *
V, F, W, PT = r_['V'], r_['F'], r_['W'], np.array([str(x) for x in r_['parts']])[r_['part']]
J = {q: np.array([[IX[f'Loin{q}{c}'], IX[f'Loin{q}{c}b']] for c in range(3)]) for q in 'FB'}; X0 = np.array([[[H[J[q][c, 0]], H[J[q][c, 1]], T[J[q][c, 1]]] for c in range(3)] for q in 'FB']); LEN = np.linalg.norm(np.diff(X0, axis=2), axis=3); WID = np.linalg.norm(np.diff(X0, axis=1), axis=3); OUT_ = np.array([[0, -1., 0], [0, 1., 0]])
def profile(s):
    """Radius of the thigh along hip..knee, measured on the skin (front and back separately matter little: the larger one)."""
    a, b = H[IX[f'B_{s}_Thigh']], H[IX[f'B_{s}_Calf']]; m = (PT == 'skin') & (W[:, IX[f'B_{s}_Thigh']] > .5); d = b - a; t = (V[m] - a) @ d / (d @ d); r = np.linalg.norm(V[m] - a - t[:, None] * d, axis=1); u = np.linspace(0, 1, 11); return np.array([np.quantile(r[np.abs(t - x) < .07], .93) if (np.abs(t - x) < .07).any() else 0 for x in u])
RP = profile('L'); RP[:2] = RP[2]
WIND = dict(walk=.35, run=.75, sprint=1.0)                 # he runs into standing air: it streams back past him (m/s in the sheltered layer at the body, far less than his speed)
def simulate(t, R, X, loop, death=False, margin=.007, wind=0., along=0., drag=7.):
    n = len(t); SUB = 10; pv = IX['B_Pelvis']; rest = lambda R1, x1: (X0 - H[pv]) @ R1.T + x1; order = [(i, i + 1) for i in range(n - 1)] * (5 if loop else 1); dt = (t[1] - t[0]) / SUB; q = rest(R[0, pv], X[0, pv]); v = np.zeros_like(q); out = np.zeros((n, *q.shape)); g = np.array([0, 0, -9.8])
    def step(q, v, Ra, xa, legs, dt, drag=7.):
        old = q.copy(); rs = rest(Ra, xa); v = v + g * dt + (np.array([0, wind, 0]) + along * (rs[:, :, 0] - old[:, :, 0]).mean((0, 1)) / dt - v) * (1 - np.exp(-drag * dt)); q = q + v * dt; q[:, :, 0] = rs[:, :, 0]; o = OUT_ @ Ra.T
        for _ in range(8):
            for k in (0, 1):                                # links keep their length
                d = q[:, :, k + 1] - q[:, :, k]; l = np.linalg.norm(d, axis=-1, keepdims=True); e = d * (1 - LEN[:, :, k, None] / np.maximum(l, 1e-6)); q[:, :, k + 1] -= e if k == 0 else .5 * e
                if k: q[:, :, k] += .5 * e
            d = q[:, 1:, 1:] - q[:, :-1, 1:]; l = np.linalg.norm(d, axis=-1, keepdims=True); w0 = WID[:, :, 1:, None]; e = d * (1 - np.clip(l, .82 * w0, 1.04 * w0) / np.maximum(l, 1e-6)); q[:, 1:, 1:] -= .5 * e; q[:, :-1, 1:] += .5 * e
            for a, b in legs:                              # thighs: outward from the leg's axis, on the cloth's own side of it
                ab = b - a; s = ((q - a) @ ab) / (ab @ ab); s_ = np.clip(s, 0, 1); c = a + s_[..., None] * ab; e = q - c; r = np.interp(s_, np.linspace(0, 1, 11), RP) + margin; l = np.linalg.norm(e, axis=-1); hit = l < r; side_ = (e * o[:, None, None]).sum(-1); e = e + np.where(side_ < .02, .02 - side_, 0)[..., None] * o[:, None, None]; e = nrm(e); q[:, :, 1:] = np.where(hit[:, :, 1:, None], (c + e * r[..., None])[:, :, 1:], q[:, :, 1:])
            dep = ((q - rs) * o[:, None, None]).sum(-1); lim = np.array([0, -.012, -.045]); q += np.maximum(lim - dep, 0)[..., None] * o[:, None, None]      # not into belly and seat
            for k in (0, 1) if not death else (): q[:, :, k + 1, 2] = np.minimum(q[:, :, k + 1, 2], q[:, :, k, 2] + (.0 if k else -.25) * LEN[:, :, k])      # cloth may lie level over a raised thigh, never fly up
            if death:                                      # thrown on his back, the back piece stays spread under the seat
                dn = -Ra[:, 2]
                for k in (0, 1): sh = ((q[1, :, k + 1] - q[1, :, k]) * dn).sum(-1); q[1, :, k + 1] += np.maximum(.72 * LEN[1, :, k] - sh, 0)[..., None] * dn
            q[..., 2] = np.maximum(q[..., 2], .004); q[:, :, 0] = rs[:, :, 0]
        return q, np.clip((q - old) / dt, -6, 6)
    def at(i, j, u): Q = slerp(R[i, pv][None], R[j, pv][None], [u])[0]; m = lambda k: X[i, k] * (1 - u) + X[j, k] * u; return Q, m(pv), [(m(IX[f'B_{s}_Thigh']), m(IX[f'B_{s}_Calf'])) for s in 'LR']
    for _ in range(150): q, v = step(q, v, *at(0, 0, 0), .004); v *= .97
    out[0] = q
    for i, j in order:
        for k in range(SUB): q, v = step(q, v, *at(i, j, (k + 1) / SUB), dt, drag)
        out[j] = q
    if loop: out[0] = out[-1]
    q_ = gaussian_filter1d(out[:-1] if loop else out, 1.6 if death or wind > .7 else 1.3, axis=0, mode='wrap' if loop else 'nearest'); return np.concatenate([q_, q_[:1]]) if loop else q_
def on_thighs(Q, R, X, fall, loop):
    """A raised thigh carries the strip above it; when he falls (fall) the whole front piece lies on the thighs and goes with them."""
    n = len(Q); pv = R[:, IX['B_Pelvis']]; th = {s: R[:, IX[f'B_{s}_Thigh']] for s in 'LR'}; mid = slerp(th['L'], th['R'], np.full(n, .5)); f = np.arange(n)
    up = {s: ss(12, 66, np.degrees(np.arcsin(np.clip(-np.einsum('ni,ni->n', th[s][:, :, 2], pv[:, :, 1]) * -1, -1, 1)))) for s in 'LR'}      # how far the thigh is raised against the pelvis, 28..62 degrees
    for c in range(3):
        x = X0[0, c, 0, 0]; q = None if abs(x) < .02 else 'L' if x > 0 else 'R'; own_ = mid if q is None else th[q]; M = slerp(pv, own_, np.full(n, (.85 if c == 1 else SIDE) if fall else .95)); p = Q[:, 0, c, 0]
        w = ss(4, 11, f) if fall else up[q] if q else 0 * f; w = gaussian_filter1d(w[:-1] if loop else w, 2.3, mode='wrap' if loop else 'nearest'); w = (np.r_[w, w[0]] if loop else w)[:, None]
        for k in (0, 1): p = p + M @ (X0[0, c, k + 1] - X0[0, c, k]) if fall or k == 0 else p + LEN[0, c, k] * nrm(M @ nrm(X0[0, c, 2] - X0[0, c, 1]) + np.array([0, 0, -.35])); Q[:, 0, c, k + 1] = Q[:, 0, c, k + 1] * (1 - w) + p * w
    return Q
def slide(Q, R, X):
    """The knee pulled up high (attack): the strip over that thigh slips off to its inner side and hangs beside it, close to the middle strip. The middle strip gives way to the other side."""
    n = len(Q); pv = R[:, IX['B_Pelvis']]
    for c, s in ((0, 'R'), (2, 'L')):
        th = R[:, IX[f'B_{s}_Thigh']]; up = np.degrees(np.arcsin(np.clip(np.einsum('ni,ni->n', th[:, :, 2], pv[:, :, 1]), -1, 1))); w = ss(18, 52, up); w = gaussian_filter1d(w, 2.0, mode='nearest')[:, None]; sg = np.sign(X0[0, c, 0, 0]); a, b = X[:, IX[f'B_{s}_Thigh']], X[:, IX[f'B_{s}_Calf']]; side = pv[:, :, 0] * sg
        for k, off in ((0, IN[0]), (1, IN[1])):              # inner side of the thigh at the height where the strip hangs
            p = Q[:, 0, 1, k + 1].copy(); u = np.clip(((p - a) * (b - a)).sum(1) / ((b - a) ** 2).sum(1), 0, 1); ax = a + u[:, None] * (b - a); r = np.interp(u, np.linspace(0, 1, 11), RP); lim = ((ax - p) * side).sum(1) - r - .006      # how far out the cloth may reach before it meets the thigh
            Q[:, 0, 1, k + 1] += side * np.minimum(lim - off, 0)[:, None] * w * .8; q = Q[:, 0, 1, k + 1] + side * np.clip(lim, .012, off)[:, None]; Q[:, 0, c, k + 1] = Q[:, 0, c, k + 1] * (1 - w) + q * w
    return Q
def hang(Q, most):
    """The back piece in the lunge: it lags behind him, but its own weight keeps it hanging. Each link's tilt to the back (off straight down, seen from the side) beyond the stand's runs softly into its limit in degrees, upper and lower link; its sideways slant stays, and all of it together at most 40."""
    p = Q[:, 1, :, 0].copy()
    for k in (0, 1):
        d = Q[:, 1, :, k + 1] - Q[:, 1, :, k]; a = np.degrees(np.arctan2(d[..., 1], -d[..., 2])); b0 = a[:1]; m = np.maximum(most[k] - b0, 1.); b = np.where(a > b0, b0 + m * np.tanh((a - b0) / m), a); l = np.hypot(d[..., 1], d[..., 2]); b = np.radians(b); d = np.stack([d[..., 0], l * np.sin(b), -l * np.cos(b)], -1); w = np.degrees(np.arccos(np.clip(-nrm(d)[..., 2], -1, 1))); w = np.where(w > 36, 36 + 4 * np.tanh((w - 36) / 4), w); w = np.radians(w)[..., None]; h = nrm(d * [1, 1, 0] + 1e-9); p = p + LEN[1, :, k][:, None] * (h * np.sin(w) - [0, 0, 1.] * np.cos(w)); Q[:, 1, :, k + 1] = p
    return Q
LUNGE = dict(drag=25., along=.9, most=(35., 37.))               # the attack's back piece: the share of his speed at which the air behind him moves along (0 in every other clip), limits of hang
IN = (.045, .035); SIDE = 1.03                      # how much of the thigh's turn the outer strips take when he falls: a little more, so that they lie on it
def wrap(R, j, a, c, d, roll, k):
    """An outer strip rolls about its own length, so that its free edge lies on the thigh instead of in it."""
    if roll is None or c == 1: return
    sg = np.sign(np.cross([np.sign(X0[a, c, 0, 0]), 0, 0], OUT_[a]) @ (X0[a, c, k + 1] - X0[a, c, k])); R[:, j] = rv(nrm(d) * (sg * roll[:, a, c, k])[:, None]) @ R[:, j]
def on_floor(Q, h=.030):
    """Links of true length whose ends stay above the floor."""
    p = Q[:, :, :, 0].copy()
    for k in (0, 1):
        L = LEN[None, :, :, k]; d = nrm(Q[:, :, :, k + 1] - p); q = p + d * L[..., None]; low = q[..., 2] < h; dz = np.clip(h - p[..., 2], -L, L); hz = nrm(np.concatenate([d[..., :2], 0 * d[..., :1]], -1) + 1e-6); q2 = p + hz * np.sqrt(np.maximum(L ** 2 - dz ** 2, 0))[..., None]; q2[..., 2] = p[..., 2] + dz; q[low] = q2[low]; Q[:, :, :, k + 1] = q; p = q
    return Q
def aim(Q, R, X, roll=None):
    """Particles -> turns of the strips' joints; positions follow from the joints."""
    pv = IX['B_Pelvis']
    for a, q in enumerate('FB'):
        for c in range(3):
            for k in (0, 1): j = J[q][c, k]; d0 = X0[a, c, k + 1] - X0[a, c, k]; par = R[:, PA[j]]; d = Q[:, a, c, k + 1] - Q[:, a, c, k]; R[:, j] = np.array([between(p @ d0, w) @ p for p, w in zip(par, d)]); wrap(R, j, a, c, d, roll, k)
    X[:] = fk(R, X[:, 0])
def posed(R, X, m): return np.einsum('vj,jab,vjb->va', W[m], R, V[m][:, None] - H[None], optimize=True) + W[m] @ X
CL = PT == 'cloth'; BV, BW = r_['BV'], r_['BW']; fl = r_['BF']; fl = fl[(BV[fl][:, :, 2].max(1) < 1.10) & (BV[fl][:, :, 2].min(1) > .35)]; vl = np.unique(fl); inv = -np.ones(len(BV), int); inv[vl] = np.arange(len(vl)); FL = inv[fl]
half = np.r_[np.zeros(196, int), np.ones(196, int)]; row = np.tile(np.repeat(np.arange(7), 14), 4); col = np.tile(np.arange(14), 28)
def depth(R, X):
    """How deep the cloth's vertices lie under the skin of hips and thighs (mm, below the belt), each vertex."""
    c = posed(R, X, CL); l = np.einsum('vj,jab,vjb->va', BW[vl], R, BV[vl][:, None] - H[None], optimize=True) + BW[vl] @ X; d = fast.nearest(c, l, FL, .06)[0]; return np.where(row >= 1, np.minimum(d, .06), .06), c
def clear(Q, R, X, loop, down=None, gap=.0022, rounds=10, turn=1.0, far=9., soft=1.4):
    """Push the particles out of the skin the way each strip's worst vertex needs it, smoothly in time."""
    from scipy.ndimage import maximum_filter1d; md = 'wrap' if loop else 'nearest'; pv = IX['B_Pelvis']
    Q = on_floor(Q); Q0 = Q.copy(); roll = np.zeros(Q.shape[:-1])[..., :2]; ease = lambda y: (lambda z: np.concatenate([z, z[:1]]) if loop else z)(gaussian_filter1d(maximum_filter1d(y[:-1] if loop else y, 5, axis=0, mode=md), soft, axis=0, mode=md))
    for it in range(rounds):
        aim(Q, R, X, roll); DC = [depth(R[f], X[f]) for f in range(len(R))]; D = np.array([x[0] for x in DC]); dig = np.maximum(.002 - np.array([x[1][:, 2] for x in DC]), 0); print('   round', it, 'in the floor mm', round(1000 * float(dig.max()) - 2, 1), 'deepest mm', round(1000 * float(D.min()), 1), 'vertices under the skin', int((D < 0).sum()), flush=True); need = np.maximum(gap - D, 0)
        if down is not None: need[:, half == 1] *= (1 - ss(down - 4, down, np.arange(len(R))))[:, None]      # under his seat the back piece is pressed flat: nothing to push
        if max(need.max(), dig.max()) < gap * .95 or it == rounds - 1: break
        push = np.zeros(Q.shape[:-1])
        for a in (0, 1):
            for c in range(3):
                cw = np.clip(1 - np.abs((col - 1.6) / 4.9 - c), 0, 1); m = half == a
                push[:, a, c, 2] = (need[:, m & (row >= 4)] * np.minimum(1.5 * cw[m & (row >= 4)], 1)).max(1); lev = np.array([1, 2.4, 1.6, 1, 1, 1, 1])[row]; push[:, a, c, 1] = ((need * lev)[:, m & (row >= 1) & (row <= 4)] * np.minimum(1.6 * cw[m & (row >= 1) & (row <= 4)], 1)).max(1)
        for a in (0, 1):
            for c, cs in ((0, col <= 1), (2, col >= 12)): m = (half == a) & cs; roll[:, a, c, 0] += ease(need[:, m & (row >= 1) & (row <= 2)].max(1)) / .020; roll[:, a, c, 1] += ease(need[:, m & (row >= 3)].max(1)) / .020
        roll = np.clip(roll, 0, turn); push *= .75
        push = push[:-1] if loop else push; push = gaussian_filter1d(maximum_filter1d(push, 5, axis=0, mode=md), soft, axis=0, mode=md); push = np.concatenate([push, push[:1]]) if loop else push
        o = np.einsum('nij,aj->nai', R[:, pv], OUT_); best = np.full(Q.shape[:-1], 9.); dr = np.broadcast_to(o[:, :, None, None], Q.shape).copy()      # out of the skin: straight away from the nearer thigh's axis, on the cloth's own side
        for s_ in 'LR':
            a_, b_ = X[:, IX[f'B_{s_}_Thigh']], X[:, IX[f'B_{s_}_Calf']]; ab = (b_ - a_)[:, None, None, None]; w = Q - a_[:, None, None, None]; u = np.clip((w * ab).sum(-1) / (ab * ab).sum(-1), 0, 1); e = w - u[..., None] * ab; l = np.linalg.norm(e, axis=-1); so = (e * o[:, :, None, None]).sum(-1); e = nrm(e + np.maximum(.03 - so, 0)[..., None] * o[:, :, None, None]); m = l < best; dr[m] = e[m]; best = np.minimum(best, l)
        Q = Q + 1.15 * push[..., None] * dr; mv = Q - Q0; Q = Q0 + mv * np.minimum(1, far / np.maximum(np.linalg.norm(mv, axis=-1, keepdims=True), 1e-6)); Q = on_floor(Q)      # never further than `far` from where it hung or lay: no tents
        if dig.max() > .002:                               # real vertices in the floor: lift the strip and take its roll away
            for a in (0, 1):
                for c in range(3): m = (half == a) & (np.abs((col - 1.6) / 4.9 - c) < .75); y = ease(dig[:, m].max(1)); Q[:, a, c, 1:, 2] += y[:, None]; roll[:, a, c] *= (1 - np.clip(y / .010, 0, .6))[:, None]
    return Q
def one(k):
    o = dict(np.load(P / 'work/clips.npz')); loop = k in ('walk', 'run', 'sprint'); fall = k == 'death'; t, R, X = o[k + '|t'], o[k + '|R'].copy(), o[k + '|p'].copy(); Q = simulate(t, R, X, loop, death=fall, wind=WIND.get(k, 0.))
    if k == 'attack': Q[:, 1] = hang(simulate(t, R, X, loop, along=LUNGE['along'], drag=LUNGE['drag']), LUNGE['most'])[:, 1]; Q = slide(Q, R, X)
    elif k in ('death', 'run', 'sprint', 'walk'): Q = on_thighs(Q, R, X, fall, loop)
    clear(Q, R, X, loop, down=23 if fall else None, rounds=20 if fall else 10, **(dict(far=.080) if fall else dict(turn=0., far=.015) if k == "attack" else dict(soft=2.0) if k == "run" else {})); return k, R, X
if __name__ == '__main__':
    from multiprocessing import Pool
    o = dict(np.load(P / 'work/clips.npz')); want = [k for k in (sys.argv[1].split(',') if len(sys.argv) > 1 else [k[:-2] for k in o if k.endswith('|t')]) if k != 'dead']
    with Pool(min(8, len(want))) as pool:                  # every clip on its own
        for k, R, X in pool.imap(one, want, chunksize=1): o[k + '|R'], o[k + '|p'] = R, X
    if 'death' in want: o['dead|R'], o['dead|p'] = np.repeat(o['death|R'][-1:], 2, 0), np.repeat(o['death|p'][-1:], 2, 0)
    save('clips', o)
