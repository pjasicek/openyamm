"""Paint, step 1: the frozen mesh in the sets of sets.py, straight views, flat material colours and the baked normals, for the picture model to paint over. repaint_views.py [set ...] -> <work or trial folder>/repaint/<set>_<view>.png (1254 square). No Blender."""
import sys
import bvh, raster
from sets import *
from PIL import Image
S_ = 1254; O = OUT / 'repaint'; lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); enc = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 0) ** (1 / 2.4) - .055); nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-20); img = lambda f: np.asarray(Image.open(f).convert('RGB'), 'f4') / 255
SKIN, GREEN, MAIL, GOLD, LEATHER, STEEL = (214, 172, 152), (52, 118, 52), (128, 128, 134), (190, 150, 60), (104, 66, 40), (150, 152, 158)
COL = dict(head=SKIN, belly=SKIN, arm_L=SKIN, arm_R=SKIN, thigh=SKIN, collar=GREEN, sash=GREEN, rag=GREEN, mail=MAIL, trunks=MAIL, wrap=(44, 48, 92), glove=(104, 66, 40), cuffs=(112, 72, 44), hair=(150, 116, 66), helmet=STEEL, under=(60, 52, 46), comb=GOLD, belt=(168, 162, 146), tasset_L=GOLD, tasset_R=GOLD, plate=GOLD, buckle=GOLD, rings=GOLD, studs=GOLD, straps=LEATHER, bands=LEATHER, scabbard=(34, 34, 42), greave_L=STEEL, greave_R=STEEL, shoe_L=STEEL, shoe_R=STEEL)
def look(t, uv):
    """bilinear, uv with v down"""
    h, w = t.shape[:2]; x, y = np.clip(uv[:, 0] * w - .5, 0, w - 1.001), np.clip(uv[:, 1] * h - .5, 0, h - 1.001); i, j = x.astype(int), y.astype(int); a, b = (x - i)[:, None], (y - j)[:, None]; return (t[j, i] * (1 - a) + t[j, i + 1] * a) * (1 - b) + (t[j + 1, i] * (1 - a) + t[j + 1, i + 1] * a) * b
def paint_ids(which):
    """colour per texel: the parts, on the head the marks of clay_paint for eyes, brows and lips are left to the picture model: the eyes only as pale balls"""
    from scipy import ndimage; R = raster.load(which); c = np.zeros((*R['part'].shape, 3), 'f4'); own = R['face'] >= 0
    for i, n in enumerate(NAMES): c[R['part'] == i] = np.array(COL[n]) / 255
    e = g['eye'][GEO[which]['tri']] == 1; c[own & e[np.maximum(R['face'], 0)]] = np.array((214, 208, 198)) / 255; i = ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True); return c[tuple(i)]
def depth(s, view, L, size, ss=1):
    """-> per picture point: geo face (-1 none), corner weights, item"""
    q = GEO[SETS[s]['which']]; n = S_ * ss; y, x = np.mgrid[:n, :n] + .5; X, Y = ((x / n - .5) * size).ravel(), ((.5 - y / n) * size).ravel(); face = np.full(n * n, -1, 'i4'); W = np.zeros((n * n, 3), 'f4'); item = np.full(n * n, -1, 'i2'); wx = [(l['o'], np.ptp(q['v'][np.unique(q['f'][m])] @ l['r']) / 2 + .01) for l, (m, _) in zip(L[view], SETS[s]['items'])]
    for i, ((m, _), l) in enumerate(zip(SETS[s]['items'], L[view])):
        k = np.abs(X - wx[i][0]) < wx[i][1]; idx = np.flatnonzero(m); T = bvh.Tree(q['v'], q['f'][idx]); o = l['c'] + (X[k] - l['o'])[:, None] * l['r'] + Y[k][:, None] * l['u'] + 3 * l['d']; _, h, b = T.trace(o, np.tile(-l['d'], (k.sum(), 1)), 6., 1); f = np.where(h >= 0, idx[np.maximum(h, 0)], -1); p = np.flatnonzero(k)[h >= 0]; face[p] = f[h >= 0]; W[p] = b[h >= 0]; item[p] = i
    return face, W, item
if __name__ == '__main__':
    O.mkdir(exist_ok=True); tex = {k: (paint_ids(k), img(OUT / f'{k}_normal.png')) for k in ('Head', 'Body')}
    for s in sys.argv[1:] or SETS:
        L, size = layout(s); q = GEO[SETS[s]['which']]; C, NM = tex[SETS[s]['which']]
        for view in L:
            face, W, item = depth(s, view, L, size, 2); m = face >= 0; i = face[m]; b = W[m]; uv3 = q['uv'][i] * [1, -1] + [0, 1]; uv = (uv3 * b[..., None]).sum(1); N = nrm((q['n'][i] * b[..., None]).sum(1)); z = look(NM, uv) * 2 - 1; e = q['v'][q['f'][i]]
            M = np.stack([e[:, 1] - e[:, 0], e[:, 2] - e[:, 0], N], 1); B = np.zeros((len(i), 3, 2)); B[:, 0] = uv3[:, 1] - uv3[:, 0]; B[:, 1] = uv3[:, 2] - uv3[:, 0]; M[np.abs(np.linalg.det(M)) < 1e-16] = np.eye(3); G = np.linalg.solve(M, B); G /= np.maximum(np.linalg.norm(G, axis=1).max(1), 1e-9)[:, None, None]; N = nrm(G[..., 0] * z[:, :1] - G[..., 1] * z[:, 1:2] + N * np.maximum(z[:, 2:], .05))
            r, u, d = (np.stack([l[k] for l in L[view]])[item[m]] for k in 'rud'); sun = nrm(-.45 * r + .65 * u + .8 * d); c = lin(look(C, uv)) * (.42 + .16 * (N * u).sum(1) + .62 * np.maximum((N * sun).sum(1), 0))[:, None]; p = np.tile([.045, .075, .16], (len(m), 1)); p[m] = c; p = p.reshape(S_, 2, S_, 2, 3).mean((1, 3)); Image.fromarray((enc(np.clip(p, 0, 1)) * 255 + .5).astype('u1')).save(O / f'{s}_{view}.png')
        print('SET', s, 'size', round(size, 3), 'px per mm', round(S_ / size / 1000, 2), [int(m.sum()) for m, _ in SETS[s]['items']], flush=True)
