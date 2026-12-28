"""The detailed mesh on the frozen UVs, material by material, without Blender: bake.py <Head|Body>. A ray per texel runs from outside against the game mesh's normal to the detailed surface of the same material.
-> work/pt/bake_<set>.npz: n (detailed normal), ok (hit), cav (open share within 12 mm of the detailed surface), ao (open share within 90 mm of the whole figure without the arrow), and <set>_normal.png"""
import sys
import raster, bvh
from common import *
from PIL import Image
from scipy import ndimage
EXT = dict(Skin=.014, Hair=.012, Vest=.010, Trousers=.010)
def normals(v, f): n = np.zeros_like(v); c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); [np.add.at(n, f[:, i], c) for i in range(3)]; return nrm(n)
if __name__ == '__main__':
    s = sys.argv[1]; g = rig(); q = np.load(F_ / f'geo_{s}.npz'); R = raster.load(s); own = R['face'] >= 0; mt = np.where(own, q['mat'][np.maximum(R['face'], 0)], -1); hid = own & q['hid'][np.maximum(R['face'], 0)]; D = np.load(OUT / 'dense.npz')
    n = R['nor'].copy(); ok = np.zeros(own.shape, bool); cav = np.ones(own.shape, 'f4')
    for k in ('Skin', 'Hair', 'Vest', 'Trousers'):
        m = (mt == list(g['MT']).index(k)) & ~hid
        if not m.any(): continue
        v, f = D[k + '_v'].astype(float), D[k + '_f'].astype(int); e = EXT[k]; N = normals(v, f); T = bvh.Tree(v, f); x0, d = R['pos'][m], R['nor'][m]; t, h, b = T.trace(x0 + e * d, -d, 2.4 * e, 1); y = h >= 0; a = y.copy(); x = x0.copy(); x[y] = (v[f[h[y]]] * b[y][..., None]).sum(1); c = d.copy(); c[y] = nrm((N[f[h[y]]] * b[y][..., None]).sum(1)); a &= ~((c * d).sum(1) < .25)
        co = np.ones(len(x0), 'f4'); co[a] = T.open(x[a], c[a], .012, 64, 1.5e-4) if a.any() else 1; n[m], ok[m], cav[m] = np.where(a[:, None], c, d), a, co; dist = 1000 * np.abs(t[y] - e); print(f'{k:9s} texels {m.sum():7d} met {a.mean():.4f}  distance mm p50 {np.median(dist):.2f} p99 {np.percentile(dist, 99):.2f}  cavity mean {co.mean():.3f}', flush=True)
    fill = own & ~ok & np.isin(mt, [list(g['MT']).index(k) for k in EXT])
    if fill.any() and ok.any():                             # no hit: the turn from the game mesh's normal comes from the nearest texel that has one
        i = ndimage.distance_transform_edt(~ok, return_distances=False, return_indices=True); z = np.zeros(n.shape); z[ok] = raster.encode(n[ok], R, ok); z = z[tuple(i)][fill]; n[fill] = nrm(R['tu'][fill] * z[:, :1] - R['tv'][fill] * z[:, 1:2] + R['nor'][fill] * z[:, 2:]); cav[fill] = cav[tuple(i)][fill]
    live = g['PN'][g['part']][g['f'][:, 0]] == 'Arrow.live'; T = bvh.Tree(g['v'], g['f'][~live]); ao = np.ones(own.shape, 'f4'); ao[own] = T.open(R['pos'][own] + 1e-3 * R['nor'][own], R['nor'][own], .09, 128, 5e-4)
    np.savez(OUT / f'bake_{s}.npz', n=n.astype('f2'), ok=ok, cav=cav.astype('f2'), ao=ao.astype('f2')); z = np.zeros(n.shape); z[..., 2] = 1; z[own] = raster.encode(n[own], R, own); Image.fromarray(((z * .5 + .5) * 255 + .5).clip(0, 255).astype('u1')).save(OUT / f'{s}_normal.png'); print('BAKED', s, 'filled', round(float(fill.sum() / own.sum()), 4), 'open share mean', round(float(ao[own].mean()), 3))
