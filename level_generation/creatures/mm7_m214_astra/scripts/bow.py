"""The recurve bow and the arrow, in their own node frames -> work/bow.npz, work/arrow.npz (v, f, m = material per face, mats). bow.py [high]
Bow: origin in the middle of the grip, z along the upper limb, y towards the string (at rest at y BRACE, tied at z +-TIE). Arrow: z to the tip, nock at -.386, tip at .416."""
import sys, numpy as np
from pathlib import Path
from scipy.interpolate import PchipInterpolator
P = Path(__file__).resolve().parents[1]; HI = 'high' in sys.argv; BRACE, TIE, NZ = .178, .590, .074
MATS = ['wrap', 'riser', 'wood', 'horn', 'bronze']; V, F, M = [], [], []
def ring(c, t, w, d, n, pw):                               # a superellipse, w across (x), d deep (in the bow's plane)
    nrm = np.array([0, t[2], -t[1]]); a = (np.arange(n) + .5) * 2 * np.pi / n; q = lambda x: np.sign(x) * np.abs(x) ** (2 / pw); return c + np.outer(q(np.cos(a)) * w / 2, [1, 0, 0]) + np.outer(q(np.sin(a)) * d / 2, nrm)
def tube(rings, mats, caps=(True, True), vs=V, fs=F, ms=M):
    b = len(vs); n = len(rings[0]); [vs.append(p) for r in rings for p in r]
    for i in range(len(rings) - 1):
        for k in range(n): a, c = b + i * n + k, b + i * n + (k + 1) % n; fs.append((a, c, c + n)); fs.append((a, c + n, a + n)); ms.extend([mats[i]] * 2)
    for end, on in ((0, caps[0]), (len(rings) - 1, caps[1])):
        if on:
            o = b + end * n; m = mats[0 if end == 0 else -1]
            for k in range(1, n - 1): fs.append((o, o + k + 1, o + k) if end == 0 else (o, o + k, o + k + 1)); ms.append(m)
line = PchipInterpolator([0, .06, .13, .22, .34, .46, .55, .59, .618, .640], [0, .001, .006, .019, .064, .139, .175, .178, .157, .112])       # the back of the C with tips that curl away again
# z, width, depth, material of the band above it. Steps: two stations close together
ST = [(0, .0190, .0225, 0), (.030, .0190, .0225, 0), (.052, .0205, .0245, 0), (.053, .0285, .0345, 4), (.060, .0285, .0345, 4), (.061, .0265, .0340, 1), (.100, .0290, .0430, 1), (.182,.036,.049,1),(.190,.041,.054,4),(.213,.041,.054,1),(.229,.035,.034,2),
      (.31,.032,.026,2),(.40,.028,.023,2),(.48,.027,.022,2),(.526,.026,.022,4),(.542,.026,.022,3),
      (.55,.023,.019,3),(.592,.022,.021,3),(.614,.019,.018,3),(.640,.008,.01,3)]
def bow():
    n = 28 if HI else 8; pw = 3.0 if HI else 2.6; up = lambda z: z if z < .031 else .600 + (z - .600) * (1 if z > .6 else .533 / .547) if z > .06 else z + .014; ST_ = [(up(z), w, d, m) for z, w, d, m in ST]; st = [(-z, w, d, None) for z, w, d, _ in ST[:0:-1]] + ST_; bands = [m for *_, m in ST[-2::-1]] + [m for *_, m in ST[:-1]]; zs = np.array([s[0] for s in st]); W, D = [np.array([s[i] for s in st]) for i in (1, 2)]
    if HI: zz = np.unique(np.r_[zs, np.arange(-.64, .6401, .004)]); bands = [bands[min(np.searchsorted(zs, (a + b) / 2) - 1, len(bands) - 1)] for a, b in zip(zz[:-1], zz[1:])]; W, D, zs = np.interp(zz, zs, W), np.interp(zz, zs, D), zz
    R = []
    for z, w, d in zip(zs, W, D): e = 1e-3; f = lambda q: float(line(min(abs(q), .64))); t = np.array([0, f(z + e) - f(z - e), 2 * e]); t /= np.linalg.norm(t); R.append(ring(np.array([0, f(z), z]), t, w, d, n, pw))
    tube(R, bands)
def arrow():
    vs, fs, ms = [], [], []; k = 16 if HI else 6; c = lambda r, z: np.c_[r * np.cos(np.arange(k) * 2 * np.pi / k), r * np.sin(np.arange(k) * 2 * np.pi / k), np.full(k, z)]
    tube([c(.0042, -.386), c(.0042, -.372), c(.0036, -.370), c(.0036, .345), c(.0052, .348), c(.0046, .366)], [1, 1, 0, 2, 2], (True, True), vs, fs, ms); b = len(vs)      # nock, shaft, socket of the head
    h = [(0, 0, .416), (.021, 0, .345), (.015, 0, .336), (0, 0, .352), (-.015, 0, .336), (-.021, 0, .345), (0, .0055, .358), (0, -.0055, .358)]; [vs.append(np.array(x, float)) for x in h]
    for s in (6, 7):
        for a, b_ in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0)): fs.append((b + s, b + b_, b + a) if s == 6 else (b + s, b + a, b + b_)); ms.append(2)
    for i in range(3):                                      # vanes: a thin wedge, each closed
        a = np.pi / 2 + i * 2 * np.pi / 3; r, t = np.array([np.cos(a), np.sin(a), 0]), np.array([-np.sin(a), np.cos(a), 0]); o = len(vs); prof = [(.003, -.366), (.0195, -.362), (.0185, -.318), (.003, -.262)]
        for s in (1, -1): [vs.append(r * x + t * s * (.0011 if x < .01 else .0005) + np.array([0, 0, z])) for x, z in prof]
        for q in ((0, 1, 2), (0, 2, 3)): fs.append(tuple(o + x for x in q)); fs.append(tuple(o + 4 + x for x in q[::-1])); ms.extend([3, 3])
        for x in range(4): u, w = x, (x + 1) % 4; fs.append((o + w, o + u, o + 4 + u)); fs.append((o + w, o + 4 + u, o + 4 + w)); ms.extend([3, 3])
    return vs, fs, ms
def orient(v, f):                                          # outward by component
    v, f = np.array(v, float), np.array(f); lab = np.arange(len(v))
    while 1:
        l2 = lab.copy(); [np.minimum.at(l2, f[:, i], lab[f].min(1)) for i in range(3)]
        if (l2 == lab).all(): break
        lab = l2
    for c in np.unique(lab): k = lab[f[:, 0]] == c; t = v[f[k]]; vol = np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() / 6; f[k] = f[k][:, ::-1] if vol < 0 else f[k]
    return v, f
bow(); v, f = orient(V, F); v[:,0]*=.94; v[:,1]*=np.interp(abs(v[:,2]),[.056,.090],[.94,1]); s = '_hi' if HI else ''; np.savez(P / f'work/bow{s}.npz', v=v, f=f, m=np.array(M), mats=MATS, brace=BRACE, tie=TIE, nz=NZ); print('bow', len(v), 'verts', len(f), 'tris', v.min(0).round(3), v.max(0).round(3))
v, f, m = arrow(); v, f = orient(v, f); np.savez(P / f'work/arrow{s}.npz', v=v, f=f, m=np.array(m), mats=['shaft', 'nock', 'copper', 'fletch']); print('arrow', len(v), 'verts', len(f), 'tris', v.min(0).round(3), v.max(0).round(3))
