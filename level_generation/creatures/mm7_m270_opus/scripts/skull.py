"""Skull and jaw of the staff lich, signed distances in skull space (skel.SK; world y; face to -Y). Long, narrow and old: brows that slant down
to the nose, big square sockets, cheeks closed by dried skin, a long nose bone, a long upper jaw, worn teeth, hollow cheeks. skull.py [fine] -> work/s_skull.npz"""
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sdf import *; import skel
from laid import loft, join
P = Path(__file__).resolve().parents[1]; H = .0009 if 'fine' in sys.argv else .0014; out = {}
def M(p, k): return [(a * k, *b) for a, *b in p]
F = Field((-.095, -.125, -.085), (.095, .100, .152), H)
F.add(ell((0, -.002, .062), (.0755, .085, .077))).add(ell((0, -.046, .060), (.0560, .0500, .0560)), k=.03).add(ell((0, .046, .032), (.058, .038, .046)), k=.03)
F.add(ell((0, .012, .004), (.050, .062, .034)), k=.03).add(ell((0, .030, -.022), (.030, .028, .018)), k=.022)
F.add(ell((0, -.052, -.006), (.0385, .034, .048)), k=.02).add(ell((0, -.066, -.036), (.0290, .0290, .0300)), k=.02)
for k in (1, -1):
    F.groove(ell((k * .084, -.046, .040), (.017, .034, .042)), .0085, .022)                                       # temples fallen in
    F.add(tube(M([(.005, -.1000, .0335), (.020, -.1040, .0425), (.0385, -.0985, .0535), (.0540, -.0810, .0590), (.0620, -.0620, .0500)], k), [.0074, .0092, .0090, .0078, .0060], 24), k=.012)   # brow, low at the nose, high outside
    F.add(tube(M([(.0615, -.0615, .044), (.0625, -.0600, .022), (.0585, -.0660, .002)], k), [.0052, .0050, .0074], 14), k=.012)          # outer rim
    F.add(tube(M([(.0185, -.0870, -.0060), (.034, -.0850, -.0060), (.0520, -.0720, -.0030), (.0610, -.0580, .0005)], k), [.0070, .0080, .0084, .0076], 24), k=.012)  # cheekbone
    F.add(tube(M([(.0600, -.0580, .0000), (.0680, -.0350, .0040), (.0690, -.0100, .0050), (.0640, .0060, .0040)], k), [.0078, .0052, .0050, .0070], 22), k=.006)       # arch, free of the skull
    F.add(tube(M([(.055, .006, .000), (.056, .020, -.016), (.050, .024, -.034)], k), [.011, .013, .008], 10), k=.012)
F.add(tube([(0, -.092, .0480), (0, -.0985, .034), (0, -.1045, .0180), (0, -.1085, .0065)], [.0085, .0066, .0056, .0036], 18, ((1, 0, 0), .82)), k=.008)   # long nose bone
for k in (1, -1): F.add(tube(M([(.0060, -.0990, .0220), (.0115, -.0970, -.0020), (.0135, -.0950, -.0200), (.006, -.0965, -.0290)], k), [.0044, .0046, .0050, .0048], 18), k=.007)
def arch(a, w, y0, y1): c = math.cos(a); return np.array([w * math.sin(a), y1 + (y0 - y1) * (c ** .9 if c > 0 else 0)])
UP = [arch(a, .0275, -.0990, -.050) for a in np.radians([-72, -49, -28, -9.5, 9.5, 28, 49, 72])]; LO = [arch(a, .0250, -.0935, -.046) for a in np.radians([-70, -47, -26, -8.5, 8.5, 26, 47, 70])]
for q in UP: F.add(tube([(q[0] * .92, q[1] * .985 + .0025, -.022), (q[0], q[1] - .0006, -.0485)], [.0040, .0054]), k=.0025)        # roots show through the jaw
F.noise(.0009, .026, 23).noise(.0004, .007, 24); F.add(tube([(q[0] * .93, q[1] + .0068, -.0400) for q in UP], .0082, 40), k=.012)
for k in (1, -1):
    F.cut(box((k * .0352, -.092, .0208), (.0226, .034, .0205), (0, k * -25, 0), .0070), k=.003)                       # sockets cut off by the slanting brow
    F.cut(ell((k * .0355, -.066, .0180), (.0208, .046, .0200)), k=.005)                                              # deep, its top below the brow's line
    F.add(tube(M([(.0085, -.1035, .0310), (.0205, -.1055, .0380), (.0360, -.0998, .0462), (.0520, -.0830, .0530)], k), [.0036, .0044, .0046, .0036], 24), k=.0035)          # sharp lower edge of the brow, a straight slanting line
    F.cut(ell((k * .0600, -.022, -.018), (.0090, .034, .0190)), k=.006)                                           # hollow under the arch
    F.groove(ell((k * .029, -.090, -.0230), (.0090, .012, .0110)), .0085, .009)                                   # sunken cheek
    F.cut(ell((k * .0062, -.108, -.0095), (.0066, .036, .0165), (0, k * -13, 0)), k=.003)
F.cut(ell((0, -.108, .0000), (.0046, .032, .0100)), k=.003)
def bowl(k): e = ell((k * .0355, -.066, .0180), (.0208, .046, .0200)); return func(e.lo - .004, e.hi + .004, lambda x, y, z: np.maximum(np.maximum(e.fn(x, y, z) - .0036, -e.fn(x, y, z)), -.062 - y))
for k in (1, -1): F.add(bowl(k), k=.006)
F.cut(ell((0, -.044, -.062), (.0175, .042, .022)), k=.006); F.cut(box((0, -.07, -.0825), (.06, .09, .0300)), k=.004)
def crack(F, pts, w, d, seed, n=30): r = np.random.default_rng(seed); q = spline(pts, n) + np.c_[r.normal(0, .0011, (n, 3))]; F.groove(tube(q, w), d, w * 1.6)
crack(F, [(-.012, -.100, .056), (-.018, -.096, .078), (-.010, -.080, .104), (-.016, -.05, .126)], .0009, .0028, 11, 40); crack(F, [(.066, -.040, .05), (.070, -.015, .066), (.074, .010, .060)], .0006, .002, 12); crack(F, [(.020, -.092, -.018), (.034, -.086, -.012), (.045, -.078, -.004)], .0006, .0018, 13); crack(F, [(-.048, -.080, -.004), (-.040, -.086, -.016), (-.030, -.089, -.028)], .0006, .0018, 14)
out['Skull'] = F.mesh(); T = Field((-.05, -.115, -.105), (.05, -.02, -.030), .0008); L = Field((-.05, -.112, -.115), (.05, -.02, -.045), .0008); rng = np.random.default_rng(31); PATH = {'up': [], 'low': []}
def tooth(F, which, q, z0, z1, w, t, seed, point=.62):
    r = np.random.default_rng(seed); dx = r.uniform(-.0010, .0010); a = math.atan2(q[0], -q[1] - .035); n = np.array([math.sin(a), -math.cos(a)]); c = np.array([[q[0], q[1], z0], [q[0] + dx * .5, q[1], z0 * .45 + z1 * .55], [q[0] + dx - n[0] * .0012, q[1] - n[1] * .0012, z1]]); PATH[which].append(np.c_[c, [w * .84, w, w * point]]); F.add(tube(c, [w * .84, w, w * point], 8, (np.array([n[0], n[1], 0]), t)), k=.0006)
for i, q in enumerate(UP):
    a = abs(i - 3.5); l = {.5: .0100, 1.5: .0092, 2.5: .0104, 3.5: .0078}[a] + rng.uniform(-.0012, .0010); w = {.5: .0062, 1.5: .0055, 2.5: .0056, 3.5: .0058}[a]
    tooth(T, 'up', q, -.0440, -.0440 - (.0062 if i == 2 else l), w * 1.14, .78, 100 + i, .82)          # low, worn, few
for i, q in enumerate(LO):
    a = abs(i - 3.5); l = {.5: .0118, 1.5: .0120, 2.5: .0126, 3.5: .0104}[a] + rng.uniform(-.0012, .0010); w = {.5: .0050, 1.5: .0050, 2.5: .0052, 3.5: .0054}[a]
    if i == 5: continue                                # one is missing
    tooth(L, 'low', q, -.0860, -.0860 + l, w * 1.14, .78, 140 + i, .82)
out['Teeth.up'] = T.mesh(); out['Teeth.low'] = L.mesh()
F = Field((-.085, -.120, -.145), (.085, .040, .022), H)
for k in (1, -1):
    F.add(tube(M([(.0640, .000, -.004), (.0620, .000, -.020), (.0560, -.002, -.048), (.0500, -.006, -.072)], k), [.0072, .0066, .0090, .0098], 24, ((1, 0, 0), .60)), k=.006)      # ramus
    F.add(ell((k * .0570, -.014, -.040), (.0044, .0205, .0400), (0, k * 9, 0)), k=.006)
    F.add(tube(M([(.0610, -.030, -.004), (.0590, -.026, -.030), (.0520, -.018, -.055)], k), [.0042, .0066, .0088], 14, ((1, 0, 0), .55)), k=.008)                   # front blade of the ramus
    F.add(tube(M([(.0490, -.006, -.076), (.0385, -.031, -.092), (.0245, -.057, -.1040), (.0125, -.0750, -.1100), (0, -.0800, -.1120)], k), [.0100, .0104, .0106, .0106, .0112], 34), k=.006)
    F.add(tube(M([(.0365, -.032, -.080), (.0275, -.058, -.086), (.0145, -.0800, -.0880), (0, -.0865, -.0885)], k), [.0084, .0092, .0094, .0094], 30), k=.008)         # tooth ridge
    F.add(ell((k * .0110, -.0800, -.1160), (.0110, .0085, .0100)), k=.012)                                         # square chin
    F.groove(ell((k * .0290, -.0640, -.0960), (.012, .010, .006)), .0024, .008)
F.add(ell((0, -.0815, -.1010), (.0230, .0085, .0170)), k=.012); F.noise(.0011, .02, 41).noise(.0005, .007, 42)
for q in LO: F.add(tube([(q[0], q[1] + .001, -.090), (q[0] * .97, q[1] + .002, -.080)], [.0046, .0040]), k=.003)
crack(F, [(.004, -.095, -.088), (.007, -.092, -.104), (.004, -.090, -.120)], .0006, .002, 15); out['Jaw'] = F.mesh(); _U = [(.0495, -.006, -.0780, .0125, .0088), (.0385, -.031, -.0875, .0155, .0088), (.0265, -.057, -.0960, .0188, .0092), (.0145, -.0765, -.1010, .0208, .0098), (0, -.0835, -.1020, .0218, .0104)]; _U = _U[:4] + [(-a, *b) for a, *b in _U[::-1]]; _U = np.array(_U)
_R = [(.0510, -.007, -.080, .0135, .0062), (.0555, -.009, -.052, .0185, .0056), (.0600, -.011, -.022, .0165, .0052), (.0625, -.010, -.002, .0125, .0050)]
LJ = loft(_U[:, :3], _U[:, 3:], 6, (0, 0, 1), 0, (.4, .4))            # its branches lie behind the dried skin of the cheeks
CH = np.array([[(.0400, -.0780, -.0120), (.0530, -.0700, -.0080), (.0615, -.0560, -.0030), (.0655, -.0340, -.0010), (.0655, -.0100, -.0020)], [(.0285, -.0700, -.0320), (.0415, -.0660, -.0310), (.0510, -.0540, -.0300), (.0575, -.0340, -.0290), (.0600, -.0100, -.0280)],
    [(.0285, -.0660, -.0560), (.0375, -.0580, -.0570), (.0460, -.0460, -.0570), (.0540, -.0280, -.0550), (.0580, -.0080, -.0520)], [(.0325, -.0560, -.0880), (.0400, -.0420, -.0880), (.0455, -.0300, -.0850), (.0525, -.0140, -.0780), (.0565, -.0020, -.0700)]])          # dried skin from the cheekbone to the jaw: rows down, columns back
def cheek(nu, nv, fine):
    from scipy.interpolate import PchipInterpolator as Pc
    u, v = np.linspace(0, 1, nu), np.linspace(0, 1, nv); G = Pc(np.linspace(0, 1, 4), CH, axis=0)(v); G = Pc(np.linspace(0, 1, 5), G, axis=1)(u); du, dv = np.gradient(G, axis=1), np.gradient(G, axis=0); n = np.cross(du, dv); n /= np.linalg.norm(n, axis=-1)[..., None] + 1e-12; n *= np.sign(n[..., 0].mean())
    if fine: U, V_ = np.meshgrid(u, v); G = G + n * (.0005 * np.sin(17 * U + 5 * V_ + 1.5 * np.sin(7 * V_)) * np.sin(math.pi * V_) + .0002 * np.sin(41 * U + 9 * np.sin(5 * V_ + 1)) * np.sin(math.pi * V_))[..., None]
    i, j = np.meshgrid(np.arange(nv - 1), np.arange(nu - 1), indexing='ij'); i, j = i.ravel(), j.ravel(); q = np.stack([i * nu + j, i * nu + j + 1, (i + 1) * nu + j + 1, (i + 1) * nu + j], 1); f = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); A = G.reshape(-1, 3); N_ = n.reshape(-1, 3); x = A[f]; f = f if (np.cross(x[:, 1] - x[:, 0], x[:, 2] - x[:, 0]) * N_[f[:, 0]]).sum() > 0 else f[:, ::-1]
    B = A - N_ * .0024; e = [(j, j + 1) for j in range(0)] + [(r * nu, (r + 1) * nu) for r in range(nv - 1)]; rim = np.array([t for a, b in e for t in ((a, b, len(A) + b), (a, len(A) + b, len(A) + a))]); x = np.vstack([A, B])[rim]; ok = np.cross(x[0, 1] - x[0, 0], x[0, 2] - x[0, 0])[1] < 0; return np.vstack([A, B]), np.concatenate([f, f[:, ::-1] + len(A), rim if ok else rim[:, ::-1]])
out['Cheek.L'] = cheek(90, 80, True); LC = cheek(5, 4, False)
THR = join(loft([(0, -.054, -.040), (0, -.054, -.066), (0, -.046, -.098)], [(.0205, .031), (.0205, .031), (.0220, .029)], 6, (1, 0, 0)), loft([(0, -.090, .016), (0, -.089, -.004), (0, -.086, -.026)], [(.0030, .013), (.0035, .017), (.0040, .014)], 4, (1, 0, 0))); O = skel.SK
_a = math.radians(2.3); _c = np.array([0, 0, -.004]); CL = np.array([[1, 0, 0], [0, math.cos(_a), -math.sin(_a)], [0, math.sin(_a), math.cos(_a)]]).T                          # the jaw was sculpted open; closed to the slit of the bitmap
if ((np.array([[0, -.09, -.09]]) - _c) @ CL.T + _c)[0, 2] < -.09: CL = CL.T
LJ = (LJ[0] - _c) @ CL.T + _c, LJ[1]; out['Throat'] = THR
for n in ('Jaw', 'Teeth.low'): out[n] = ((out[n][0] - _c) @ CL.T + _c, out[n][1])
PATH['low'] = [np.c_[(t[:, :3] - _c) @ CL.T + _c, t[:, 3]] for t in PATH['low']]
np.savez(P / 'work/p_teeth.npz', up=np.array(PATH['up']), low=np.array(PATH['low'])); np.savez_compressed(P / 'work/s_skull.npz', names=np.array(list(out)), hinge=O + [0, .000, -.004], **{'low_Jaw_v': LJ[0] + O, 'low_Jaw_f': LJ[1], 'low_Throat_v': THR[0] + O, 'low_Throat_f': THR[1], 'low_Cheek.L_v': LC[0] + O, 'low_Cheek.L_f': LC[1]}, **{n + '_v': v + O for n, (v, f) in out.items()}, **{n + '_f': f for n, (v, f) in out.items()}); print({n: len(f) for n, (v, f) in out.items()})
