"""The gog's motion kit: standing pose, keyed curves, feet by their ball, tail and beard as chains with inertia, checks. Used by clips.py. Metres, degrees, 30 fps; +x is his left, -y ahead."""
from rt import *
from scipy.interpolate import PchipInterpolator as PC, CubicSpline
r = Rig(); ix, NM, BR, Bp = r.ix, r.NM, r.BR, r.Bp; X, Y, Z = np.eye(3); A = lambda *x: np.array(x, float); SIDE = (('L', 1), ('R', -1))
TR = ('B_Pelvis', 'B_Spine', 'B_Spine1', 'B_Spine2', 'B_Neck', 'B_Head'); FR = [f'Finger{a}{b}' for a in range(1, 6) for b in (1, 2, 3)]
def keys(t, K, sm=0., per=None):
    """smooth curve through [(time, value or vector), ...]; per: length of the loop"""
    T, V = np.array([k[0] for k in K], float), np.array([np.atleast_1d(k[1]) for k in K], float)
    if len(T) == 1: o = np.repeat(V, len(t), 0)
    elif per: f = CubicSpline(np.r_[T, T[0] + per], np.vstack([V, V[:1]]), bc_type='periodic'); o = f(np.mod(t, per))
    else: o = PC(T, V)(np.clip(t, T[0], T[-1]))
    if sm and not per: o = gaussian_filter1d(o, sm, axis=0, mode='nearest')
    return o[:, 0] if o.shape[1] == 1 else o
def wave(t, per, amp, ph=0., n=1): return amp * np.sin(2 * math.pi * (n * t / per - ph))
def trunk(t, D):
    """world turns of the trunk against the rest pose. D: joint -> (forward lean, turn to his left, tilt to his left), each number or curve in degrees"""
    n = len(t); R = np.zeros((n, len(NM), 3, 3)); R[:] = BR
    for j in TR:
        a, b, c = (np.broadcast_to(np.radians(x), n) for x in D[j]); R[:, ix[j]] = rz(b) @ rx(a) @ ry(c) @ BR[ix[j]]
    return R
def spread_trunk(t, pel, chest, neck, head): return trunk(t, dict(zip(TR, [pel] + [tuple(np.asarray(p) * (1 - k) + np.asarray(c) * k for p, c in zip(pel, chest)) for k in (.35, .7, 1.)] + [neck, head])))
def clav(R, q, up=0., fw=0.):
    """shoulder raised / brought forward against the chest"""
    k = 1 if q == 'L' else -1; i, c = ix[f'B_{q}_Clavicle'], ix['B_Spine2']; n = len(R); W_ = R[:, c] @ BR[c].T; R[:, i] = W_ @ ry(np.radians(np.broadcast_to(-k * np.asarray(up, float), n))) @ rz(np.radians(np.broadcast_to(-k * np.asarray(fw, float), n))) @ BR[i]; return R
BALL = {q: Bp[ix[f'B_{q}_Toe0']].copy() for q in 'LR'}; FL = {q: r.loc[ix[f'B_{q}_Toe0']] for q in 'LR'}
def foot(R, root, q, ball, yaw=0., pitch=0., toe=None, knee=0., roll=0.):
    """leg from the ball of the foot (n,3: its height above the rest height counts as lift), turn of the foot outwards, heel up, bend of the toes against the floor (default flat while the ball is down), knee: degrees outside the foot's direction"""
    n = len(R); k = 1 if q == 'L' else -1; f, tt, h = ix[f'B_{q}_Foot'], ix[f'B_{q}_Toe0'], np.broadcast_to(np.asarray(ball, float), (n, 3)); ya = np.radians(np.broadcast_to(np.asarray(yaw, float) * k, n)); pi = np.radians(np.broadcast_to(np.asarray(pitch, float), n)); to = np.radians(np.broadcast_to(np.asarray(0. if toe is None else toe, float), n)); Yw = rz(ya); lat = np.c_[np.cos(np.radians(8.) * k) * np.ones(n), np.sin(np.radians(8.) * k) * np.ones(n), 0 * ya]; Rp = lambda a: Ro.from_rotvec(lat * a[:, None]).as_matrix()
    R[:, f] = Yw @ Rp(pi) @ BR[f]; R[:, tt] = Yw @ Rp(to) @ BR[tt]; an = h + A(0, 0, Bp[tt][2]) - np.einsum('nij,j->ni', R[:, f], FL[q]); p = r.fk(R, root); a = ya + np.radians(k * (8. + np.asarray(knee, float))); d = np.c_[np.sin(a), -np.cos(a), 0 * a]; u = unit(an - p[:, ix[f'B_{q}_Thigh']]); d = d.copy(); d[:, 2] = -(d * u).sum(1) / np.minimum(u[:, 2], -.25); return r.solve(R, root, q, 'leg', an, d, .998)
FTV = {q: np.flatnonzero(((r.W[:, [ix[f'B_{q}_Foot'], ix[f'B_{q}_Toe0']]].sum(1) > .95) & (r.V[:, 2] < .16)) | np.isin(r.part, [i for i, x in enumerate(r.PN) if x[-1] == q and x.startswith(('ToeClaw', 'HeelSpur'))])) for q in 'LR'}
def foot_clear(R, root, q, ball, clear, *a, **k):
    """foot() with the height of the lowest point of sole, claws and spurs given instead of the height of the ball"""
    b = np.array(ball, float); b[:, 2] = 0; R = foot(R, root, q, b, *a, **k)
    for _ in range(2): m = r.skin(R, r.fk(R, root), FTV[q])[:, :, 2].min(1); b[:, 2] += clear - m; R = foot(R, root, q, b, *a, **k)
    return R
def arm(R, root, q, T, pole, sw=None): return r.solve(R, root, q, 'arm', T, np.asarray(pole, float) * [1 if q == 'L' else -1, 1, 1], .985)
def low(R, root, sel=None): p = r.fk(R, root); return r.skin(R, p, slice(None) if sel is None else sel)[:, :, 2].min(1)
PS = {n: np.flatnonzero(np.isin(r.part, [i for i, x in enumerate(r.PN) if x.startswith(n)])) for n in ('Skin', 'SideHorn', 'CrownHorn', 'Claw', 'ToeClaw', 'HeelSpur', 'TailArrow', 'Goatee', 'Spine', 'ElbowSpike', 'Tusk')}
TAIL = [ix[f'B_Tail{i}'] for i in range(1, 11)]; GOAT = [ix[f'B_Goatee{i}'] for i in (1, 2, 3)]; LT = [np.linalg.norm(Bp[b] - Bp[a]) for a, b in zip(TAIL[:-1], TAIL[1:])] + [.20]; LG = [np.linalg.norm(Bp[b] - Bp[a]) for a, b in zip(GOAT[:-1], GOAT[1:])] + [.045]
RT_ = np.interp(np.r_[0, np.cumsum(LT)], [0, .1, .3, .6, .85, 1.05, 1.3], [.046, .040, .034, .029, .024, .018, .016])
def between(a, b):
    a, b = unit(np.asarray(a, float)), unit(np.asarray(b, float)); v = np.cross(a, b); c = (a * b).sum(-1); K = np.zeros(v.shape[:-1] + (3, 3)); K[..., 0, 1], K[..., 0, 2], K[..., 1, 0], K[..., 1, 2], K[..., 2, 0], K[..., 2, 1] = -v[..., 2], v[..., 1], v[..., 2], -v[..., 0], -v[..., 1], v[..., 0]; return np.eye(3) + K + K @ K / np.maximum(1 + c, 1e-6)[..., None, None]
def chain(P0, D, L, rad, stiff, grav, damp, loop, caps=None, sub=8, turns=4, start=None, floor=True, first=2):
    """particles on a line: P0 (n,3) root, D (n,m,3) wanted directions; returns the directions. caps(k) -> [(a, b, radius)] at frame k"""
    n, m = D.shape[:2]; stiff = np.broadcast_to(stiff, m); q = [P0[0]]
    for i in range(m): q.append(q[-1] + (D[0, i] if start is None else start[i]) * L[i])
    q = np.array(q); vel = np.zeros_like(q); out = np.zeros((n, m, 3)); dt = 1 / 30 / sub; N = (n - 1) * (turns if loop else 1); out[0] = unit(np.diff(q, axis=0))
    for k in range(N):
        a, b = k % (n - 1), k % (n - 1) + 1; cp = caps(a) if caps else ()
        for s in range(sub):
            w = (s + 1) / sub; o = q.copy(); q = q + vel * dt; q[1:, 2] -= grav * dt * dt; q[0] = P0[a] * (1 - w) + P0[b] * w; want = D[a] * (1 - w) + D[b] * w
            for i in range(m): q[i + 1] += (q[i] + unit(want[i]) * L[i] - q[i + 1]) * stiff[i]
            for _ in range(2):
                if floor: q[1:, 2] = np.maximum(q[1:, 2], rad[1:] + .004)
                for ca, cb, cr in cp:
                    ab = cb - ca; tt = np.clip(((q - ca) @ ab) / (ab @ ab), 0, 1); e = q - ca - tt[:, None] * ab; dd = np.linalg.norm(e, axis=1); g = np.maximum(cr + rad + .008 - dd, 0); g[:first] = 0; q += e / np.maximum(dd, 1e-6)[:, None] * g[:, None]
                for i in range(m): q[i + 1] = q[i] + unit(q[i + 1] - q[i]) * L[i]
            vel = (q - o) / dt * damp
        if not loop or k >= N - (n - 1): out[b] = unit(np.diff(q, axis=0))
    if loop: out[0] = out[-1]
    return out
def tail_dirs(R, D, yaw=1., pitch=.35):
    """wanted directions (m,3) or (n,m,3) given for the standing pelvis, carried by the pelvis"""
    i = ix['B_Pelvis']; e = R[:, i] @ BR[i].T; ya = np.arctan2(e[:, 1, 0], e[:, 0, 0]); rest = rz(-ya) @ e; D = np.broadcast_to(D, (len(R),) + np.shape(D)[-2:]); return np.einsum('nij,nmj->nmi', rz(ya * yaw) @ mix(np.repeat(np.eye(3)[None], len(R), 0), rest, pitch), D)
def set_tail(R, dirs, roll=90.):
    q = BR[TAIL]; rd = -q[:, :, 0]; prev = None
    ro = np.radians(np.broadcast_to(roll, len(R)))
    for i, j in enumerate(TAIL): R[:, j] = between(np.broadcast_to(rd[i], dirs[:, i].shape), dirs[:, i]) @ rot(rd[i], ro * max(0, (i - 1) / 8)) @ q[i]
    return R
def rot_axis(ax, a): return Ro.from_rotvec(np.asarray(ax) * a).as_matrix()
def legs_caps(p):
    def f(k): return [(p[k, ix[f'B_{q}_{a}']], p[k, ix[f'B_{q}_{b}']], c) for q in 'LR' for a, b, c in (('Thigh', 'Calf', .085), ('Calf', 'Foot', .070), ('Foot', 'Toe0', .070))] + toes(k)
    def toes(k):
        o = []
        for q in 'LR':      # three lines of the broad ball and its toes
            a = p[k, ix[f'B_{q}_Toe0']]; u = unit((a - p[k, ix[f'B_{q}_Foot']]) * A(1, 1, 0)); v = np.array([-u[1], u[0], 0.])
            o += [(a + v * j * .055 - u * .02, a + v * j * .075 + u * .075, .055) for j in (-1, 0, 1)]
        return o
    return f
def clear_legs(base, d, caps, loop, first=2):
    """the calmed tail is pushed out of the legs once more (points on the links too); the push itself is spread over the neighbouring frames"""
    d = d.copy(); L = np.broadcast_to(np.ravel(LT), d.shape[1]); rad = np.resize(np.ravel(RT_), d.shape[1] + 1) if np.size(RT_) > 1 else np.full(d.shape[1] + 1, float(np.ravel(RT_)[0]))
    for _ in range(6):
        q = np.concatenate([base[:, None], base[:, None] + np.cumsum(d * L[:, None], 1)], 1); push = np.zeros_like(q)
        for k in range(len(d)):
            for ca, cb, cr in caps(k):
                for t in (0., .5):
                    x = q[k, :-1] * (1 - t) + q[k, 1:] * t if t else q[k, 1:]; rr = rad[1:]; ab = cb - ca; u = np.clip(((x - ca) @ ab) / (ab @ ab), 0, 1); e = (x - ca - u[:, None] * ab); dd = np.linalg.norm(e, axis=1); g = np.maximum(cr + rr + .004 - dd, 0); g[:first] = 0; e = unit(e * A(1, 1, .3)) * g[:, None]
                    for i in range(first, d.shape[1]):
                        if g[i] > 0: push[k, i + 1] += e[i]; push[k, i] += e[i] * (1 if t else 0)
        if np.abs(push).max() < .002: break
        m = 'wrap' if loop else 'nearest'; w = push[:-1] if loop else push; a = gaussian_filter1d(w, 1.2, axis=0, mode=m) * 1.3; w = np.where(np.linalg.norm(a, axis=2, keepdims=True) > np.linalg.norm(w, axis=2, keepdims=True), a, w); push = np.concatenate([w, w[:1]]) if loop else w
        if not loop: push[0] = 0
        d = unit(np.diff(q + push * .8, axis=1))
    print('tail pushed out of the legs, left mm', round(float(np.linalg.norm(push, axis=2).max() * 1000), 1)); return d
SD = np.array([unit(A(*x)) for x in ((0, .42, -.90), (0, .14, -.99), (0, .05, -1.), (0, .04, -1.), (.02, .08, -.99), (.12, .34, -.93), (.50, .85, -.18), (.72, .52, .45), (.58, .16, .80), (.50, .0, .86))])      # the hang of the tail as on the sprite
def tail(R, root, loop, D=SD, start=None, stiff=None, yaw=.45, pitch=.35, damp=.925, grav=1.5, roll=90., caps=True):
    p = r.fk(R, root); st = np.linspace(.17, .085, 10) if stiff is None else stiff; d = chain(p[:, TAIL[0]], tail_dirs(R, D, yaw, pitch), LT, RT_, st, grav, damp, loop, legs_caps(p) if caps else None, start=start); d = calm_dirs(d, 1.5, loop); d = clear_legs(p[:, TAIL[0]], d, legs_caps(p), loop) if caps else d; d = unkink(p[:, TAIL[0]], d); return set_tail(R, d, roll), d
def calm_dirs(d, s, loop):
    """takes the jerks of a struck chain out of its directions; the first picture of a one-shot stays"""
    if loop: return unit(np.concatenate([gaussian_filter1d(d[:-1], s, axis=0, mode='wrap'), gaussian_filter1d(d[:-1], s, axis=0, mode='wrap')[:1]]))
    e = gaussian_filter1d(d, s, axis=0, mode='nearest'); w = np.minimum(1, np.arange(len(d)) / 3.)[:, None, None]; return unit(d * (1 - w) + e * w)
def floor_dirs(base, d, m=.004):
    """lifts the links that a smoothed tail pushes under the floor: every joint and the tip stay their own radius above it"""
    d = d.copy(); z = base[:, 2].copy()
    for i in range(d.shape[1]):
        L = float(np.ravel(LT)[i]) if np.ndim(LT) else LT; lo = (float(np.ravel(RT_)[min(i + 1, np.size(RT_) - 1)]) if np.ndim(RT_) else RT_) + (m if np.ndim(m) == 0 else m[:, i]); w = np.clip((lo - z) / L, -1, .98); dz = np.maximum(d[:, i, 2], w); h = d[:, i, :2]; n = np.linalg.norm(h, axis=1); d[:, i, :2] = h / np.maximum(n, 1e-6)[:, None] * np.sqrt(np.maximum(1 - dz ** 2, 0))[:, None]; d[:, i, 2] = dz; z = z + L * dz
    return d
def unkink(base, d, lim=40., m=.004):
    """no joint of the tail bends more than lim degrees: a sharp corner is shared with its neighbours, the floor stays free"""
    d = floor_dirs(base, d, m)
    for _ in range(12):
        for i in range(1, d.shape[1]):
            a = np.degrees(np.arccos(np.clip((d[:, i - 1] * d[:, i]).sum(1), -1, 1))); k = np.maximum(a - lim, 0) / np.maximum(a, 1e-6); lo, hi = d[:, i - 1].copy(), d[:, i].copy(); w = .0 if i == 1 else .5; d[:, i] = unit(hi * (1 - k * (1 - w))[:, None] + lo * (k * (1 - w))[:, None]); d[:, i - 1] = unit(lo * (1 - k * w)[:, None] + hi * (k * w)[:, None])
        d = floor_dirs(base, d, m)
    print('tail: sharpest bend', round(float(np.degrees(np.arccos(np.clip((d[:, 1:] * d[:, :-1]).sum(2), -1, 1))).max()), 1)); return d
def goatee(R, root, loop, start=None, calm=0.):
    p = r.fk(R, root); jw = ix['B_Jaw']; loc = np.array([BR[jw].T @ unit(-BR[j][:, 0]) for j in GOAT]); D = np.einsum('nij,mj->nmi', R[:, jw], loc); hg = .45 * np.clip((R[:, ix['B_Spine2']] @ BR[ix['B_Spine2']].T)[:, 2, 2], 0, 1)[:, None, None]; D = unit(D * (1 - hg) + A(0, -.10, -1) * hg); cs = ix['B_Spine2']; at = lambda k, *x: p[k, cs] + R[k, cs] @ BR[cs].T @ (A(*x) - Bp[cs]); hd = lambda k: [(at(k, 0, -.045, 1.12), at(k, 0, -.045, 1.30), .118), (at(k, 0, -.040, 1.28), at(k, 0, -.030, 1.37), .096)]      # breastbone and throat, carried by the chest
    d = chain(p[:, GOAT[0]], D, LG, np.full(4, .010), np.array([.30, .17, .10]), 1.5, .93, loop, hd, start=start, floor=False, first=1)
    if calm: d = calm_dirs(d, calm, loop)      # one trailing bend instead of a shaking tip
    for i, j in enumerate(GOAT): rd = -BR[j][:, 0]; R[:, j] = between(np.broadcast_to(rd, d[:, i].shape), d[:, i]) @ BR[j]
    return R, d
def jaw(R, a): R[:, ix['B_Jaw']] = R[:, ix['B_Head']] @ (BR[ix['B_Head']].T @ rx(np.radians(np.broadcast_to(a, len(R)))) @ BR[ix['B_Jaw']]); return R
CLAW = A([8, 10, 10], [6, 14, 12], [8, 16, 14], [10, 18, 14], [12, 20, 14]); OPENH = A([-14, -4, 4], [-14, -2, 6], [-12, 0, 6], [-12, 0, 6], [-12, 0, 6]); FIST = A([20, 30, 25], [55, 60, 35], [58, 62, 35], [60, 62, 35], [60, 62, 35])
def cone(R, q, f, deg):
    """direction of the fingers, at most deg off the forearm; the last quarter runs in softly"""
    a = -R[:, ix[f'B_{q}_Forearm']][:, :, 0]; f = unit(np.broadcast_to(f, a.shape)); an = np.degrees(np.arccos(np.clip((a * f).sum(1), -1, 1))); k = deg * .75; an2 = np.where(an > k, k + (deg - k) * np.tanh((an - k) / (deg - k)), an); x = unit(f - a * (a * f).sum(1, keepdims=True)); th = np.radians(an2)[:, None]; return a * np.cos(th) + x * np.sin(th)
def roll_of(R, q):
    """roll of the hand against the forearm in degrees, + = palm turned up (both sides)"""
    f, h = ix[f'B_{q}_Forearm'], ix[f'B_{q}_Hand']; L = BR[f].T @ BR[h]; rel = np.einsum('nji,njk->nik', R[:, f], R[:, h]) @ L.T; v = Ro.from_matrix(rel).as_quat(); v = np.where(v[:, 3:] < 0, -v, v); return np.degrees(2 * np.arctan2(v[:, 0], v[:, 3])) * (1 if q == 'L' else -1)
def roll_to(R, q, want):
    """turns the hand round its own long axis until its roll is `want` (n); the fingers go along with it"""
    h = ix[f'B_{q}_Hand']; fg = [ix[f'B_{q}_Finger{a}{b}'] for a in range(1, 6) for b in (1, 2, 3)]; H0 = R[:, h].copy(); f = ix[f'B_{q}_Forearm']; L = BR[f].T @ BR[h]; d = (np.asarray(want, float) - roll_of(R, q)) * (1 if q == 'L' else -1); d = (d + 180) % 360 - 180; R[:, h] = R[:, f] @ np.einsum('nji,njk->nik', R[:, f], R[:, h]) @ L.T @ rx(np.radians(d)) @ L; R[:, fg] = np.einsum('nij,nkj,nfkl->nfil', R[:, h], H0, R[:, fg]); return R
def roll_limit(R, q, lo=-70., hi=80.):
    x = roll_of(R, q); m, k = (lo + hi) / 2, (hi - lo) / 2; y = (x - m) / k; y = np.where(np.abs(y) > .75, np.sign(y) * (.75 + .25 * np.tanh((np.abs(y) - .75) / .25)), y); return roll_to(R, q, m + k * y)
def calm(R, root, q, s=1.8, add=0.):
    """same path of the wrist, the elbow swings softly round it"""
    p = r.fk(R, root); T = p[:, ix[f'B_{q}_Hand']]; u = unit(T - p[:, ix[f'B_{q}_UpperArm']]); po = unit(r.pole(R, root, q, 'arm')); e = np.zeros_like(po); e[0] = po[0]
    for k in range(1, len(R)): e[k] = between(u[k - 1], u[k]) @ e[k - 1]                      # carried along without any roll
    a = np.unwrap(np.arctan2((np.cross(e, po) * u).sum(1), (e * po).sum(1))); a = gaussian_filter1d(a, s, mode='nearest'); a += (np.arctan2((np.cross(e, po) * u).sum(1), (e * po).sum(1))[0] - a[0]) * np.maximum(0, 1 - np.arange(len(a)) / 8) ** 2; return r.solve(R, root, q, 'arm', T, e * np.cos(a)[:, None] + np.cross(u, e) * np.sin(a)[:, None], .985)
def retime(R, root, g):
    """whole body read at frame g[i]"""
    x = np.arange(len(R)); g = np.clip(g, 0, len(R) - 1); return np.stack([Slerp(x, Ro.from_matrix(R[:, j]))(g).as_matrix() for j in range(R.shape[1])], 1), np.stack([np.interp(g, x, root[:, c]) for c in range(3)], 1)
