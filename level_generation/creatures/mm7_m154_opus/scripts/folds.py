"""Step 1b2 (venv python): folds in the hung tunic. work/tunic_hang.npz -> work/tunic_sim.npz. Ridges with a furrow beside them run from the belt, the armpits and the shoulder strap and fade out, staggered; the cloth
bags a little over the belt; the skirt hangs in waves that deepen to an even hem; rolls round the short sleeves. The middle of the chest stays calm for the tree."""
import numpy as np, json
from pathlib import Path
P = Path(__file__).resolve().parents[1]; Q = np.load(P / 'work/tunic_hang.npz'); T = np.load(P / 'work/tunic_cage.npz'); V, F = Q['v'].copy(), Q['f']; n0 = len(T['v']); J = json.loads((P / 'work/body_joints.json').read_text())
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
unit = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def normals(v):
    n = np.zeros_like(v); f = np.cross(v[F[:, 2]] - v[F[:, 0]], v[F[:, 3]] - v[F[:, 1]]); [np.add.at(n, F[:, k], f) for k in range(4)]; return unit(n)
N = normals(V); z = V[:, 2]; th = np.degrees(np.arctan2(V[:, 0], -(V[:, 1] - .002))); E = np.unique(np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]), 1), axis=0)
if (np.mean((N * (V * [1, 1, 0]))[(z > .98) & (z < 1.1)].sum(1)) < 0): N = -N
el = {s: (np.array(J['upperarm01.' + s][0]), np.array(J['lowerarm01.' + s][0])) for s in 'LR'}; torso = np.ones(len(V), bool); AR = {}
for s in 'LR':
    a, b = el[s]; ax = unit(b - a); al = (V - a) @ ax; on = (np.sign(V[:, 0]) == np.sign(a[0])) & (np.abs(V[:, 0]) > .165) & (al > .0) & (z > 1.02); AR[s] = (al, on); torso &= ~(on & (al > .03))
# ---- the hem behind is even
bn = np.zeros(len(V), int); c_ = {}
Eg = np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]), 1); u_, cnt = np.unique(Eg, axis=0, return_counts=True); bd = np.unique(u_[cnt == 1]); hem = bd[(z[bd] < .80) & torso[bd]]
o = np.argsort(th[hem]); hz = z[hem][o]; ht = th[hem][o]; g = np.arange(-180, 181, 2.); near_ = lambda q, r: hz[np.abs((ht - q + 180) % 360 - 180) < r]; lo = np.array([np.median(near_(q, next(r for r in (6, 10, 20, 60) if len(near_(q, r))))) for q in g])
level = np.median(lo[np.abs(g) > 95])
low_ = np.array([near_(q, next(r for r in (9, 15, 25, 60) if len(near_(q, r)))).min() for q in g[:-1]]); ker = np.hanning(15); ker /= ker.sum(); low_ = np.convolve(np.r_[low_[-20:], low_, low_[:20]], ker, 'same')[20:-20]; here = np.interp(th, g, np.r_[low_, low_[0]])      # the lowest line of the hem, smooth: slits and notches ride along
want = level - .004 - .016 * ss(.25, .85, np.cos(np.radians(th))) + .003 * np.sin(np.radians(th) * 3 + .8); k = np.clip((.93 - z) / np.maximum(.93 - here, .02), 0, 1) * torso; V[:, 2] += (want - here) * k * k; z = V[:, 2]
D = np.zeros(len(V))
# ---- ridges: (angle, height) from the root to the end; amplitude mm, half width mm, furrow on the side of +1 or -1
def ridge(pts, amp, w, side=1, root=.12):
    pts = np.array(pts, float); t = np.linspace(0, 1, 26); a = np.interp(t, np.linspace(0, 1, len(pts)), pts[:, 0]); h = np.interp(t, np.linspace(0, 1, len(pts)), pts[:, 1]); ii = np.nonzero(torso)[0]; p = np.array([V[ii[np.argmin(((np.abs((th[ii] - x + 180) % 360 - 180)) * .0026) ** 2 + (z[ii] - y) ** 2)]] for x, y in zip(a, h)])
    for _ in range(4): p[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4
    d = np.linalg.norm(V[:, None] - p[None], axis=2); i = d.argmin(1); d = d.min(1); tn = unit(np.gradient(p, axis=0)); sg = np.einsum('ij,ij->i', V - p[i], np.cross(tn[i], N)) * side; s_ = np.sign(sg) * d; u = t[i]; a_ = 1.45 * amp * .001 * ss(0, root, u + .02) * (1 - u) ** .75; w = w * .001 * (1 + .5 * u)
    return a_ * (np.exp(-(s_ / w) ** 2) - .55 * np.exp(-((s_ - 1.9 * w) / (1.1 * w)) ** 2)) * torso
up = lambda a0, a1, z1, amp=5., w=8., s=1, z0=.992: ridge([(a0, z0), ((a0 + a1) / 2 + 2 * s, (z0 + z1) / 2), (a1, z1)], amp, w, s, .10)
for x in ((-66, -50, 1.085, 6.5, 9, 1), (-43, -36, 1.050, 5, 8, -1), (-21, -24, 1.024, 3.5, 7, 1), (13, 10, 1.028, 3.5, 7, -1), (33, 41, 1.066, 5.5, 8.5, 1), (54, 47, 1.100, 6.5, 9, -1), (76, 70, 1.062, 5.5, 8, 1), (95, 88, 1.095, 6, 9, -1), (-88, -80, 1.068, 6, 9, -1),
          (118, 126, 1.075, 6, 9, 1), (141, 137, 1.110, 6.5, 10, -1), (163, 168, 1.055, 5, 8, 1), (-171, -166, 1.095, 6, 9, -1), (-148, -154, 1.060, 5.5, 8, 1), (-127, -120, 1.105, 6.5, 10, -1), (-107, -110, 1.055, 5, 8, 1)): D += up(*x[:3], amp=x[3], w=x[4], s=x[5])
for k in (1, -1):                                          # from the armpits, in front and behind
    q = 1 if k > 0 else .93
    for pts, amp, w, s in (([(66, 1.178), (54, 1.150), (41, 1.138 * q ** .02)], 6, 8.5, 1), ([(71, 1.160), (62, 1.118), (54, 1.082)], 6.5, 9, -1), ([(80, 1.140), (77, 1.100), (72, 1.070)], 5, 8, 1),
                           ([(114, 1.178), (127, 1.158), (141, 1.146)], 6, 9, -1), ([(108, 1.158), (117, 1.115), (124, 1.076)], 6.5, 9.5, 1), ([(99, 1.140), (102, 1.105), (104, 1.072)], 5, 8, -1)): D += ridge([(a * k, h) for a, h in pts], amp * q, w, s * k, .08)
for pts, s in (([(16, 1.232), (27, 1.214), (37, 1.206)], 1), ([(2, 1.190), (12, 1.166)], -1), ([(-24, 1.090), (-35, 1.106), (-47, 1.112)], 1), ([(-38, 1.040), (-50, 1.046), (-60, 1.040)], -1)): D += ridge(pts, 3.6, 7, s)      # pulled by the strap
# ---- it bags over the belt, the chest and the place of the strap stay calm
lz = z - .967 + .004 * np.cos(np.radians(th)); D += torso * .0075 * np.exp(-((lz - .040) / .017) ** 2) * (.75 + .25 * np.sin(np.radians(th) * 5 + 1))
calm = 1 - .72 * np.exp(-((V[:, 0] / .085) ** 4)) * (V[:, 1] < 0) * ss(1.03, 1.06, z); L = np.array([(.100, 1.310), (.070, 1.284), (.036, 1.245), (.008, 1.190), (-.022, 1.130), (-.054, 1.070), (-.086, 1.012), (-.112, .985)]); ds = np.full(len(V), 9.)
for a, b in zip(L, L[1:]): q = V[:, [0, 2]] - a; e = b - a; t = np.clip(q @ e / (e @ e), 0, 1); ds = np.minimum(ds, np.linalg.norm(q - t[:, None] * e, axis=1))
calm *= np.where(V[:, 1] < 0, .15 + .85 * ss(.017, .028, ds), 1.); D *= calm * ss(.020, .030, np.abs(lz))
# ---- skirt: waves, only outwards, deeper to the hem
kz = np.clip((.940 - z) / .185, 0, 1) * torso; r = np.radians(th); w_ = .62 * np.cos(7 * r + .5 + .5 * np.sin(2 * r)) + .30 * np.cos(4 * r + 1.9) + .16 * np.cos(11 * r + .7 + 9 * z); sl = np.exp(-(((np.abs(th) - 90) / 9) ** 2)); D += .0058 * kz ** 1.1 * (w_ + .50) * (1 - .8 * sl)
# ---- sleeves: slanting rolls
for s in 'LR':
    al, on = AR[s]; a, b = el[s]; ax = unit(b - a); q = V - a - np.outer(al, ax); x = unit(np.cross(ax, [0, -1, 0])); y = np.cross(ax, x); f = np.arctan2(q @ y, q @ x)
    for l0, sl_, f0, amp, w in ((.050, .016, .3, 4.2, .0075), (.079, -.013, 2.6, 3.8, .0070), (.103, .012, -1.2, 3.4, .0065), (.122, -.010, 1.2, 2.6, .0060)): dd = al - l0 - sl_ * np.cos(f - f0); D += on * amp * .001 * (np.exp(-(dd / w) ** 2) - .5 * np.exp(-((dd - 1.8 * w) / w) ** 2)) * np.clip(.35 + .75 * np.cos(f - f0 - .8), 0, 1) * ss(.150, .135, al)
    ang = np.cos(np.arctan2(q @ unit(np.array([0, 0, 1.]) - ax * ax[2]), q @ np.cross(ax, unit(np.array([0, 0, 1.]) - ax * ax[2]))) + np.pi / 2); GUS = on * .016 * ss(.15, .75, ang) * np.sin(np.pi * np.clip((al + .02) / .150, 0, 1)); VS = V.copy() if 'VS' not in globals() else VS; V -= GUS[:, None] * unit(np.array([0, 0, 1.]) - ax * ax[2]); PIT = .030 * np.exp(-((np.abs(V[:, 0]) - .170) / .024) ** 2 - (V[:, 1] / .065) ** 2 - ((V[:, 2] - 1.172) / .030) ** 2); V[:, 2] += PIT * on; print('crease mm', (1000 * PIT.max()).round(1), 'gusset mm', (1000 * GUS.max()).round(1), GUS[GUS > .005].size)      # more cloth under the arm: it hangs there until he raises it
def noise(x, y, seed, k=6):
    g = np.random.default_rng(seed); return sum(g.uniform(.5, 1) * np.sin(g.uniform(1, 3) * x + g.uniform(-3, 3) * y + g.uniform(0, 6.28)) for _ in range(k)) / k
D += .0009 * noise(V[:, 0] * 45 + V[:, 1] * 30, z * 40, 9) * ss(.016, .03, np.abs(lz)); V += N * D[:, None]
np.savez(P / 'work/tunic_sim.npz', v=V, f=F, vs=VS); print('folds mm: out', (1000 * D.max()).round(1), 'in', (1000 * D.min()).round(1), 'game mesh spread', (1000 * np.percentile(D[:n0], [5, 50, 95])).round(1), '; hem', want.min().round(3), want.max().round(3))
