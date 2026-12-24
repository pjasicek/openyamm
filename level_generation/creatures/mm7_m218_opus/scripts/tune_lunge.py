"""Hill climb over the numbers of lunge.json that move the left arm (spear path, blade direction, shoulder): python tune_lunge.py <seed> <seconds> -> work/tmp/lunge_<seed>.json. The body stays."""
import sys, time, copy, contextlib, io
import lunge; from lunge import *
seed, secs = int(sys.argv[1]), float(sys.argv[2]); rng = np.random.default_rng(seed); A0 = copy.deepcopy(lunge.A); B_ = body(); face(B_[1], (X0_ := fk(B_[1], B_[2])), B_[0]); H26 = 26
def pack(a): return np.concatenate([np.ravel([v for _, v in a['up']]) / .03, np.array(a['load']) / .02, np.array(a['reach']) / .03, np.ravel([v for _, v in a['down']]) / .03, np.ravel([v for _, v in a['dir']][2:9 + 1]) / 1.5, np.ravel([v for _, v in a['shoulder']][1:5]) / 2.])
def unpack(x):
    a = copy.deepcopy(A0); i = 0
    def take(n, s): nonlocal i; v = x[i:i + n] * s; i += n; return v
    a['up'] = [[f, take(3, .03).tolist()] for f, _ in a['up']]; a['load'] = take(3, .02).tolist(); a['reach'] = take(3, .03).tolist(); a['down'] = [[f, take(3, .03).tolist()] for f, _ in a['down']]
    for k in range(2, 10): a['dir'][k][1] = take(2, 1.5).tolist()
    for k in range(1, 5): a['shoulder'][k][1] = take(2, 2.).tolist()
    a['load'][1] = A0['load'][1]; return a
def score(x, full=False):
    a = unpack(x); lunge.A.update(a); t, R, root = B_[0], B_[1].copy(), B_[2]; X = fk(R, root); G0, D0 = carry(t, R, X, .03 + 0 * t, 31. + 0 * t); G, D = path(t, G0, D0); s = track(t, a['shoulder']); ch = R[:, IX['B_Spine2']]; turn_from(R, X, IX['B_L_Clavicle'], ch @ rv(np.stack([0 * t, -np.radians(s[:, 1]), -np.radians(s[:, 0])], 1)) @ np.swapaxes(ch, 1, 2))
    al = hold('L', G, D, R, X, pin=pin(), n1=24, n2=24); g = np.degrees; f = np.arange(len(t)); up = lambda v, l, w: float(((np.maximum(np.abs(np.asarray(v)) - l, 0) / w) ** 2).sum())
    dev = g(al['dev']); blow = (f >= 25) & (f <= 27); c = up(dev[~blow], 21, 3) + up(dev[blow], 30, 4) + up(g(al['flex']), 42, 6) + up(g(al['tu']), 95, 12) + up(g(al['tw']), 90, 15) + float((np.maximum(al['short'], 0) ** 2).sum()) / 1e-5
    q = np.stack([R[:, IX[f'B_L_{n}']] for n in ('Clavicle', 'UpperArm', 'Forearm', 'Hand')], 1); w = Ro.from_matrix((q[1:] @ np.swapaxes(q[:-1], -1, -2)).reshape(-1, 3, 3)).magnitude().reshape(-1, 4); c += up(g(w), 23, 2) + .4 * up(g(np.diff(w, axis=0)), 9, 4)
    tip = G + 1.005 * D; v = np.diff(tip, axis=0) * 30; sp = np.linalg.norm(v, axis=1); off = g(np.arccos(np.clip(-D[:, 1], -1, 1))); side = g(np.arctan2(D[:, 0], -D[:, 1])); c += up(off[14:23], 14, 1) + up(off[23:32], 21, .7) + up(side[13:33], 11, .6) + up(np.maximum(.09 - tip[:, 2], 0), 0, .01) + up(np.r_[tip[26:30, 0]], .06, .02) + up(np.maximum(1.85 + tip[26:30, 1], 0), 0, .03) + up(np.r_[tip[26:30, 2] - 1.06], .05, .02)
    c += up(np.maximum(sp[np.r_[0:21, 30:46]], 0), 7.0, .4) + up(np.maximum(9.5 - sp[23:26].max(), 0), 0, .3) + up(np.maximum(.88 * sp[23:26] + v[23:26, 1], 0), 0, .2) + up(np.maximum(v[20:26, 1], 0), 0, .1) + up(tip[27:30] - tip[26], .025, .006)
    el = 180 - g(al['bend']); c += up(np.maximum(118 - el[26:30], 0), 0, 5) + up(np.maximum(52 - el, 0), 0, 5)
    dn_ = g(np.arcsin(np.clip(-D[:, 2], -1, 1))); c += up(dn_[13:24] - 7, 3, 1) + up(side[8:13], 11, .8); L_ = np.degrees(Ro.from_matrix((np.swapaxes(q[0], -1, -2) @ q[1])).as_rotvec()); L2 = np.swapaxes(q[0], -1, -2) @ q[1]; dj = g(Ro.from_matrix(np.swapaxes(L2[:-1], -1, -2) @ L2[1:]).magnitude()); c += up(dj, 28, 2) + up(np.diff(dj), 16, 2)
    c += up(np.minimum(s[14:31, 1] - 4, 0), 0, 1.5) + up(np.maximum(s[:, 1] - 20, 0), 0, 1.5) + up(np.minimum(s[:, 1], 0), 0, 1.5) + up(s[:, 0], 16, 2)      # the shoulder girdle: up with the raised arm, not down, not far to the front or back
    u = nrm(tip[26] - tip[17]); e = tip[15:27] - tip[17]; c += up(np.linalg.norm(e - (e @ u)[:, None] * u, axis=1), .02, .012)      # aim, load and thrust on one line
    hd = X[:, IX['B_Head']] + [0, 0, .06]; d = hd - G; al_ = np.clip((d * D).sum(1), -.62, 1.0); far = np.linalg.norm(d - al_[:, None] * D, axis=1); c += up(np.maximum(.255 - far[2:44], 0), 0, .012)      # head with ears and leaves
    c += .02 * float(((x - x00) ** 2).sum()); return (c, dev, off, sp, far, al) if full else c
x00 = pack(A0); best = x00.copy(); cb = score(best); t0 = time.time(); step = 1.; print(seed, 'start', round(cb, 1), flush=True); n = 0
while time.time() - t0 < secs:
    m = rng.random(len(best)) < rng.choice([.04, .1, .25]); x = best + m * rng.normal(size=len(best)) * step * rng.choice([.4, 1., 2.]); c = score(x); n += 1
    if c < cb: cb, best = c, x
print(seed, 'end', round(cb, 1), n, 'trials'); c, dev, off, sp, far, al = score(best, True); print(' wrist', dev.round()[10:36], '\n head to shaft mm', (1000 * far.min()).round(), int(far.argmin()), 'twist', np.degrees(np.abs(al['tu'])).max().round()); (P / f'work/tmp/lunge_{seed}.json').write_text(json.dumps(dict(cost=cb, A=unpack(best))))
