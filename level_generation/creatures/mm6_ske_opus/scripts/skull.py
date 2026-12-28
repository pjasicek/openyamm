"""His skull, own sculpt from the native heads: high round smooth dome over a small face, sockets full of round eyeballs, a narrow upper jaw inside a wide, thin lower jaw, so that a dark
curved gap runs from cheek to cheek. No frown, no clenched rows of teeth. Skull space: origin between the ear holes, upright, face to -y; placed with 10 degrees of look-down.
Jaw modelled closed and opened about its joints by GRIN degrees (bind pose = the sprite's grin). -> work/s_skull.npz"""
from geo import *; from sdf import *; import skel
H = .0010 if 'fine' in sys.argv else .0013; OUT = Parts('skull'); GRIN = 10.0; Rp = euler(skel.PITCH, 0, 0); place = lambda v: (np.asarray(v, float) * [1, .95, 1]) @ Rp.T + skel.SKO
M = lambda p, k: [(a * k, *b) for a, *b in p]
F = Field((-.074, -.094, -.066), (.074, .090, .106), H)
F.add(ell((0, .006, .028), (.0635, .0745, .0510))).add(ell((0, .032, .012), (.0520, .0430, .0400)), k=.030).add(ell((0, -.034, .034), (.0530, .0440, .0390)), k=.028)      # dome, back of the head, forehead
F.add(ell((0, .008, -.014), (.0400, .0480, .0180)), k=.022).add(ell((0, .024, -.026), (.0200, .0200, .0110)), k=.014)                                        # base and the seat of the neck
F.add(ell((0, -.046, .004), (.0360, .0290, .0300)), k=.020).add(ell((0, -.0460, -.0290), (.0290, .0262, .0285)), k=.014)                                       # small face, narrow upper jaw
for k in (1, -1):
    F.groove(ell((k * .0660, -.036, .010), (.0100, .0220, .0200)), .0052, .032)                                                                              # temple
    F.add(tube(M([(.0040, -.0735, .0325), (.0160, -.0745, .0355), (.0290, -.0710, .0350), (.0415, -.0610, .0290), (.0465, -.0500, .0180)], k), [.0042, .0044, .0046, .0046, .0040], 24), k=.012)      # upper rim: an even arch
    F.add(tube(M([(.0465, -.0500, .0190), (.0462, -.0510, .0050), (.0400, -.0580, -.0065), (.0260, -.0680, -.0095), (.0130, -.0715, -.0040)], k), [.0038, .0036, .0044, .0042, .0032], 24), k=.008)   # outer and lower rim, cheekbone
    F.add(tube(M([(.0370, -.0570, -.0085), (.0310, -.0580, -.0220), (.0270, -.0560, -.0380)], k), [.0062, .0058, .0050], 14), k=.012).add(ell((k * .0245, -.0330, -.0270), (.0100, .0190, .0220)), k=.014)                         # buttress from the cheek to the upper jaw
    F.add(tube(M([(.0490, .0060, -.0060), (.0470, .0120, -.0200), (.0430, .0150, -.0290)], k), [.0090, .0080, .0046], 10), k=.010)                            # bone behind the ear
F.add(tube([(0, -.0740, .0240), (0, -.0775, .0130), (0, -.0790, .0050)], [.0052, .0044, .0034], 14, ((1, 0, 0), .8)), k=.007)                               # bridge of the nose
def arch(a, w, y0, y1): return np.array([w * math.sin(a), y1 + (y0 - y1) * max(math.cos(a), 0) ** .9])
UP = [arch(a, .0262, -.0715, -.0390) for a in np.radians([-72, -53, -36, -21, -7, 7, 21, 36, 53, 72])]
EDGE = lambda x: -.0550 + 17. * np.asarray(x) ** 2                    # height of the upper biting edge: lowest in the middle, drawn up to the corners
for q in UP: z = EDGE(q[0]); F.add(tube([(q[0] * .95, q[1] + .0034, z + .0190), (q[0], q[1] + .0014, z + .0030)], [.0014, .0030]), k=.004)
F.noise(.0007, .026, 3)
ARC = [(.0415, -.0560, -.0065), (.0500, -.0420, -.0068), (.0555, -.0250, -.0040), (.0560, -.0080, .0000), (.0510, .0040, .0010)]; ARR = [.0062, .0044, .0036, .0040, .0048]
for k in (1, -1):
    F.cut(ell((k * .0262, -.0740, .0125), (.0157, .0250, .0162), (0, k * 10, 0)), k=.0045).cut(ell((k * .0245, -.0530, .0130), (.0135, .0190, .0140)), k=.006)      # round sockets, closed behind
    F.cut(ell((k * .0046, -.0830, -.0070), (.0050, .0200, .0105), (0, k * -16, 0)), k=.0022).cut(ell((k * .0500, -.0200, -.0190), (.0062, .0200, .0140)), k=.005)     # nose hole; room under the cheek arch
    F.cut(ell((k * .0590, -.0330, .0040), (.0090, .0170, .0095)), k=.004).cut(ball((k * .0600, .0010, -.0010), .0030), k=.003)                               # daylight behind the cheek arch, ear hole
F.cut(ell((0, -.0340, -.0590), (.0170, .0260, .0120)), k=.005)                                        # palate; the biting edge is level
LOW = F.d.copy()
def line(F, p, w, d, seed, n=40, j=.0007): r = np.random.default_rng(seed); F.groove(tube(spline(p, n) + r.normal(0, j, (n, 3)), w), d, w * 1.8)
def on(F, a, e, c=(0, 0, .034)):                      # point of the dome in the direction az, el seen from its middle
    d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); r = np.arange(.03, .11, .0005); q = (np.asarray(c) + r[:, None] * d - F.lo) / F.h; return np.asarray(c) + d * r[np.nonzero(map_coordinates(F.d, q.T, order=1, mode='nearest') > 0)[0][0]]
R_ = np.radians; line(F, [on(F, R_(a), R_(e)) for a, e in ((-78, 20), (-64, 45), (-40, 66), (0, 74), (40, 66), (64, 45), (78, 20))], .0004, .0009, 1, 90); line(F, [on(F, R_(a), R_(e)) for a, e in ((0, 76), (180, 84), (180, 60), (180, 34))], .0004, .0009, 2, 60)      # seams of the dome
line(F, [on(F, R_(a), R_(e)) for a, e in ((34, 30), (30, 42), (36, 52), (31, 60))], .0004, .0011, 5, 26)
# ------------------------------------------------------------------ lower jaw: a wide thin U with a real body and a branch that stands clear of the neck
G = Field((-.068, -.092, -.100), (.068, .022, .012), H)
RIM = lambda x: -.0560 + 7.0 * np.asarray(x) ** 2                     # its upper edge follows the upper jaw
for k in (1, -1):
    G.add(tube(M([(.0020, -.0670, -.0705), (.0170, -.0645, -.0705), (.0315, -.0540, -.0670), (.0420, -.0350, -.0590), (.0475, -.0140, -.0490)], k), [.0074, .0074, .0076, .0076, .0070], 28, ((0, 0, 1), 1.78)), k=.006)            # high thick body
    G.add(tube(M([(.0470, -.0130, -.0580), (.0495, -.0090, -.0360), (.0510, -.0050, -.0160), (.0510, -.0020, -.0050)], k), [.0072, .0060, .0052, .0052], 20, ((0, 1, 0), 1.85)), k=.009).add(tube(M([(.0480, -.0250, -.0400), (.0485, -.0290, -.0170)], k), [.0072, .0034], 10, ((0, 1, 0), 1.7)), k=.008)      # broad branch, hinge knob, front horn
    G.add(ell((k * .0130, -.0665, -.0780), (.0150, .0078, .0065)), k=.012).groove(ell((k * .0540, -.0180, -.0500), (.0050, .0150, .0110)), .0012, .008)
for a in np.radians([-64, -46, -30, -15, 0, 15, 30, 46, 64]): q = arch(a, .0300, -.0705, -.0380); G.add(tube([(q[0], q[1] + .0026, -.0660 + 9 * q[0] ** 2), (q[0], q[1] + .0030, -.0575 + 9 * q[0] ** 2)], [.0026, .0027]), k=.0045)           # worn stumps, hardly more than a wavy edge
G.noise(.0006, .022, 13); LOWJ = G.d.copy()
HINGE = np.array([0, -.0020, -.0040]); Rj = euler(GRIN, 0, 0); jw = lambda p: (np.asarray(p, float) - HINGE) @ Rj.T + HINGE
# ------------------------------------------------------------------ teeth: short worn crowns that grow out of the bone, different widths
def row(Q, z0, tip, lens, wid, seed, fn, name):
    r = np.random.default_rng(seed); T = Field((-.034, -.082, min(z0, z0 + tip * .012) - .004), (.034, -.02, max(z0, z0 + tip * .012) + .004), .0006); L = []
    for i, q in enumerate(Q):
        a = int(abs(i - 4.5)); l = lens[a] * r.uniform(.90, 1.08); an = math.atan2(q[0], -q[1] - .034); n = np.array([math.sin(an), -math.cos(an), 0]); s = np.array([math.cos(an), math.sin(an), 0]); g = [np.linalg.norm(np.asarray(Q[k]) - q) for k in (i - 1, i + 1) if 0 <= k < len(Q)]; w = np.mean(g) * .5 * r.uniform(.93, 1.0)
        c = [np.r_[q, z0] - n * .0006, np.r_[q, z0 + tip * l * .5] + n * .0004, np.r_[q, z0 + tip * l] - n * .0004]; T.add(tube(c, [w * .92, w * 1.02, w * .86], 8, (n, .70)), k=.0006)
        L.append((np.r_[q, z0], l, w, n, s))
    v, f = T.noise(.0002, .004, seed).mesh(); C = []                                       # game mesh: one row, a crown and a dip in turn
    for i, (o, l, w, n, sd) in enumerate(L):
        l = l + w * .40
        if i in (0, 9): C += [(o + sd * w * k, l * .94, n, 1) for k in (-.95, .80)]
        else: C += [(o + sd * w * k, l, n, 1) for k in (-.70, .70)]
        if i < 9: C.append(((o + L[i + 1][0]) / 2, .52 * (l + L[i + 1][1]) / 2, unit(n + L[i + 1][3]), 0))
    z = np.array([0, 0, 1.]); R = [[o - n * .0030 - z * tip * .0016, o + n * (.0016 if k else .0006) - z * tip * .0016, o + n * (.0014 if k else .0002) + z * tip * l - n * .0004] for o, l, n, k in C]; lv, lf = outward(rings(R, caps=(True, True))); OUT.add(name, (place(fn(v)), f), (place(fn(lv)), lf))
TE = np.array([[q[0], q[1] + .0014, EDGE(q[0])] for q in UP]); row(TE[:, :2], 0, -1, [.0030, .0029, .0029, .0024, .0020], [.0037, .0036, .0036, .0035, .0034], 60, lambda p: p + np.c_[np.zeros((len(p), 2)), EDGE(p[:, 0]) + .0012], 'Teeth.up')
# ------------------------------------------------------------------ eyeballs that fill the sockets
def globe(c, r, n, m): q = np.linspace(0, math.pi, n + 2)[1:-1]; return outward((lambda V, f: (V, f))(*rings_ball(c, r, q, m)))
def rings_ball(c, r, q, m):
    V = [[np.array([math.sin(a) * math.sin(b), -math.cos(a), math.sin(a) * math.cos(b)]) * r + c for b in 2 * math.pi * np.arange(m) / m] for a in q]; v, f = rings(V); k = len(v); v = np.vstack([v, np.array(c) + [0, -r, 0], np.array(c) + [0, r, 0]]); n = len(q) - 1
    return v, np.vstack([f, [((j + 1) % m, j, k) for j in range(m)], [(n * m + j, n * m + (j + 1) % m, k + 1) for j in range(m)]])
E_ = np.array([.0258, -.0615, .0130]); hv, hf = globe(E_, .0118, 20, 32); lv, lf = globe(E_, .0120, 3, 9); OUT.add('Eye.L', (place(hv), hf), (place(lv), lf)); OUT.add('Eye.R', (place(hv * [-1, 1, 1]), hf[:, ::-1]), (place(lv * [-1, 1, 1]), lf[:, ::-1]))
for n, k in (('Cheek.L', 1), ('Cheek.R', -1)): A = Field((-.066, -.066, -.018), (.066, .016, .012), H); c = M(ARC, k); A.add(tube(c, ARR, 30, ((1, 0, 0), .75))); q = np.linspace(0, 1, 40); v, f = A.mesh(); m = band(spline(c, 40), np.interp(q, np.linspace(0, 1, 5), ARR), 7, 5, False, up=(0, 0, 1)); OUT.add(n, (place(v), f), (place(m[0]), m[1]))
# dark ground between the jaws: hangs from the skull (upper rings) to the floor of the lower jaw (lower rings); rig.py blends it
def half_(w, y0, y1, z, m=9): t = np.linspace(-1, 1, m); return np.array([[w * math.sin(a * math.pi / 2), y1 + (y0 - y1) * math.cos(a * math.pi / 2) ** .8, z] for a in t])
RR = [half_(.0455, -.0500, -.0060, -.0100), half_(.0435, -.0490, -.0060, -.0360), jw(half_(.0400, -.0540, -.0060, -.0560)), jw(half_(.0370, -.0540, -.0120, -.0690))]; m = outward(rings(RR, caps=(True, True))); OUT.add('Dark.mouth', (place(m[0]), m[1]), (place(m[0]), m[1]))
# ------------------------------------------------------------------ game meshes: dense in the face
hv, hf = F.mesh(); hj, hjf = G.mesh(); F.d = LOW; G.d = LOWJ; sv, sf = F.mesh(); sf = tri(sf); sv, sf = biggest(sv, sf); jv, jf = G.mesh(); jf = tri(jf)
def dens(v): return .30 + .7 * ((v[:, 1] < -.034) & (v[:, 2] < .038)) + .35 * ((v[:, 2] < .004) & (v[:, 1] > -.045))
lv, lf = thin(sv, sf, 1108, dens(sv), planar=False); OUT.add('Skull', (place(hv), hf), (place(lv), lf)); lv, lf = thin(jv, jf, 480, planar=False); OUT.add('Jaw', (place(jw(hj)), hjf), (place(jw(lv)), lf)); np.savez(P / 'work/skull_frame.npz', hinge=place(HINGE[None])[0], eye=place(E_[None])[0]); OUT.save()
a = place(hv); print('skull', 'top', a[:, 2].max().round(3), 'wide', np.ptp(a[:, 0]).round(3), 'deep', np.ptp(a[:, 1]).round(3), 'chin', place(jw(hj))[:, 2].min().round(3), 'jaw wide', np.ptp(hj[:, 0]).round(3))
