"""Stick skeleton with the sprite's proportions (measure.py) for motion studies: joints, bind positions, his stand, and a simple mesh. World: z up, facing -y, his left +x."""
import sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts'))
LEN = dict(uarm=.243, farm=.262, hand=.139, thigh=.411, shin=.425, foot=.198); ANK = .062; HIPW = .071; SHO = .145
u = lambda v: np.asarray(v, float) / np.linalg.norm(v)
UA0 = lambda s: u([s * .50, .10, -.86]); FA0 = lambda s: u([s * .42, -.22, -.88])
B = {'Hips': (0, .0, .865), 'Spine': (0, .018, .955), 'Spine1': (0, .012, .995), 'Spine2': (0, .010, 1.045), 'Neck': (0, -.022, 1.300), 'Head': (0, -.074, 1.432), 'Jaw': (0, -.104, 1.465)}; PAR = {'Hips': None, 'Spine': 'Hips', 'Spine1': 'Spine', 'Spine2': 'Spine1', 'Neck': 'Spine2', 'Head': 'Neck', 'Jaw': 'Head'}
for S, s in (('Left', 1), ('Right', -1)):
    B[S + 'Shoulder'] = (s * .016, -.080, 1.285); PAR[S + 'Shoulder'] = 'Spine2'; a = np.array([s * SHO, -.012, 1.262]); B[S + 'Arm'] = a; PAR[S + 'Arm'] = S + 'Shoulder'; e = a + UA0(s) * LEN['uarm']; B[S + 'ForeArm'] = e; PAR[S + 'ForeArm'] = S + 'Arm'; w = e + FA0(s) * LEN['farm']; B[S + 'Hand'] = w; PAR[S + 'Hand'] = S + 'ForeArm'
    h = np.array([s * HIPW, .0, .845]); B[S + 'UpLeg'] = h; PAR[S + 'UpLeg'] = 'Hips'; k = h + u([s * .20, -.09, -.97]) * LEN['thigh']; B[S + 'Leg'] = k; PAR[S + 'Leg'] = S + 'UpLeg'; f = k + u([s * .06, .10, -.99]) * LEN['shin']; B[S + 'Foot'] = f; PAR[S + 'Foot'] = S + 'Leg'; B[S + 'ToeBase'] = f + np.array([s * .035, -.125, -.048]); PAR[S + 'ToeBase'] = S + 'Foot'
BLADE0 = lambda s=-1: u(np.array([0, -1, 0.]) - FA0(s) * (np.array([0, -1, 0.]) @ FA0(s)))
import json as _j
SEAT, *HOLD = _j.loads((P / 'scripts/seat.json').read_text())['seat']        # degrees the hilt lies slanting across the right palm (0 = square to the fingers); the grip's middle in that hand: along the fingers, out of the palm, along the hand's width. Written by gripfit.py
SB = BLADE0() * np.cos(np.radians(SEAT)) + FA0(-1) * np.sin(np.radians(SEAT)); SE = FA0(-1) * np.cos(np.radians(SEAT)) - BLADE0() * np.sin(np.radians(SEAT))        # cutlass in the bind pose: along the blade, towards the edge
B['Sword'] = B['RightHand'] + FA0(-1) * HOLD[0] - np.cross(FA0(-1), BLADE0()) * HOLD[1] + BLADE0() * HOLD[2]; PAR['Sword'] = 'RightHand'
NAMES = list(B); IX = {n: i for i, n in enumerate(NAMES)}; PA = np.array([IX[PAR[n]] if PAR[n] else -1 for n in NAMES]); POS = np.array([np.asarray(B[n], float) for n in NAMES])
def basis(d, h): d = u(d); h = u(h - d * (h @ d)); return np.stack([d, h, np.cross(d, h)], 1)
def mesh():
    """-> parts for glbw.mesh: (V, F, material 0 bone / 1 dark / 2 eye, joint, crease)"""
    out = []
    def tube(a, b, ra, rb, j, mat=0, n=6, belly=None):
        a, b = np.asarray(a, float), np.asarray(b, float); d = u(b - a); x = u(np.cross(d, [0, 1, 0] if abs(d[1]) < .9 else [1, 0, 0])); y = np.cross(d, x); q = np.arange(n) / n * 2 * np.pi; rs = [(0, ra * .45), (.03, ra), (.14, ra * .72 if belly is None else belly), (.86, rb * .72 if belly is None else belly), (.97, rb), (1, rb * .45)]
        V = np.vstack([a + (b - a) * t + r * (np.cos(q)[:, None] * x + np.sin(q)[:, None] * y) for t, r in rs] + [a, b]); F = []
        for i in range(len(rs) - 1):
            for k in range(n): p, r = i * n + k, i * n + (k + 1) % n; F += [(p, r, p + n), (r, r + n, p + n)]
        m = len(rs) * n; F += [(m, (k + 1) % n, k) for k in range(n)] + [(m + 1, m - n + k, m - n + (k + 1) % n) for k in range(n)]; out.append((V, np.array(F), mat, IX[j], 50))
    def ball(c, r, j, mat=0, n=12, R=None):
        r = np.broadcast_to(np.asarray(r, float), 3); th = np.linspace(0, np.pi, 9)[1:-1]; ph = np.arange(n) / n * 2 * np.pi; V = [np.array([0, 0, 1.])] + [np.array([np.sin(t) * np.cos(p), np.sin(t) * np.sin(p), np.cos(t)]) for t in th for p in ph] + [np.array([0, 0, -1.])]; V = np.array(V) * r; V = (V if R is None else V @ R.T) + c; F = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
        for i in range(len(th) - 1):
            for k in range(n): p, q = 1 + i * n + k, 1 + i * n + (k + 1) % n; F += [(p, p + n, q), (q, p + n, q + n)]
        m = len(V) - 1; F += [(m, m - n + (k + 1) % n, m - n + k) for k in range(n)]; out.append((V, np.array(F), mat, IX[j], 60))
    g = lambda n: POS[IX[n]]
    ball([0, -.110, 1.482], (.061, .078, .064), 'Head'); ball([0, -.160, 1.432], (.036, .026, .040), 'Head')
    for s in (1, -1): ball([s * .026, -.180, 1.468], .0135, 'Head', 2, 8); tube([s * .047, -.100, 1.446], [s * .036, -.112, 1.392], .008, .008, 'Jaw'); tube([s * .036, -.112, 1.392], [0, -.170, 1.378], .010, .010, 'Jaw')
    ball([0, -.163, 1.404], (.026, .012, .006), 'Head', 1, 8)
    for i in range(6): t = (i + .5) / 6; ball(g('Neck') * (1 - t) + g('Head') * t + [0, .006, 0], (.017, .016, .0095), 'Neck' if t < .7 else 'Head', 0, 8)
    for i in range(12): ball([0, .012 + .022 * np.sin(np.pi * i / 11), 1.045 + i * .0225], (.016, .018, .010), 'Spine2', 0, 8)
    for i, z in enumerate((.965, .995, 1.02)): ball([0, .016, z], (.024, .020, .012), ('Spine', 'Spine1', 'Spine1')[i], 0, 8)
    tube([0, -.110, 1.275], [0, -.142, 1.150], .012, .010, 'Spine2', belly=.010)
    for s in (1, -1):
        for i in range(10):
            z = 1.268 - .0205 * i; w = np.interp(i, [0, 2, 6, 9], [.062, .094, .113, .102]); dp = np.interp(i, [0, 7, 9], [.050, .090, .088]); front = i < 8; q = np.linspace(.12, .93 if front else .62, 7) * np.pi; drop = np.interp(i, [0, 9], [.02, .062])
            p = np.array([[s * w * np.sin(t), -.050 + dp * np.cos(t) + (.016 if i < 2 else 0), z - drop * (1 - np.cos(t)) / 2 * 1.2] for t in q])
            for a, b in zip(p, p[1:]): tube(a, b, .0055, .0055, 'Spine2', 0, 4, .0055)
            if front: tube(p[-1], [0, -.112 - .0042 * i, 1.268 - .0165 * i], .0045, .0045, 'Spine2', 0, 4, .0045)
    for S, s in (('Left', 1), ('Right', -1)):
        a, e, w, h, k, f, t = (g(S + n) for n in ('Arm', 'ForeArm', 'Hand', 'UpLeg', 'Leg', 'Foot', 'ToeBase')); sh = S + 'Shoulder'; tube(g(sh), a + [-s * .012, 0, .018], .009, .009, sh, belly=.0065)
        for q0, q1 in (([s * .125, .015, 1.268], [s * .060, .052, 1.245]), ([s * .060, .052, 1.245], [s * .068, .060, 1.150]), ([s * .068, .060, 1.150], [s * .125, .015, 1.255])): tube(q0, q1, .008, .008, sh, belly=.006)
        tube(a, e, .019, .020, S + 'Arm', belly=.0088); x = basis(FA0(s), np.array([0, -1, 0.]))[:, 1]; tube(e + x * .010, w + x * .012, .012, .012, S + 'ForeArm', belly=.007); tube(e - x * .010, w - x * .010, .012, .009, S + 'ForeArm', belly=.0067)
        d = FA0(s); n = BLADE0(s)
        for i in range(4):
            o = n * (.024 - .016 * i); kn = w + d * .062 + o; tube(w + o * .5, kn, .005, .006, S + 'Hand', 0, 5, .004)
            if S == 'Left': tube(kn, kn + d * (.072 - .006 * abs(i - 1)) + np.cross(d, n) * .012, .005, .004, S + 'Hand', 0, 5, .004)
            else: c = np.cross(d, n) * s; tube(kn, kn + d * .012 - c * .028, .006, .006, S + 'Hand', 0, 5); tube(kn + d * .012 - c * .028, kn - d * .020 - c * .024, .006, .005, S + 'Hand', 0, 5)
        tube(w + n * .012, w + d * .045 + n * .045, .006, .005, S + 'Hand', 0, 5, .005)
        ball(h, .021, S + 'UpLeg', 0, 8); tr = h + [s * .040, .004, -.012]; tube(h, tr, .013, .016, S + 'UpLeg', belly=.013); tube(tr, k, .018, .034, S + 'UpLeg', belly=.0135); ball(k + [s * .006, -.036, .006], (.014, .010, .015), S + 'UpLeg', 0, 8)
        tube(k, f, .030, .018, S + 'Leg', belly=.0125); fb = [s * .028, .014, 0]; tube(k + fb + [0, 0, -.035], f + [s * .024, .010, .004], .007, .008, S + 'Leg', belly=.0035)
        ball(f + [0, .024, -.034], (.018, .024, .027), S + 'Foot', 0, 8); td = u((t - f) * [1, 1, 0]); sd = np.array([-td[1], td[0], 0])
        for i in range(5): q1 = t + sd * (i - 2) * .013; q1[2] = f[2] - ANK + .010; tube(f + td * .02 + sd * (i - 2) * .007 + [0, 0, -.022], q1, .008, .007, S + 'Foot', 0, 5, .005); q2 = q1 + td * (.062 - .006 * abs(i - 1.5)); q2[2] = f[2] - ANK + .006; tube(q1, q2, .007, .005, S + 'ToeBase', 0, 5, .005)
        il = np.array([[s * .022, .035, .945], [s * .065, .030, .968], [s * .105, -.005, .955], [s * .115, -.045, .915], [s * .075, -.020, .850], [s * .030, .030, .870]]); c = il.mean(0) + [s * .012, .022, 0]; V = np.vstack([il, c[None], c[None] + [-s * .012, -.010, 0]]); F = []
        for i in range(6): j = (i + 1) % 6; F += [(i, j, 6)[::s], (j, i, 7)[::s]]
        out.append((V, np.array(F), 0, IX['Hips'], 30)); tube([s * .070, -.018, .845], [s * .006, -.052, .815], .010, .010, 'Hips', belly=.007); tube([s * .060, .012, .840], [s * .038, .006, .785], .010, .012, 'Hips', belly=.009); tube([s * .038, .006, .785], [s * .006, -.050, .810], .010, .008, 'Hips', belly=.006)
    V = np.array([[-.038, .040, .950], [.038, .040, .950], [0, .062, .855], [0, .018, .950], [0, .070, .925]]); out.append((V, np.array([(0, 2, 4), (4, 2, 1), (0, 4, 1), (0, 3, 2), (3, 1, 2), (0, 1, 3)]), 0, IX['Hips'], 40))
    return out
