"""Step 3: her whole skin with rig weights: Skin(level) gives the fitted cage (level 0) or its Catmull-Clark refinement (1, 2) with bones and muscles laid on as strokes, so that the
game mesh and the detailed mesh agree."""
import json
from mh import *
import body, face, fast, joints as RIG
swap = [RIG.ix[n.replace('_L_', '_#_').replace('_R_', '_L_').replace('_#_', '_R_')] if ('_L_' in n or '_R_' in n) else i for i, n in enumerate(RIG.NM)]
# strokes: view (f front, b back, n face, measured from the eye), line (x, z), height mm (minus = groove), half width mm
S = [('f', [(.014, 1.398), (.040, 1.412), (.085, 1.424), (.130, 1.430)], 2.6, 5.5), ('f', [(.040, 1.434), (.085, 1.446)], -2.0, 8), ('f', [(.035, 1.392), (.080, 1.402)], -1.0, 8), ('f', [(0, 1.402), (0, 1.396)], -2.4, 6.5),
     ('f', [(.012, 1.412), (.026, 1.446), (.044, 1.492)], 1.7, 6), ('f', [(0, 1.375), (0, 1.330), (0, 1.27), (0, 1.17)], -1.4, 7), ('f', [(.020, 1.37), (.024, 1.33)], .8, 10),
     ('f', [(0, 1.150), (0, 1.092)], -1.5, 6.5), ('f', [(0, 1.062), (0, .985)], -1.0, 7), ('f', [(0, 1.0785), (0, 1.0745)], -4.6, 4.2), ('f', [(.052, 1.150), (.056, 1.080), (.044, 1.000)], -1.7, 9), ('f', [(.026, 1.130), (.028, 1.060)], .9, 14), ('f', [(.092, 1.085), (.104, 1.040), (.092, 1.000)], 1.7, 13), ('f', [(.082, 1.160), (.064, 1.186)], 1.2, 9),
     ('b', [(0, 1.170), (0, 1.080), (0, 1.010)], -2.4, 9), ('b', [(.030, 1.160), (.032, 1.080), (.030, 1.020)], 1.8, 13), ('b', [(.032, 1.004), (.033, 1.000)], -2.0, 6),
     ('f', [(.176, 1.402), (.196, 1.362), (.207, 1.330)], 5.6, 14), ('f', [(.150, 1.412), (.160, 1.372), (.176, 1.335), (.198, 1.302)], -3.0, 6.5), ('b', [(.166, 1.398), (.182, 1.345), (.206, 1.298)], -2.6, 7), ('f', [(.196, 1.296), (.222, 1.262), (.246, 1.222)], 2.2, 11), ('f', [(.206, 1.330), (.224, 1.296)], -1.5, 6), ('b', [(.206, 1.330), (.236, 1.270), (.252, 1.232)], 1.8, 12), ('b', [(.184, 1.392), (.203, 1.345)], 5.0, 14), ('b', [(.275, 1.158), (.280, 1.148)], 2.6, 7), ('f', [(.262, 1.180), (.272, 1.150)], -1.2, 6),
     ('f', [(.292, 1.140), (.318, 1.080)], 1.2, 9), ('b', [(.300, 1.120), (.326, 1.050)], 1.0, 9),
     ('f', [(.193, .205), (.196, .130)], 1.2, 6), ('b', [(.194, .150), (.196, .095)], 1.6, 5), ('b', [(.180, .110), (.182, .085)], -1.6, 5), ('b', [(.210, .110), (.210, .085)], -1.6, 5),
     ('n', [(.016, .0078), (.027, .0092), (.039, .0072)], -.7, 1.5), ('n', [(0, -.0470), (0, -.0420)], -.3, 2.0), ('n', [(.017, -.0400), (.0235, -.0480)], -.35, 2.6), ('n', [(.0305, -.0610), (.0330, -.0660)], -.4, 2.6), ('n', [(0, -.0705), (.006, -.0700)], -.4, 3.0)]
# the sprite's upper arms are slim and smooth (review of STOP B): deltoid, biceps, triceps and the furrows between them only as a hint
S = [(v, p, h * (.38 if v in 'fb' and min(q[0] for q in p) >= .145 and min(q[1] for q in p) > 1.12 else 1.), w * (1.25 if v in 'fb' and min(q[0] for q in p) >= .145 and min(q[1] for q in p) > 1.12 else 1.)) for v, p, h, w in S]
def figure(X, arm):
    """what the native side view shows and the first body lacked (trunk.py): a full seat, a hollow small of the back, a deeper bust; the skin of the trunk only"""
    from scipy.interpolate import PchipInterpolator as PC
    x, y, z = np.abs(X[:, 0]), X[:, 1], X[:, 2]; w = ss(.45, .10, arm); mm = .001; bk = ss(.005, .055, y); fr = ss(-.030, -.085, y); o = X.copy()
    seat = PC([.70, .80, .845, .895, .945, .995, 1.04, 1.09, 1.18, 1.27, 1.35, 1.41, 1.6], [0, 0, 11, 29, 30, 15, 2, -2, 0, 4, 6, 0, 0])(np.clip(z, .70, 1.6)); lat = np.where(z < 1.02, .35 + .65 * ss(.004, .035, x) * ss(.185, .120, x), 1)
    o[:, 1] += mm * w * bk * seat * lat; bust = PC([.80, .88, .96, 1.05, 1.17, 1.215, 1.262, 1.315, 1.385, 1.6], [0, -3, -2, 0, 0, -7, -26, -17, 0, 0])(np.clip(z, .80, 1.6)); o[:, 1] += mm * w * fr * bust * ss(0, .030, x); o[:, 0] *= 1 + w * .045 * np.exp(-((z - .935) / .055) ** 2); return o
def lay(V, f, EZ):
    o = []
    for vw, p, h, w in S:
        p = np.array(p, float) + ([0, EZ] if vw == 'n' else [0, 0]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(2, int(s[-1] / .003) + 1); u = np.linspace(0, s[-1], n); q = np.c_[np.interp(u, s, p[:, 0]), np.interp(u, s, p[:, 1])]; z0 = 0 * u; O, D = (np.c_[q[:, 0], z0 + 1, q[:, 1]], [0, -1., 0]) if vw == 'b' else (np.c_[q[:, 0], z0 - 1, q[:, 1]], [0, 1., 0]); t = fast.cast(O, np.tile(D, (n, 1)), V, f, far=False); g = np.isfinite(t)
        if not g.any(): print('stroke missed', vw, p.tolist()); continue
        o.append((O[g] + np.array(D) * t[g][:, None], h * .001, w * .001))
    return o
def shape(V, N, L):
    from scipy.spatial import cKDTree
    d = np.zeros(len(V)); m = V * [-1, 1, 1]
    for p, h, w in L:
        mid = np.abs(p[:, 0]).max() < .002
        for X in ((V,) if mid else (V, m)): q = cKDTree(p).query(X, distance_upper_bound=3.2 * w)[0]; g = np.isfinite(q); d[g] += h * np.exp(-.5 * (q[g] / w) ** 2)
    return V + N * d[:, None]
def rig_weights(X, W, names, F):
    ix = RIG.ix; B = np.zeros((NB, len(ix))); [np.add.at(B, (slice(None), ix[body.jmap(n)]), W[:, i]) for i, n in enumerate(names)]; z = X[:, 2]; e = np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)]); e = np.vstack([e, e[:, ::-1]]); A = sp.csr_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(NB, NB)); A.data[:] = 1; A = sp.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
    tr = [ix[n] for n in ('B_Pelvis', 'B_Spine', 'B_Spine1')]; u = B[:, tr].sum(1) * ss(.93, 1.01, z); ch, hp = ss(1.038, 1.17, z), ss(1.13, 1.010, z); k = ss(.93, 1.01, z)[:, None]; B[:, tr] = B[:, tr] * (1 - k) + k * np.c_[(1 - ch) * hp, (1 - ch) * (1 - hp), ch] * B[:, tr].sum(1)[:, None]
    for s, sg in (('L', 1), ('R', -1)):                    # armpit, breast and shoulder run into each other over a wide strip
        c = np.array([.150 * sg, .012, 1.330]); d = np.linalg.norm(X - c, axis=1); f = ss(.125, .055, d)[:, None]; cl = ix[f'B_{s}_Clavicle']; mv = B[:, ix['B_Spine1']] * .45 * ss(.13, .05, d); B[:, ix['B_Spine1']] -= mv; B[:, cl] += mv
        for _ in range(30): B = B * (1 - .6 * f) + (A @ B) * .6 * f
        # the elbow bends over a hand's breadth
        c = RIG.pos[ix[f'B_{s}_Forearm']]; f = ss(.075, .030, np.linalg.norm(X - c, axis=1))[:, None]
        for _ in range(6): B = B * (1 - .5 * f) + (A @ B) * .5 * f
        c = RIG.pos[ix[f'B_{s}_Calf']]; f = ss(.12, .050, np.linalg.norm(X - c, axis=1))[:, None]
        for _ in range(8): B = B * (1 - .5 * f) + (A @ B) * .5 * f
    f = ss(.130, .040, np.linalg.norm((X - [0, -.01, .840]) * [.7, .8, 1], axis=1))[:, None]
    for _ in range(16): B = B * (1 - .6 * f) + (A @ B) * .6 * f
    for s in 'LR':
        i = lambda n: ix[f'B_{s}_{n}']; a, b, c = (RIG.pos[i(n)] for n in ('UpperArm', 'Forearm', 'Hand')); t = (X - a) @ (b - a) / ((b - a) @ (b - a)); r = ss(.78, .18, t); mv = B[:, i('UpperArm')] * r; B[:, i('UpperArm')] -= mv; B[:, i('UpperArmTwist')] += mv; t = (X - b) @ (c - b) / ((c - b) @ (c - b)); r = ss(.20, .82, t); mv = B[:, i('Forearm')] * r; B[:, i('Forearm')] -= mv; B[:, i('ForearmTwist')] += mv
        for h, p, q in (('Elbow', 'UpperArm', 'Forearm'), ('Radius', 'Forearm', 'ForearmTwist')): m = np.minimum(B[:, i(p)], B[:, i(q)]); B[:, i(p)] -= m; B[:, i(q)] -= m; B[:, i(h)] += 2 * m
    return four(B)
def four(W): i = np.argsort(-W, 1)[:, 4:]; W = W.copy(); np.put_along_axis(W, i, 0, 1); W[W < .012] = 0; return W / W.sum(1)[:, None]
class Skin:
    def __init__(s, level=0, strokes=True):
        T = json.loads((P / 'scripts/cr/shape.json').read_text()); V, F, J, names, W = body.fitted(T); s.J = J; s.eye = J['eye.L'][0]; s.C = face.finish(V, s.eye); s.CF = F; s.names = names; s.M = mirror_map(); RW = rig_weights(s.C, W, names, F); RW = .5 * (RW + RW[s.M][:, swap]); s.cw = four(RW); s.mhw = W
        import dress; ar_ = W[:, [i for i, n in enumerate(names) if n.startswith(('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal'))]].sum(1); s.C = figure(s.C, ar_); Z = s.C[:, 2]; C2 = dress.membrane(s.C, F, (Z > 1.150) & (Z < 1.395) & (s.C[:, 1] < -.045) & (W[:, [i for i, n in enumerate(names) if n.startswith(('upperarm', 'lowerarm'))]].sum(1) < .05)); k = .80 * ss(.075, .035, np.abs(s.C[:, 0])); s.body = s.C.copy(); s.C = s.C + (C2 - s.C) * k[:, None]
        X, FF, WW, G = s.C, F, s.cw, W; B_ = s.body
        S2, F2 = subdivide(NB, F.tolist()); v2 = S2 @ s.C; L = lay(v2, tris(F2), s.eye[2]) if strokes else []; s.strokes = L
        for _ in range(level): Sx, F_ = subdivide(len(X), FF.tolist()); X, WW, G, FF, B_ = Sx @ X, Sx @ WW, Sx @ G, F_, Sx @ B_
        s.X = shape(X, normals(X, FF), L) if L else X; s.F = FF; s.W = four(WW) if level else WW; s.G = G; s.N = normals(s.X, FF); s.B = shape(B_, normals(B_, FF), L) if L else B_
    def of(s, *k): return s.G[:, [i for i, n in enumerate(s.names) if n.startswith(k)]].sum(1)
if __name__ == '__main__':
    import sys; K = Skin(1); f = tris(K.F); np.savez_compressed(P / 'work/cr/body.npz', V=K.C, F=K.CF, W=K.mhw, names=np.array(K.names)); from headpic import colours, eyes; S2, F2 = subdivide(len(K.X), K.F.tolist()); v = S2 @ K.X; f = tris(F2); c = np.full((len(f), 3), .42)
    fast.save([[fast.draw(v, f, c, a, 0, (0, 0, 1.25), .62, 800, 2) for a in (0, -45, 180)], [fast.draw(v, f, c, a, 0, (.0, 0, .30), .75, 800, 2) for a in (0, -90, 180)]], P / 'work/tmp/skin.png')
    fast.save([[fast.draw(v, f, c, a, e, (.385, -.02, .89), .24, 800, 2) for a, e in ((0, 0), (90, 0), (-90, 0), (180, 0))]], P / 'work/tmp/skin_hand.png')
