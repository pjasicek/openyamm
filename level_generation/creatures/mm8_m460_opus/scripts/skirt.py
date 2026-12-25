"""Step 1d: the long skirt (closed grid, uneven tube folds from the belt down, widening), the belt of gold beads, the front cloth (red pointed band with stones, cream strips, two short pairs), the broad
gold cuffs. Grids carry row and column data so the game mesh thins the same surface. Writes work/skirt.blend and work/skirt_lines.npz."""
exec(open(__file__.replace('skirt.py', 'helpers.py')).read())
TL = np.load(P / 'work/top_lines.npz'); wl = TL['waist']; keep = []; c0 = wl.mean(0); an = np.arctan2(wl[:, 0], -(wl[:, 1] - c0[1])) % (2 * math.pi); r0 = np.hypot(wl[:, 0], wl[:, 1] - c0[1]); i = np.argsort(an); an, r0 = an[i], r0[i]; r0 = np.convolve(np.pad(r0, 20, mode='wrap'), np.ones(41) / 41, 'valid'); wr = lambda t: np.interp(t % (2 * math.pi), np.r_[an[-1] - 2 * math.pi, an, an[0] + 2 * math.pi], np.r_[r0[-1], r0, r0[0]]); print('waist centre', c0.round(3))
def noise1(u, seed, k=4): g = np.random.default_rng(seed); return sum(g.uniform(.4, 1) * np.sin(2 * math.pi * (i + 1) * u + g.uniform(0, 6.28)) for i in range(k)) / k
NP = 8; C, R = 450, 130; ZT, ZC = 1.092, 1.072; rng = np.random.default_rng(12); w = np.cumsum(rng.uniform(.75, 1.35, NP)); w = np.r_[0, w] / w[-1]; dp = rng.uniform(.80, 1.20, NP); dp = np.r_[dp, dp[0]]; birth = rng.uniform(0, .05, NP); birth = np.r_[birth, birth[0]]; ph = rng.uniform(0, 6.28, 3)
u = np.linspace(0, 1, C, endpoint=False); th = 2 * math.pi * u; hw, hf, hb = .272, .220, .258; ZH = .036 + .029 * np.maximum(np.cos(th), 0) ** 1.4      # the hem lies a little higher in front: bare toes look out
rows = []
for j in range(R):
    if j < 8: v = 0.; z = np.full(C, ZT + (ZC - ZT) * j / 8)
    else: v = (j - 8) / (R - 9); z = ZC + (ZH - ZC) * v
    g = v; ell = 1 / np.sqrt((np.sin(th) / hw) ** 2 + (np.cos(th) / np.where(np.cos(th) > 0, hf, hb)) ** 2)
    q = (u + .008 * np.sin(3.0 * v + 2 * math.pi * u + ph[0]) + .004 * np.sin(6 * v - 4 * math.pi * u + ph[1])) % 1.; k = np.interp(q, w, np.arange(NP + 1)); f = np.cos(2 * math.pi * k); d = np.interp(k, np.arange(NP + 1), dp) * ss(np.interp(k, np.arange(NP + 1), birth) - .05, np.interp(k, np.arange(NP + 1), birth) + .20, v)
    front = np.exp(-(((th + math.pi) % (2 * math.pi) - math.pi) / .42) ** 2); prof = np.where(f > 0, np.abs(f) ** .80, -np.abs(f) ** .65 * .9) * d * (1 - .55 * front); fine = np.cos(2 * math.pi * k * 5.0 + 1.6 * np.sin(5 * u * 2 * math.pi)) * ss(0, .02, v) * ss(.42, .08, v)
    crk = noise(u * 26 + v * 9, v * 24 - u * 10, 4, 8, .7, 2.4) * .0022 * ss(.30, .55, v)                                       # crinkled, worn cloth on the lower half
    base = (wr(th) - .004) * (1 - g) + ell * g; r = base + (.0030 * ss(0, .05, v) + .0300 * v) * prof + .0026 * fine + .003 * noise1(u + .07 * v, 3) * ss(.1, .5, v) + crk + .003 * ss(0, .04, v); cy = c0[1] * (1 - v) + .004 * v
    rows.append(np.c_[np.sin(th) * r, cy - np.cos(th) * r, z + .004 * prof * v ** 5])
vv, f = grid(np.array(rows)); o = fix(obj('Skirt', vv, f, 'robe')); keep.append('Skirt'); SK = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get()); print('SKIRT hem', np.ptp(rows[-1], axis=0).round(3), 'y', rows[-1][:, 1].min().round(3), rows[-1][:, 1].max().round(3))
# ---- belt of beads
NB = 56; ring = []
for t_ in np.linspace(0, 2 * math.pi, NB * 10, endpoint=False):
    d = Vector((math.sin(t_), -math.cos(t_), 0)); hz = [SK.ray_cast(Vector((0, c0[1], z_)) + d * .4, -d)[0] for z_ in (1.066, 1.074)]; p = max((np.array(h) for h in hz if h is not None), key=lambda p: np.hypot(p[0], p[1] - c0[1])); p[2] = 1.079 - .003 * math.cos(t_); ring.append(p + np.array(d) * .0045)
ring = np.array(ring); 
for _ in range(60): ring = (np.roll(ring, 1, 0) + 2 * ring + np.roll(ring, -1, 0)) / 4
al = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([ring, ring[:1]]), axis=0), axis=1))]; ring = np.array([np.interp(np.linspace(0, al[-1], NB * 10, endpoint=False), al, np.r_[ring[:, a], ring[0, a]]) for a in range(3)]).T; rad = .0088 * np.sqrt(np.clip(1 - (2 * ((np.arange(NB * 10) / 10) % 1) - 1) ** 2, .14, 1)); o_ = ring - [0, c0[1], 0]; o_[:, 2] = 0; o_ /= np.linalg.norm(o_, axis=1)[:, None]; a = np.linspace(0, 2 * math.pi, 16, endpoint=False)
vv, f = grid(np.array([ring[i] + np.outer(np.cos(a) * rad[i], o_[i]) + np.outer(np.sin(a) * rad[i], (0, 0, 1)) for i in range(len(ring))]), close_v=True); fix(obj('Belt', vv, f, 'gold')); keep.append('Belt'); print('BELT', np.ptp(ring, axis=0).round(3), 'front', ring[0].round(3))
# ---- front cloth: panels that hang plumb from under the belt in front of the skirt
zs = np.linspace(1.076, .40, 60); xs = np.linspace(-.115, .115, 24); Y = np.array([[min((h[0][1] if (h := SK.ray_cast(Vector((x + dx, -.6, z)), Vector((0, 1, 0))))[0] is not None else 0) for dx in (-.008, 0, .008)) for x in xs] for z in zs])
env = np.minimum.accumulate(Y.min(1)); env = np.convolve(np.pad(env, 6, mode='edge'), np.ones(13) / 13, 'valid'); curve = lambda x: .75 * (x / .115) ** 2 * .013      # follows the round of the belly a little
def yy(x, z): return np.interp(z, zs[::-1], env[::-1]) + curve(x) * ss(.4, 1.0, z) - .008 * ss(.62, .45, z) + .012 * ss(1.00, 1.074, z)
def strip(name, m, xa, wa, xb, wb, z1, end, off, seed, n=64, tk=.0030, tip=None):
    """Panel from (centre xa, half width wa) at the belt to (xb, wb) at the end z1; end(t): how much higher the end lies at t -1..1 across."""
    T_ = np.linspace(-1, 1, 9); rows = []; g = np.random.default_rng(seed); a1, a2 = g.uniform(0, 6, 2)
    for v in np.linspace(0, 1, n):
        t = np.r_[T_, T_[::-1]]; z = 1.079 + (z1 + end(t) - 1.079) * v; q = (1.079 - z) / (1.079 - z1); hw = wa + (wb - wa) * q; x = xa + (xb - xa) * q + t * hw; back = np.r_[np.zeros(9), np.ones(9)]
        y = yy(x, z) - off + back * tk + (.0016 * np.sin(5 * v + a1 + t) + .0012 * np.sin(9 * v + a2 - 2 * t)) * ss(.1, .5, v); rows.append(np.c_[x, y, z])
    vv, f = grid(np.array(rows), cap0=True, cap1=True); fix(obj(name, vv, f, m)); keep.append(name); return np.array(rows)
point = lambda h: (lambda t: h * np.abs(t)); slant = lambda h, s: (lambda t: h * (1 + s * t) / 2)
for s, k in (('.L', 1), ('.R', -1)):
    strip('ShortRed' + s, 'red', k * .062, .017, k * .092, .022, .760, slant(.022, k), .0015, 5 + k); strip('ShortCream' + s, 'cream', k * .060, .013, k * .097, .015, .885, slant(.020, k), .0062, 9 + k); strip('LongCream' + s, 'cream', k * .032, .011, k * .093, .0190, .560, slant(.026, k), .0078, 13 + k)
RB = strip('Band', 'red', 0, .021, 0, .076, .452, point(.072), .0112, 1); strip('Tab', 'cream', 0, .0165, 0, .0215, .955, point(.012), .0145, 2, n=30)
BB = BVHTree.FromObject(bpy.data.objects['Band'], bpy.context.evaluated_depsgraph_get()); ST = [(-.0125, .925, .0062), (.0125, .925, .0062), (0, .889, .0092), (-.0155, .852, .0070), (.0155, .852, .0070), (0, .812, .0088), (-.0160, .776, .0078), (.0160, .776, .0078), (0, .732, .0125), (-.0205, .682, .0135), (.0205, .682, .0135), (0, .614, .0255), (-.0285, .566, .0120), (.0285, .566, .0120), (0, .528, .0120)]; vs, fs = [], []; g = np.random.default_rng(8)
for x, z, r in ST:                                         # uneven pale stones, domed
    h = BB.ray_cast(Vector((x, -.7, z)), Vector((0, 1, 0))); y0 = h[0][1]; b = len(vs); A = np.linspace(0, 2 * math.pi, 24, endpoint=False); wob = 1 + .07 * np.cos(2 * A + g.uniform(0, 6)) + .05 * np.cos(3 * A + g.uniform(0, 6))
    for q, hh in ((1., .0015), (.98, -.0020), (.80, -.0050), (.45, -.0072)): vs += np.c_[x + np.cos(A) * r * q * wob, np.full(24, y0 + hh * min(1, r / .012 + .25)), z + np.sin(A) * r * q * wob].tolist()
    vs.append([x, y0 - .0080 * min(1, r / .012 + .25), z]); fs += [(b + i * 24 + j, b + i * 24 + (j + 1) % 24, b + (i + 1) * 24 + (j + 1) % 24, b + (i + 1) * 24 + j) for i in range(3) for j in range(24)] + [(b + 72 + j, b + 72 + (j + 1) % 24, b + 96) for j in range(24)]
st_ = fix(obj('Stones', vs, fs, 'stone')); keep.append('Stones')
if np.mean([p.normal.y for p in st_.data.polygons]) > 0: st_.data.flip_normals()
# ---- cuffs
from bpy import data as D_
sk = take('skin', ['Skin', 'Hand.L', 'Hand.R']); pts = np.vstack([coords(x) for x in sk.values()]); [bpy.data.objects.remove(x) for x in sk.values()]; CU = {}
for s, k in (('.L', 1), ('.R', -1)):
    w_, e_ = J['wrist' + s][0], J['lowerarm01' + s][0]; d = (e_ - w_) / np.linalg.norm(e_ - w_); q = pts[(np.linalg.norm(pts - w_, axis=1) < .16)]; t = (q - w_) @ d; r_ = q - w_ - np.outer(t, d); up = np.array([0, 0, 1.]) - d * d[2]; up /= np.linalg.norm(up); sd = np.cross(d, up); al_ = np.arctan2(r_ @ sd, r_ @ up); A = np.linspace(-math.pi, math.pi, 48, endpoint=False)
    def ell(t0):                                           # the arm's own oval at this place
        m = np.abs(t - t0) < .010; return np.array([np.linalg.norm(r_[m & (np.abs((al_ - a + math.pi) % (2 * math.pi) - math.pi) < .16)], axis=1).max() for a in A])
    Lc = np.linspace(.004, .098, 12); E = np.array([ell(x) for x in Lc]); 
    for _ in range(10): E = (np.roll(E, 1, 1) + 2 * E + np.roll(E, -1, 1)) / 4
    E = E * .55 + E.mean(1, keepdims=True) * .45; E = np.maximum.accumulate(E, 0) ; prof = [(.012, .0010), (.0060, .0030), (.0040, .0052), (.0052, .0072), (.0090, .0080), (.0125, .0070), (.0150, .0052), (.040, .0046), (.066, .0050), (.0835, .0062), (.0870, .0084), (.0915, .0098), (.0955, .0088), (.0970, .0064), (.0945, .0040), (.0860, .0012)]      # t from the wrist, height over the arm: rolled edges, turned in at both ends
    rr = []
    for t0, h in prof: Et = np.array([np.interp(max(t0, .004), Lc, E[:, j]) for j in range(48)]); rr.append(w_ + d * t0 + np.outer(np.cos(A) * (Et + h), up) + np.outer(np.sin(A) * (Et + h), sd))
    vv, f = grid(np.array(rr)); fix(obj('Cuff' + s, vv, f, 'gold')); keep.append('Cuff' + s); CU[s] = np.array(rr); print('CUFF', s, 'radius mm', (E.mean(1)[[0, -1]] * 1000).round(1))
np.savez(P / 'work/skirt_lines.npz', ring=ring, env=np.c_[zs, env], stones=np.array(ST), cuffL=CU['.L'], cuffR=CU['.R']); save('skirt', keep)
