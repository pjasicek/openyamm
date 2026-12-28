"""far_poke.py <levels>: every frame of every clip from eight sides: pixels where a level shows an inner part (lining, dark core, ribs, bones under cloth) although LOD0 shows closed cloth there and 12 mm around -> slivers through the cloth; worst frames -> stdout"""
import sys
from far_view import *
from multiprocessing import Pool
from PIL import ImageFilter
C = ('Attack', 'Run', 'Walk', 'Standing', 'Hit', 'Fidget', 'Death', 'Dead'); S = 1.7; PX = 280
OUT = ('Coat.', 'Mail.', 'Breeches', 'Boot', 'Glove', 'Shoe', 'Band', 'Belt', 'Buckle', 'Button', 'Coat', 'Coif', 'GF'); IN = ('Lining', 'Dark', 'Bone', 'Chest', 'Neck')
def ids(m, x, d, r, u, at):
    """nearest face's class per pixel: 0 nothing, 1 cloth, 2 inner, 3 other"""
    Zb = np.full((PX, PX), -1e9); C_ = np.zeros((PX, PX), 'u1'); Lb = np.full((PX, PX), -1); s = PX / S; base = 0
    for q_, xx in zip(m, x):
        f = q_[1]; nm = q_[7]; cl = np.where([n.startswith(IN) for n in nm], 2, np.where([n.startswith(OUT) for n in nm], 1, 3)); q = xx - at; X, Y, Z = (q @ r) * s + PX / 2, PX / 2 - (q @ u) * s, q @ d; T = np.stack([X[f], Y[f]], 2); A = (T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0]); lo = np.maximum(np.ceil(T.min(1) - .5), 0).astype(int); hi = np.minimum(np.floor(T.max(1) - .5), PX - 1).astype(int)
        for i in np.flatnonzero((np.abs(A) > 1e-9) & (lo <= hi).all(1)):
            gx, gy = np.meshgrid(np.arange(lo[i, 0], hi[i, 0] + 1) + .5, np.arange(lo[i, 1], hi[i, 1] + 1) + .5); a, b, c = T[i]; w1 = ((gx - a[0]) * (c[1] - a[1]) - (gy - a[1]) * (c[0] - a[0])) / A[i]; w2 = ((b[0] - a[0]) * (gy - a[1]) - (b[1] - a[1]) * (gx - a[0])) / A[i]; ok = (w1 >= 0) & (w2 >= 0) & (w1 + w2 <= 1)
            if not ok.any(): continue
            yy, xx_ = gy[ok].astype(int), gx[ok].astype(int); z = (1 - w1 - w2)[ok] * Z[f[i, 0]] + w1[ok] * Z[f[i, 1]] + w2[ok] * Z[f[i, 2]]; k = z > Zb[yy, xx_]; yy, xx_ = yy[k], xx_[k]; Zb[yy, xx_] = z[k]; C_[yy, xx_] = cl[i]; Lb[yy, xx_] = base + i
        base += len(f)
    return C_, Lb
def one(a):
    k, fr = a; R, p = at(k, fr); c = np.array([p[0][0], p[0][1], max(p[0][2] - .05, .35)]); o = []; Pz = {l: [pose(x, R, p, JX, SWJ)[0] for x in M_[l]] for l in M_}
    for az in range(0, 360, 45):
        d, r, u = axes(az, 8); A = ids(M_['0'], Pz['0'], d, r, u, c)[0]; closed = np.asarray(Image.fromarray(((A == 1) * 255).astype('u1')).filter(ImageFilter.MinFilter(5))) > 0
        for l in M_:
            if l == '0': continue
            B, Lb = ids(M_[l], Pz[l], d, r, u, c); h = closed & (B == 2)
            if h.any(): nm = np.concatenate([x[7] for x in M_[l]]); n_, q_ = np.unique(nm[Lb[h]], return_counts=True); o += [(l, k, fr, az, str(n), int(q)) for n, q in zip(n_, q_)]
    return o
if __name__ != 'far_poke':      # also in the pool's own copies
    LV = sys.argv[1:] or ['1', '2', '3']; at, N, JX, SWJ = poser(C); M_ = {l: level(l, True) for l in ['0'] + LV}
if __name__ == '__main__':
    with Pool(6) as P_: r = [y for x in P_.map(one, [(k, f) for k in C for f in range(N[k])], 4) for y in x]
    mm = (S / PX * 1000) ** 2; print(f'{sum(N.values())} frames, 8 sides, one pixel = {S / PX * 1000:.1f} mm')
    for l in LV:
        for n in sorted({x[4] for x in r if x[0] == l}): h = sorted((x for x in r if x[0] == l and x[4] == n), key=lambda x: -x[5]); print(f'LOD{l} {n}: {len(h)} pictures, worst', [(f'{x[1]} f{x[2]} side {x[3]}', f'{x[5]} px') for x in h[:4]])
        if not any(x[0] == l for x in r): print(f'LOD{l}: clean')
