"""Carry the shared Kreegan body layout (hh_kreegan_claude work/uv_v1.npz, made on the Drudge's LOD0) onto a body
export of the same MM6 Demon mesh whose triangles partly differ (the old Lancer/Forge/Harrower bodies: skin under
removed plates restored, bulked parts re-cut, so some triangles carry old UVs that are not Drudge corners).

1. Exact triangles (same primitive, same three old UV corners) take their new UVs as map_layout.py does.
2. The rest follow through UV space: each corner's old UV finds the Drudge triangle under it in the old atlas
   (same primitive; nearest covered texel when it lies in a gutter), and maps through that triangle's
   old -> new affine map. A triangle whose three corners land in different new charts (it straddles a new seam) takes
   all three corners through the host of its centroid instead (that chart's affine extension), so no triangle spans
   two charts.
Prints counts, the worst 3D distance between a corner and its host point (bulk), and how many straddled.
Usage: map_layout_follow.py <drudge layout npz> <drudge lod0 npz> <target lod0 npz> <out layout npz>"""
import sys

import numpy as np
from scipy import ndimage

sys.path.insert(0, __file__.rsplit('/', 1)[0])
import tp_common as C  # noqa: E402
import texlib  # noqa: E402
import texture_quality as TQ  # noqa: E402

lay_path, src_path, dst_path, out_path = sys.argv[1:5]
L, S, D = np.load(lay_path), np.load(src_path), np.load(dst_path)


def keys(d):
    old = np.round(d['uv'][d['tri']] * 65536).astype(np.int64)
    code = old[..., 0] * 70001 + old[..., 1]
    order = np.argsort(code, axis=1, kind='stable')
    return [(int(p),) + tuple(c) for p, c in zip(d['prim'], np.take_along_axis(code, order, 1))], order


skeys, sorder = keys(S)
lookup = {}
for t, k in enumerate(skeys):
    lookup.setdefault(k, t)
dkeys, dorder = keys(D)
uv = np.zeros((len(dkeys), 3, 2))
missing = []
for t, k in enumerate(dkeys):
    s = lookup.get(k)
    if s is None:
        missing.append(t)
        continue
    uv[t][dorder[t]] = L['uv'][s][sorder[s]]
print('exact', len(dkeys) - len(missing), 'follow', len(missing))
chart = TQ.islands(L['uv'], S['pos'][S['tri']])
old_s = S['uv'][S['tri']]
R = 4096
straddle = 0
worst = 0.0
dst_uv = D['uv'][D['tri']]
dst_xyz = D['pos'][D['tri']]
src_xyz = S['pos'][S['tri']]
for prim in np.unique(D['prim'][missing]) if missing else []:
    sel_s = np.nonzero(S['prim'] == prim)[0]
    tid, _ = texlib.raster(old_s[sel_s], R)
    _, (iy, ix) = ndimage.distance_transform_edt(tid < 0, return_indices=True)
    tid = tid[iy, ix]
    for t in [m for m in missing if D['prim'][m] == prim]:
        pts = dst_uv[t]

        def host_of(p):
            return sel_s[tid[np.clip(int(p[1] * R), 0, R - 1), np.clip(int(p[0] * R), 0, R - 1)]]

        hosts = [host_of(p) for p in pts]
        if len({chart[h] for h in hosts}) > 1:
            straddle += 1
            hosts = [host_of(pts.mean(0))] * 3
        for c in range(3):
            h = hosts[c]
            a, b_, c_ = old_s[h]
            v0, v1, v2 = b_ - a, c_ - a, pts[c] - a
            d00, d01, d11 = v0 @ v0, v0 @ v1, v1 @ v1
            den = d00 * d11 - d01 * d01
            den = den if abs(den) > 1e-20 else 1e-20
            bv = (d11 * (v2 @ v0) - d01 * (v2 @ v1)) / den
            bw = (d00 * (v2 @ v1) - d01 * (v2 @ v0)) / den
            n = L['uv'][h]
            uv[t, c] = n[0] + bv * (n[1] - n[0]) + bw * (n[2] - n[0])
            p3 = src_xyz[h, 0] + bv * (src_xyz[h, 1] - src_xyz[h, 0]) + bw * (src_xyz[h, 2] - src_xyz[h, 0])
            worst = max(worst, float(np.linalg.norm(p3 - dst_xyz[t, c])))
print('straddled', straddle, 'worst host distance mm', round(worst * 1000, 1))
tri = D['tri']
np.savez(out_path, uv=uv, tri=tri, xyz=D['pos'][tri], prim=D['prim'])
print('MAP_LAYOUT_FOLLOW', len(dkeys), 'triangles')
