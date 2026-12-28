"""far_shadow.py: where a shadow copy lies in front of the surface that is seen with it (LOD0 for s0, else the far level of the same number), from 14 directions in three poses: share of the pixels more than 6 mm in front, 95 % and most in mm, per part.
That is where a creature would shade itself in spots; and the outline of the shadow against the seen one (overlap)."""
import sys; sys.argv = sys.argv[:1]
from far_view import *
VW = [(a, e) for a in range(0, 360, 60) for e in (5, 40)] + [(30, 75), (210, 75)]
for l in ('s0', 's1', 's2', 's3'):
    S = level(l, grey=True)[0]; B = level(l[1], grey=True, staff=False); E, IOU, lab = [], [], []; pn = np.unique([x.split('.')[0] for x in S['lab']])
    for k, f in (('Standing', 0), ('Attack', 19), ('Jog', 5)):
        R, p = at(k, f); c = centre(p); a = [pose(m, R, p) for m in B]; b = [pose(S, R, p)]
        for az, el in VW:
            z = []; picture(B, a, az, el, c, 2.1, 420, 1, z=z); picture([S], b, az, el, c, 2.1, 420, 1, z=z); za, zb = z[0], z[1]; ha, hb = za < 1e8, zb < 1e8; IOU.append((ha & hb).sum() / (ha | hb).sum()); m = ha & hb; E.append(np.maximum(za[m] - zb[m], 0) * 1000)
            if k == 'Standing':
                for q in pn: g = np.array([x.split('.')[0] == q for x in S['lab']]); T = dict(S, f=S['f'][g], n=S['n'][g]); zz = []; picture([T], [pose(T, R, p)], az, el, c, 2.1, 420, 1, z=zz); m = ha & (zz[0] < 1e8) & (zz[0] <= zb + 1e-6); lab.append((q, np.maximum(za[m] - zz[0][m], 0) * 1000))
    e = np.concatenate(E); part = {str(q): np.concatenate([y for x, y in lab if x == q]) for q in pn}; print(l, len(S['f']), f'triangles: more than 6 mm in front {100 * (e > 6).mean():.1f} % of the picture, 95 % {np.percentile(e, 95):.1f} mm, 99 % {np.percentile(e, 99):.0f} | outline overlap least {min(IOU):.2f} middle {np.median(IOU):.2f} | 95 % per part', {q: round(float(np.percentile(x, 95))) for q, x in part.items() if len(x) and np.percentile(x, 95) > 5}, flush=True)
