"""Limb thickness and heights of the game mesh in Standing against the native sprite (front m468sa0, side m468sa2; 8.735 mm a pixel). Prints a table, writes work/logs/limbs.txt."""
from geo import *
import rt
PX = 8.735; r = rt.Rig('work/rig.npz'); C = np.load(P / 'work/clips.npz'); R, p = C['Standing|R'][:1], C['Standing|p'][:1]; X = r.skin(R, p)[0] * 1e3; J = {n: p[0][i] * 1e3 for n, i in r.ix.items()}; PN = [str(x) for x in r.g['parts']]; F = r.g['f']; pt = r.g['part'][F[:, 0]]
def sel(*n): return F[np.isin(pt, [i for i, q in enumerate(PN) if q.split('.')[0] in n])]
def cut(f, o, d, ax, keep=None):
    """width along ax of the section of faces f with the plane through o across d"""
    s = (X - o) @ d; q = f[(s[f] > 0).any(1) & (s[f] < 0).any(1)]; pts = []
    for a, b in ((0, 1), (1, 2), (2, 0)):
        i, j = q[:, a], q[:, b]; m = s[i] * s[j] < 0; t = s[i][m] / (s[i][m] - s[j][m]); pts.append(X[i[m]] + (X[j[m]] - X[i[m]]) * t[:, None])
    c = np.vstack(pts); c = c[np.linalg.norm(c - o, axis=1) < (keep or 90)]; u = (c - o) @ ax; return u.max() - u.min()
out = []
def row(name, mm, lo, hi=None): hi = hi or lo; a, b = lo * PX, hi * PX; mid = (a + b) / 2; off = 0 if a <= mm <= b else (mm / (b if mm > b else a) - 1) * 100; out.append(f'{name:34s} ours {mm:6.0f} mm   sprite {lo}{"-" + str(hi) if hi != lo else ""} px = {a:.0f}{"-" + format(b, ".0f") if hi != lo else ""} mm   {off:+.0f} %')
def limb(name, a, b, t, lo, hi, view=(0, 1, 0), parts=('Skin',), keep=80): A, B = J[a], J[b]; d = un(B - A); v = np.array(view, float); ax = un(np.cross(d, v)); row(name, cut(sel(*parts), A + (B - A) * t, d, ax, keep), lo, hi)
for s, k in (('right', 'R'), ('left', 'L')):
    q = f'B_{k}_'; limb(f'{s} upper arm, middle', q + 'UpperArm', q + 'Forearm', .62, 9, 11); limb(f'{s} forearm, upper third', q + 'Forearm', q + 'Hand', .25, 8, 10); limb(f'{s} wrist', q + 'Forearm', q + 'Hand', .95, 6, 7); limb(f'{s} shin, calf', q + 'Calf', q + 'Foot', .30, 10, 11); limb(f'{s} ankle', q + 'Calf', q + 'Foot', .90, 7, 8); limb(f'{s} trousers, thigh', q + 'Thigh', q + 'Calf', .45, 22, 24, parts=('Trousers',), keep=130)
H = X[np.unique(sel('Skin')[(r.W[sel('Skin')][:, :, r.ix['B_Head']] + r.W[sel('Skin')][:, :, r.ix['B_Jaw']]).min(1) > .9])]; nk = J['B_Neck'] * .25 + J['B_Neck1'] * .75; d = un(J['B_Head'] - J['B_Neck']); row('neck, front', cut(sel('Skin'), nk, d, np.array([1, 0, 0.]), 110), 12, 14); row('neck, side', cut(sel('Skin'), nk, d, un(np.cross(d, [1, 0, 0])), 110), 17, 19)
ids = np.unique(sel('Skin')); r0 = r.V[ids]; no_ear = (np.abs(r0[:, 0]) < .0885) & (r.W[ids][:, r.ix['B_Head']] > .9); row('head, wide (without ears)', np.ptp(X[ids][no_ear][:, 0]), 18, 21); row('head with ears', np.ptp(H[:, 0]), 27, 28); row('head, deep', np.ptp(H[:, 1]), 30); row('head, high', np.ptp(H[:, 2]), 35, 36)
sp = J['B_Spine']; row('waist skin, front', cut(sel('Skin'), sp + [0, 0, 25], np.array([0, .12, 1.]), np.array([1, 0, 0.]), 220), 34); row('waist skin, side', cut(sel('Skin'), sp + [0, 0, 25], np.array([0, .12, 1.]), np.array([0, 1, 0.]), 200), 18, 20); B = X[np.unique(sel('Belt'))]; row('belt, front', np.ptp(B[:, 0]), 40); row('belt, side', np.ptp(B[:, 1]), 22, 25); c = sel('Skin'); row('chest, side', cut(c, J['B_Spine2'] + [0, -40, 0], un(np.array([0, -.45, 1.])), un(np.array([0, 1., .45])), 190), 26, 30)
out.append(''); T = X[:, 2].max()
def high(name, z, px): out.append(f'{name:34s} ours {z:6.0f} mm   sprite {px * PX:.0f} mm   {100 * (z - px * PX) / T:+.1f} % of his height')
for s, k, el, wr, tip, kn, an in (('right', 'R', 187 - 64, 187 - 86, 187 - 100, 187 - 136, 187 - 176), ('left', 'L', 187 - 62, 187 - 87, 187 - 106, 187 - 145, 187 - 174)):
    q = f'B_{k}_'; hv = X[(r.W[:, [i for n, i in r.ix.items() if n.startswith(q + 'Finger')]].sum(1) > .6)]; high(f'{s} elbow', J[q + 'Forearm'][2], el); high(f'{s} wrist', J[q + 'Hand'][2], wr); high(f'{s} finger tips', hv[:, 2].min(), tip); high(f'{s} knee', J[q + 'Calf'][2], kn); high(f'{s} ankle', J[q + 'Foot'][2], an)
high('crown', T, 187); high('chin', X[np.unique(sel('Skin'))][r.W[np.unique(sel('Skin'))][:, r.ix['B_Jaw']] > .9][:, 2].min(), 187 - 36.5); high('belt, middle', (B[:, 2].min() + B[:, 2].max()) / 2, 187 - 83)
print('\n'.join(out)); (P / 'work/logs/limbs.txt').write_text('\n'.join(out) + '\n')
