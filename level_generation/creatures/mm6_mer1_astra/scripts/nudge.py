"""Final review 2: small moves of finished parts, the same smooth field on game mesh and detailed mesh, so triangles and UVs stay. Used by assemble.py. Units: metres for parts, millimetres for hands.
Points 6 (buckle under the belly), 15 (neckline lower in the middle, thicker trim, dent under the chin), 18 (boots, left sleeve), 4 (wrists)."""
import numpy as np
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); g = lambda x, c, w: np.exp(-((x - c) / w) ** 2)
RING = {}
def neckline(q): return -(11. * g(q[:, 0], 0, 62) + 4. * np.exp(-np.abs(q[:, 0]) / 16.)) * ss(-q[:, 1], 45, 85) * ss(q[:, 2], 1325, 1412)
def moved(name, v, low):
    q = v * 1000; x, y, z = q.T; q = q.copy()
    if name in ('Doublet', 'Binding', 'Collar'):
        dz = neckline(q)
        if name == 'Binding':
            if low: b = q.reshape(6, 28, 3); RING['c'] = b.mean(0)
            c = RING['c']; a = np.arctan2(c[:, 0], -c[:, 1]); o = np.argsort(a); C_ = np.stack([np.interp(np.arctan2(x, -y), a[o], c[o, i], period=2 * np.pi) for i in range(3)], 1); q += (q - C_) * np.array([.18, .18, .22])
        q[:, 2] += dz
        if name == 'Doublet': q[:, 0] += 7. * g(z, 1222, 42) * ss(x, 285, 335)
    elif name == 'Face': q[:, 1] -= 4.5 * g(z, 1503, 8.5) * g(x, 0, 24) * ss(-y, 85, 110)
    elif name == 'Buckle': q[:, 2] = np.interp(z, [840, 851, 860, 885, 889, 897, 903, 945], [835, 846, 854, 869.5, 872.5, 880, 881, 883.5])
    elif name.endswith('Boot'):
        s = np.sign(np.median(x)); zz = np.linspace(0, 700, 71)
        if low: o = np.argsort(z); RING[name] = [np.interp(zz, z[o], np.convolve(np.pad(q[o, i], 10, 'edge'), np.ones(21) / 21, 'valid')) for i in (0, 1)]
        cx, cy = (np.interp(z, zz, k) for k in RING[name]); k = .135 * g(z, 198, 34); q[:, 0] += (x - cx) * -(k + .13 * g(z, 88, 20)); q[:, 1] += (y - cy) * -k
    return q / 1000
def part(name, p):
    if name not in ('Doublet', 'Binding', 'Collar', 'Face', 'Buckle', 'R_Boot', 'L_Boot'): return p
    lv = moved(name, p.lv, True); return type('P', (), dict(lv=lv, v=moved(name, p.v, False), f=p.f, lf=p.lf, m=p.m, lm=p.lm))
def palm(side, v, w, bk, hand):                            # wrist 47 mm from the front against 72 in the sprite: thicker under the cuff, back of the hand only below it, so that the grip stays
    s = 1 if side == 'R' else -1; q = np.array(v, float) - hand; x, y, z = q.T; own = sum(w[:, i] for i, k in enumerate(bk) if 'Finger' not in k and 'Thumb' not in k); c = np.interp(z, [-60, -20, 0, 20, 45], [5, 3, 1.5, 3, 6]) * s; t = (x - c) * s
    up = ss(z, -34, -8) * (1 - .75 * ss(z, 12, 48)); dn = ss(z, -95, -40) * (1 - ss(z, -34, -8)); q[:, 0] += s * own * (t * .27 * up + np.minimum(t, 0) * .34 * dn); cy = np.interp(z, [-40, 0, 45], [-4, -5, 14]); q[:, 1] += own * (y - cy) * .10 * up; return q + hand
