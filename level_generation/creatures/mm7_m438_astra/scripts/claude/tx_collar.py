"""tx_collar.py: the skin sleeve of the torn-off forearm is an open tube; from in front one looked past the flesh through it. A ring of triangles joins its rim to the flesh (texture: the flesh next to it). -> work/f2/collar.npz (v, n, uv, f), added by tx_export.py; frozen meshes and UVs stay as they are."""
from tx import *
m = mesh('Club'); v, f, pt = m['v'], m['f'].astype(int), m['part']; q, inv = np.unique(np.round(v * 1e5), axis=0, return_inverse=True); inv = inv.ravel(); pos = np.zeros((len(q), 3)); pos[inv] = v; lab = np.empty(len(q), object); lab[inv] = pt
e = np.vstack([inv[f][:, a] for a in ([0, 1], [1, 2], [2, 0])]); key = np.sort(e, 1); _, first, c = np.unique(key, axis=0, return_index=True, return_counts=True); rim = e[first[c == 1]]; rim = rim[[lab[a] == 'Club' for a in rim[:, 0]]]
u = np.load(F2 / 'uv_Club.npz'); flesh = np.flatnonzero((pt[f] == 'Elbow').all(1)); T = Tree(v, f[flesh]); uv = np.zeros((len(f), 3, 2)); uv[u['fid']] = u['uv']; ax = np.array([0, -1., 0])
from PIL import Image
pc = np.load(PT / 'paint_Club.npz'); s_ = Sheet('Club', 2048); q_ = s_.image(np.where((pc['mat'] == 0), pc['col'] @ L * pc['ao'], 9.).astype('f4')); q_ = ndimage.maximum_filter(q_, 13); yy, xx = np.unravel_index(np.argsort(q_, axis=None)[2000], q_.shape); DARK = np.array([xx, yy]) / 2048      # a dark, even spot of the flesh
def bary(p, t):
    a, b, c = v[f[t]]; w = np.linalg.lstsq(np.c_[b - a, c - a], p - a, rcond=None)[0]; w = np.clip(np.r_[1 - w.sum(), w], .06, 1); return w / w.sum()
V, N, U = [], [], []; cen = pos[np.unique(rim)].mean(0)
for a, b in rim:
    ra, rb = pos[a], pos[b]; d, i, h, _, _n = T.near(np.array([ra, rb, (ra + rb) / 2]), .05); t = flesh[i[2]]; ins = lambda p, o: p + unit((p - o + [0, .001, 0])[None])[0] * .002
    ha, hb = ins(h[0], ra), ins(h[1], rb); W4 = [ra, rb, hb, ha]; uv4 = np.repeat(DARK[None], 4, 0) + (np.array([[0, 0], [1, 0], [1, 1], [0, 1]]) * 1.5 / 1024)
    for k in ((0, 1, 2), (0, 2, 3)):
        p = np.array([W4[x] for x in k]); w = np.array([uv4[x] for x in k]); n = np.cross(p[1] - p[0], p[2] - p[0]); 
        if np.linalg.norm(n) < 1e-9: continue
        if n @ (ax + .6 * unit(((cen - p.mean(0)) * [1, 0, 1])[None])[0]) < 0: p, w, n = p[::-1], w[::-1], -n
        V.append(p); N.append(np.repeat(unit((unit(n[None]) + ax) )[:1], 3, 0)); U.append(w)
V, N, U = np.vstack(V), np.vstack(N), np.vstack(U); np.savez(F2 / 'collar.npz', v=V, n=N, uv=U, f=np.arange(len(V)).reshape(-1, 3)); print('rim edges', len(rim), 'collar triangles', len(V) // 3, 'widest', (np.linalg.norm(V[1::3] - V[2::3], axis=1).max() * 1000).round(1), 'mm')
