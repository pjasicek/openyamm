"""The Lord's light lines (panel round 2, point 10): third channel of the region mask. Only skin C has a ramp for it (compose.py), the engine ignores the channel for A and B.
ridge(which, R, near, pn, nor) -> 0..1 per texel: a narrow line along upper arm, ulna and radius on the side that faces the player, knuckles, some tooth faces; on the cutlass the front of the guard, the bevel and the edge."""
import json, numpy as np
from scipy import ndimage
import sets
from rig import J, JI, JX, P
T = json.loads((P / 'scripts/tune.json').read_text())['ridge']; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); U = lambda v: v / np.linalg.norm(v)
def front():
    """direction to the player in the bind pose of every joint: Standing twice (free arm: almost only Standing), the raised and the low hand of Attack once each"""
    import clips, export
    c = clips.clips(['Standing', 'Attack']); d = np.zeros((len(J), 3))
    for k, i, w in (('Standing', 0, 2), ('Attack', 5, 1), ('Attack', 22, 1)): R, p = export.full(k, c[k]); d += (np.where([n.startswith('Left') for n in J], w if k == 'Attack' else 8, w))[:, None] * np.einsum('jba,b->ja', R[i], [0, -.85, .53])
    return d / np.linalg.norm(d, axis=1)[:, None]
def ridge(which, R, near, pn, nor):
    X = R['pos'][near].astype('f8'); o = np.zeros(pn.shape); wob = np.random.default_rng(5)
    if which == 'Body':
        D = front(); B = dict(Humerus='Arm', Ulna='ForeArm', Radius='Radius')
        for S, side in (('R', 'Right'), ('L', 'Left')):
            for n, j in B.items():
                e = pn == f'{n}.{S}'; x = X[e]; d = D[JI[side + j]]; m = x.mean(0); ax = np.linalg.svd((x - m)[::97], full_matrices=False)[2][0]; u = (x - m) @ ax; lo, hi = np.percentile(u, [.5, 99.5]); u = (u - lo) / (hi - lo); g = np.linspace(0, 1, 25)
                ce = np.array([[np.ptp(x[abs(u - q) < .03][:, k]) / 2 + x[abs(u - q) < .03][:, k].min() for k in range(3)] for q in g]); ce = ndimage.gaussian_filter1d(ce, 1., axis=0); c = np.stack([np.interp(u, g, ce[:, k]) for k in range(3)], 1); f = U(d - (d @ ax) * ax); s = np.cross(ax, f); r = x - c
                a = np.interp(u, np.linspace(0, 1, 13), ndimage.gaussian_filter1d(wob.normal(size=13), 1.)) * .0012; w = T['width'][n] * (1 + np.interp(u, np.linspace(0, 1, 17), wob.normal(size=17)) * .16)
                o[e] = (1 - ss(w * .5, w * .5 + .0012, abs(r @ s - a))) * (r @ f > 0) * ss(.03, .14, u) * ss(.03, .14, 1 - u) * (.86 + .14 * np.interp(u, np.linspace(0, 1, 23), wob.uniform(-1, 1, 23)))
            hand = np.any([np.char.startswith(pn, k) for k in ('Meta', 'Finger')], 0) & np.char.endswith(pn, '.' + S) & ~np.char.startswith(pn, 'Meta.toe'); f = D[JI[side + 'Hand']]
            for k, w in T['knuckles'].items():
                q = X[hand] - JX[JI[side + 'Hand' + k]]; o[hand] = np.maximum(o[hand], w * (1 - ss(.0055, .0085, np.linalg.norm(q, axis=1))) * ss(-.1, .3, nor[hand] @ f))
    if which == 'Head':
        te = np.char.startswith(pn, 'Teeth'); x = X[te]; k = np.zeros(len(x))
        for a, b, w in T['teeth']: k = np.maximum(k, w * ss(a, a + .0006, x[:, 0]) * (1 - ss(b - .0006, b, x[:, 0])))
        o[te] = k * ss(.35, .8, -nor[te][:, 1])
    if which == 'Sword':
        import cutlass as C
        K = (X[..., 1] / C.K) + 119.2; b, e = C.Z(C.bk(np.clip(K, 131, 224))), C.Z(C.eg(np.clip(K, 131, 224))); w = (X[..., 2] - b) / np.where(abs(e - b) < 1e-4, -1e-4, e - b); bl = pn == 'blade'
        o = np.where(bl, np.maximum(ss(.56, .60, w) * (1 - ss(.66, .72, w)), .8 * ss(.93, .97, w)) * ss(131, 136, K), o); gu = pn == 'guard'; d = [U(np.array([s * .55, .75, .1])) for s in (1, -1)]; o = np.where(gu, np.max([ss(.86, .97, nor @ q) for q in d], 0), o)
    return o
