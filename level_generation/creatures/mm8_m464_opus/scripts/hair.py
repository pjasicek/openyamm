"""Step 1f: short tousled hair: a shell over the skull and clumps of fine tapered strands that lie along one smooth flow from the crown, uneven V-shaped fringe, a sideburn that runs out of the side hair, ears free, nape running out in points.
Writes work/hair.npz ('Hair.shell' closed cap, 'Hair.locks' strands) and work/locks.npz (paths, for the game mesh)."""
from limb import *
HAIR = (.56, .27, .13); H = Mesh.load(P / 'work/head.npz'); hv, hf, _ = H.p['Skin']; hf = tri(np.asarray(hf)); rng = np.random.default_rng(7)
C0 = np.array([0, -.035, 0.]); W = np.array([.006, .034, 1.655])                 # azimuth axis; the crown the hair falls from
# skull without the ears: radius map in spherical angles round a point inside the head
O = np.array([0, -.020, 1.560]); T0 = Tree(hv, hf); na, nb = 180, 90; az = np.linspace(-math.pi, math.pi, na, endpoint=False); el = np.linspace(-math.pi / 2, math.pi / 2, nb); A, B = np.meshgrid(az, el, indexing='ij'); D = np.stack([np.sin(A) * np.cos(B), -np.cos(A) * np.cos(B), np.sin(B)], -1)
R0 = T0.ray(np.tile(O, (na * nb, 1)), D.reshape(-1, 3), .5)[0].reshape(na, nb); R0 = np.where(np.isfinite(R0), R0, .08); side = np.exp(-((np.abs(A) - math.radians(92)) / .33) ** 2) * np.exp(-((B + .22) / .45) ** 2); lim = .064 / np.maximum(np.abs(np.sin(A)) * np.cos(B), .5); R0 = np.where(side > .25, np.minimum(R0, lim), R0); RS = gaussian_filter(R0, (2.2, 2.2), mode=('wrap', 'nearest'))
def sph(p): d = p - O; r = np.linalg.norm(d, axis=-1); return np.arctan2(d[..., 0], -d[..., 1]), np.arcsin(np.clip(d[..., 2] / r, -1, 1)), r
def rs(a, b): return map_coordinates(np.pad(RS, ((0, 1), (0, 0)), mode='wrap'), [((a + math.pi) / (2 * math.pi) * na) % na, (b + math.pi / 2) / math.pi * (nb - 1)], order=1)
NAPE = [[121, 1.496], [128, 1.480], [136, 1.4665], [143, 1.474], [148, 1.492], [153, 1.476], [163, 1.4645], [171, 1.468], [177, 1.489], [183, 1.488], [189, 1.472], [196, 1.4665], [204, 1.476], [208, 1.491], [213, 1.478], [222, 1.468], [231, 1.480], [239, 1.496]]      # the nape runs out in four uneven groups
_N = [[a if a <= 180 else a - 360, z] for a, z in NAPE]; _N = sorted(_N) ; _E = [[-180, 1.4885], [180, 1.4885]]
OUT = np.array(sorted([[-121, 1.496], [-111, 1.545], [-100, 1.568], [-81, 1.562], [-73, 1.518], [-65, 1.512], [-57, 1.548], [-46, 1.571], [-37, 1.576], [-29, 1.588], [-20, 1.600], [-13, 1.600], [-7, 1.588], [-1, 1.575], [5, 1.584], [11, 1.597], [19, 1.603], [27, 1.592], [35, 1.577], [46, 1.572], [57, 1.550], [65, 1.514], [73, 1.518], [81, 1.562], [100, 1.568], [111, 1.545]] + _E + [x for x in _N if x[0] != -121]))
def _fringe():
    """the outline over the forehead, read off the front master: three masses, two or three points each; pixels -> azimuth, height"""
    S = json.loads((P / 'scripts/face.json').read_text()); q = np.array(S['fringe'], float); x, z = (q[:, 0] - 640) * S['k'], S['z0'] - (q[:, 1] - 556) * S['k']; y = T0.ray(np.c_[x, np.full(len(x), -.6), z], [0, 1, 0])[0] - .6; return np.c_[x, y, z]
FRP = _fringe(); _a = np.degrees(np.arctan2(FRP[:, 0], -(FRP[:, 1] - C0[1]))); _g = FRP[:, 2] > 1.5145 + (556 - 270) * .000283; _o = np.vstack([np.c_[_a, FRP[:, 2] - .002 * _g], np.c_[_a[_g] - 4.5, FRP[_g, 2] + .001], np.c_[_a[_g] + 4.5, FRP[_g, 2] + .001]]); _o = _o[np.argsort(_o[:, 0])]; OUT = np.vstack([OUT[OUT[:, 0] < _a[0] - 6], _o, OUT[OUT[:, 0] > _a[-1] + 6]])
def azs(p): return np.degrees(np.arctan2(p[..., 0], -(p[..., 1] - C0[1])))
def azh(p): return np.degrees(np.abs(np.arctan2(p[..., 0], -(p[..., 1] - C0[1]))))
def zmin(p): return np.interp(azs(p), OUT[:, 0], OUT[:, 1])
def vol(p):
    """how far the hair stands off the skull"""
    z, a = p[..., 2], azh(p); d = z - zmin(p); top = .0135 + .0055 * np.sin(np.radians(np.minimum(a, 120)) * 1.3) * ss(1.63, 1.59, z); nape = .45 + .55 * ss(1.46, 1.55, z); top = top + .0045 * ss(1.56, 1.60, z) + .0025; return top * (.38 + .62 * np.where(a > 105, nape, ss(.0, .035, d))) * np.where((a > 55) & (a < 105), .55 + .45 * ss(1.53, 1.585, z), 1)
def on(p, h):
    a, b, _ = sph(p); r = rs(a, b) + h; return O + np.stack([np.sin(a) * np.cos(b), -np.cos(a) * np.cos(b), np.sin(b)], -1) * r[..., None]
def noise(p, f, seed):
    """smooth noise on the head, about -1..1"""
    r = np.random.default_rng(seed); o = 0
    for _ in range(5): k = r.normal(0, 1, 3); k *= f / np.linalg.norm(k); o = o + np.sin(p @ k * 2 * math.pi + r.uniform(0, 6.3))
    return o / 2.2
def flow(p, tw):
    n = un(p - O); g = p - W; a = azh(p)[:, None]; s = np.sign(p[:, :1] + 1e-9); down = np.array([0, 0, -1.])
    d = un(g) + down * ss(.03, .10, np.linalg.norm(g, axis=1))[:, None] * .9; d = d + np.array([0, -1., -.1]) * ss(62, 20, a) * .5 + np.array([0, .55, 0]) * ss(78, 100, a) * ss(160, 115, a) + np.array([0, -.20, -.5]) * np.exp(-((a - 66) / 12) ** 2) + np.array([.22, 0, 0]) * ss(35, 5, a)
    d = d - n * (d * n).sum(1, keepdims=True); d = un(d); b = np.cross(n, d); return un(d * np.cos(tw)[:, None] + b * np.sin(tw)[:, None]), n
rng = np.random.default_rng(7); N = 980; K = 16
cand = np.c_[rng.uniform(-math.pi, math.pi, 16000), np.arcsin(rng.uniform(-.75, 1, 16000))]; cp = O + np.c_[np.sin(cand[:, 0]) * np.cos(cand[:, 1]), -np.cos(cand[:, 0]) * np.cos(cand[:, 1]), np.sin(cand[:, 1])] * rs(cand[:, 0], cand[:, 1])[:, None]; cp = cp[cp[:, 2] > zmin(cp) + .006]
sel = [0]; d2 = np.linalg.norm(cp - cp[0], axis=1)
while len(sel) < N: i = int(d2.argmax()); sel.append(i); d2 = np.minimum(d2, np.linalg.norm(cp - cp[i], axis=1))
i = np.argsort(np.linalg.norm(cp - W, axis=1))[:900]; sel[-70:] = list(rng.choice(i, 70, replace=False)); root = cp[sel]; a = azh(root); L = np.interp(a, [0, 40, 65, 90, 120, 180], [.056, .054, .046, .044, .050, .056]) * rng.uniform(.75, 1.25, N)
tousle = .55 * noise(root, 14, 3) + .30 * noise(root, 32, 5) + rng.normal(0, .10, N)                     # neighbours turn together
cv = .45 * noise(root, 18, 9) + rng.normal(0, .12, N); lift = np.maximum(noise(root, 40, 21), 0) * .0070 * np.interp(a, [0, 40, 62, 105, 125, 180], [1, .9, .25, .35, .9, .7]) * ss(1.49, 1.55, root[:, 2]); over = np.where(rng.random(N) < .28, rng.uniform(.004, .013, N), rng.uniform(-.009, .003, N)) * np.where(a > 110, .45, 1) * np.where(a < 45, .55, 1)
P_ = np.zeros((N, K, 3)); Nn = np.zeros_like(P_); q = root.copy()
for k in range(K):
    t = k / (K - 1); h = vol(q) * (.52 + .54 * t) + lift * t ** 1.5 + .0010 * np.sin(math.pi * t); P_[:, k] = on(q, h); d, n = flow(q, tousle * (1 - .4 * t) + cv * t); Nn[:, k] = n; q = on(q + d * (L / (K - 1))[:, None], 0.)
for i in range(N):                                          # a tip passes the outline only by its own bit; longer clumps are shortened, not cut
    low = P_[i, :, 2] < zmin(P_[i]) - over[i]
    if low.any(): j = max(int(np.argmax(low)), 5); s_ = np.linspace(0, j, K); P_[i] = np.stack([np.interp(s_, np.arange(K), P_[i, :, c]) for c in range(3)], 1); Nn[i] = un(np.stack([np.interp(s_, np.arange(K), Nn[i, :, c]) for c in range(3)], 1))
wd = rng.uniform(.0036, .0066, N) * np.interp(np.linalg.norm(root - W, axis=1), [0, .03], [.8, 1.])
def strand(p, n, r, S=6):
    """tapered strand: half round, ends in a point"""
    k = len(p); t = np.linspace(0, 1, k); d = un(np.gradient(p, axis=0)); b = un(np.cross(n, d)); m = np.cross(d, b); rr = r * np.interp(t, [0, .15, .55, .85, 1], [.55, 1, .95, .5, .04]); an = np.linspace(0, 2 * math.pi, S, endpoint=False); return p[:, None] + rr[:, None, None] * (np.cos(an)[None, :, None] * b[:, None] * 1.25 + np.sin(an)[None, :, None] * m[:, None] * .9)
SF = np.array([[r * 6 + s_, r * 6 + (s_ + 1) % 6, (r + 1) * 6 + (s_ + 1) % 6, (r + 1) * 6 + s_] for r in range(K - 1) for s_ in range(6)])
def clump(p, n, w, rg):
    """strands side by side that meet again near the tip, each with its own length, height and small wave"""
    k = len(p); t = np.linspace(0, 1, k); d = un(np.gradient(p, axis=0)); b = un(np.cross(n, d)); m = int(rg.integers(8, 12)); o = []
    for x in np.linspace(-1, 1, m) + rg.uniform(-.10, .10, m):
        f = np.interp(t, [0, .2, .5, .8, 1], [.75, 1, .92, .55, .22]); off = x * w * f + w * .16 * np.sin(t * rg.uniform(2, 5) + rg.uniform(0, 6.3)) * t; h = (1 - x * x) * .0016 * f + rg.uniform(-.0005, .0008) + .0009 * np.sin(t * rg.uniform(1, 4) + rg.uniform(0, 6.3)) * t; q = p + off[:, None] * b + h[:, None] * n; e = rg.uniform(.74, 1.) if abs(x) > .25 else rg.uniform(.9, 1.); s_ = np.linspace(0, e * (k - 1), k); q = np.stack([np.interp(s_, np.arange(k), q[:, c]) for c in range(3)], 1); o.append(strand(q, n, w * rg.uniform(.15, .23)))
    return o
# shell
u = np.linspace(-math.pi, math.pi, 200, endpoint=False); vv = np.linspace(0, 1, 70); rows = []
def low_el(a):
    """elevation where the outline lies at each azimuth"""
    e = np.linspace(-1.2, 1.5, 200); p = O + np.stack([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)], -1) * rs(np.full(200, a), e)[:, None]; ok = p[:, 2] > zmin(p) + .004; return e[np.argmax(ok & (np.cumsum(~ok[::-1])[::-1] == 0))]
E0 = gaussian_filter(np.array([low_el(x) for x in u]), 1.0, mode='wrap')
def shell(a, t, e0, off=0.):
    b = e0 + (math.pi / 2 - .02 - e0) * t; d = np.stack([np.sin(a) * np.cos(b), -np.cos(a) * np.cos(b), np.sin(b)], -1); p = O + d * rs(a, b)[..., None]; h = vol(p) * .60 * ss(-.02, .10, t) + off + .0004; return O + d * (rs(a, b) + h)[..., None]
if __name__ == '__main__':
    U, V = np.meshgrid(u, vv, indexing='xy'); s = shell(U, V, np.tile(E0, (70, 1))); inn = shell(u, 0 * u + .0, E0, -.004); v, f = grid(np.concatenate([inn[None], s]), cap1=True); m = Mesh(); m.add('Hair.shell', v, outward(v, f), tuple(np.array(HAIR) * .8)); V_, F_, o = [], [], 0
    for i in range(N):
        for g in clump(P_[i], Nn[i], wd[i], rng): V_.append(g.reshape(-1, 3)); F_.append(SF + o); o += K * 6
    F_ = np.vstack(F_); t = tri(F_[:1])[0]; V_ = np.vstack(V_); c_ = V_[:6].mean(0); nr = np.cross(V_[t[1]] - V_[t[0]], V_[t[2]] - V_[t[0]]); F_ = F_[:, ::-1] if nr @ (V_[t[0]] - c_) < 0 else F_
    m.add('Hair.locks', V_, F_, HAIR); m.save(P / 'work/hair.npz'); np.savez(P / 'work/locks.npz', p=P_, n=Nn, w=wd, root=root); print('locks', N, 'tris', len(F_) * 2, 'top', s[..., 2].max(), V_[:, 2].max())
