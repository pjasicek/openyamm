"""Step 1: the bare man: MakeHuman base body with the build in shape.json and the face from face_targets.json, in the bind pose (arms 40 degrees out, legs a little
apart, relaxed open hands). 1.687 m from the soles to the top of the hair-less skull minus hair; writes work/body.npz (cage V, quads F, joints, weights)."""
import json, sys
import numpy as np
from mh import *
def elf(B, W, names):
    """Slimmer than the masters, as the sprite has him: jaw and chin drawn in below high cheek bones, narrow nose, neck 8 % thinner. Ears and eyes keep their place."""
    x, y, z = B.T; o = B.copy(); arm = W[:, [i for i, n in enumerate(names) if n.startswith(('upperarm', 'clavicle', 'shoulder'))]].sum(1) if W is not None else 0 * x; q = np.linalg.norm(target('l-ear-trans-up') + target('r-ear-trans-up'), axis=1)[:NB]; ear = q / q.max()
    front = ss(.005, -.050, y); up = ss(1.462, 1.478, z); jaw = np.interp(z, [1.455, 1.468, 1.485, 1.505, 1.525, 1.545, 1.560, 1.60, 1.64], [.90, .875, .895, .92, .95, .985, .99, .975, 1.0]); a = 1 - (1 - jaw) * front * ss(1.450, 1.466, z) * (1 - ss(.02, .25, ear))
    neck = ss(1.395, 1.440, z) * ss(1.545, 1.500, z) * (1 - front * up) * ss(.120, .075, np.abs(x)); o[:, 0] = x * (a * (1 - neck) + .915 * neck); o[:, 1] = y + neck * (-.010 - y) * .075
    g = {}; ID = json.loads((P / 'scripts/face_ids.json').read_text()); [g.setdefault(k, ([], []))[j].append(int(v)) for j, d in enumerate((ID['UP'], ID['LO'])) for v, k in d.items()]; M = mirror_map()
    for u, l in g.values():                                # closed lips up to the corners, the detailed mesh too
        if u and l: a, b = o[u].mean(0), o[l].mean(0); m = (a + b) / 2; o[u] += (m - a) * [0, .5, 1]; o[l] += (m - b) * [0, .5, 1] + [0, .0004, .0005]; o[M[u]] = o[u] * [-1, 1, 1]; o[M[l]] = o[l] * [-1, 1, 1]
    n = ss(-.112, -.124, y) * ss(.030, .018, np.abs(x)) * ss(1.522, 1.532, z) * ss(1.600, 1.575, z); o[:, 0] = o[:, 0] * (1 - .20 * n); return o
def build(face=True, log=True):
    T = json.loads((P / 'scripts/shape.json').read_text()); V, F = base(); FT = P / 'scripts/face_targets.json'; ft = json.loads(FT.read_text()) if face and FT.exists() else {'targets': {}}
    for n, w in macro(T['macro']): V = V + w * target(n)
    for n, w in {**T['targets'], **ft['targets']}.items(): V = V + w * both(n)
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
    if face and 'ear_tip' in T:                             # the ears of the masters are longer than the targets reach: the upper half is drawn out to a point
        for sg, n in ((1, 'l'), (-1, 'r')): q = np.linalg.norm(target(n + '-ear-trans-up'), axis=1)[:NB]; m = q > .93 * q.max(); z = B[m, 2]; k = ss(z.min() + .35 * np.ptp(z), z.max(), B[:, 2]) ** 1.4 * ss(.80, .97, q / q.max()); w = np.abs(B[:, 0]); k = k * ss(np.quantile(w[m], .45), np.quantile(w[m], .9), w); B += k[:, None] * (np.array(T['ear_tip']) * [sg, 1, 1])
    M = mirror_map(); B = (B + B[M] * [-1, 1, 1]) / 2                                    # exactly symmetric
    B = elf(B, W, names) if face else B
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
