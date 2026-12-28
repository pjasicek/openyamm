"""Relief of the leather suit and of the skin beside it, as heights in mm along the surface normal (Claude round, 26 December 2026).
folds(p): large creases, for the game mesh and the bake mesh. fine(p): seams with piping, puckers, small creases, side strip, for the bake mesh only.
veins(p): raised veins and tendons on the bare skin, bake mesh only. p is (n,3) in mm, +Y up, +Z forward.
Every fold is one stroke with its own place, length, width and depth: no sine waves, they read as a corset or a lattice."""
import numpy as np
A = np.array

def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def g(x, s): return np.exp(-(x / s) ** 2)

# Unrolled leg: angle 0 = shin, +90 = outside, 180 = calf. Arc length in mm.
def leg(p, s):
    x, y, z = p.T; cx = s * np.interp(y, [82, 503, 923], [176, 117, 81]); cz = np.interp(y, [82, 300, 503, 780, 923], [-4, -8, 14, 0, -4])
    return np.degrees(np.arctan2((x - cx) * s, z - cz)), y
def radius(y): return np.interp(y, [100, 200, 350, 503, 700, 880], [36, 42, 55, 58, 74, 88])
def trunk(p):
    x, y, z = p.T; return np.degrees(np.arctan2(x, z + 8)), y

def polyline(u, y, pts):
    """signed distance (+ = left of the direction of travel) and place 0..1 along a polyline, in mm"""
    pts = A(pts, float); seg = np.diff(pts, axis=0); L = np.linalg.norm(seg, axis=1); at = np.r_[0, np.cumsum(L)]
    best = np.full(len(u), 1e9); sign = np.ones(len(u)); where = np.zeros(len(u))
    for k in range(len(seg)):
        dx, dy = u - pts[k, 0], y - pts[k, 1]; d = seg[k] / L[k]; t = np.clip(dx * d[0] + dy * d[1], 0, L[k])
        e = np.hypot(dx - t * d[0], dy - t * d[1]); m = e < best
        best[m] = e[m]; where[m] = (at[k] + t[m]) / at[-1]; sign[m] = np.where((d[0] * dy - d[1] * dx)[m] >= 0, 1, -1)
    return best * sign, where, at[-1]
def bend(a, b, sag, n=7):
    a, b = A(a, float), A(b, float); t = np.linspace(0, 1, n)[:, None]; m = b - a; nrm = A([-m[1], m[0]]) / (np.hypot(*m) + 1e-9)
    return a + m * t + nrm * sag * 4 * t * (1 - t)
def crease(out, u, y, a, b, sag, w, h, head=.30, tail=.62):
    """one fold: a rounded ridge with a tighter valley beside it, deepest near its start (the support), fading to its end"""
    pts = bend(a, b, sag); lo, hi = pts.min(0) - 5 * w, pts.max(0) + 5 * w
    k = np.flatnonzero((u > lo[0]) & (u < hi[0]) & (y > lo[1]) & (y < hi[1]))
    if not len(k): return
    d, t, _ = polyline(u[k], y[k], pts); fade = ss(0, head, t) * ss(1, 1 - tail, t)
    ww = w * (.65 + .5 * t); out[k] += h * fade * (g(d, ww) - .75 * g(d - 1.55 * ww, .75 * ww))

# (start angle, start height), (end angle, end height), sag, width, depth. Start = where the leather is held or squeezed.
LEG = [((-84, 812), (24, 906), 9, 8, 4.4), ((-88, 800), (2, 858), 8, 7.5, 3.8), ((-92, 786), (-22, 812), 6, 8, 2.6), ((-100, 776), (-52, 700), -8, 9, 2.8), ((-70, 742), (-14, 655), 9, 10, 2.0),   # groin fan, front
       ((-104, 806), (-172, 862), -9, 9, 4.2), ((-108, 792), (-158, 806), 7, 8, 3.2), ((-112, 772), (-168, 712), 9, 10, 2.8), ((150, 838), (196, 796), -8, 11, 2.4),                                        # under the seat
       ((60, 760), (18, 690), 7, 9, 2.2), ((112, 720), (160, 640), -8, 10, 2.4), ((-150, 676), (-108, 604), 7, 9, 2.0), ((44, 640), (4, 592), 6, 8, 2.2),                                                 # thigh, pulled lengthwise
       ((104, 552), (34, 590), -5, 7, 3.0), ((98, 522), (18, 540), 6, 6.5, 3.8), ((102, 488), (30, 466), -6, 6.5, 3.4), ((96, 462), (44, 416), 6, 8, 2.6),                                                 # knee, outside
       ((-92, 558), (-26, 592), 6, 8, 2.8), ((-98, 510), (-30, 522), -5, 6.5, 3.6), ((-94, 478), (-22, 444), -6, 7, 3.2),                                                                                  # knee, inside
       ((112, 541), (206, 566), 9, 6.5, 3.4), ((108, 516), (228, 503), 8, 6.5, 4.8), ((128, 492), (232, 470), -6, 6.5, 4.2), ((150, 466), (214, 428), -5, 8, 2.8), ((246, 536), (196, 528), 5, 6, 2.6),       # hollow of the knee
       ((70, 392), (128, 330), 7, 8, 2.2), ((-140, 372), (-84, 296), -7, 9, 2.0), ((170, 300), (222, 236), 6, 8, 2.2), ((24, 262), (76, 212), -6, 7, 2.2),                                                 # calf, long and shallow
       ((-30, 178), (74, 160), 6, 6, 2.8), ((58, 156), (188, 143), -5, 6, 3.8), ((-122, 164), (-28, 142), 5, 6, 3.4), ((26, 134), (138, 121), 5, 5.5, 3.6),                                                # ankle, no ring closes
       ((-150, 136), (-52, 119), -5, 5.5, 3.2), ((158, 176), (250, 194), 6, 7, 2.4), ((200, 118), (262, 130), 4, 5, 2.4)]
TRUNK = [((9, 1086), (47, 1121), 6, 8, 3.8), ((-8, 1080), (-52, 1108), -7, 8, 3.8), ((12, 1066), (58, 1073), -7, 8, 3.2), ((-11, 1060), (-44, 1049), -6, 9, 2.8),
         ((82, 1064), (28, 1035), 7, 9, 3.6), ((-88, 1071), (-31, 1022), -9, 9, 3.6), ((97, 1034), (44, 1003), 6, 8, 2.8), ((-95, 1031), (-52, 990), -5, 8, 3.0),
         ((90, 1092), (136, 1078), 6, 8, 3.2), ((-94, 1099), (-141, 1089), -6, 8, 3.0), ((166, 1062), (108, 1047), -6, 8.5, 4.0), ((-170, 1052), (-116, 1056), 7, 8.5, 3.8),
         ((172, 1029), (124, 1012), 5, 9, 3.0), ((-168, 1021), (-128, 1026), 6, 9, 2.8), ((94, 1150), (58, 1128), 5, 8, 2.2), ((-97, 1142), (-61, 1129), -5, 8, 2.4),
         ((104, 1128), (150, 1133), -6, 9, 2.2), ((-102, 1131), (-147, 1124), -6, 9, 2.2)]

def folds(p, seed=470):
    x, y, z = p.T; h = np.zeros(len(p)); rng = np.random.default_rng(seed)
    for s in (-1, 1):
        own = np.flatnonzero((x * s > -2) & (y < 905) & (y > 60)); a, yy = leg(p[own], s); out = np.zeros(len(own)); r = radius(yy)
        for (a0, y0), (a1, y1), sag, w, d in LEG:
            j = rng.normal(size=6)          # the two legs do not match
            a0, a1, y0, y1 = a0 + 5 * j[0], a1 + 7 * j[1], y0 + 4 * j[2], y1 + 5 * j[3]; mid = (a0 + a1) / 2; rr = radius(A([(y0 + y1) / 2]))[0]; k = np.pi / 180 * rr
            rel = (a - mid + 180) % 360 - 180; crease(out, rel * np.pi / 180 * (.5 * r + .5 * rr), yy, ((a0 - mid) * k, y0), ((a1 - mid) * k, y1), sag, w * (1 + .1 * j[4]), 1.25 * d * (1 + .13 * j[5]))
        h[own] += out * ss(905, 872, yy) * ss(60, 100, yy)
    own = np.flatnonzero((y > 965) & (y < 1200) & (abs(x) < 215)); a, yy = trunk(p[own]); out = np.zeros(len(own))
    for (a0, y0), (a1, y1), sag, w, d in TRUNK:
        mid = (a0 + a1) / 2; k = np.pi / 180 * 118; rel = (a - mid + 180) % 360 - 180; crease(out, rel * k, yy, ((a0 - mid) * k, y0), ((a1 - mid) * k, y1), sag, w, 1.2 * d)
    h[own] += out * ss(965, 990, yy); return h

# Panel seams with a gold piping, from the sprite: V from the hips to the crotch, line down the thigh, chevrons at the knee, line to the ankle, waist seam and two lines behind.
FRONT = {'v': [(141, 986), (118, 943), (86, 893), (48, 846), (4, 806)], 'thigh': [(126, 958), (110, 880), (103, 800), (104, 700), (112, 610), (122, 548)],
         'knee1': [(66, 590), (92, 556), (122, 536), (150, 556), (176, 592)], 'knee2': [(74, 486), (98, 446), (125, 424), (150, 444), (176, 482)], 'shin': [(125, 432), (133, 350), (148, 250), (164, 150), (170, 112)]}
BACK = {'waist': [(0, 984), (46, 996), (96, 992), (150, 984)], 'thigh': [(52, 994), (84, 900), (104, 800), (112, 680), (118, 566)], 'knee1': [(70, 584), (94, 552), (119, 534), (142, 552), (166, 586)],
        'knee2': [(78, 444), (102, 408), (126, 390), (150, 408), (176, 446)], 'calf': [(126, 396), (142, 290), (160, 180), (170, 118)]}
def smooth(pts, n=9):
    from scipy.interpolate import PchipInterpolator
    pts = A(pts, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; return PchipInterpolator(t, pts)(np.linspace(0, t[-1], n * (len(pts) - 1) + 1))
def seams(p, normal):
    """nearest seam: distance, place along it in mm, 0/1 presence; piping seams only"""
    x, y, z = p.T; ax = abs(x); best = np.full(len(p), 1e3); along = np.zeros(len(p)); end = np.ones(len(p))
    for table, face in ((FRONT, normal[:, 2] > -.12), (BACK, normal[:, 2] < .12)):
        for name, pts in table.items():
            q = smooth(pts); k = np.flatnonzero(face & (y > q[:, 1].min() - 25) & (y < q[:, 1].max() + 25) & (ax < q[:, 0].max() + 25))
            # Arc length: near the outline the surface turns away, so the drawn x is stretched by the normal.
            if len(k):
                d, t, L = polyline(ax[k], y[k], q); d = d / np.maximum(.45, abs(normal[k, 2]) + .12); m = abs(d) < abs(best[k]); best[k[m]] = d[m]; along[k[m]] = t[m] * L; end[k[m]] = (ss(0, 22, t * L) * ss(L, L - 22, t * L))[m]
    return best, along, end
def stripe(p):
    """signed place across the leather strip that carries the rings (mm from its middle), 1e3 where there is none"""
    x, y, z = p.T; d = z - np.interp(y, [140, 360, 540, 790], [4, 2, 18, 21]); cx = np.interp(y, [82, 503, 923], [176, 117, 81]); return np.where((abs(x) > cx + 12) & (y > 118) & (y < 850), d, 1e3)
HOOKS = [786, 683, 580, 481, 375, 271, 165]
def random_creases(p, count, seed):
    x, y, z = p.T; h = np.zeros(len(p)); rng = np.random.default_rng(seed)
    spots = [(500, 48, .30), (820, 55, .22), (140, 32, .18), (640, 110, .12), (320, 90, .18)]
    for s in (-1, 1):
        own = np.flatnonzero((x * s > -2) & (y < 905) & (y > 60)); a, yy = leg(p[own], s); r = radius(yy); out = np.zeros(len(own))
        for _ in range(count):
            m, sd, _ = spots[rng.choice(5, p=[k[2] for k in spots])]; y0 = rng.normal(m, sd * .7); a0 = rng.uniform(-180, 180); L = rng.uniform(28, 78); tilt = rng.normal(0, .55) if abs(y0 - 500) < 70 or y0 < 200 else rng.choice([-1, 1]) * rng.uniform(.35, 1.25); rr = radius(A([y0]))[0]
            rel = (a - a0 + 180) % 360 - 180; crease(out, rel * np.pi / 180 * r, yy, (-L / 2 * np.cos(tilt), y0 - L / 2 * np.sin(tilt)), (L / 2 * np.cos(tilt), y0 + L / 2 * np.sin(tilt)), rng.normal(0, 4), rng.uniform(1.8, 3.6), rng.uniform(.6, 1.9), .35, .5)
        h[own] += out * ss(905, 880, yy)
    own = np.flatnonzero((y > 900) & (y < 1270) & (abs(x) < 215)); a, yy = trunk(p[own]); out = np.zeros(len(own))
    for _ in range(int(count * .9)):
        y0 = rng.choice([rng.normal(1050, 40), rng.uniform(920, 1230)], p=[.6, .4]); a0 = rng.uniform(-180, 180); L = rng.uniform(28, 80); tilt = rng.normal(0, .5); rel = (a - a0 + 180) % 360 - 180
        crease(out, rel * np.pi / 180 * 118, yy, (-L / 2, y0 - L / 2 * tilt), (L / 2, y0 + L / 2 * tilt), rng.normal(0, 5), rng.uniform(1.8, 3.6), rng.uniform(.6, 1.8), .35, .5)
    h[own] += out * ss(900, 925, yy); return h
def fine(p, normal, leather):
    """leather: 0..1, 1 inside the suit"""
    x, y, z = p.T; ax = abs(x); d, t, end = seams(p, normal); e = abs(d); pucker = .5 + .5 * np.cos(2 * np.pi * t / 8.5 + 1.7 * np.sin(t / 23))
    h = random_creases(p, 170, 71) * ss(0, 12, e)
    h += end * (1.8 * g(e, 1.7) - 1.2 * g(e - 3.2, 1.2) + (.5 + .8 * pucker) * g(d - 6.5, 2.6) + .7 * pucker * g(d + 6, 3.2))      # piping, ditch, turned edge on one side, puckers
    q = stripe(p); w = abs(q); h += 2.6 * ss(19.5, 17, w) - 1.0 * g(w - 13.5, 1.3) - 1.4 * g(w - 21.5, 2.2)      # strip with a stitched edge
    for k in HOOKS: h += (w < 60) * (-1.6 * g(np.hypot(q, y - k + 2), 10))                                       # hollow worn under each ring
    # The lacing pulls: short creases run outwards from every stud, front and back.
    for i in range(5):
        for j, (tilt, L) in enumerate([(.42, 46), (.05, 62), (-.34, 40)]):
            u = ax - (24 + 11 * i); yy = y - (1100 + 43 * i); a, b = u * np.cos(tilt) + yy * np.sin(tilt), -u * np.sin(tilt) + yy * np.cos(tilt); L = L * (1 + .2 * np.sin(i * 7 + j * 3))
            h += (y < 1290) * 1.5 * ss(10, 20, a) * ss(L, L * .35, a) * (g(b, 2.4) - .6 * g(b - 3.8, 1.9)) * (abs(z) > 25)
    return h * leather

def veins(p, normal, joints, fine=True):
    x, y, z = p.T; ax = abs(x); h = np.zeros(len(p))
    for side, s in (('R', -1), ('L', 1)):
        sh, el, wr = [joints['B_' + side + '_' + k] for k in ('UpperArm', 'Forearm', 'Hand')]; axis = (el - sh) / np.linalg.norm(el - sh)
        out = np.cross(axis, [0, 0, 1]) * -s; out /= np.linalg.norm(out); up = np.cross(axis, out) * s; q = p - sh; t = q @ axis; a = np.degrees(np.arctan2(q @ up, q @ out))
        own = np.flatnonzero((x * s > 120) & (t > -45) & (t < 300) & (y > 1080)); r = 42 * np.pi / 180; o = np.zeros(len(own))
        for path in ([(66, -40), (52, 30), (40, 90), (52, 150), (38, 215), (46, 285)], [(40, 90), (12, 128), (6, 180), (-14, 240)], [(-58, 60), (-72, 130), (-60, 190), (-78, 270)],
                     [(-72, 130), (-104, 170), (-98, 230)], [(130, 90), (112, 160), (128, 230)]):
            d, k, _ = polyline(a[own] * r, t[own], smooth([(u * r, v) for u, v in path])); o = np.maximum(o, 1.25 * g(d, 2.6) * (1 - .45 * k))
        h[own] += o * ss(35, 95, t[own])
        # Tendons of the foot fan out to the toes, a vein crosses them.
        own = np.flatnonzero((x * s > 90) & (y < 125) & (z > 20)); o = np.zeros(len(own)); u, v = x[own] * s, z[own]
        for i, end in enumerate([146, 168, 186, 202, 217]):
            d, k, _ = polyline(u, v, [(170 + 2.5 * (i - 2), 42), ((170 + end) / 2, 105), (end, 178)]); o = np.maximum(o, 1.9 * g(d, 3.4) * ss(0, .25, k))
        for path in ([(196, 48), (188, 92), (206, 126), (200, 160)], [(188, 92), (166, 118), (158, 150)]):
            d, k, _ = polyline(u, v, smooth(path)); o += 1.1 * g(d, 2.4) * ss(0, .1, k) * ss(1, .8, k)
        h[own] += o * ss(8, 30, y[own])
    # Chest, collar and shoulder blade: thin veins, not lines ruled across the body.
    front = normal[:, 2] > .1
    for path in ([(150, 1392), (120, 1360), (96, 1338), (78, 1296)], [(120, 1360), (128, 1322), (112, 1290)], [(96, 1338), (52, 1330), (30, 1312)]):
        d, k, _ = polyline(ax, y, smooth(path)); h += front * (x * np.sign(x) > 0) * .9 * g(d, 2.2) * (1 - .6 * k)
    return h
