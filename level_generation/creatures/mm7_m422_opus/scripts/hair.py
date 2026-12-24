"""Step 1c: the hair: a short, close, slightly wavy cap combed back from a low point over the forehead, the ear half covered at its top, sideburns, down to
the nape. A thin cap whose edge lies in the skin (surface) and overlapping wavy locks as own ridges on it (LOCKS); detailed mesh and game mesh are the same
functions with more or fewer rows. Writes work/hair.blend/.npz."""
exec(open(__file__.replace('hair.py', 'helpers.py')).read())
EZ = J['eye.L'][0][2]; H = take('head', ['Skin']); sk = H['Skin']; SB = BVHTree.FromPolygons([v.co[:] for v in sk.data.vertices], [p.vertices[:] for p in sk.data.polygons]); C0 = np.array([0, -.040, EZ + .014])
AZ = [0, 7, 17, 30, 42, 52, 60, 66, 71, 76, 81, 86, 92, 99, 106, 113, 121, 133, 150, 165, 180]
HZ = [.0490, .0520, .0575, .0610, .0590, .0525, .0400, .0160, -.0130, -.0200, -.0120, .0020, .0105, .0130, .0090, -.0060, -.0270, -.0480, -.0600, -.0650, -.0660]      # hairline over the eyes
def hairline(a):                                           # as on the sprite: one low point in the middle of the forehead, higher corners at the temples
    d = np.degrees(np.asarray(a)); g = np.abs(d); return np.interp(g, AZ, HZ) - .0105 * np.exp(-((d + 4) / 6.5) ** 2) - .0060 * np.exp(-((d - 9) / 4.5) ** 2)
def skull(d):                                              # the bare skin along a ray; ears are bridged by the smaller of the neighbours
    h_ = SB.ray_cast(Vector(C0 + d * .30), Vector(-d)); return .1 if h_[0] is None else float((np.array(h_[0]) - C0) @ d)
NA, NE = 180, 60; aa = np.linspace(-np.pi, np.pi, NA, endpoint=False); ee = np.linspace(-1.35, np.pi / 2, NE); R0 = np.array([[skull(np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)])) for a in aa] for e in ee])
from numpy.lib.stride_tricks import sliding_window_view as sw
def ears(R):                                               # an ear sticks out of the row of radii round it: a wide running minimum takes it off
    Q = np.pad(R, ((0, 0), (12, 12)), mode='wrap'); lo = sw(Q, 25, axis=1).min(2); Q2 = np.pad(lo, ((0, 0), (12, 12)), mode='wrap'); op = sw(Q2, 25, axis=1).max(2); k = np.abs(np.degrees(aa)); m = (k > 72) & (k < 128); m2 = (ee > -.75) & (ee < .35); o = R.copy(); o[np.ix_(m2, m)] = np.minimum(R, op)[np.ix_(m2, m)]; return o
RS = ears(R0); print('ear taken off, mm', (1000 * (R0 - RS)).max().round(1))
for _ in range(3): RS = (RS + np.roll(RS, 1, 1) + np.roll(RS, -1, 1)) / 3
def rs(a, e):
    x = (np.asarray(a) + np.pi) / (2 * np.pi) * NA; y = np.clip((np.asarray(e) + 1.35) / (np.pi / 2 + 1.35) * (NE - 1), 0, NE - 1.001); i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, w = x - i, y - j; g = lambda p, q: RS[p, q % NA]; return (g(j, i) * (1 - u) + g(j, i + 1) * u) * (1 - w) + (g(j + 1, i) * (1 - u) + g(j + 1, i + 1) * u) * w
def pt(a, e, r): return C0 + np.stack([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)], -1) * np.asarray(r)[..., None]
def e0(a):                                                 # elevation at which the skin has the hairline's height
    return up_to(a, hairline(a) + EZ)
def up_to(a, z):
    e = np.zeros_like(a)
    for _ in range(30): e = np.arcsin(np.clip((z - C0[2]) / rs(a, e), -.98, .98)) * .6 + e * .4
    return e
def surface(A, T, relief=1.0):
    """A: azimuths (n), T: 0 at the hairline .. 1 at the crown (m). Rows from hairline to the crown, which lies at the back of the head's top."""
    E0 = e0(A); a, t = np.meshgrid(A, T); dg = np.degrees(np.abs(a)); e = E0[None] + (np.pi / 2 - .02 - E0[None]) * t; sg = np.sign(a) + (a == 0)
    d = np.stack([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)], -1); w_ = .50 * ss(.15, 1, t); d = np.stack([d[..., 0], d[..., 1] * np.cos(w_) + d[..., 2] * np.sin(w_), -d[..., 1] * np.sin(w_) + d[..., 2] * np.cos(w_)], -1); a2, e2 = np.arctan2(d[..., 0], -d[..., 1]), np.arcsin(np.clip(d[..., 2], -1, 1)); base = rs(a2, e2)
    th = np.maximum(-.0012 + .0105 * ss(0, .30, t) + .0045 * ss(.25, .60, t), -.0012) * np.interp(dg, [0, 40, 60, 72, 88, 110, 180], [1, 1, .86, .72, .72, .95, 1]); flow = a * 3.4 + sg * (.55 * np.sin(8.5 * t + 1.6 * np.sin(2.3 * a + .6)) * (1 - .6 * t) + 1.1 * t * ss(15, 90, dg)) + .35 * noise(2.2 * a, 6 * t, 5, 6, .6, 2.2)
    fine = np.sin(26 * flow + 3 * noise(3.1 * a, 9 * t, 11, 6, .8, 2.8)) * .5 + .5; th = th + relief * .0009 * (fine - .5) * ss(0, .1, t); r = base + th; X = C0 + d * r[..., None]; return X, a, t, base, flow
def dirs(a, t):                                            # the direction from C0 at azimuth a (degrees), height t between hairline (0) and crown (1); t < 0: on the skin
    a = np.radians(np.asarray(a, float)); t = np.asarray(t, float); E0 = e0(a); e = E0 + (np.pi / 2 - .02 - E0) * t; d = np.stack([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)], -1); w_ = .50 * ss(.15, 1, t); return np.stack([d[..., 0], d[..., 1] * np.cos(w_) + d[..., 2] * np.sin(w_), -d[..., 1] * np.sin(w_) + d[..., 2] * np.cos(w_)], -1)
# root ... tip as (azimuth, t), width mm, height mm. All front locks start at the hairline and run back and to the sides; the low point is a tuft of three roots; the back hangs to the nape
LOCKS = [([(172, .92), (165, .66), (176, .42), (168, .20)], 38, 8), ([(-165, .88), (-150, .62), (-157, .38), (-148, .16)], 38, 8), ([(140, .84), (138, .60), (146, .38), (138, .16)], 38, 8), ([(-120, .80), (-122, .58), (-130, .36), (-124, .16)], 36, 8), ([(108, .78), (112, .58), (120, .38), (116, .20)], 36, 8),
         ([(178, .34), (171, .13), (177, .05)], 28, 6), ([(154, .32), (149, .12), (155, .05)], 28, 6), ([(-152, .30), (-160, .11), (-154, .05)], 28, 6), ([(131, .30), (127, .12), (133, .05)], 24, 6), ([(-130, .30), (-136, .12), (-130, .05)], 26, 6),
         ([(90, 34, 0), (105, 15, 0), (114, -6, 0), (118, -22, 0)], 27, 6), ([(-92, 36, 0), (-106, 16, 0), (-115, -6, 0), (-119, -23, 0)], 27, 6), ([(66, 34, 0), (71, 10, 0), (74, -16, 0)], 15, 3), ([(-66, 34, 0), (-71, 10, 0), (-74, -17, 0)], 15, 3),
         ([(43, 58, 0), (60, 43, 0), (82, 27, 0), (103, 10, 0)], 24, 3), ([(-54, 50, 0), (-68, 38, 0), (-86, 25, 0), (-105, 8, 0)], 24, 3), ([(41, 98, 0), (68, 92, 0), (96, 76, 0), (124, 48, 0)], 33, 9), ([(40, .74), (74, .72), (112, .74), (146, .66)], 34, 8),
         ([(-7, 0.02), (-10, 0.2), (-20, 0.46), (-48, 0.76)], 30, 8), ([(7, 0.01), (11, 0.2), (24, 0.46), (52, 0.76)], 30, 8), ([(-3, -0.035), (2, 0.14), (-2, 0.42), (-14, 0.8)], 27, 9), ([(-20, 0.0), (-30, 0.17), (-48, 0.38), (-80, 0.6)], 29, 8), ([(20, 0.0), (30, 0.17), (50, 0.38), (84, 0.6)], 29, 8), ([(-33, 57, 0), (-56, 65, 0), (-84, 53, 0), (-113, 30, 0)], 30, 3), ([(33, 57, 0), (55, 67, 0), (82, 56, 0), (110, 34, 0)], 30, 3)]
def lock(k, n, m, relief):
    """One lock as an open ridge, n rows and m points across: both long edges and the root lie inside the cap, the tip comes down on the skin."""
    P_, w, h = LOCKS[k]
    if len(P_[0]) == 3: az = np.radians([p[0] for p in P_]); E0 = e0(az); e = up_to(az, EZ + np.array([p[1] for p in P_]) * .001); D = np.stack([np.sin(az) * np.cos(e), -np.cos(az) * np.cos(e), np.sin(e)], -1); T0 = (e - E0) / (np.pi / 2 - .02 - E0)      # points by their height over the eyes in mm
    else: D = dirs([p[0] for p in P_], [p[1] for p in P_]); T0 = np.array([p[1] for p in P_])
    u = np.linspace(0, 1, n); q = np.interp(u, np.linspace(0, 1, 50), np.linspace(0, 1, 50)); L = spline(D, 50); c = np.array([np.interp(q, np.linspace(0, 1, 50), L[:, i]) for i in range(3)]).T; c /= np.linalg.norm(c, axis=1)[:, None]; tt = np.interp(u, np.linspace(0, 1, len(T0)), T0)
    tg = np.gradient(c, axis=0); tg -= c * (tg * c).sum(1)[:, None]; tg /= np.linalg.norm(tg, axis=1)[:, None]; sd = np.cross(c, tg); sg = 1 if k % 2 else -1; W = w * .001 * np.interp(u, [0, .15, .40, .70, .90, 1], [.55, .85, 1, .85, .50, .10]); top = tt.max() > .7; H = h * .001 * np.interp(u, [0, .18, .5, .8, 1], [-.70, .80, .50, .15, -.40] if top else [-.70, .70, 1, .60, -.40]); X = np.zeros((n, m, 3)); s_ = np.linspace(-1, 1, m); rg = -.20 * sg
    for i in range(n):                                     # "top": over the crown the ridges die away, so the outline is one calm curve
        wave = .0022 * np.sin(5.5 * u[i] * 2 + k * 1.7) * ss(.1, .4, u[i]); p = np.where(s_ < rg, (s_ + 1) / (rg + 1), (1 - s_) / (1 - rg)) if m > 3 else np.array([0, 1., 0]); s2 = s_ if m > 3 else np.array([-1, rg, 1.]); pr = p ** .75 if m > 3 else p
        off = sd[i] * (s2[:, None] * W[i] / 2 + wave) / .1; d = c[i] + off; d /= np.linalg.norm(d, axis=1)[:, None]; a2, e2 = np.arctan2(d[:, 0], -d[:, 1]), np.arcsin(np.clip(d[:, 2], -1, 1)); cap = (.0133 if top else .0145) * ss(-.02, .42, tt[i]) * np.interp(abs(np.degrees(np.arctan2(c[i][0], -c[i][1]))), [40, 60, 72, 88, 110, 180], [1, .86, .72, .72, .95, 1]); st = (np.sin(s2 * 15 + 2.5 * np.sin(4 * u[i] + k)) * .0007 + np.sin(s2 * 31 + 5 * u[i] + 2 * k) * .0004) * relief * np.sqrt(pr) * ss(0, .1, u[i]); X[i] = C0 + d * (rs(a2, e2) + np.maximum(cap, .0002) - (.0022 if m > 3 else .0070) * (1 - pr) + H[i] * pr + st)[:, None]
    return X
def hair(A, T, n, m, relief):
    """Vertices, faces, number of cap faces."""
    X, *_ = surface(A, T, relief); nr, nc = len(T), len(A); V = [*X.reshape(-1, 3), C0 + (X[-1].mean(0) - C0) * 1.012]; F = [(r * nc + s, r * nc + (s + 1) % nc, (r + 1) * nc + (s + 1) % nc, (r + 1) * nc + s) for r in range(nr - 1) for s in range(nc)] + [((nr - 1) * nc + s, (nr - 1) * nc + (s + 1) % nc, nr * nc) for s in range(nc)]; ncap = len(F)
    q = np.array([V[i] for i in F[nc * 2][:3]]); flip = np.cross(q[1] - q[0], q[2] - q[0]) @ (q[0] - C0) < 0; F = [f[::-1] for f in F] if flip else F
    for k in range(len(LOCKS)):
        L = lock(k, n if len(LOCKS[k][0]) > 3 or n > 9 else n - 1, m, relief); R = len(L); b = len(V); V += [*L.reshape(-1, 3)]; g = [(b + r * m + s, b + r * m + s + 1, b + (r + 1) * m + s + 1, b + (r + 1) * m + s) for r in range(R - 1) for s in range(m - 1)]; q = np.array([V[i] for i in g[len(g) // 2][:3]]); g = [f[::-1] for f in g] if np.cross(q[1] - q[0], q[2] - q[0]) @ (q[0] - C0) < 0 else g; F += g
    return np.array(V), F, ncap
if __name__ == '__main__':
    A = np.linspace(-np.pi, np.pi, 240, endpoint=False); T = np.r_[0, .012, .03, .05, np.linspace(.075, 1, 45)[:-1], .995]; v, f, _ = hair(A, T, 34, 15, 1.0); o = obj('Hair', v, f, 'hair'); save('hair', ['Hair'])
