"""Head at the look limits (yaw 45, pitch 25, half on the neck, half on the head) in several moments: how deep skull, crown and coif go into plates, wings, staff. Writes work/corner.npz
for strip.py (CLIPS=work/corner.npz), one clip "Look" with a frame per corner. corner.py"""
import numpy as np, sys; from pathlib import Path; from scipy.spatial.transform import Rotation as Ro; from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); NM = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(NM)}; par = g['parent'].astype(int); BR, Bp, V, W, F, part = (g[k] for k in ('R', 'pos', 'v', 'w', 'f', 'part')); PN = [str(x) for x in g['parts']]
def sub(j):
    r = []
    for i in range(len(NM)):
        k = i
        while k >= 0 and k != j: k = par[k]
        if k == j: r.append(i)
    return r
MO = [('Standing', 0), ('Walking', 8), ('Walking', 22), ('Attack', 13), ('Attack', 19), ('Attack', 25), ('Fidget', 38), ('Hit', 6)]; LR, Lp, tag = [], [], []
hd = np.unique(F[np.isin(part[F[:, 0]], [i for i, n in enumerate(PN) if n.startswith(('Skull', 'Jaw', 'Crown', 'Pearl'))])]); pl = np.isin(part[F[:, 0]], [i for i, n in enumerate(PN) if n.startswith(('Plate', 'Wing.', 'Trim.neck', 'Trim.wing', 'Strap'))])
st = np.load(P / 'work/s_low.npz'); SV = np.concatenate([st[k] for k in st.files if k.startswith('Staff') and k.endswith('_v')]) @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]]).T
for cl, f in MO:
    for y, q in ((0, 0), (45, 25), (-45, 25), (45, -25), (-45, -25)):
        R, p = c[cl + '|R'][f].copy(), c[cl + '|p'][f].copy(); X = Ro.from_euler('ZX', [y / 2, q / 2], degrees=True).as_matrix()
        for j in ('B_Neck', 'B_Head'):
            s = sub(ix[j]); o = p[ix[j]].copy(); p[s] = (p[s] - o) @ X.T + o; R[s] = np.einsum('ab,nbc->nac', X, R[s])
        A = R @ BR.transpose(0, 2, 1); v = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ (p - np.einsum('jab,jb->ja', A, Bp)); t = v[F[pl][:, :3]]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; ce = t.mean(1); T = cKDTree(ce); d, i = T.query(v[hd]); s_ = ((v[hd] - ce[i]) * n[i]).sum(1); de = np.where((s_ < 0) & (d < .05), -s_, 0)
        sv = SV @ R[ix['Staff']].T + p[ix['Staff']]; ds = cKDTree(sv[::1]).query(v[hd])[0].min(); LR.append(R); Lp.append(p); tag.append(f'{cl}:{f} {y:+d}/{q:+d}'); print(f'{tag[-1]:22s} skull or crown into plate {de.max() * 1000:5.1f} mm   nearest staff point {ds * 100:5.1f} cm')
np.savez(P / 'work/corner.npz', **{'Look|R': np.array(LR), 'Look|p': np.array(Lp)}); print('CORNER', len(tag))
