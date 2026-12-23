"""Eyelids as loops, one shape for the detailed head (head.py) and the game mesh (low.py): an almond rim on the ball, a lid with thickness, a
crease, then the skin round the socket. Runs inside those scripts; bm holds the skin with the socket region still closed or cut."""
import math
import numpy as np
from mathutils import Vector
EX, EZL = .0335, 1.1585                                    # middle of the opening (his left eye; mirrored for the right)
HW, HU, HL, TILT = .0127, .0023, .0036, .0020              # half width, upper and lower height, outer corner higher than the inner one
BR_, BC = .0155, np.array([.0335, -.1080 + .0155, 1.1592]) # ball: radius and centre
AX, AU, AL = .0180, .0098, .0104                           # the region that is rebuilt
IRIS, PUPIL = .0061, .0027
def inside(c, k, f=1.0): x, z = (c[0] * k - EX) / AX, c[2] - EZL; return c[1] < -.055 and x * x + (z / (AU if z > 0 else AL)) ** 2 < f * f
def angle(c, k): z = c[2] - EZL; return math.atan2(z / (AU if z > 0 else AL), (c[0] * k - EX) / AX) % (2 * math.pi)      # 0 = outer corner, 90 degrees = top
def edge(phi): return np.array([EX + AX * math.cos(phi), EZL + (AU if math.sin(phi) > 0 else AL) * math.sin(phi)])
def ball(x, z): return BC[1] - math.sqrt(BR_ ** 2 - min(math.hypot(x - BC[0], z - BC[2]), .0151) ** 2)
def rimxz(phi):
    s, c = math.sin(phi), math.cos(phi); up = s > 0; h = (HU if up else -HL) * abs(s) ** (.85 if up else 1.0); return np.array([EX + HW * c, EZL + TILT * c + h * (1 + (-.16 if up else .14) * c)])      # the upper lid is highest towards the nose, the lower one sags outwards
KEYS = (0, .11, .40, .66, 1.0)
def lid(phi, t, yb, sink=0.0):
    """Point of the lid at the angle phi and t = 0 (rim on the ball) .. 1 (skin round the socket, depth yb). His left side."""
    s = math.sin(phi); up = s > 0; a = rimxz(phi); b = edge(phi); tap = .40 + .60 * abs(s); out = a * (1 - t) + b * t; q = lambda u: a * (1 - u) + b * u; d0 = ball(*q(0)) + sink; d1 = ball(*q(.11)) - (.0021 if up else .0017) * tap; d2 = ball(*q(.40)) - (.0027 if up else .0021) * tap
    d3 = min(ball(*q(.66)), .55 * ball(*q(.66)) + .45 * yb) - (.0004 if up else .0012) * tap; return np.array([out[0], np.interp(t, KEYS, (d0, d1, d2, d3, yb)), out[1]])
def loop(bm, k):
    """Boundary points of the cut round the eye, in order of their angle."""
    return sorted({v for v in bm.verts if v.is_boundary and inside(v.co, k, 1.35)}, key=lambda v: angle(v.co, k))
def patch(bm, k, vs, ts, sink=0.0, smooth=0):
    """Rings from the boundary points vs in to the rim; ts runs from the rim out, without 1."""
    phi = [angle(v.co, k) for v in vs]
    if len(vs) < 20:                                       # few points: two of them are the corners of the eye
        phi[int(np.argmin([min(p, 2 * math.pi - p) for p in phi]))] = 0.0; phi[int(np.argmin([abs(p - math.pi) for p in phi]))] = math.pi
    G = np.array([[lid(p, t, v.co.y, sink) for p, v in zip(phi, vs)] for t in ts])
    for _ in range(smooth): G[2:-1, :, 1] = .25 * G[1:-2, :, 1] + .5 * G[2:-1, :, 1] + .25 * G[3:, :, 1]
    R = [[bm.verts.new(Vector((q[0] * k, q[1], q[2]))) for q in row] for row in G] + [vs]; n = len(vs); fs = []
    for a, b in zip(R, R[1:]):
        for i in range(n): j = (i + 1) % n; f = (a[i], b[i], b[j], a[j]); fs.append(bm.faces.new(f if k < 0 else f[::-1]))
    bm.normal_update()
    if sum(f.normal.y * f.calc_area() for f in fs) > 0: [f.normal_flip() for f in fs]
    return R, fs
def eyeball(k, rings, S):
    """Front cap of the ball as rings; returns points, faces and the material of every face (0 white, 1 iris, 2 pupil)."""
    v = [BC * [k, 1, 1] - [0, BR_, 0]]; f, m = [], []
    for r in rings: v += [np.array([(BC[0] + math.cos(a) * r) * k, BC[1] - math.sqrt(BR_ ** 2 - r * r), BC[2] - .0004 + math.sin(a) * r]) for a in np.linspace(0, 2 * math.pi, S, endpoint=False)]
    for i in range(S): f.append((0, 1 + i, 1 + (i + 1) % S)); m.append(2)
    for j, r in enumerate(rings[1:]):
        for i in range(S): a, b = 1 + j * S, 1 + (j + 1) * S; f.append((a + i, b + i, b + (i + 1) % S, a + (i + 1) % S)); m.append(2 if r <= PUPIL + 1e-6 else 1 if r <= IRIS + 1e-6 else 0)
    return np.array(v), f if k > 0 else [x[::-1] for x in f], m
