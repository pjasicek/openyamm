"""ropegap.py: gap between belt and trousers, every clip, every 30th of a second: for each of the ring's cross sections the smallest distance of its points to the cloth (mm)."""
from strip import *
from bvh import Tree
import strip as s_
def run(b, g, lab):
    V = b['v'] * 1000; WD = np.array([np.bincount(a.astype(int), w, len(NAMES)) for a, w in zip(b['j'], b['w'])]); pt = b['part']; F = b['f'].astype(int); leg = F[np.isin(pt[F], ['Seat', 'L trouser', 'R trouser']).all(1)]; r = np.flatnonzero(pt == 'Rope').reshape(-1, 5); print(lab)
    for a in g.j['animations']:
        t, M, Sw = mats(g, a['name']); BK = []; ks = np.unique([np.abs(t - x).argmin() for x in np.arange(0, t[-1] + 1e-4, 1 / 30)]); R = []; BK = []
        for k in ks: A = np.einsum('ij,jkl->ikl', WD, M[k]); v = np.einsum('ikl,il->ik', A[:, :3, :3], V) + A[:, :3, 3]; T = Tree(v, leg); d = T.signed(v[r.ravel()], 80).reshape(-1, 5); R.append(d.min(1)); bk = v[r[r.shape[0] // 2 - 5:r.shape[0] // 2 + 6].ravel()]; TT = Tree(v, F[(pt[F] == 'Torso').all(1)]); BK.append(TT.near(bk, 200)[0].min())
        R = np.array(R); i = np.unravel_index(R.argmax(), R.shape); print(f"  {a['name']:9s} largest gap {R.max():5.1f} at frame {ks[i[0]]}, section {i[1]}; median {np.median(R):5.1f}; belt to the skin of the back {min(BK):.0f} to {max(BK):.0f}")
run(np.load(W / 'stopA/body.npz'), G('', W / 'stopA/mm7_m438.glb'), 'STOP A'); run(np.load(W / 'body.npz'), G('', P / 'export/mm7_m438.glb'), 'now')
