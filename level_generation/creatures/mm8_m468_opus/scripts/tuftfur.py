"""tuftfur.py <tuftuv in> <tuftuv out>: panel round 2, point 24. Tufts whose own strip of hide was too narrow lay on a speck of one or two texels and looked like flat dark triangles. Each of those takes a patch of painted fur of its own size from elsewhere on the vest: at the root the colour of the hide it grows from, darker to the tip. The other tufts and the hide itself keep their mapping. Reads the painted map, so run it after compose.py."""
import sys
from PIL import Image
from geo import *
import raster, sets
from scipy import ndimage
g = np.load(P / 'work/frozen/rig.npz'); q = np.load(P / 'work/frozen/geo_Body.npz'); z = dict(np.load(sys.argv[1])); PN = [str(x) for x in g['parts']]; V = g['v'].astype(float); f, uv = z['f'], z['uv'].astype(float).copy(); N = 2048
IM = np.asarray(Image.open(P / 'work/maps/m468_basecolor.png').convert('RGB').resize((N, N)), float) / 255; MK = np.asarray(Image.open(P / 'work/maps/m468_region_mask.png').convert('RGB').resize((N, N), 0)).astype(int); R = raster.load('Body', N); own = R['part'] == sets.NAMES.index('Vest'); own &= MK.sum(2) == np.median(MK[own].sum(1)); ins = ndimage.binary_erosion(own, iterations=2)
k = q['lab'].astype(str) == 'Vest'; T3 = V[q['f'][k]]; U3 = (q['uv'].reshape(-1, 3, 2)[k] * [1, -1] + [0, 1]) * N; T = Tree(T3.reshape(-1, 3), np.arange(3 * len(T3)).reshape(-1, 3)); SC = np.linalg.norm(U3[:, 1] - U3[:, 0], axis=1) / np.linalg.norm(T3[:, 1] - T3[:, 0], axis=1); SC = float(np.median(SC)); print('texels per metre', round(SC))
tu = np.nonzero(np.array(PN)[g['part'][f[:, 0]]] == 'Tufts')[0]; root = {}; key = np.round(V * 1e5).astype(int); par = {}
def find(x):
    while par.setdefault(x, x) != x: x = par[x]
    return x
for i in tu:
    a = [tuple(key[j]) for j in f[i]]; par[find(a[1])] = find(a[0]); par[find(a[2])] = find(a[0])
gr = {}; [gr.setdefault(find(tuple(key[f[i][0]])), []).append(i) for i in tu]; rng = np.random.default_rng(4); BU = np.array([(a / 6, b / 6, 1 - a / 6 - b / 6) for a in range(7) for b in range(7 - a)]); yy, xx = np.nonzero(ins); done = 0; cost = []; LIM = float(__import__('os').environ.get('SHORT', .45))
for ids in gr.values():
    X = V[f[ids]]; px = (uv[ids] * [1, -1] + [0, 1]) * N; L3 = np.linalg.norm(X - np.roll(X, 1, 1), axis=2).sum(); Lp = np.linalg.norm(px - np.roll(px, 1, 1), axis=2).sum()
    if Lp > LIM * L3 * SC: continue
    P_ = X.reshape(-1, 3); d, t, y, w, n = T.near(P_); r = P_[d.argmin()]; ti = int(t[d.argmin()]); n = un(n[d.argmin()]); far = P_[np.linalg.norm(P_ - r, axis=1).argmax()]; ax = un(far - r); ax = un(ax - n * (ax @ n)); sd = np.cross(n, ax); al = (X - r) @ ax; cr = (X - r) @ sd; ln = al.max()
    c = U3[ti].mean(0).astype(int); w_ = np.s_[max(c[1] - 9, 0):c[1] + 10, max(c[0] - 9, 0):c[0] + 10]; col = np.median(IM[w_][own[w_]], 0) if own[w_].any() else np.median(IM[own], 0)
    Q = np.stack([al, cr], -1); S_ = np.einsum('kj,ijc->ikc', BU, Q).reshape(-1, 2); tt = (S_[:, 0] / ln).clip(0, 1); want = col * (1 - .5 * tt ** 1.2)[:, None]
    ca = rng.integers(0, len(yy), 9000); th = rng.uniform(0, 2 * np.pi, 9000); D = np.stack([np.cos(th), np.sin(th)], 1); E = np.stack([-D[:, 1], D[:, 0]], 1); base = np.stack([xx[ca], yy[ca]], 1); at = base[:, None] + SC * (S_[None, :, :1] * D[:, None] + S_[None, :, 1:] * E[:, None]); ij = at.round().astype(int); ok = ((ij >= 0) & (ij < N)).all(-1).all(1); ij = ij.clip(0, N - 1); ok &= ins[ij[..., 1], ij[..., 0]].all(1); C = IM[ij[..., 1], ij[..., 0]]; e = np.abs(C - want).mean((1, 2)) / col.mean() - .25 * C.mean(2).std(1) / col.mean() + (~ok) * 9; b = int(e.argmin()); cost.append(e[b])
    if e[b] > 5: print('no patch found for a tuft of', round(ln * 1e3), 'mm'); continue
    u = base[b] + SC * (al[..., None] * D[b] + cr[..., None] * E[b]) + .5; uv[ids] = (u / N - [0, 1]) * [1, -1]; done += 1
z['uv'] = uv.astype(z['uv'].dtype); np.savez(sys.argv[2], **z); print('tufts', len(gr), 'given fur of their own', done, 'match error', np.round(np.percentile(cost, [50, 90, 100]), 2))
