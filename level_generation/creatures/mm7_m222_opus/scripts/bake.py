"""The detailed model on the frozen UVs, part by part, without Blender: bake.py <Head|Body>. A ray per texel runs from outside against the game mesh's normal to the detailed part of the same name.
-> bake_<set>.npz: n (detailed normal), p (point on the detailed surface), ok (hit), cav (open share within 12 mm of the detailed part: folds, scrolls, seams), ao (open share within 90 mm of the whole figure), and <set>_normal.png,
beside the frozen files' raster (work/, or the trial folder of M222_FROZEN)."""
import sys
import gear, preview, raster, bvh
from shapes import *
from PIL import Image
from scipy import ndimage
EXT = dict(head=.010, hair=.014, helmet=.010, comb=.008, belt=.008, buckle=.006, studs=.005, rings=.008, plate=.008, tasset_L=.008, tasset_R=.008); INNER = ('under',); nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-20)
def detailed():
    K = Skin(); X, F_, C_, D = preview.scene(K, gear.Dressed(K), True); e = np.cumsum([0] + list(D.values())); return {k: (X, F_[e[i]:e[i + 1]]) for i, k in enumerate(D)}
if __name__ == '__main__':
    s = sys.argv[1]; g = np.load(raster.F_ / 'rig.npz'); names = [str(x) for x in g['parts']]; R = raster.load(s); part = R['part']; G = detailed(); q = np.load(raster.F_ / f'geo_{s}.npz'); em = (g['eye'][q['tri']] == 1)[np.maximum(R['face'], 0)] & (R['face'] >= 0)
    n = R['nor'].copy(); p = R['pos'].copy(); ok = np.zeros(part.shape, bool); cav = np.ones(part.shape, 'f4'); jobs = [(k, *G[k], (part == i) & ~em, EXT.get(k, .008)) for i, k in enumerate(names) if (part == i).any() and k in G and k not in INNER] + ([('eyes', *G['eyes'], em, .004)] if em.any() else []); print('parts without a detailed one:', [k for i, k in enumerate(names) if (part == i).any() and k not in G])
    for k, v, f, m, e in jobs:
        u, f = np.unique(f, return_inverse=True); f = f.reshape(-1, 3); v = np.asarray(v[u], float); N = normals(v, f); T = bvh.Tree(v, f); x0, d = R['pos'][m], R['nor'][m]; t, h, b = T.trace(x0 + e * d, -d, 2.6 * e, 1); y = h >= 0; a = y.copy(); x = x0.copy(); x[y] = (v[f[h[y]]] * b[y][..., None]).sum(1); c = d.copy(); c[y] = nrm((N[f[h[y]]] * b[y][..., None]).sum(1)); a &= ~((c * d).sum(1) < .12)
        co = np.ones(len(x0), 'f4'); co[a] = T.open(x[a], c[a], .012, 64, 1.5e-4) if a.any() else 1; n[m], p[m], ok[m], cav[m] = np.where(a[:, None], c, d), x, a, co; dist = 1000 * np.abs(t[y] - e) if y.any() else np.zeros(1); print(f'{k:9s} texels {m.sum():7d} met {a.mean():.4f}  distance mm p50 {np.median(dist):.2f} p99 {np.percentile(dist, 99):.2f}  cavity mean {co.mean():.3f}', flush=True)
    own = part >= 0; fill = own & ~ok & ~np.isin(part, [names.index(k) for k in INNER])
    if fill.any():                                        # no hit (linings, edges): the turn from the game mesh's normal comes from the nearest texel that has one
        i = ndimage.distance_transform_edt(~ok, return_distances=False, return_indices=True); z = np.zeros(n.shape); z[ok] = raster.encode(n[ok], R, ok); z = z[tuple(i)][fill]; n[fill] = nrm(R['tu'][fill] * z[:, :1] - R['tv'][fill] * z[:, 1:2] + R['nor'][fill] * z[:, 2:]); cav[fill] = cav[tuple(i)][fill]
    T = bvh.Tree(g['V'], g['F']); ao = np.ones(part.shape, 'f4'); ao[own] = T.open(R['pos'][own] + 1e-3 * R['nor'][own], R['nor'][own], .09, 128, 5e-4)
    np.savez(raster.OUT / f'bake_{s}.npz', n=n.astype('f2'), p=p.astype('f4'), ok=ok, cav=cav.astype('f2'), ao=ao.astype('f2')); z = np.zeros(n.shape); z[..., 2] = 1; z[own] = raster.encode(n[own], R, own); Image.fromarray(((z * .5 + .5) * 255 + .5).clip(0, 255).astype('u1')).save(raster.OUT / f'{s}_normal.png'); print('BAKED', s, 'filled', round(float(fill.sum() / own.sum()), 4), 'open share mean', round(float(ao[own].mean()), 3))
