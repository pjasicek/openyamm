"""reshape.py [freeze]: the proportions of the STOP B review, on the accepted build (work/rig_b1.npz, work/frozen_b1, work/high/posed_b1.npz): only vertices, normals and joints move; topology, weights, UVs, bake and paint stay.
Head with helmet, crest and neck guard larger about the neck joint and higher; breastplate, back plate and shoulders narrower, fading out at the waist; shoulders sloping, arms unchanged in length and shape; the mail sleeve's
corner at the shoulder rounded; the knees lower at the same leg length; the circlet's prongs thicker, the middle pair tallest, out of a raised centre piece. Writes work/rig.npz (workshop) and the detail mesh; after clips.py `reshape.py freeze` writes work/frozen from both."""
import sys; from pathlib import Path; import numpy as np
from scipy.spatial.transform import Rotation as Ro
P = Path(__file__).resolve().parents[1]; W = P / 'work'; MX, DZ = np.diag([-1., 1, 1]), np.diag([1., 1, -1])
HEAD, UP, FWD = 1.12, .019, .004                           # size of the head, how much higher, how far back again (metres)
NARROW, SLOPE = .10, .032                                  # chest and shoulders across; how far the shoulders' ends sink
NK = np.array([0, -.031, 1.456]); SHX, SHZ = .214, 1.376   # neck joint, shoulder joint
HEADP = ('Eye', 'Dome', 'Band', 'Prongs', 'Cheek', 'Guard', 'Rail', 'Crest', 'Beard', 'Moustache', 'HelmRivets'); ARMP = ('Forearm', 'Hand')
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def head(v): return NK + (v - NK) * HEAD + [0, FWD, UP]
def chest(v):
    f = ss(1.02, 1.24, v[:, 2]); o = v.copy(); o[:, 0] *= 1 - NARROW * f; o[:, 2] -= SLOPE * ss(1.16, 1.44, v[:, 2]) * ss(.050, .180, np.abs(v[:, 0])); return o
ARM = (chest(np.array([[SHX, 0, SHZ]])) - [[SHX, 0, SHZ]])[0]
def arm(v): return v + ARM * np.c_[np.sign(v[:, 0]), np.ones((len(v), 2))]
CX, CZ, CY = np.array([.099, .152, .200, .233, .256, .275, .297, .319, .339, .352, .390]), np.array([1.335, 1.337, 1.333, 1.323, 1.311, 1.291, 1.261, 1.229, 1.202, 1.183, 1.117]), -.016
def sleeve(v):
    a = np.abs(v[:, 0]); c = np.c_[np.zeros(len(v)), np.full(len(v), CY), np.interp(a, CX, CZ)]; d = (v - c) * [0, 1, 1]; u = d[:, 2] / np.maximum(np.linalg.norm(d, axis=1), 1e-6); g_ = lambda c, w: np.exp(-((a - c) / w) ** 2); k = (.21 * g_(.246, .020) + .11 * g_(.293, .022)) * ss(-.1, .9, u); v = v - np.c_[np.sign(v[:, 0]) * .007 * g_(.293, .022) * ss(-.1, .9, u), d[:, 1] * k * .6, d[:, 2] * k]      # the square corner on top of the shoulder
    t = ss(.12, .235, np.abs(v[:, 0]))[:, None]; return chest(v) * (1 - t) + arm(v) * t
def collar(v): k = ss(1.394, 1.470, v[:, 2])[:, None]; c = np.array([0, -.038, 0]); return v + (v - c) * [1, 1, 0] * k * .10 + [0, 0, UP * .85] * k
def tuck(v, hw):                                           # the neck's skin stays inside the mail collar down to its lower edge: the sloping shoulders no longer cover it there (neck.py)
    c = np.array([0, -.038, 0]); f = np.interp(v[:, 2], [1.405, 1.415, 1.430, 1.443, 1.458, 1.475], [.74, .74, .78, .85, .92, 1.]); f = 1 - (1 - f) * (1 - ss(.45, .80, hw)); o = np.where((v[:, 2] < 1.475)[:, None], c * [1, 1, 0] + (v - c) * np.c_[f, f, np.ones(len(v))], v); o[:, 2] -= .015 * ss(-.056, -.043, v[:, 1]) * (1 - ss(1.474, 1.492, v[:, 2])) * (1 - ss(.42, .70, hw)); return o      # and at the sides and the nape its open edge goes down into the collar
PR = {}                                                    # prongs: (side, middle or outer) -> path of the three rings and the tip, (x, y, z) at rest before the head grows, and the rings' thickness
MID = np.array([[.0125, -.1755, 1.588], [.0215, -.1810, 1.6075], [.0350, -.1845, 1.6300], [.0480, -.1840, 1.6520], [.0525, -.1810, 1.6665]]); OUT = np.array([[.0500, -.1580, 1.588], [.0600, -.1600, 1.6030], [.0690, -.1590, 1.6190], [.0750, -.1560, 1.6340], [.0765, -.1530, 1.6440]]); TH = dict(m=(2.0, 2.0, 2.1, 1.9), o=(1.7, 1.75, 1.8, 1.6))
def prongs(v):
    o = v.copy()
    if len(v) != 84: return v
    for i in range(4):
        q = v[i * 21:i * 21 + 21]; s = np.sign(q[:, 0].mean()); m = np.abs(q[0, 0]) < .035; path = (MID if m else OUT) * [s, 1, 1]; old = np.array([q[r * 5:r * 5 + 5].mean(0) for r in range(4)] + [q[20]])
        for r in range(4):
            t0, t1 = (x[min(r + 1, 4)] - x[max(r - 1, 0)] for x in (old, path)); t0, t1 = t0 / np.linalg.norm(t0), t1 / np.linalg.norm(t1); c = np.cross(t0, t1); l = np.linalg.norm(c); M = np.eye(3) if l < 1e-9 else Ro.from_rotvec(c / l * np.arctan2(l, t0 @ t1)).as_matrix(); o[i * 21 + r * 5:i * 21 + r * 5 + 5] = path[r] + (q[r * 5:r * 5 + 5] - old[r]) @ M.T * TH['m' if m else 'o'][r]
        o[i * 21 + 20] = path[4]
    return o
def band(v): k = ss(.036, .0, np.abs(v[:, 0])) * (v[:, 1] < -.15); o = v.copy(); o[:, 2] += k * .017 * ss(1.580, 1.596, v[:, 2]); o[:, 1] -= k * .0045 * ss(1.578, 1.590, v[:, 2]); return o
KNEE, KIN = .045, .0043                                   # how much lower the knee sits, and the way along the leg inwards or outwards
def leg(v): k = ss(.10, .40, v[:, 2]) * (1 - ss(.64, .93, v[:, 2])); o = v.copy(); o[:, 2] -= KNEE * k; o[:, 0] += np.sign(v[:, 0]) * KIN * k; return o
def shape(v, name, hw=None):
    """v of part name (rest) -> new places; hw: share of the head in the weights, for the skin."""
    v = np.asarray(v, float); b = name.split('.')[0]
    if b == 'Prongs': v = prongs(v)
    if b == 'Band': v = band(v)
    if b in HEADP: return head(v)
    if b == 'Skin': v = tuck(v, hw); return v + hw[:, None] * (head(v) - v) + (1 - hw[:, None]) * (collar(v) - v)
    if b == 'Collar': return collar(v)
    if b in ('Cuirass', 'Waist', 'Belly', 'Lace'): return chest(v)
    if b == 'Sleeve': return sleeve(v)
    if b in ARMP: return arm(v)
    if b in ('Legs', 'Knee', 'Ring', 'Boot'): return leg(v)
    if b == 'Sole': o = v.copy(); o[:, 2] += .0075 * (v[:, 2] > .0185) * ss(-.205, -.155, v[:, 1]); return o      # its upper edge reaches into the boot: daylight showed under the heel
    return v
def headshare(w, names): return w[:, names.index('B_Head')] + .55 * w[:, names.index('B_Neck')]
def allparts(v, part, parts, w, names):
    o = np.array(v, float); h = headshare(w, names)
    for i, n in enumerate(parts): k = part == i; o[k] = shape(o[k], str(n), h[k])
    return o
def joints(pos, names):
    o = np.array(pos, float); sword = names.index('Sword')
    for i, n in enumerate(names):
        q = o[i:i + 1]
        if n == 'B_Head': o[i] = head(q)[0]
        elif n == 'B_Neck': o[i] += [0, 0, UP * .5]
        elif n.endswith(('Knee', 'Calf')): o[i] = leg(q)[0]
        elif n.endswith('Clavicle'): o[i] = chest(q)[0]
        elif i == sword or any(x in n for x in ('UpperArm', 'Elbow', 'Forearm', 'Hand', 'Finger')): o[i] = arm(q)[0]
    return o
def vnorm(v, f): n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); o = np.zeros_like(v); [np.add.at(o, f[:, k], n) for k in range(3)]; return o / np.maximum(np.linalg.norm(o, axis=1), 1e-14)[:, None]
def turn(n, a, b):                                         # n turned as the surface turned: from the old smooth normal a to the new one b
    c = np.cross(a, b); s = np.linalg.norm(c, axis=1); r = Ro.from_rotvec(c * (np.arctan2(s, (a * b).sum(1)) / np.maximum(s, 1e-12))[:, None]); return r.apply(n)
if __name__ == '__main__':
    if sys.argv[1:] == ['freeze']:                         # workshop rig and clips, mirrored (as freeze.py), UVs and triangles of the first freeze
        F0, F = W / 'frozen_b1', W / 'frozen'; g = dict(np.load(F0 / 'rig.npz')); names = [str(x) for x in g['names']]; v0 = g['v'].astype(float); v1 = allparts(v0, g['part'], g['parts'], g['w'], names); a, b = vnorm(v0, g['f']), vnorm(v1, g['f']); g['n'] = turn(g['n'], a, b); g['v'] = v1; g['pos'] = joints(g['pos'], names); np.savez(F / 'rig.npz', **g)
        w = np.load(W / 'rig.npz'); assert np.abs(w['v'] @ MX - v1).max() < 1e-6 and np.abs(w['pos'] @ MX - g['pos']).max() < 1e-6, 'work/rig.npz is not the reshaped one'
        c = dict(np.load(W / 'clips.npz')); np.savez_compressed(F / 'clips.npz', **{k: MX @ x @ DZ if k.endswith('|R') else x @ MX if k.endswith('|p') else x for k, x in c.items()})
        for s in ('Body', 'Head'): q = dict(np.load(F0 / f'geo_{s}.npz')); ri = q['ri']; n = turn(q['n'].reshape(-1, 3).astype(float), a[ri.ravel()], b[ri.ravel()]); q['n0'] = q['n']; q['n'] = (n / np.linalg.norm(n, axis=1)[:, None]).reshape(q['n'].shape); q['v'] = v1.astype(q['v'].dtype); np.savez(F / f'geo_{s}.npz', **q); print(s, 'normals turned, degrees', np.degrees(np.arccos(np.clip((n * q['n0'].reshape(-1, 3)).sum(1), -1, 1))).max().round(1))
    else:
        g = dict(np.load(W / 'rig_b1.npz')); names = [str(x) for x in g['names']]; v0 = g['v'].astype(float); v1 = allparts(v0, g['part'], g['parts'], g['w'], names); g['n'] = turn(g['n'], vnorm(v0, g['f']), vnorm(v1, g['f'])); g['v'] = v1; p0 = g['pos'].copy(); g['pos'] = joints(p0, names)
        for s in 'LR': d = arm(p0[[names.index(f'B_{s}_Hand')]])[0] - p0[names.index(f'B_{s}_Hand')]; h = g[f'hand{s}'].copy(); h[0] += d; g[f'hand{s}'] = h; g[f'tips{s}'] = g[f'tips{s}'] + d
        np.savez_compressed(W / 'rig.npz', **g); d = dict(np.load(W / 'high/posed_b1.npz')); hw = np.zeros(len(d['v'])); [np.add(hw, d['w'][:, k] * ((d['j'][:, k] == names.index('B_Head')) + .55 * (d['j'][:, k] == names.index('B_Neck'))), out=hw) for k in range(4)]; vp = np.zeros(len(d['v']), int); vp[d['f'][:, 0]] = d['n']; [vp.__setitem__(d['f'][:, k][d['f'][:, k] >= 0], d['n'][d['f'][:, k] >= 0]) for k in range(1, 4)]; o = d['v'].astype(float)
        for i, n in enumerate(d['names']): k = vp == i; o[k] = shape(o[k], str(n), hw[k])
        d['v'] = o.astype('f4'); np.savez(W / 'high/posed.npz', **d); print('arm moves', ARM.round(4), 'shoulder', g['pos'][names.index('B_L_UpperArm')].round(3), 'head', g['pos'][names.index('B_Head')].round(3), 'height at rest', v0[:, 2].max().round(3), '->', v1[:, 2].max().round(3))
