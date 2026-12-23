"""where.py <film> <lod> <ref> <variant>...: outline mismatch against ref per tenth of the figure's box height (top to bottom), standing/walking/running/attack, in pixels per picture; + is variant outside, - is missing"""
import sys; sys.argv, A = sys.argv[:2], sys.argv
import metric as M, numpy as np
l = int(A[2]); px = {x['pose']: x['px'] for x in M.I if x['lod'] == l}
for v in A[4:]:
    H = np.zeros((10, 2)); n = 0; tot = 0
    for (L, p, w, s, view), i in M.im.items():
        j = M.im.get((l, p, A[3], s, view))
        if L != l or w != v or j is None or p in ('death', 'dead'): continue
        e = M.empty[str(l), p]; a, b = M.cut(j, e, px[p])[1], M.cut(i, e, px[p])[1]; ys = np.flatnonzero(a.any(1)); y0, h = ys.min(), np.ptp(ys) + 1; n += 1; tot += a.sum()
        for k, d in enumerate((b & ~a, a & ~b)): y = np.nonzero(d)[0]; np.add.at(H[:, k], np.clip((y - y0) * 10 // h, 0, 9), 1)
    print(v, 'area', round(tot / n), 'mismatch', round(H.sum() / n), '|', ' '.join(f'+{a:.0f}/-{b:.0f}' for a, b in H / n))
