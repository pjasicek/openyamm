"""Step 1: the bare woman: MakeHuman base body with the build in shape.json and the face from face_targets.json, in the bind pose (arms 40 degrees out, legs a little
apart, relaxed open hands), crown of the skull at shape.json's height; writes work/body.npz (cage V, quads F, joints, weights)."""
import json, sys
import numpy as np
from mh import *
# the mouth as shares of its half width: height of the upper and the lower border over and under the closing line, mm; then the rings of the cage between line (0) and border (1): share, and how far they stand out, mm
LX = [0, .13, .30, .52, .76, 1.]; LU = [7.6, 8.4, 9.3, 7.4, 3.9, .7]; LL = [7.7, 7.8, 7.8, 7.0, 4.6, .5]; SEAM = [.5, .1, -.5, -.3, .2, .3]
RU, PU = [0, .30, .62, .88, 1.0, 1.20], [0, 2.3, 3.6, 4.1, 3.9, 3.2]; RL, PL = [0, .25, .55, .83, 1.0, 1.25], [0, 1.9, 3.0, 2.4, .2, -3.4]
def woman(B, eye):
    """What the targets do not reach: lips closed up to the corners, full, with a bow and a clear border, and almond eyes that run out a little to the side."""
    o = B.copy(); ID = json.loads((P / 'scripts/face_ids.json').read_text()); L = [np.array(q) for q in ID['LIP']]; M = mirror_map(); g = {}; [g.setdefault(k, ([], []))[j].append(int(v)) for j, d in enumerate((ID['UP'], ID['LO'])) for v, k in d.items()]
    for u, l in g.values():
        if u and l: a, b = o[u].mean(0), o[l].mean(0); m = (a + b) / 2; o[u] += (m - a) * [0, .5, 1]; o[l] += (m - b) * [0, .5, 1] + [0, .0004, .0005]
    s = L[0][10:]; xc = o[L[0][5:11], 0].mean(); mm = .001; yb = np.polyfit(o[s, 0] ** 2, o[s, 1], 2); zb = o[s, 2].mean()
    for k, r in enumerate(L):
        up = np.arange(20) >= 9; x = o[r, 0]; q = np.clip(x / xc, 0, 1); env = (1 - q ** 2) ** .75; w = (1 - ss(.86, 1., q)) * (.75 if k == 5 else 1); sm = np.interp(q, LX, SEAM)
        z = zb - sm * mm + np.where(up, RU[k] * np.interp(q, LX, LU), -RL[k] * np.interp(q, LX, LL)) * mm; y = np.polyval(yb, x ** 2) - np.where(up, PU[k], PL[k]) * mm * env; w = w * (1 if k else (up | (q < .9)))
        z = z + (0 if k else np.where(up, 0, .0004)); y = y + (0 if k else np.where(up, 0, .0004)); o[r, 2] += w * (z - o[r, 2]); o[r, 1] += w * (y - o[r, 1])
    d = o[:, [0, 2]] - eye[[0, 2]]; f = np.exp(-(np.linalg.norm(d * [1, 1.25], axis=1) / .0225) ** 4) * (o[:, 1] < eye[1] + .004) * ss(.006, .016, o[:, 0]); r = np.linalg.norm(o - eye, axis=1); p = o.copy(); p[:, 0] += f * d[:, 0] * .13; p[:, 2] -= f * np.maximum(d[:, 1], 0) * .16; on = np.unique(np.concatenate([ID['LID'][0], ID['LID'][1], ID['LID'][2]])); q = p[on] - eye; q = q * (r[on] / np.linalg.norm(q, axis=1))[:, None]; p[on] = eye + q; o = p
    # a calm look: the upper lid lies over the top of the iris (a fifth of the opening lower), the outer corner a trace higher, and the lid has an edge
    d = (o - eye) * 1000; r = np.linalg.norm(o - eye, axis=1); near = (o[:, 1] < eye[1] + .004) * ss(.006, .012, o[:, 0]); up = ss(-2.6, .6, d[:, 2]) * ss(11.5, 5.2, d[:, 2]); p = o.copy(); p[:, 2] += .001 * near * (-2.2 * up * np.maximum(1 - (d[:, 0] / 15.5) ** 2, 0) ** .8 + .7 * ss(3, 14, d[:, 0]) * np.exp(-(np.hypot(d[:, 0] - 14, d[:, 2]) / 8) ** 2))
    q = p[on] - eye; q = q * (r[on] / np.linalg.norm(q, axis=1))[:, None]; p[on] = eye + q
    for k, h in ((1, .0006), (2, .0004)): i = np.array(ID['LID'][k]); u = ss(-1.5, 1., d[i, 2]) * ss(17, 13, np.abs(d[i, 0])); p[i] += unit(p[i] - eye) * (h * u)[:, None]
    o = p
    half = B[:, 0] > 1e-6; o[M[half]] = o[half] * [-1, 1, 1]; return o
def build(face=True, log=True):
    T = json.loads((P / 'scripts/shape.json').read_text()); FT = P / 'scripts/face_targets.json'; ft = json.loads(FT.read_text()) if face and FT.exists() else {'targets': {}}
    V, F = shaped(T, ft['targets'])
    J, par = joints(V); names, W = weights(); S = Pose(J, par); q = T['pose']
    for s, k in (('.L', 1), ('.R', -1)):
        ua, fa, lg = (np.radians(q[x]) for x in ('upper', 'lower', 'leg'))
        S.aim('upperarm01' + s, 'lowerarm01' + s, (k * np.sin(ua), .03, -np.cos(ua))); S.aim('lowerarm01' + s, 'wrist' + s, (k * np.sin(fa), -.20, -np.cos(fa)))
        S.aim('upperleg01' + s, 'lowerleg01' + s, (k * np.sin(lg), -.02, -np.cos(lg))); S.aim('lowerleg01' + s, 'foot' + s, (k * np.sin(lg * .8), .05, -np.cos(lg * .8)))
        S.aim('wrist' + s, 'finger3-1' + s, (k * np.sin(fa * .9), -.17, -np.cos(fa * .9)))
        w = S.at('wrist' + s); K = {f: S.at(f'finger{f}-1' + s) for f in range(2, 6)}; along = unit(np.mean(list(K.values()), 0) - w); ax = K[2] - K[5]; ax = unit(ax - along * (ax @ along)); pn = np.cross(along, ax); pn *= np.sign(pn @ (S.at('finger1-3' + s, 1) - w)) or 1; sg = 1 if np.cross(ax, along) @ pn > 0 else -1
        for f, c in {2: (8, 10, 7), 3: (11, 12, 8), 4: (14, 14, 9), 5: (16, 16, 9)}.items(): [S.turn(f'finger{f}-{j}{s}', rot(ax, np.radians(d * sg))) for j, d in zip((1, 2, 3), c)]
    B = S.skin(V[:NB], names, W); J = {n: np.array([S.at(n), S.at(n, 1)]) for n in J}; lo = B[:, 2].min(); K = T['crown'] / (B[:, 2].max() - lo); fix = lambda a: (np.asarray(a) - [0, 0, lo]) * K
    B = fix(B); J = {n: fix(a) for n, a in J.items()}; c = B[(np.abs(B[:, 2] - .95) < .05)][:, 1]; dy = -(c.min() + c.max()) / 2; B[:, 1] += dy; J = {n: a + [0, dy, 0] for n, a in J.items()}
    if 'head' in T:                                        # the sprite's head is a little larger than nature's
        c = np.array([0, -.005, J['head'][0][2] - .06]); big = lambda X: X + (X - c) * ((T['head'] - 1) * ss(c[2] - .02, c[2] + .05, X[:, 2]))[:, None]; h0 = B[:, 2].max(); B = big(B); J = {n: big(a) for n, a in J.items()}; k = h0 / B[:, 2].max(); B, J = B * k, {n: a * k for n, a in J.items()}
    M = mirror_map(); B = (B + B[M] * [-1, 1, 1]) / 2                                    # exactly symmetric
    B = woman(B, J['eye.L'][0]) if face else B
    if log: print('scale', round(K, 3), 'size', np.ptp(B, 0).round(3))
    return B, F, J, names, W
if __name__ == '__main__':
    B, F, J, names, W = build(); np.savez_compressed(P / 'work/body.npz', V=B, F=F, jn=np.array(list(J)), jp=np.array(list(J.values())), names=np.array(names), W=W)
    for n in ('head', 'neck01', 'eye.L', 'clavicle.L', 'upperarm01.L', 'lowerarm01.L', 'wrist.L', 'finger3-3.L', 'upperleg01.L', 'lowerleg01.L', 'foot.L', 'spine05', 'spine03', 'spine01'): print(n, J[n][0].round(3))
    for z in (1.45, 1.40, 1.3, 1.2, 1.1, 1.0, .95, .85, .7, .5, .35, .1):
        s = B[(np.abs(B[:, 2] - z) < .007) & (np.abs(B[:, 0]) < .24)]; print(z, 'width', np.ptp(s[:, 0]).round(3), 'depth', np.ptp(s[np.abs(s[:, 0]) < .10][:, 1]).round(3) if (np.abs(s[:, 0]) < .10).any() else '')
    if 'pic' in sys.argv:
        import fast
        S1, F1 = subdivide(NB, F.tolist()); v = S1 @ B; f = tris(F1); col = np.tile([.42, .40, .39], (len(f), 1)); fast.save([[fast.draw(v, f, col, az, 0, (0, 0, .86), 1.8, 900, 1) [:, 150:750] for az in (0, 40, 90, 180)]], P / 'work/clay/body.png')
        h = B[:, 2].max(); fast.save([[fast.draw(v, f, col, az, 0, (0, -.02, h - .14), .34, 700, 1) for az in (0, 40, 90)]], P / 'work/clay/body_head.png')
