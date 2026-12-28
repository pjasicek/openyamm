"""clear.py [clips]: true distance of the drawn cloth to the drawn skin, every frame. Dense points (9 mm) on thighs, shins and barrel; side from the normal of the nearest skin point.
Two numbers per sheet: all of the free cloth, and only what is seen (a point of the cloth or the skin over it that is not under the belt, height below 852 in the rest pose)."""
import sys; ARG = sys.argv[1:]; sys.argv = ['x']; import multiprocessing as mp
from settle import *
import cloth as C_
z = dict(np.load(P / 'work/c/cloth.npz')); SD = samples(np.isin(pt, BODY) & ~shell & (low < 930) & (low > 200), 9.); CLD = {}
for sh, part in (('B', 'Skirt'), ('F', 'Rag')): CLD[sh] = samples(pt == part, 16.)
def one(role):
    p, r = clip(role, False); out = []
    for sh in 'BF':
        s = CLD[sh]; vb = (m['vb'][F[s[0]]] * s[1][..., None]).sum(1); c = CL[sh]; W = np.einsum('ij,ijk->ik', s[1], WD[F[s[0]]])[:, c['k']]; W0 = 1 - W.sum(1); q, T = z[f'{role}|{sh}|p'], z[f'{role}|{sh}|r']; D = np.einsum('ij,nja->nia', W, q) + np.einsum('ij,njab,ijb->nia', W, T, vb[:, None] - c['c'][None], optimize=True) + W0[:, None] * vb; w = []; bad = 0; bs = 0; o = vb[:, 1] < 852; dg = np.degrees(np.arctan2(vb[:, 0], vb[:, 2]))
        for i in range(len(p)):
            v, n = points(fit.skinned(m['vb'] / 1000, m['j'], m['w'], p[i], r[i]) * 1000, SD); v = topelvis(v, p[i], r[i]); n = n @ r[i, 0]; d, k = cKDTree(v).query(D[i], 6, distance_upper_bound=70); ok = np.isfinite(d[:, 0]) & (d[:, 0] < 60); kk = np.where(np.isfinite(d), k, k[:, :1]) % len(v); side = np.einsum('ijk,ijk->ij', D[i][:, None] - v[kk], n[kk]); s_ = np.sign(np.median(side[:, :3], 1)); h = np.where(ok, s_ * np.where(np.isfinite(d[:, 0]), d[:, 0], 99), 99); a, b = h.argmin(), np.where(o, h, 99).argmin(); w.append((h[a], h[b], dg[a], vb[a, 1], dg[b], vb[b, 1]))
        w = A(w); a, b = w[:, 0].argmin(), w[:, 1].argmin(); out.append(f'{role:9s} {sh}  all {w[a, 0]:6.1f} mm f{a} (angle {w[a, 2]:.0f} height {w[a, 3]:.0f})   below the belt {w[b, 1]:6.1f} mm f{b} (angle {w[b, 4]:.0f} height {w[b, 5]:.0f})  frames under 4: {(w[:, 1] < 4).sum()}, under 0: {(w[:, 1] < 0).sum()} of {len(p)}')
    return '\n'.join(out)
if __name__ == '__main__':
    with mp.Pool(6) as pool:
        for t in pool.imap(one, ARG or ['Standing', 'Hit', 'Fidget', 'Walking', 'Jog', 'Running', 'Sprint', 'Attack', 'Death']): print(t, flush=True)
