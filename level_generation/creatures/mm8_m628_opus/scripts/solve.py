"""Shared by attack.py and clips.py: keys read off the sprite (px: to his left, forwards, up) -> tracks -> body, legs, arms with the bow, string, arrow. Everything per frame, 30 fps.
The bow leads: its grip point and axis are keyed, the bow hand holds it with a free turn round the grip, the wrist stays near straight; the draw hand goes to a point, elbow by a keyed point."""
from scipy.interpolate import PchipInterpolator, CubicSpline
from motion import *
PX = 1.2 / 140.87076500163997; Y1 = np.array([0, 1., 0]); from solve_hook import HOOK
FING = .110                # fingers' hook: from the wrist along the hand
LF, LFF, RF, RFF = (ix[f'B_{s}_Finger{k}'] for s in 'LR' for k in ('1', '11'))
rx = lambda a: rv(np.radians(-np.asarray(a, float))[:, None] * [1, 0, 0]); ry = lambda a: rv(np.radians(np.asarray(a, float))[:, None] * [0, 1, 0]); rz = lambda a: rv(np.radians(np.asarray(a, float))[:, None] * [0, 0, 1])      # lean back +, roll to his left +, turn to his left +
def track(T, rows, N, sig=.8, deg=False, loop=False, ease=True, xyz=None):
    """Keys -> (N,) or (N,3) at 30 fps. px points turn into metres in Blender axes unless deg; loop: closed (T[-1] is the period, the first row is repeated by itself)."""
    t = np.arange(N) / 30; a = np.array(rows, float).reshape(len(rows), -1); T = np.asarray(T, float)
    if loop:
        q = CubicSpline(T, np.concatenate([a, a[:1]]) if len(a) == len(T) - 1 else a, bc_type='periodic')(t % T[-1]); q[:-1] = gaussian_filter1d(q[:-1], sig, axis=0, mode='wrap') if sig else q[:-1]; q[-1] = q[0]
    else:
        if ease: a = np.concatenate([a[:1], a, a[-1:]]); T = np.r_[T[0] - .1, T, T[-1] + .1]
        q = PchipInterpolator(T, a)(np.clip(t, T[0], T[-1])); g_ = gaussian_filter1d(np.concatenate([np.repeat(q[:1], 9, 0), q, np.repeat(q[-1:], 9, 0)]), sig, axis=0)[9:-9] if sig else q; w = (ss(0, .08, t) * (1 - ss(t[-1] - .08, t[-1], t)))[:, None]; q = q + (g_ - q) * w
    if deg: return q[:, 0] if q.shape[1] == 1 else q
    return q * [1, -1, 1] * PX
def trunk(N, HIP, PEL, CH, LEAN, ROLL=None, PL=.35, extra=None):
    """Pelvis and spine from turn, lean and roll in degrees. HIP: middle between the hip joints. extra: {'pel': (N,3) rotation vectors, 'chest': ..}, the donor's momentum."""
    ROLL = np.zeros(N) if ROLL is None else ROLL; R = np.zeros((N, NJ, 3, 3)); R[:] = BR; full = ry(ROLL) @ rx(LEAN) @ rz(CH); pel = ry(ROLL * .3) @ rx(LEAN * PL) @ rz(PEL)
    if extra: pel = rv(extra['pel']) @ pel; full = rv(extra['chest']) @ full
    R[:, 0] = pel
    for n, w in (('B_Spine', .3), ('B_Spine1', .65), ('B_Spine2', 1.)): R[:, ix[n]] = slerpR(pel, full, w)
    return R, HIP + np.einsum('nab,b->na', pel, Bp[0] - (Bp[ix['B_L_Thigh']] + Bp[ix['B_R_Thigh']]) / 2)
def head(R, HY, HP, HR=None):
    hd = ry(np.zeros(len(R)) if HR is None else HR) @ rx(HP) @ rz(HY); R[:, ix['B_Neck']] = slerpR(R[:, ix['B_Spine2']], hd, .5); R[:, ix['B_Head']] = R[:, ix['Jaw']] = hd
def legs(R, root, LA, RA, LK, RK, Rl, Rr, toe=None):
    p = fk(R, root); e = {}
    for s, tgt, pole in (('Lleg', LA, LK), ('Rleg', RA, RK)): e[s] = reach(R, p, s, tgt, pole - (p[:, ix[f'B_{s[0]}_Thigh']] + tgt) / 2)
    for s, q in (('L', Rl), ('R', Rr)): R[:, ix[f'B_{s}_Foot']] = R[:, ix[f'B_{s}_Toe0']] = q
    return e
def bowframe(bz, back=None): b = np.repeat(Y1[None], len(bz), 0) if back is None else unit(back); bz = unit(bz); by = unit(b - bz * (b * bz).sum(1)[:, None]); return np.stack([np.cross(by, bz), by, bz], 2)
def swivel(u, pole, sig, scale=.10):
    """Elbow direction as an angle round the line shoulder - hand, in a frame carried along with that line: where the keyed pole lies near the line it counts little, and the angle is smoothed over time."""
    n = len(u); e = np.zeros((n, 3)); a = unit(np.cross(u[0], [.3, .5, .8])); e[0] = a
    for f in range(1, n): a = minrot(u[f - 1], u[f]) @ a; a = unit(a - (a @ u[f]) * u[f]); e[f] = a
    b = np.cross(u, e); x, y = (pole * e).sum(1), (pole * b).sum(1); w = np.clip(np.hypot(x, y) / scale, .02, 1) ** 2; ph = np.unwrap(np.arctan2(y, x)); g_ = lambda q: gaussian_filter1d(q, sig, mode='nearest'); m = ph[0] + 0; q_ = g_(w * ph) / g_(w); k_ = np.arange(n); ph = q_ + (ph[0] - q_[0]) * (1 - ss(0, 8, k_)) + (ph[-1] - q_[-1]) * ss(n - 9, n - 1, k_); return e * np.cos(ph)[:, None] + b * np.sin(ph)[:, None]
def rolled(z0, z1, x, w):
    """z0 turned round x towards z1 by the share w of the angle between them: the hand rolls evenly, without the snap a blend of two far directions has."""
    a = unit(z0 - x * (z0 * x).sum(1)[:, None]); b = unit(z1 - x * (z1 * x).sum(1)[:, None]); an = np.unwrap(np.arctan2((np.cross(a, b) * x).sum(1), (a * b).sum(1))); an = an - 2 * np.pi * round(an[int(np.argmax(w))] / (2 * np.pi)); an = an * w; return a * np.cos(an)[:, None] + np.cross(x, a) * np.sin(an)[:, None]
def arms(R, root, GR, Rb, FI, EL, ELL, clav=(.22, .22), zr=None, zw=None, open_=None, wristL=.75, sig=1.8, hook=None):
    """Shoulders help towards the elbows, two-bone arms. zr, zw: direction the draw hand's thumb side is turned to, and how much. open_: 0 = fingers hooked, 1 = flat. hook: 0..1, the target lies in the crook of the draw fingers (HOOK: along, palm, thumb) instead of on the middle of the hand."""
    n = len(R); err = {}; bz, by, bx = Rb[:, :, 2], Rb[:, :, 1], Rb[:, :, 0]; ch = R[:, ix['B_Spine2']]
    for s, tgt, pole, c in (('L', GR, ELL, clav[0]), ('R', FI, EL, clav[1])):
        c = np.broadcast_to(c, n); i = ix[f'B_{s}_Clavicle']; hand = ix[f'B_{s}_Hand']; p = fk(R, root); d0 = np.einsum('nab,b->na', ch, unit(Bp[ix[f'B_{s}_UpperArm']] - Bp[i])); d1 = unit(pole - p[:, i]); R[:, i] = np.array([slerpR(np.eye(3)[None], minrot(d0[f], d1[f])[None], c[f])[0] @ ch[f] @ BR[i] for f in range(n)]); p = fk(R, root); L = GRIP if s == 'L' else FING; dirv = unit(tgt - p[:, ix[f'B_{s}_Forearm']]) if s == 'R' else -by.copy()
        if s == 'R' and hook is not None:                       # the string itself is the target: elbow from shoulder and string with forearm + hand as one part, then the hand in line with the forearm. (A loop over the hand's direction runs away when the elbow is as bent as at full draw.)
            uj, fj = ix['B_R_UpperArm'], ix['B_R_Forearm']; a0 = p[:, uj]; L1 = np.linalg.norm(Bp[fj] - Bp[uj]); L2 = np.linalg.norm(Bp[hand] - Bp[fj]); hk = np.broadcast_to(hook, n)[:, None]; o_ = np.array([L, 0, 0]) * (1 - hk) + np.array(HOOK) * hk; lv = np.linalg.norm(o_ + [L2, 0, 0], axis=1)
            D_ = np.linalg.norm(tgt - a0, axis=1); u_ = (tgt - a0) / D_[:, None]; Dc = np.clip(D_, np.abs(L1 - lv) + 1e-4, L1 + lv - 1e-4); po = pole - (a0 + tgt) / 2; po = swivel(u_, po, sig) if sig else po; w_ = unit(po - u_ * (po * u_).sum(1)[:, None]); ca = (L1 ** 2 + Dc ** 2 - lv ** 2) / (2 * L1 * Dc); E_ = a0 + u_ * (L1 * ca)[:, None] + w_ * (L1 * np.sqrt(np.maximum(1 - ca ** 2, 0)))[:, None]; tv = a0 + u_ * Dc[:, None] - E_; dirv = unit(tv)
            for _ in range(4):
                zf = R[:, fj, :, 2].copy()
                for _i in range(12): hz_ = rolled(zf, unit(zr), -dirv, zw) if _ else unit(zr); hz_ = unit(hz_ - dirv * (hz_ * dirv).sum(1)[:, None]); pal = np.cross(hz_, dirv); dirv = unit(tv - pal * o_[:, 1:2] - hz_ * o_[:, 2:3])
                tw = E_ + dirv * L2; q_ = E_ - (a0 + tw) / 2; ut = unit(tw - a0); q_ = unit(q_ - ut * (q_ * ut).sum(1)[:, None]); b_ = ss(.12, .35, np.sqrt(np.maximum(1 - ca ** 2, 0)))[:, None]; reach(R, p, s, tw, q_ * b_ + w_ * (1 - b_))          # a straight arm has no elbow to steer by: the keyed side counts
            err[s] = np.maximum(D_ - (L1 + lv), 0); fd = -R[:, fj, :, 0]
        for _ in range(0 if s == 'R' and hook is not None else 8):
            if s == 'R' and hook is not None:
                hz_ = rolled(R[:, ix['B_R_Forearm'], :, 2], unit(zr), -dirv, zw) if _ else unit(zr); hz_ = unit(hz_ - dirv * (hz_ * dirv).sum(1)[:, None]); pal = np.cross(hz_, dirv); off_ = dirv * HOOK[0] + pal * HOOK[1] + hz_ * HOOK[2]; ow = dirv * L * (1 - hook)[:, None] + off_ * hook[:, None]
            else: ow = dirv * L
            tw = tgt - ow; a0 = p[:, ix[f'B_{s}_UpperArm']]; po = pole - (a0 + tw) / 2; err[s] = reach(R, p, s, tw, swivel(unit(tw - a0), po, sig) if sig else po); fd = -R[:, ix[f'B_{s}_Forearm'], :, 0]
            if s == 'L': e = unit(fd - bz * (fd * bz).sum(1)[:, None]); a = np.clip(np.arctan2((e * bx).sum(1), (e * -by).sum(1)), -wristL, wristL); dirv = -by * np.cos(a)[:, None] + bx * np.sin(a)[:, None]
            else: dirv = unit(dirv + fd)
        x = -dirv; z = bz if s == 'L' else R[:, ix['B_R_Forearm'], :, 2]
        if s == 'R' and zr is not None: z = rolled(z, unit(zr), x, zw)
        z = unit(z - x * (z * x).sum(1)[:, None]); R[:, hand] = np.stack([x, np.cross(z, x), z], 2); err[s + ' wrist'] = np.degrees(np.arccos(np.clip((dirv * fd).sum(1), -1, 1)))
        o = np.zeros(n) if s == 'L' or open_ is None else open_; k = -1 if s == 'L' else 1; c1 = (85 if s == 'L' else 62) * (1 - o) + 8 * o; c2 = (95 if s == 'L' else 78) * (1 - o) + 12 * o; R[:, LF if s == 'L' else RF] = R[:, hand] @ rz(k * c1); R[:, LFF if s == 'L' else RFF] = R[:, hand] @ rz(k * (c1 + c2))
    return fk(R, root), err
def momentum(key, Tours, Tdonor, N, gain=1.0):
    """What the donor's hips and chest do BETWEEN our key times: his motion minus the smooth curve through his own values at the keys. {'hip': (N,3), 'pel', 'chest'}"""
    t = np.arange(N) / 30; c = load(key); td = PchipInterpolator(Tours, Tdonor)(np.clip(t, 0, Tours[-1])); R, root = sample(c, td); k = np.clip(np.round(np.asarray(Tours) * 30).astype(int), 0, N - 1); o = {}
    base = PchipInterpolator(k / 30, root[k])(np.clip(t, k[0] / 30, k[-1] / 30)); o['hip'] = gaussian_filter1d(root - base, .8, axis=0) * gain
    for nm, j in (('pel', 'B_Pelvis'), ('chest', 'B_Spine2')):
        Q = Ro.from_matrix(R[:, ix[j]]); v = (Q * Q[0].inv()).as_rotvec(); v = np.unwrap(v, axis=0); b = PchipInterpolator(k / 30, v[k])(np.clip(t, k[0] / 30, k[-1] / 30)); o[nm] = gaussian_filter1d(v - b, .8, axis=0) * gain
    for v in o.values(): v *= (ss(0, .1, t) * (1 - ss(t[-1] - .1, t[-1], t)))[:, None]
    return o
def mk(z): z = unit(z); x = np.array([1., 0, 0]); x = unit(x - (x @ z) * z); return np.stack([x, np.cross(z, x), z], 1)
def rests(n): return np.full((n, 3), np.nan)
def report(name, R, p, err):
    st = lambda j: np.linalg.norm(np.diff(p[:, ix[j]], axis=0), axis=1) * 1000; print(f"{name}: {len(R)} frames, missing reach {({k: round(float(v.max() * 1000), 1) for k, v in err.items() if 'wrist' not in k})} mm, wrists bent up to {({k[0]: int(v.max()) for k, v in err.items() if 'wrist' in k})} deg, most mm per frame: hips {st('B_Pelvis').max():.0f} chest {st('B_Neck').max():.0f} head {st('B_Head').max():.0f} bow {st('Bow').max():.0f} hand {st('B_R_Hand').max():.0f}")
