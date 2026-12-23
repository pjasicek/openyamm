"""Step 1a: skull and jaw, sculpted with signed distances in skull space (origin between the ear holes, metres, face to -Y), then
placed by skel.SKULL. Writes work/s_skull.npz. Angry brow, deep sockets, hollow cheeks, long uneven teeth, mouth open."""
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sdf import *; import skel
P = Path(__file__).resolve().parents[1]; H = .0009 if 'fine' in sys.argv else .0013
both = lambda f, *a: [f(k, *a) for k in (1, -1)]
def M(p, k): return [(a * k, *b) for a, *b in p]
rng = np.random.default_rng(7)
# ---------------------------------------------------------------- cranium and face
F = Field((-.085, -.125, -.088), (.085, .108, .135), H)
F.add(ell((0, .018, .055), (.0690, .086, .064)), k=.0).add(ell((0, -.040, .046), (.0555, .052, .050)), k=.03).add(ell((0, .055, .030), (.056, .046, .046)), k=.03)
F.add(ell((0, .02, .004), (.050, .062, .030)), k=.03).add(ell((0, .026, -.018), (.030, .030, .018)), k=.022)                                                      # skull base, down to the first vertebra
F.add(ell((0, -.050, -.010), (.040, .034, .040)), k=.02)                                                   # core of the face
F.add(ell((0, -.064, -.036), (.030, .031, .026)), k=.02)                                                   # upper jaw
for k in (1, -1):
    F.groove(ell((k * .083, -.040, .022), (.016, .034, .034)), .009, .022)                                 # temple hollow
    F.add(tube(M([(.005, -.0935, .0165), (.020, -.0965, .0245), (.040, -.0885, .0345), (.056, -.0705, .0300), (.0605, -.056, .016)], k), [.0075, .0085, .0082, .0070, .0052], 22), k=.020)   # brow, low inside: scowl
    F.add(tube(M([(.0605, -.057, .020), (.0600, -.058, .002), (.0555, -.064, -.018)], k), [.0052, .0048, .0072], 12), k=.014)        # outer rim of the socket
    F.add(tube(M([(.018, -.084, -.030), (.036, -.080, -.0245), (.054, -.066, -.0215), (.0585, -.056, -.0200)], k), [.0080, .0098, .0108, .0086], 22), k=.014)   # cheekbone; the arch is a bar of its own
    F.add(tube(M([(.052, -.004, -.004), (.054, .014, -.018), (.050, .020, -.034)], k), [.011, .013, .008], 10), k=.012)                     # mastoid
F.add(tube([(0, -.090, .018), (0, -.0985, .004), (0, -.1035, -.0075)], [.0072, .0062, .0042], 14, ((1, 0, 0), .8)), k=.010)     # bridge of the nose
for k in (1, -1): F.add(tube(M([(.006, -.094, .008), (.0125, -.0935, -.012), (.0145, -.0915, -.030)], k), [.0045, .0048, .0052], 14), k=.008)      # rim of the nose hole
# root ridges over the upper teeth, along the arch
def arch(a, w, y0, y1): return np.array([w * math.sin(a), y1 + (y0 - y1) * math.cos(a) ** .9 if math.cos(a) > 0 else y1])
UP = [arch(a, .0290, -.0975, -.050) for a in np.radians([-82, -66, -50.5, -36.5, -24, -8.5, 8.5, 24, 36.5, 50.5, 66, 82])]
LO = [arch(a, .0265, -.0930, -.048) for a in np.radians([-80, -63, -48, -34, -21, -7, 7, 21, 34, 48, 63, 80])]
for i, q in enumerate(UP): F.add(tube([(q[0] * .93, q[1] * .985 + .003, -.032), (q[0], q[1] + .001, -.054)], [.0040, .0056]), k=.004)
F.noise(.0011, .020, 3).noise(.0005, .007, 4)
F.add(tube([(q[0] * .93, q[1] + .0065, -.0440) for q in UP], .0085, 40), k=.014)                               # tooth ridge all along the arch
# sockets: big, square at the top, slanting down to the nose
for k in (1, -1):
    F.cut(ell((k * .0325, -.090, .0035), (.0215, .034, .0170), (0, k * 14, 0)), k=.006)
    F.cut(ell((k * .0310, -.070, .0030), (.0175, .040, .0145)), k=.008)
    F.cut(ell((k * .0375, -.056, -.052), (.0100, .020, .018)), k=.012) if 0 else None                                     # hollow behind the upper teeth
    F.cut(ell((k * .0625, -.022, -.034), (.0095, .030, .0250)), k=.008)                                    # hollow under the arch
    F.groove(ell((k * .029, -.093, -.0335), (.007, .010, .006)), .0035, .008)                              # pit under the socket
    F.cut(ell((k * .0062, -.103, -.0215), (.0070, .034, .0150), (0, k * -16, 0)), k=.003)                      # nose hole
def bowl(k):
    e = ell((k * .0310, -.070, .0030), (.0175, .040, .0145)); return func(e.lo - .004, e.hi + .004, lambda x, y, z: np.maximum(np.maximum(e.fn(x, y, z) - .0034, -e.fn(x, y, z)), -.061 - y))
for k in (1, -1):
    F.add(bowl(k), k=.0070)                                # the socket has a back and side wall: nobody looks through his head
    F.add(tube(M([(.0085, -.0915, .0085), (.0190, -.0955, .0165), (.0330, -.0930, .0245), (.0470, -.0835, .0290), (.0580, -.0680, .0250)], k), [.0050, .0066, .0070, .0062, .0048], 24), k=.0050)      # heavy brow, low at the nose: it cuts the socket off at a slant
F.cut(ell((0, -.104, -.0125), (.0050, .030, .0095)), k=.004)
F.cut(ell((0, -.046, -.066), (.0185, .040, .020)), k=.006)                                                 # roof of the mouth
F.cut(box((0, -.09, -.0885), (.05, .06, .032)), k=.004)
# seams, cracks, a sword cut over the left brow
def crack(F, pts, w, d, seed, n=26):
    r = np.random.default_rng(seed); q = spline(pts, n) + np.c_[r.normal(0, .0011, (n, 3))]; F.groove(tube(q, w), d, w * 1.6)
crack(F, [(.030, -.080, .062), (.026, -.090, .042), (.034, -.094, .026)], .0009, .0030, 1); crack(F, [(-.052, -.030, .085), (-.060, -.012, .070), (-.068, .010, .060), (-.070, .030, .040)], .0006, .0020, 2)
crack(F, [(.055, -.030, .080), (.050, .0, .108), (0, -.012, .121), (-.050, .0, .108), (-.058, -.030, .078)], .0006, .0014, 3, 40); crack(F, [(-.018, -.092, -.036), (-.030, -.084, -.030), (-.040, -.078, -.018)], .0006, .0018, 5)
PATHS = []
TU = Field((-.060, -.115, -.085), (.060, .010, -.040), .0009)
def tooth(q, z0, z1, w, t, seed, point=.55):
    """A long worn tooth from z0 (root) to z1 (tip) at arch point q."""
    r = np.random.default_rng(seed); dx = r.uniform(-.0009, .0009); a = math.atan2(q[0], -q[1] - .035); n = np.array([math.sin(a), -math.cos(a)]); c = np.array([[q[0], q[1], z0], [q[0] + dx * .5, q[1], z0 * .45 + z1 * .55], [q[0] + dx - n[0] * .0015, q[1] - n[1] * .0015, z1]])
    ax = np.array([n[0], n[1], 0]); PATHS.append({'p': c.tolist(), 'w': [w * .86, w, w * point], 'n': [n[0], n[1], 0], 't': t}); return tube(c, [w * .86, w, w * point], 8, (ax, t))
for i, q in enumerate(UP):                                 # incisors long, eye teeth longer; one broken stump
    a = abs(i - 5.5); L = {.5: .0185, 1.5: .0165, 2.5: .0215, 3.5: .0150, 4.5: .0130, 5.5: .0115}[a] + rng.uniform(-.0012, .0012); L = .0065 if i == 7 else L; w = {.5: .0052, 1.5: .0043, 2.5: .0045, 3.5: .0046, 4.5: .0050, 5.5: .0050}[a]
    TU.add(tooth(q, -.050, -.0545 - L, w, .62, i, .42 if a == 2.5 else .72 if i != 7 else .9), k=.0012)
sk = F
# ---------------------------------------------------------------- jaw: modelled closed, then turned open about its joints
G = Field((-.078, -.120, -.135), (.078, .035, .020), H)
for k in (1, -1):
    G.add(tube(M([(.003, -.0925, -.1030), (.016, -.0880, -.1030), (.032, -.0640, -.0985), (.0460, -.0320, -.0905), (.0535, -.0090, -.0790)], k), [.0092, .0088, .0080, .0078, .0088], 26, ((0, 0, 1), 1.62)), k=.008)
    G.add(tube(M([(.0545, -.0090, -.0830), (.0580, -.0100, -.0520), (.0590, -.0090, -.0280), (.0575, -.0045, -.0110)], k), [.0112, .0100, .0084, .0082], 18, ((0, 1, 0), 1.75)), k=.010)       # ramus and joint head
    G.add(tube(M([(.0565, -.0210, -.0560), (.0560, -.0300, -.0230)], k), [.0080, .0030], 6, ((0, 1, 0), 1.3)), k=.008)                                                                             # front spur
    G.groove(ell((k * .0520, -.040, -.080), (.008, .018, .010)), .0025, .010)
    G.add(ell((k * .0095, -.0985, -.1140), (.0080, .0070, .0065)), k=.012)                                 # chin corners
    G.add(tube(M([(.052, -.004, -.092), (.058, .000, -.088)], k), [.006, .0045]), k=.006)
for i, q in enumerate(LO): G.add(tube([(q[0] * 1.0, q[1] * .985, -.1000), (q[0], q[1], -.0865)], [.0040, .0046]), k=.006)
G.noise(.0009, .017, 13).noise(.0004, .006, 14)
G.groove(ell((0, -.0985, -.0975), (.020, .006, .0045)), .0022, .006); crack(G, [(-.014, -.094, -.088), (-.018, -.092, -.100), (-.015, -.090, -.114)], .0006, .0018, 9)
UPP, PATHS[:] = list(PATHS), []; TL = Field((-.060, -.115, -.100), (.060, .010, -.055), .0009)
for i, q in enumerate(LO):
    a = abs(i - 5.5); L = {.5: .0140, 1.5: .0145, 2.5: .0180, 3.5: .0125, 4.5: .0100, 5.5: .0095}[a] + rng.uniform(-.0012, .0012); L = .003 if i in (3,) else L; w = {.5: .0040, 1.5: .0040, 2.5: .0043, 3.5: .0043, 4.5: .0048, 5.5: .0048}[a]
    TL.add(tooth(q, -.0890, -.0855 + L, w, .64, 40 + i, .45 if a == 2.5 else .74), k=.0012)
OPEN = math.radians(10); HINGE = np.array([0, -.004, -.013])
c, s = math.cos(OPEN), math.sin(OPEN); Rj = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])      # chin swings down and back
LOP, PATHS[:] = list(PATHS), []
def jw(p): return (np.asarray(p, float) - HINGE) @ Rj.T + HINGE + [0, -.0035, 0]
T = Field((-.080, -.095, -.120), (.080, .045, .010), H); r2 = np.random.default_rng(11)
for k in (1, -1):
    for n_, (a_, b_, w_) in enumerate((((.0665, -.040, -.018), (.0530, -.030, -.088), .0032), ((.0680, -.028, -.015), (.0560, -.016, -.080), .0040), ((.0690, -.017, -.011), (.0575, -.008, -.070), .0030), ((.0600, -.054, -.024), (.0470, -.043, -.092), .0022))):
        if k == -1 and n_ in (1,): continue                 # torn on his right
        a_ = np.array(a_) * [k, 1, 1]; b_ = jw(np.array(b_) * [k, 1, 1]); mid = (a_ + b_) / 2 + [-k * .004, r2.normal(0, .003), 0]; PATHS.append({'p': np.array([a_, a_ * .7 + mid * .3, mid, b_ * .7 + mid * .3, b_]).tolist(), 'w': [w_ * 1.7, w_, w_ * .62, w_, w_ * 1.8]}); T.add(tube([a_, a_ * .7 + mid * .3, mid, b_ * .7 + mid * .3, b_], [w_ * 1.7, w_, w_ * .62, w_, w_ * 1.8], 20, ((k, 0, 0), .55)), k=.004)
T.noise(.0006, .006, 21)
AR = Field((-.085, -.085, -.040), (.085, .025, .015), .0010); AP = [(.0490, -.0700, -.0225), (.0595, -.0560, -.0200), (.0668, -.0380, -.0150), (.0692, -.0140, -.0065), (.0640, .0070, -.0010)]; AW = [.0092, .0090, .0076, .0070, .0086]
for k in (1, -1): AR.add(tube(M(AP, k), AW, 26, ((1, 0, 0), .80)))
AR.noise(.0007, .014, 61).noise(.0004, .005, 62)
from scipy.ndimage import map_coordinates
def sweep(F_, C, m, hint, caps=True):
    """Closed bar for the game mesh: rings of m points around the centre line C, each on the sculpted surface."""
    C = np.asarray(C, float); t = np.gradient(C, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; V_ = []; r_ = np.arange(0, .040, .0004)
    for c, d, h in zip(C, t, np.broadcast_to(hint, C.shape)):
        x = h - d * (d @ h); x /= np.linalg.norm(x); y = np.cross(d, x)
        for a in np.linspace(0, 2 * math.pi, m, endpoint=False) + math.pi / m:
            u = x * math.cos(a) + y * math.sin(a); q = (c + np.outer(r_, u) - F_.lo) / F_.h; e = map_coordinates(F_.d, q.T, order=1, mode='nearest'); i = np.argmax(e > 0) if (e > 0).any() else len(r_) - 1; V_.append(c + u * (r_[i] + .0006))
    n = len(C); f = [q for i in range(n - 1) for j in range(m) for q in ((i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m), (i * m + j, (i + 1) * m + (j + 1) % m, (i + 1) * m + j))]
    if caps: f += [(0, j + 1, j) for j in range(1, m - 1)] + [((n - 1) * m, (n - 1) * m + j, (n - 1) * m + j + 1) for j in range(1, m - 1)]
    V_ = np.array(V_); f = np.array(f); q = V_[f] - V_.mean(0) * 0; w = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); s_ = (w * (q.mean(1) - C[np.minimum(f.min(1) // m, n - 1)])).sum(); return V_, (f if s_ > 0 else f[:, ::-1])
half_ = [(.0575, -.0040, -.0060), (.0588, -.0070, -.0270), (.0582, -.0092, -.0520), (.0545, -.0110, -.0800), (.0465, -.0310, -.0905), (.0340, -.0610, -.0975), (.0205, -.0840, -.1020), (.0085, -.0930, -.1045)]
JC = half_ + [(0, -.0945, -.1050)] + M(half_, -1)[::-1]; HN = [(1, 0, 0)] * 4 + [(.9, -.45, 0), (.75, -.66, 0), (.6, -.8, 0), (.25, -1, 0), (0, -1, 0), (-.25, -1, 0), (-.6, -.8, 0), (-.75, -.66, 0), (-.9, -.45, 0)] + [(-1, 0, 0)] * 4
JB = sweep(G, JC, 8, np.array(HN, float)); av, af = AR.mesh(); AB = [sweep(AR, M([AP[0], AP[1], AP[2], (.0692, -.0260, -.0106), AP[3], AP[4]], k), 6, np.array([k, 0, 0.])) for k in (1, -1)]
sv, sf = sk.mesh(); jv, jf = G.mesh(); tv, tf = T.mesh(); jv = (jv - HINGE) @ Rj.T + HINGE + [0, -.0035, 0]
import json; O, K = skel.SKULL; TU.noise(.0005, .006, 31); TL.noise(.0005, .006, 32); (uv_, uf_), (lv_, lf_) = TU.mesh(), TL.mesh(); lv_ = jw(lv_); wo = lambda L, f=lambda p: np.asarray(p): [dict(x, p=(f(x['p']) * K + O).tolist(), w=[y * K for y in x['w']]) for x in L]
pk = lambda v, f, g_=lambda p: p: [(g_(v) * K + O).tolist(), f.tolist()]; ab = np.concatenate([AB[0][0], AB[1][0]]), np.concatenate([AB[0][1], AB[1][1] + len(AB[0][0])]); json.dump({'Jaw': pk(*JB, jw), 'Arch': pk(*ab), 'Teeth.up': wo(UPP), 'Teeth.low': wo(LOP, jw), 'Sinew.jaw': wo(PATHS)}, open(P / 'work/p_skull.json', 'w')); np.savez_compressed(P / 'work/s_skull.npz', names=np.array(['Skull', 'Arch', 'Jaw', 'Sinew.jaw', 'Teeth.up', 'Teeth.low']), **{'Teeth.up_v': uv_ * K + O, 'Teeth.up_f': uf_, 'Teeth.low_v': lv_ * K + O, 'Teeth.low_f': lf_, 'Sinew.jaw_v': tv * K + O, 'Sinew.jaw_f': tf, 'Arch_v': av * K + O, 'Arch_f': af}, Skull_v=sv * K + O, Skull_f=sf, Jaw_v=jv * K + O, Jaw_f=jf, hinge=HINGE * K + O)
print('SKULL', len(sf), 'JAW', len(jf))
