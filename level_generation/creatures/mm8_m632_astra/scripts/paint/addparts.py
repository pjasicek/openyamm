"""The pieces added after the painting (shoulders 'Cap', nostrils) take their place in the frozen UVs: work/uv2/geo_<set>.npz. Every triangle that was there keeps number, UV and painted position; the new ones come last in their set, each with an island of its own in free atlas space. addparts.py: starts from work/uv2/before_parts/, writes geo_*.npz and FROZEN."""
import json, shutil, sys
import numpy as np
import geo, mesh as Q
U = geo.U; K = U / 'before_parts'
if not K.exists(): K.mkdir(); [shutil.copy2(U / f, K / f) for f in ('geo_Head.npz', 'geo_Body.npz', 'geo_Bow.npz', 'FROZEN')]
NEW = {'Cap': 'Body', 'Nostril': 'Head'}; old = {w: dict(np.load(K / f'geo_{w}.npz')) for w in geo.SETS}; isnew = np.isin(np.r_[Q.N, Q.bn].astype(str), list(NEW)); nb = len(Q.V); where = np.flatnonzero(~isnew); v = Q.v.copy(); stand = np.vstack([Q.skin_pose(Q.pose('Standing', 0)) * Q.M, Q.bow * Q.M])
assert len(where) == len(old['Body']['v']); v[where] = old['Body']['v']; stand[where] = old['Body']['stand']; tn = np.isin(Q.name, list(NEW)); tw = np.flatnonzero(~tn)      # old point i is now where[i], old triangle j is now tw[j]
def free(which, w, h, taken, gap):
    """top left corner of a free rectangle w x h (texels) with gap on all sides, or None"""
    N = geo.SIZE[which]; occ = np.zeros((N, N), int)
    for _, r, c, _ in geo.tri_raster(old[which]['uv'] * N, N, N): occ[r, c] = 1
    for x, y, a, b in taken: occ[y:y + b, x:x + a] = 1
    s = np.pad(occ.cumsum(0).cumsum(1), ((1, 0), (1, 0))); a, b = w + 2 * gap, h + 2 * gap; t = s[b:, a:] - s[:-b, a:] - s[b:, :-a] + s[:-b, :-a]; q = np.argwhere(t == 0); return None if not len(q) else (int(q[0][1]) + gap, int(q[0][0]) + gap)
out = {}
for which in geo.SETS:
    g = old[which]; add = np.flatnonzero(tn & (Q.SET == which)); assert (Q.f[tw[g['src']]] == where[g['f']]).all(), 'an old triangle changed'; uv = []; taken = []; N = geo.SIZE[which]
    if which == 'Body':
        for i in range(0, len(add), 44):      # one strip per shoulder: 11 columns round it, 2 rows along it
            tri = Q.f[add[i:i + 44]]; ids = np.unique(tri); assert len(ids) == 33; k = np.searchsorted(ids, tri); c, r = k % 11, k // 11; c = np.where((c == 0) & (c.max(1) == 10)[:, None], 11, c)
            for m in np.arange(60, 8, -1):
                W, H = int(m * 2.6), int(m); a = free(which, W, H, taken, 4)
                if a: rot = 0; break
                a = free(which, H, W, taken, 4)
                if a: rot = 1; break
            taken.append((*a, H, W) if rot else (*a, W, H)); s, t = c / 11 * W, r / 2 * H; uv.append(np.stack([a[0] + (t if rot else s), a[1] + (s if rot else t)], -1) / N); print('shoulder', i // 44, 'island', W, 'x', H, 'texels at', a, 'turned' if rot else '')
    if which == 'Head':
        tri = Q.f[add]; ids = np.unique(tri); k = np.searchsorted(ids, tri); c, r = k % 3, k // 3
        for m in np.arange(40, 6, -1):
            a = free(which, m, m // 2, taken, 3)
            if a: break
        uv.append(np.stack([a[0] + c / 2 * m, a[1] + r * (m // 2)], -1) / N); print('nostrils island', m, 'x', m // 2, 'texels at', a)
    e = {k: g[k] for k in ('uv', 'n', 'part', 'mat')}; f = where[g['f']]; src = tw[g['src']]
    if len(add): uv = np.vstack(uv); e = dict(uv=np.vstack([g['uv'], uv]), n=np.vstack([g['n'], Q.n[Q.f[add]]]), part=np.r_[g['part'], Q.name[add].astype('U12')], mat=np.r_[g['mat'], Q.mat[add].astype('U8')]); f = np.vstack([f, Q.f[add]]); src = np.r_[src, add]
    np.savez(U / f'geo_{which}.npz', v=v, stand=stand, f=f.astype('i4'), src=src, **e); out[which] = len(f)
(U / 'FROZEN').write_text(json.dumps(geo.sums(), indent=1)); print('FROZEN with the new pieces', out, sum(out.values()))
