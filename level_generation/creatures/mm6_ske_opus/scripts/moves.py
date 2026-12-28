"""Poses as anatomical landmarks (the dict of retarget.donor): his stand from the sprite, mixing two moves of any rigs, re-timing, turning the hips.
All moves are first brought to his own proportions (own()), so a mix never changes a bone's length and feet that stand still in both stay still."""
import numpy as np
from scipy.spatial.transform import Rotation as Ro
import proxy as X, retarget as T
from proxy import IX, POS, LEN, ANK, u
PTS = [k + c for c in 'LR' for k in ('cl', 'ua', 'fa', 'ha', 'th', 'ca', 'fo', 'to')]; ROT = ('pel', 'che', 'nec', 'hea'); VEC = [k + c for c in 'LR' for k in ('fd', 'bl')]
PIT0 = float(np.arctan2(*(lambda t: (t[2], np.hypot(t[0], t[1])))(POS[IX['LeftToeBase']] - POS[IX['LeftFoot']])))
def own(c):
    """solved move -> landmarks in his own proportions"""
    R, p = c['R'], c['p']; D = dict(fam='own', leg=LEN['thigh'] + LEN['shin'], flat=ANK, hipw=X.HIPW, pit=PIT0, pel=R[:, IX['Hips']], che=R[:, IX['Spine2']], nec=R[:, IX['Neck']], hea=R[:, IX['Head']])
    for S in ('Left', 'Right'):
        for k, q in (('cl', 'Shoulder'), ('ua', 'Arm'), ('fa', 'ForeArm'), ('ha', 'Hand'), ('th', 'UpLeg'), ('ca', 'Leg'), ('fo', 'Foot'), ('to', 'ToeBase')): D[k + S[0]] = p[:, IX[S + q]].copy()
        r = np.einsum('fab,bc->fac', R[:, IX[S + 'Hand']], T.BD['ha' + S[0]]); D['fd' + S[0]], D['bl' + S[0]] = r[..., 0], r[..., 1]; D['cl0' + S[0]] = POS[IX[S + 'Arm']] - POS[IX[S + 'Shoulder']]
        pit = R[:, IX[S + 'Foot']] @ T.BD['fo' + S[0]]; D['to' + S[0]] = D['fo' + S[0]] + np.einsum('fab,b->fa', R[:, IX[S + 'Foot']], POS[IX[S + 'ToeBase']] - POS[IX[S + 'Foot']])
    return D
def rep(D, n): return {k: np.repeat(v[:1], n, 0) if isinstance(v, np.ndarray) and v.ndim > 1 else v for k, v in D.items()}
def mix(A, B, w):
    """w per frame, 0 = A, 1 = B; both from own()"""
    w = np.asarray(w, float); O = dict(A)
    for k in PTS + VEC: O[k] = A[k] * (1 - w)[:, None] + B[k] * w[:, None]
    for k in VEC: O[k] = T.nz(O[k])
    for k in ROT: O[k] = A[k] @ Ro.from_rotvec(Ro.from_matrix(np.swapaxes(A[k], 1, 2) @ B[k]).as_rotvec() * w[:, None]).as_matrix()
    return O
def turn(D, keys, piv, rv):
    """turn landmarks and frames by a rotation vector per frame (degrees) about a pivot landmark"""
    r = Ro.from_rotvec(np.radians(np.asarray(rv, float))).as_matrix(); O = dict(D); c = D[piv] if isinstance(piv, str) else piv
    for k in keys:
        if k in ROT: O[k] = r @ D[k]
        elif k in VEC: O[k] = np.einsum('fab,fb->fa', r, D[k])
        else: O[k] = np.einsum('fab,fb->fa', r, D[k] - c) + c
    return O
UP = ['che', 'nec', 'hea'] + [k + c for c in 'LR' for k in ('cl', 'ua', 'fa', 'ha', 'fd', 'bl')]
def shift(D, keys, d): O = dict(D); O.update({k: D[k] + d for k in keys if k in PTS}); return O
def ease(t, a, b): x = np.clip((np.asarray(t, float) - a) / (b - a), 0, 1); return x * x * x * (10 - 15 * x + 6 * x * x)
def bump(t, a, b, c, d): return ease(t, a, b) * (1 - ease(t, c, d))
def stand():
    """his stand, read off skesta0 (front) and skesta2 (side): legs wide, feet turned out, weight on both, cutlass hand low and behind, blade forward, free arm out and forward, open hand"""
    e = lambda x, z, y=0: Ro.from_euler('xyz', [x, y, z], degrees=True).as_matrix(); hip = np.array([0, 0, .838]); D = dict(fam='own', leg=LEN['thigh'] + LEN['shin'], flat=ANK, hipw=X.HIPW, pit=PIT0, pel=e(0, 0), che=e(-2, 0), nec=e(2, 0), hea=e(1, 0))
    for c, s, z, A, F, H, B in (('L', 1, .0, (33, -4, -25), (-16, -38, -17), (-15.5, -17.2, -1.4), (0.189, -0.159, 0.989)), ('R', -1, 0, (-20, 18, -38), (-28, 6, -22), (-18.6, 5.0, -26.1), (-.33, -.94, .05))):
        a = POS[IX['LeftArm' if s > 0 else 'RightArm']]; sh = POS[IX['LeftShoulder' if s > 0 else 'RightShoulder']]; D['cl' + c] = sh; D['ua' + c] = a + ([0, 0, .012] if s > 0 else [.004, .004, -.030]); D['fa' + c] = D['ua' + c] + u(A) * LEN['uarm']; D['ha' + c] = D['fa' + c] + u(F) * LEN['farm']; D['fd' + c] = u(H); D['bl' + c] = u(B); D['cl0' + c] = a - sh
        D['th' + c] = hip + [s * X.HIPW, 0, 0]; D['fo' + c] = np.array([s * .222, .055, ANK]); D['ca' + c] = np.array([s * .200, -.050, .447]); D['to' + c] = D['fo' + c] + [s * .045, -.122, -.048]
    return own(T.solve({k: v[None] if isinstance(v, np.ndarray) and k not in ('cl0L', 'cl0R') else v for k, v in D.items()}))
def curve(keys, t, sig=.022):
    """soft curve through [time, value] keys: monotone between the keys, corners rounded over about one frame"""
    from scipy.interpolate import PchipInterpolator; from scipy.ndimage import gaussian_filter1d
    x, y = np.array(keys, float).T; T_ = np.linspace(-.5, float(np.max(t)) + .5, round((float(np.max(t)) + 1) * 240) + 1); g = PchipInterpolator(x, y)(np.clip(T_, x[0], x[-1])); return np.interp(t, T_, gaussian_filter1d(g, sig * 240))
def lerpdir(a, B, w):
    """direction a (one) to B (per frame) on the sphere"""
    a = np.broadcast_to(a, B.shape); c = np.clip((a * B).sum(1), -1, 1); th = np.arccos(c); k = np.cross(a, B); n = np.linalg.norm(k, axis=1, keepdims=True); k = np.where(n > 1e-6, k / np.maximum(n, 1e-6), 0); return Ro.from_rotvec(k * (th * w)[:, None]).apply(a)
def reach(D, q, s, path, swivel=0.):
    """hand s onto path (world), elbow by two-bone reach on the side where it was, swung about the shoulder-hand line by swivel degrees; q = solved clip that gives the shoulder"""
    S = dict(L='Left', R='Right')[s]; sh = q['p'][:, IX[S + 'Arm']]; el = q['p'][:, IX[S + 'ForeArm']]; A, C = LEN['uarm'], LEN['farm']; v = path - sh; L = np.linalg.norm(v, axis=1); far = (A + C) * .985; m = np.minimum(L, far); m = np.maximum(m, .16); d = v / L[:, None]
    old = el - sh; pol = old - d * (old * d).sum(1, keepdims=True); pol /= np.linalg.norm(pol, axis=1, keepdims=True); pol = Ro.from_rotvec(d * np.radians(np.broadcast_to(swivel, len(d)))[:, None]).apply(pol); ca = (A * A + m * m - C * C) / (2 * A * m); O = dict(D); e = sh + d * (A * ca)[:, None] + pol * (A * np.sqrt(1 - ca * ca))[:, None]; O['ua' + s], O['fa' + s], O['ha' + s] = sh, e, sh + d * m[:, None]; O['cl' + s] = q['p'][:, IX[S + 'Shoulder']]; O['short' + s] = L - m; return O
def wframe(D, s):
    f = T.nz(D['ha' + s] - D['fa' + s]); fd, bl = D['fd' + s], D['bl' + s]; fd = T.nz(fd - bl * (fd * bl).sum(1, keepdims=True)); return f, fd, bl, np.cross(fd, bl)
def wrist(q, s):
    """flexion, tilt towards the thumb side and turn of the forearm against the elbow's hinge, degrees"""
    D = own(q); f, fd, bl, n = wframe(D, s); a = T.nz(D['fa' + s] - D['ua' + s]); h = T.nz(np.cross(a, f)); x = T.nz(bl - f * (bl * f).sum(1, keepdims=True)); y = np.cross(f, h); return np.degrees(np.stack([np.arctan2((f * n).sum(1), (f * fd).sum(1)), np.arcsin(np.clip(-(f * bl).sum(1), -1, 1)), np.arctan2((x * h).sum(1), (x * y).sum(1))], 1))
def bend(q, s): D = own(q); f = T.nz(D['ha' + s] - D['fa' + s]); a = T.nz(D['fa' + s] - D['ua' + s]); return np.degrees(np.arccos(np.clip((a * f).sum(1), -1, 1)))
def soft(x, lo, hi, k=8.):
    """clamp with a round shoulder k degrees wide"""
    g = lambda v: np.where(v > k, v, np.where(v < -k, 0, (v + k) ** 2 / (4 * k))); return x - g(x - hi) + g(lo - x)
def relax(D, s, flex=(-45, 45), side=(-22, 27), roll=0.):
    """bring the hand inside a wrist's limits: sideways first (degrees, + to the little finger; the blade gives way in its plane with the forearm), then the bend about the blade; roll = extra turn about the blade (edge)"""
    seat = X.SEAT if s == 'R' else 0.; tilt = (-side[1] - seat, -side[0] - seat)
    f, fd, bl, n = wframe(D, s); a = np.degrees(np.arcsin(np.clip(-(f * bl).sum(1), -1, 1))); b = soft(a, *tilt, 9.); k = T.nz(np.cross(f, bl)); r = Ro.from_rotvec(k * np.radians(b - a)[:, None]); O = dict(D); O['bl' + s] = r.apply(bl); O['fd' + s] = r.apply(fd); f, fd, bl, n = wframe(O, s)
    a = np.degrees(np.arctan2((f * n).sum(1), (f * fd).sum(1))); b = soft(a + roll, *flex, 14.); O['fd' + s] = Ro.from_rotvec(bl * np.radians(b - a)[:, None]).apply(fd); x = own(T.solve(O)); return O
def setwrist(D, s, flex, tilt, turn_):
    """hand from the forearm and the elbow's hinge: angles as wrist() reports them"""
    n = len(D['fa' + s]); fl, ti, tu = (np.radians(np.broadcast_to(np.asarray(v, float), n))[:, None] for v in (flex, tilt, turn_)); f = T.nz(D['ha' + s] - D['fa' + s]); a = T.nz(D['fa' + s] - D['ua' + s]); h = T.nz(np.cross(a, f)); y = np.cross(f, h); x = np.cos(tu) * y + np.sin(tu) * h; bl = x * np.cos(ti) - f * np.sin(ti); g = T.nz(f - bl * (f * bl).sum(1, keepdims=True)); O = dict(D); O['bl' + s] = bl; O['fd' + s] = Ro.from_rotvec(bl * fl).apply(g); return O
def openhand(D, s, k=1.):
    """free hand: the forearm turns the thumb up (180), wrist kept to a half of the donor's bend; k 0..1 from the hand as it is"""
    w = wrist(T.solve(D), s); d = (w[:, 2] - 180 + 180) % 360 - 180; d = np.clip(d, -70, 70); return setwrist(D, s, np.clip(w[:, 0], -45, 45) * .8, np.clip(w[:, 1], -20, 20), 180 + d)
def rots(keys, t, sig=.022):
    """[time, forward lean, roll to his right, turn to his left] keys -> rotation matrices, soft"""
    from scipy.interpolate import PchipInterpolator; from scipy.ndimage import gaussian_filter1d
    k = np.array(keys, float); v = (Ro.from_euler('z', k[:, 3], degrees=True) * Ro.from_euler('y', -k[:, 2], degrees=True) * Ro.from_euler('x', k[:, 1], degrees=True)).as_rotvec(); T_ = np.linspace(-.5, float(t[-1]) + .5, round((float(t[-1]) + 1) * 240) + 1); g = PchipInterpolator(k[:, 0], v)(np.clip(T_, k[0, 0], k[-1, 0])); g = gaussian_filter1d(g, sig * 240, axis=0); return Ro.from_rotvec(np.stack([np.interp(t, T_, g[:, i]) for i in range(3)], 1)).as_matrix()
def path(keys, t, sig=.022): k = np.array(keys, float); return np.stack([curve(np.c_[k[:, 0], k[:, i]], t, sig) for i in (1, 2, 3)], 1) * [1, -1, 1]      # keys: time, to his left, forward, up
def arm(D, q, s, hand, pole):
    """hand to a world path, elbow towards pole (world direction)"""
    p = dict(q, p=q['p'].copy()); S = dict(L='Left', R='Right')[s]; p['p'][:, IX[S + 'ForeArm']] = p['p'][:, IX[S + 'Arm']] + T.nz(pole) * .2; return reach(D, p, s, hand)
def alongarm(D, s, blade):
    """hand on the forearm's line, blade as given, tilt inside the wrist's limits"""
    O = dict(D); O['bl' + s] = T.nz(blade); O['fd' + s] = T.nz(D['ha' + s] - D['fa' + s]) + 1e-6; return relax(O, s)
def even(D, s, sig, w):
    """the hand turns evenly: its attitude smoothed over sig frames where w = 1; the first frames stay"""
    from scipy.ndimage import gaussian_filter1d
    _, fd, bl, n = wframe(D, s); R = np.stack([fd, bl, n], -1); g = gaussian_filter1d(R, sig, axis=0, mode='nearest'); g = np.array([T.orth(x) for x in g]); k = np.asarray(w, float) * np.clip(np.arange(len(R)) / 3, 0, 1); R = T.mix(R, g, k[:, None]); O = dict(D); O['fd' + s], O['bl' + s] = R[..., 0], R[..., 1]; return O
def loopeven(D, s, sig):
    """as even(), for a loop whose last frame is its first"""
    from scipy.ndimage import gaussian_filter1d
    _, fd, bl, n = wframe(D, s); g = gaussian_filter1d(np.stack([fd, bl, n], -1)[:-1], sig, axis=0, mode='wrap'); g = np.array([T.orth(x) for x in g]); g = np.concatenate([g, g[:1]]); O = dict(D); O['fd' + s], O['bl' + s] = g[..., 0], g[..., 1]; return O
def settle(q, first=6, last=6, late=0):
    """solved clip that begins (and ends) in exactly the stand: what is left of a difference fades over so many frames; late = more for the free arm, which follows by its own weight"""
    n = len(q['R']); i = np.arange(n); w = np.ones(n); w = w * ease(i, 0, first) if first else w; w = w * (1 - ease(i, n - 1 - last, n - 1)) if last else w; S_ = rep(stand(), n); B = own(q); D = mix(S_, B, w); wl = np.minimum(w, ease(i, 0, late)) if late else w; D.update({k: v for k, v in mix(S_, B, wl).items() if k in ('faL', 'haL', 'fdL', 'blL')}); x = T.solve(D); J, H = IX['Jaw'], IX['Head']; rel = Ro.from_rotvec(Ro.from_matrix(np.swapaxes(q['R'][:, H], 1, 2) @ q['R'][:, J]).as_rotvec() * w[:, None]).as_matrix(); x['R'][:, J] = x['R'][:, H] @ rel; m = wl < 1; o = {k: v.copy() for k, v in q.items()}
    for k in o: o[k][m] = x[k][m]
    return o
def steady(D, s, sig=2.5, keep=None, wrap=False):
    """the elbow swings evenly about the line shoulder to hand: its angle is smoothed over sig frames; keep = per frame 0..1, how much of the unsmoothed swing stays (the blow)"""
    from scipy.ndimage import gaussian_filter1d
    q = T.solve(D); S = dict(L='Left', R='Right')[s]; sh, el, ha = (q['p'][:, IX[S + k]] for k in ('Arm', 'ForeArm', 'Hand')); d = T.nz(ha - sh); r = np.zeros_like(d); r[0] = T.nz(np.cross(d[0], [1., .2, .1]))        # a frame carried along with the line itself, so that no direction of the arm is special
    for i in range(1, len(d)): r[i] = T.nz((lambda x: x - d[i] * (x @ d[i]))(Ro.align_vectors(d[i:i + 1], d[i - 1:i])[0].apply(r[i - 1])))
    v = el - sh; v = v - d * (v * d).sum(1, keepdims=True)
    w = np.linalg.norm(v, axis=1); a = np.unwrap(np.arctan2((np.cross(r, v) * d).sum(1), (r * v).sum(1))); n = len(a); W = np.clip(w / .05, .05, 1); f = lambda x, g: gaussian_filter1d(x, g, mode='nearest'); m = f(a * W, sig) / f(W, sig); e = lambda i: (lambda x: x * x * (3 - 2 * x))(np.clip(1 - i / (4 * sig), 0, 1)); m = m + (a[0] - m[0]) * e(np.arange(n)) + (a[-1] - m[-1]) * e(np.arange(n)[::-1])        # both ends stay where they are
    if keep is not None: m = m * (1 - keep) + a * keep
    return arm(D, q, s, ha, Ro.from_rotvec(d * m[:, None]).apply(r))
