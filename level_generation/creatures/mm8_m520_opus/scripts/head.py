"""Step 1b: the one eye. Both human eyes and the ground between them are cut out of the cage and one eye is built in the middle, loop by loop from the border to the lids and
into the slit, so that lids, fold and pouch follow the eye. Reads work/body.npz, body_rig.npz; writes work/cage.npz (Body), cage_rig.npz and work/eye.json."""
from geo import *
from limb import border
from scipy.interpolate import RBFInterpolator
EC = np.array([0., -.1655, 1.661]); RE = .056; HA, UP, DN = .0465, .0165, .0140; IRIS = .0185      # ball centre and radius, half width of the slit, its height above and below, iris radius
m = Mesh.load(P / 'work/body.npz'); v, f, SKIN = m.p['Body']; r_ = np.load(P / 'work/body_rig.npz'); W, bn = r_['W'], [str(x) for x in r_['bn']]
f = [list(q) for q in f]; ctr = np.array([v[q].mean(0) for q in f]); ax = np.abs(ctr[:, 0]); lo = np.interp(ax, [0, .012, .030, .050, .070, .080], [1.6290, 1.6240, 1.6130, 1.6130, 1.6200, 1.632]); hi = np.interp(ax, [0, .05, .08], [1.706, 1.704, 1.690])
cut = (ax < .082) & (ctr[:, 1] < -.14) & (ctr[:, 2] > lo) & (ctr[:, 2] < hi); keep = [q for q, c in zip(f, cut) if not c]
# loose eyelid and socket pieces inside go too: only what hangs together with the crown stays
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
E = edges(keep); lab = connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (len(v), len(v))))[1]; top = lab[v[:, 2].argmax()]; keep = [q for q in keep if lab[q[0]] == top]
t = tri(keep); L = [l for l in border(t) if np.abs(v[l][:, 1]).max() < 9 and v[l][:, 2].min() > 1.58 and v[l][:, 1].max() < -.12]; print('borders', [len(l) for l in L]); loop = L[0]; B = v[loop]; n = len(loop)
yb = RBFInterpolator(np.vstack([B[:, [0, 2]], v[(v[:, 1] < -.15) & (np.abs(v[:, 0]) < .1) & (v[:, 2] > 1.705) & (v[:, 2] < 1.73)][:, [0, 2]]]), np.r_[B[:, 1], v[(v[:, 1] < -.15) & (np.abs(v[:, 0]) < .1) & (v[:, 2] > 1.705) & (v[:, 2] < 1.73)][:, 1]], kernel='thin_plate_spline', smoothing=1e-5)
ph = np.arctan2((B[:, 2] - EC[2]) / .042, B[:, 0] / .080); order = np.unwrap(ph); sg = np.sign(order[-1] - order[0]); print('monotone', (np.diff(order) * sg > 0).mean(), 'n', n)
u = np.sort((order - order[0]) * sg) * sg + order[0]; even = u[0] + sg * 2 * math.pi * np.arange(n) / n; even += (u - even).mean()
def slit(a, g, gz=None):
    """almond, g metres outside the opening; the upper edge is highest a little toward the nose side, the corners are pointed"""
    gz = g if gz is None else gz; c, s = np.cos(a), np.sin(a); x = (HA + g) * np.sign(c) * np.abs(c) ** .92; h = np.where(s > 0, UP, DN) + gz; k = np.clip(1 - np.abs(x / (HA + g)) ** 2.15, 0, 1) ** .86; return x, np.where(s > 0, h * k, -h * k) - .0016 * (x / HA) ** 2
def ball(x, z, R): return EC[1] - np.sqrt(np.clip(R ** 2 - x ** 2 - z ** 2, (.35 * R) ** 2, None))
rows = []
for k, (s, g, gz, R, mix) in enumerate([(1, -.004, -.0062, .0012, 0), (1, 0, 0, .0010, 0), (.97, .0016, .0018, .0052, 0), (.9, .0050, .0055, .0070, 0), (.8, .0095, .0100, .0066, .10), (.68, .0145, .0140, .0050, .35), (.5, .021, .0215, .0060, .7)]):
    a = even * s + u * (1 - s); x, z = slit(a, g, gz); y = ball(x, z, RE + R); p = np.stack([x, y * (1 - mix) + yb(np.c_[x, z + EC[2]]) * mix, z + EC[2]], 1); rows.append(p)
for w in (.42, .72): p = rows[6] * (1 - w) + B * w; p[:, 1] = p[:, 1] * .4 + .6 * yb(p[:, [0, 2]]); rows.append(p)
print('depth of the ball under the lids mm', [round(1e3 * float((np.linalg.norm(r - EC, axis=1) - RE).min()), 1) for r in rows[:4]])
rows = rows[::-1]; nv = len(v); V = np.vstack([v] + rows); G = []; prev = list(loop)
for k in range(len(rows)): cur = [nv + k * n + i for i in range(n)]; G += [[prev[i], cur[i], cur[(i + 1) % n], prev[(i + 1) % n]] for i in range(n)]; prev = cur
fn = un(np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])); q = np.array(G[0]); nn = np.cross(V[q[1]] - V[q[0]], V[q[2]] - V[q[0]]); G = G if nn[1] < 0 else [g[::-1] for g in G]
Wn = np.zeros((len(V) - nv, W.shape[1]), W.dtype); Wn[:, bn.index('head')] = 1; at = np.vstack([W, Wn]); lid = np.zeros(len(V)); lid[nv:] = np.repeat(np.arange(len(rows)) + 1, n)
V, F, at, lid = compact(V, keep + G, at, lid); fr = (lid > 0) & (lid <= 3); V = smooth(V, edges(F), 3, .5, fr * 1.)
o = Mesh(); o.add('Body', V, F, SKIN); o.save(P / 'work/cage.npz'); np.savez(P / 'work/cage_rig.npz', W=at, bn=r_['bn'], J=r_['J'], JT=r_['JT'], lid=lid); (P / 'work/eye.json').write_text(json.dumps(dict(c=EC.tolist(), r=RE, iris=IRIS, half=HA, up=UP, dn=DN, n=n)))
