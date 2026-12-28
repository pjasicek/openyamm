"""How deep each finger of the bow hand sits in the bow, mm, per clip and frame: points of the hand skin inside the closed bow (ray parity) and their distance to its surface. grip.py [clip ...]"""
import sys; from view import *
import fast, geom as G
def setup():
    global M, HF, BF, FN, DOM
    M = Model(face=False); ix = RIG.ix; b = (M.p[M.f[:, 0]] == 'Bow') & (M.m != 'String'); BF = M.f[b]; h = M.p[M.f[:, 0]] == 'Hand.L'; HF = M.f[h]
    FN = [k for k in ('B_L_Finger0', 'B_L_Finger1', 'B_L_Finger2', 'B_L_Finger3', 'B_L_Finger4', 'B_L_Hand')]; col = [[i for i, n in enumerate(RIG.NM) if n.startswith(k)] for k in FN]; W = np.stack([M.w[:, c].sum(1) for c in col], 1); DOM = W[HF].sum(1).argmax(1)
def depth(R, p, K=4):
    v, _ = M.pose(R, p, 1.); T = v[HF]; q = np.concatenate([(i * T[:, 0] + j * T[:, 1] + (K - i - j) * T[:, 2]) / K for i in range(K + 1) for j in range(K + 1 - i)]); dm = np.tile(DOM, len(q) // len(T)); b = v[BF]; lo, hi = v[BF].reshape(-1, 3).min(0) - .001, v[BF].reshape(-1, 3).max(0) + .001
    ctr = v[HF].reshape(-1, 3).mean(0); near = np.linalg.norm(b.mean(1) - ctr, axis=1) < .16; f = BF[near]; n = G.unit(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])); from scipy.spatial import cKDTree
    t = cKDTree(v[f].mean(1)); _, idx = t.query(q, 16); best = np.full(len(q), 9.); sg = np.zeros(len(q)); mag = np.zeros(len(q))
    for g in range(16):
        k = idx[:, g]; c, _ = G.closest(q, *(v[f[k, i]] for i in range(3))); d = np.linalg.norm(q - c, axis=1); s = ((q - c) * n[k]).sum(1); m = np.abs(s) / np.maximum(d, 1e-9); w = (d < best - 1e-6) | ((d < best + 1e-6) & (m > mag)); best[w] = d[w]; sg[w] = s[w]; mag[w] = m[w]
    o = np.where(sg < 0, best, 0); return np.array([o[dm == i].max(initial=0) for i in range(6)]) * 1000
if __name__ == '__main__':
    setup(); c = np.load(P / 'work/cr/clips.npz')
    for k in sys.argv[1:] or ('Standing', 'Walking', 'Running', 'Hit', 'Attack', 'Fidget', 'Death', 'Dead'):
        d = np.array([depth(c[k + '|R'][i], c[k + '|p'][i]) for i in range(0, len(c[k + '|R']), 1 if len(sys.argv) > 1 else 4)]); print(k, 'thumb index middle ring little palm', d.max(0).round(1).tolist(), 'worst frame', int(d.max(1).argmax()) * (1 if len(sys.argv) > 1 else 4))
        if len(sys.argv) > 1: print(d.round(1).tolist())
