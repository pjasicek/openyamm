"""Hands as one distance field: metacarpals, tapered phalanges, knuckles, thumb ball, all melted together; the haft is cut out of the closed fist. Written once coarse (for the game, reduced in Blender by hands_low.py) and once fine (bake source).
Hand frame, millimetres: wrist at the origin, y towards the elbow, right hand x = palm side, z = thumb side. The left hand is computed in the same frame and mirrored in x."""
import os, sys
from ren import *
from scipy.spatial import cKDTree
SOCK = np.load(P / 'work/hands.npz')['socket'].astype(float)
def chain(m, ln, an):                                         # joints of one finger: lengths and running bend angles, starting straight down, bending towards the palm
    q = [np.array(m, float)]
    for l, a in zip(ln, np.radians(an)): q.append(q[-1] + l * np.array([np.sin(a), -np.cos(a), 0]))
    return np.array(q)
def grip(z, r, a, m=(0, -103)):                               # finger round the haft: knuckle, then joints at angles a and distances r from the haft's axis
    c = SOCK[:2]; return np.array([[m[0], m[1], z[0]]] + [[c[0] + q * np.cos(t), c[1] + q * np.sin(t), k] for q, t, k in zip(r, np.radians(a), z[1:])], float)
HANDS = {
 'R': dict(F=[grip((49, 49, 48, 46), (35, 31.5, 28.5), (263, 323, 380), (-1, -101)), grip((26, 26, 25.5, 25), (36, 32.5, 30), (262, 320, 378), (-3, -106)), grip((3.5, 3, 3, 3.5), (38, 35, 32.5), (263, 321, 374), (-2, -104)), grip((-18, -19, -19, -18), (38.5, 36, 34.5), (263, 317, 360), (2, -97))],
           T=np.array([[9, -30, 30], [36, -31, 51], [72, -45, 55], [94, -73, 41.]])),
 'L': dict(F=[chain((0, -103, 45), (40, 30, 22), (36, 112, 168)), chain((-2, -106, 22.5), (42, 32, 23), (38, 116, 172)), chain((-1, -103, 0), (39, 30, 22), (40, 118, 174)), chain((3, -96, -20.5), (33, 24, 19), (42, 120, 176))],      # half closed fist: four thick short fingers side by side, the thumb rests on the first two
           T=np.array([[9, -30, 30], [27, -58, 56], [37, -86, 64], [41, -110, 59.]]), r=[(14.3, 13.3, 12, 10.8), (14.6, 13.5, 12.2, 11), (14, 13, 11.7, 10.6), (12.6, 11.5, 10.2, 9.3)], rt=(18, 15, 13.8, 11.6))}
RAD = [(12.6, 11.4, 9.9, 8.6), (13, 11.8, 10.2, 8.9), (12.4, 11.2, 9.7, 8.5), (11.2, 9.9, 8.6, 7.6)]; RT = (17, 13.6, 12.4, 10.2)
def radii(S): h = HANDS[S]; return h.get('r', RAD), h.get('rt', RT)
def cone(p, a, b, ra, rb):
    d = b - a; h = np.clip((p - a) @ d / (d @ d), 0, 1); return np.linalg.norm(p - a - h[..., None] * d, axis=-1) - (ra + (rb - ra) * h)
def blob(p, c, r): q = np.linalg.norm((p - c) / r, axis=-1); return (q - 1) * min(r) * .9
def su(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)       # smooth union
E = lambda t: np.exp(-t * t)
GRAIN = np.random.default_rng(7).normal(size=(9, 3)); GRAIN *= (2 * np.pi / np.linspace(3.2, 7.5, 9) / np.linalg.norm(GRAIN, axis=1))[:, None]   # fine uneven skin, no regular waves
class Haft:
    """the haft as a smooth round bar: centre and radius of the club's section, height by height"""
    def __init__(s):
        v = geom(G('', CLUB))[0][:, [0, 2, 1]] * [1, -1, 1] * 1000 + SOCK; z = np.arange(v[:, 2].min() + 12, 141, 6.); c = []; s.end = v[:, 2].min()
        for q in z: m = np.abs(v[:, 2] - q) < 13; g = np.exp(-((v[m, 2] - q) / 6) ** 2); o = (v[m, :2].max(0) + v[m, :2].min(0)) / 2; r = np.hypot(*(v[m, :2] - o).T); k = r > .6 * r.max(); c.append([*o, (r[k] * g[k]).sum() / g[k].sum()])
        s.z = z; s.c = np.array(c); print('haft', s.c[::6].round(1).tolist())
    def __call__(s, p): x, y, r = (np.interp(p[..., 2], s.z, s.c[:, i]) for i in range(3)); return np.maximum(np.hypot(p[..., 0] - x, p[..., 1] - y) - r, s.end - p[..., 2])
def field(S, p, fine=False):
    h = HANDS[S]; d = 1e3; RAD, RT = radii(S)
    for i, (q, r) in enumerate(zip(h['F'], RAD)):              # back of the hand: one bone per finger, its tendon a ridge towards the knuckle
        w = np.array([-1.5, -4, (17, 7, -4, -13)[i]]); a = cone(p, w, q[0] + [0, 5, 0], 18, r[0] + 1.2); d = su(d, a, 9) if i else a
        d = su(d, cone(p, w + [-15.5, -14, 0], q[0] + [-r[0] + .2, 9, 0], 1.4, 3.0), 5)
    d = su(d, np.linalg.norm(p * [1.18, 0, .92] - [0, 0, 2.5], axis=-1) - 24, 12) if False else su(d, wrist(p), 14)
    d = su(d, blob(p, np.array([17, -52, 30.]), (17, 34, 19)), 10); d = su(d, blob(p, np.array([13, -58, -12.]), (17, 36, 17)), 10); d = su(d, blob(p, np.array([9, -94, 14.]), (13, 13, 38)), 8)
    fing = []
    for i, (q, r) in enumerate(zip(h['F'], RAD)):
        a = np.minimum.reduce([1e3 + 0 * d] + [cone(p, q[j], q[j + 1], r[j] * (.985 if j else 1.), r[j + 1]) for j in range(3)])
        for j, (b, o) in enumerate(((3.2, 0), (2.0, 0), (1.1, 0))):  # knuckles stand out on the back of each joint
            u = unit(q[j + 1] - q[j]); v = unit(q[j] - (q[j - 1] if j else [q[0][0], 0, q[0][2]])); e = unit(v - u); a = su(a, np.linalg.norm(p - q[j] - e * b * .9, axis=-1) - r[j] * (1.0 if j else 1.02), 4)
        fing.append((a, q, r))
    t = h['T']; a = np.minimum.reduce([cone(p, t[j], t[j + 1], RT[j], RT[j + 1]) for j in range(3)]); a = su(a, np.linalg.norm(p - t[1] - [2, 4, 4], axis=-1) - 13.2, 6); a = su(a, np.linalg.norm(p - t[2] - [2, 3, 2], axis=-1) - 12.2, 5); web = su(d, a, 13)
    out = web
    for i, (a, q, r) in enumerate(fing): out = np.where((p[..., 1] > q[0][1] - 16) & (p[..., 0] < 24), su(out, a, 7.5), np.minimum(out, a))
    if fine:
        for q, r in [(q, r) for _, q, r in fing] + [(t, RT)]:
            u = unit(q[3] - q[2]); prev = unit(q[2] - q[1]); e = unit(prev - (prev @ u) * u); side = np.cross(u, e); c = q[3] + e * (r[3] * .78) - u * 1.5; x = p - c; a, b, k = x @ u, x @ side, x @ e       # nail plate: a groove round it, the plate itself flat
            R_ = np.sqrt((a / 8.2) ** 2 + (b / (r[3] * .74)) ** 2); out = out + .75 * E((R_ - 1) / .13) * (k > -3) * (k < 6) - .35 * (R_ < .9) * (k > -2) * (k < 5)
            for j in (1, 2):
                v = unit(q[j + 1] - q[j]); z = (p - q[j]) @ v; out = out + .55 * sum(E((z - o) / .75) for o in (-3.2, 0, 3.4)) * E(np.maximum(np.linalg.norm(p - q[j], axis=-1) - r[j], 0) / 4) * (np.abs(z) < 7)
        x, y, z = np.moveaxis(p, -1, 0); out = out + .010 * sum(np.sin(p @ k + i) for i, k in enumerate(GRAIN)) + .5 * sum(E((y + 9 + .12 * z - o) / 1.1) for o in (0, 5.5)) * E((x + 4) / 40)
    return -su(-out, HAFT(p) - .35, 4.5) if S == 'R' else out                  # the hollow round the haft has rounded lips
def wrist(p):
    q = p - [0, 0, 2.5]; r = np.sqrt((q[..., 0] / 20.5) ** 2 + (q[..., 2] / 27) ** 2); return np.maximum((r - 1) * 20.5, np.abs(p[..., 1] - 11) - 17)
def nets(f, h):                                                # naive surface nets: one vertex per crossed cell
    s = f < 0; c = np.stack(np.meshgrid([0, 1], [0, 1], [0, 1], indexing='ij'), -1).reshape(-1, 3); n = np.array(f.shape) - 1; sg = sum(s[a:a + n[0], b:b + n[1], d:d + n[2]].astype('i1') for a, b, d in c); cells = np.argwhere((sg > 0) & (sg < 8)); idx = np.full(n, -1); idx[tuple(cells.T)] = np.arange(len(cells)); acc = np.zeros((len(cells), 3)); m = np.zeros(len(cells))
    for i in range(8):
        for j in range(i + 1, 8):
            if np.abs(c[i] - c[j]).sum() != 1: continue
            a = f[tuple((cells + c[i]).T)]; b = f[tuple((cells + c[j]).T)]; k = (a < 0) != (b < 0); t = a[k] / (a[k] - b[k]); acc[k] += c[i] + t[:, None] * (c[j] - c[i]); m[k] += 1
    v = (cells + acc / m[:, None]) * h; F = []
    for ax in range(3):
        o = np.eye(3, dtype=int)[ax]; u, w = np.eye(3, dtype=int)[(ax + 1) % 3], np.eye(3, dtype=int)[(ax + 2) % 3]; a = s; b = np.roll(s, -1, ax); e = np.argwhere(a != b); e = e[(e[:, ax] < n[ax]) & (e[:, (ax + 1) % 3] > 0) & (e[:, (ax + 2) % 3] > 0) & (e[:, (ax + 1) % 3] < n[(ax + 1) % 3]) & (e[:, (ax + 2) % 3] < n[(ax + 2) % 3])]; q = np.stack([idx[tuple((e - k).T)] for k in (0 * u, u, u + w, w)], 1); fl = s[tuple(e.T)]; q = np.where(fl[:, None], q, q[:, ::-1]); F += [q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
    F = np.vstack(F); assert (F >= 0).all(); a, b, d = v[F].transpose(1, 0, 2); 
    if np.einsum('ij,ij->i', a, np.cross(b, d)).sum() < 0: F = F[:, ::-1]
    return v, F
def build(S, h, fine):
    lo, hi = np.array([-34, -172, -46.]), np.array([116, 34, 82.]); n = ((hi - lo) / h).astype(int); ax = [lo[k] + h * np.arange(n[k]) for k in range(3)]; f = np.concatenate([field(S, np.stack(np.meshgrid(b, ax[1], ax[2], indexing='ij'), -1), fine) for b in np.array_split(ax[0], 12)]); v, F = nets(f, h); v += lo
    for _ in range(2):                                         # onto the surface
        g = np.stack([field(S, v + d, fine) - field(S, v - d, fine) for d in np.eye(3) * .4], 1) / .8; v = v - np.clip(field(S, v, fine), -1, 1)[:, None] * unit(g) * .7
    return v, F
def joints(S): h = HANDS[S]; return np.vstack([q[:3] for q in h['F']] + [h['T'][:3]])
def bind(S, p):                                               # (n,16) weights: 0 = hand, then three per digit; soft over a joint
    h = HANDS[S]; Q = h['F'] + [h['T']]; R_ = radii(S)[0] + [radii(S)[1]]; D_ = np.stack([np.min([cone(p, q[j], q[j + 1], r[j], r[j + 1]) for j in range(3)], 0) for q, r in zip(Q, R_)], 1); k = D_.argmin(1); w = np.zeros((len(p), 16))
    for i, q in enumerate(Q):
        m = k == i; x = p[m]; s = [ (x - q[j]) @ unit(unit(q[j + 1] - q[j]) + (unit(q[j] - q[j - 1]) if j else unit(q[1] - q[0]) * 0 + unit(q[1] - q[0]))) for j in range(3)]; soft = [9 if i < 4 else 16, 6, 5]; a = [np.clip(.5 + z / (2 * o), 0, 1) for z, o in zip(s, soft)]; near = np.clip(1.5 - D_[m, i] / 8, 0, 1); a0 = a[0] * near; w[m, 0] = 1 - a0; w[m, 1 + 3 * i] = a0 * (1 - a[1]); w[m, 2 + 3 * i] = a0 * a[1] * (1 - a[2]); w[m, 3 + 3 * i] = a0 * a[1] * a[2]
    return w
if __name__ == '__main__':
    only = os.environ.get('HANDS', 'RL'); HAFT = Haft() if 'R' in only else None; out = {k: x for k, x in np.load(W / 'hands_sdf.npz').items() if k != 'socket'} if only != 'RL' else {}      # HANDS=L: the right hand (its grip was fitted to an earlier club file) stays as it is
    for S in only:
        for key, h, fine in (('low', 1.7, False), ('high', .8, True)):
            v, F = build(S, h, fine); out[f'{S}{key}_w'] = bind(S, v).astype('f'); j = joints(S)
            if S == 'L': v = v * [-1, 1, 1]; F = F[:, ::-1]; j = j * [-1, 1, 1]
            out[f'{S}{key}_v'] = v.astype('f'); out[f'{S}{key}_f'] = F.astype('i'); out[f'{S}j'] = j; print(S, key, len(v), len(F), v.min(0).round(1), v.max(0).round(1))
    np.savez(W / 'hands_sdf.npz', socket=SOCK, **out)
