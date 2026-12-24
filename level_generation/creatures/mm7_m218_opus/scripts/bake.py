"""The detailed model on the frozen UVs, part by part, without Blender: bake.py <Head|Body>. A ray per texel runs from outside against the game mesh's normal to the detailed part of the same name.
-> work/bake_<set>.npz: n (detailed normal), p (point on the detailed surface), ok (hit), cav (open share within 12 mm of the detailed part: pores, folds, seams), ao (open share within 90 mm of the whole figure), and work/<set>_normal.png."""
import sys
import gear, headgear, raster, bvh
from shapes import *
from PIL import Image
from scipy import ndimage
EXT = dict(skin=.010, hair=.014, band=.004, stalks=.004, twigs=.004, belt=.006, mount=.004, gem=.004, cloth=.010, bracers=.007, strap=.004, stick=.004, sheath=.006, knife=.004); nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-20)
if __name__ == '__main__':
    s = sys.argv[1]; K = Skin(); g = np.load(P / 'work/frozen/rig.npz'); names = [str(x) for x in g['parts']]; R = raster.load(s); part = R['part']; G = {**headgear.all_(K, True), **gear.all_(K, True)}; G['skin'] = (K.V, K.f); v, f = G['sheath']; w, h = G.pop('lace'); G['sheath'] = (np.vstack([v, w]), np.vstack([tri(f), tri(h) + len(v)])); ey = headgear.eyeballs(K); eyeF = g['eye'][np.load(P / f'work/frozen/geo_{s}.npz')['tri']] == 1
    n = R['nor'].copy(); p = R['pos'].copy(); ok = np.zeros(part.shape, bool); cav = np.ones(part.shape, 'f4'); jobs = [(k, *G[k], part == i, EXT[k]) for i, k in enumerate(names) if (part == i).any() and k != 'twigs']; em = eyeF[np.maximum(R['face'], 0)] & (R['face'] >= 0)
    if em.any(): jobs = [(k, v, f, m & ~em, e) for k, v, f, m, e in jobs] + [('eyes', *ey, em, .004)]
    for k, v, f, m, e in jobs:
        f = tri(f); v = np.asarray(v, float); N = normals(v, f); T = bvh.Tree(v, f); q, d = R['pos'][m], R['nor'][m]; t, h, b = T.trace(q + e * d, -d, 2.6 * e, 1); y = h >= 0; a = np.zeros(m.sum(), bool); a[y] = True; x = q.copy(); x[y] = (v[f[h[y]]] * b[y][..., None]).sum(1); c = d.copy(); c[y] = nrm((N[f[h[y]]] * b[y][..., None]).sum(1)); back = (c * d).sum(1) < .12; a &= ~back
        co = np.ones(len(q), 'f4'); co[a] = T.open(x[a], c[a], .012, 64, 1.5e-4); n[m], p[m], ok[m], cav[m] = c, x, a, co; print(f'{k:8s} texels {m.sum():7d} met {a.mean():.4f}  distance mm p50 {1000 * np.median(np.abs(t[y] - e)):.2f} p99 {1000 * np.percentile(np.abs(t[y] - e), 99):.2f}  cavity mean {co.mean():.3f}', flush=True)
    own = part >= 0; fill = own & ~ok & (part != names.index('twigs'))
    if fill.any():                                        # no hit: the turn from the game mesh's normal is taken from the nearest texel that has one
        i = ndimage.distance_transform_edt(~ok, return_distances=False, return_indices=True); z = np.zeros(n.shape); z[ok] = raster.encode(n[ok], R, ok); z = z[tuple(i)][fill]; n[fill] = nrm(R['tu'][fill] * z[:, :1] - R['tv'][fill] * z[:, 1:2] + R['nor'][fill] * z[:, 2:]); cav[fill] = cav[tuple(i)][fill]
    V, F = g['V'], g['F']; keep = ~np.isin(g['part'][F[:, 0]], [names.index('twigs'), names.index('stalks')]); T = bvh.Tree(V, F[keep]); ao = np.ones(part.shape, 'f4'); m = own & (part != names.index('twigs')); ao[m] = T.open(R['pos'][m] + 1e-3 * R['nor'][m], R['nor'][m], .09, 128, 5e-4)
    np.savez(P / f'work/bake_{s}.npz', n=n.astype('f2'), p=p.astype('f4'), ok=ok, cav=cav.astype('f2'), ao=ao.astype('f2')); z = np.zeros(n.shape); z[..., 2] = 1; z[own] = raster.encode(n[own], R, own); Image.fromarray(((z * .5 + .5) * 255 + .5).clip(0, 255).astype('u1')).save(P / f'work/{s}_normal.png'); print('BAKED', s, 'filled', round(float(fill.sum() / own.sum()), 4), 'open share mean', round(float(ao[m].mean()), 3))
