"""Robe (cloth) gate per clip at 30 fps on LOD0: frames where a robe triangle (or its lining) crosses a leg triangle
(dominant joint a thigh, calf, foot or toe), the most-hit joints, the robe's lowest point (floor rule >= -0.005) and a
strip (front, side, 3/4 from behind; 8 frames per clip). Robe faces: every vertex within 8 mm of a robe vertex of
work/parts_<rev>.npz (the lining sits 6 mm inside).
Usage: robe_gate.py <glb> <parts npz> <strip png> [clip ...]"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
import extra_clip_gates as ecg  # noqa: E402

body = ecg.Body(sys.argv[1])
RV = np.load(sys.argv[2])['RV']
out_png = sys.argv[3]
m = body.model
P0 = m.primitives[0]['positions']
n0 = len(P0)
T, tj, names = body.tris, body.tri_joint, body.names
d, _ = cKDTree(RV).query(P0)
robe_v = d < 0.008
in0 = (T < n0).all(1)
robe = in0 & robe_v[np.minimum(T, n0 - 1)].all(1)
legj = np.array([any(k in names[j] for k in ('Thigh', 'Calf', 'Foot', 'Toe')) for j in tj])
leg = in0 & ~robe & legj
# visible robe faces: outer surface (on a robe vertex, not the lining 6 mm inside) below the embedded top rows
# (rest y 1.0 and 0.97 sit inside the torso under the belt by design)
outer_v = d < 0.002
rest_y = P0[np.minimum(T, n0 - 1)][:, :, 1].mean(1)
visible = robe & outer_v[np.minimum(T, n0 - 1)].all(1) & (rest_y < 0.955)
RT, LT, LJ = T[robe], T[leg], tj[leg]
RVIS = visible[robe]
print('ROBE faces', len(RT), 'visible', int(RVIS.sum()), 'LEG faces', len(LT))


def crossings(V):
    cr, cl = V[RT].mean(1), V[LT].mean(1)
    rr = np.linalg.norm(V[RT] - cr[:, None], axis=2).max(1)
    rl = np.linalg.norm(V[LT] - cl[:, None], axis=2).max(1)
    lists = cKDTree(cl).query_ball_point(cr, float(rr.max() + rl.max()))
    i = np.repeat(np.arange(len(RT)), [len(x) for x in lists])
    if not len(i):
        return 0, 0, []
    j = np.concatenate([np.array(x, int) for x in lists])
    ok = np.linalg.norm(cr[i] - cl[j], axis=1) <= rr[i] + rl[j]
    i, j = i[ok], j[ok]
    h = ecg.seg_tri(V, RT[i], LT[j]) | ecg.seg_tri(V, LT[j], RT[i])
    hv = h & RVIS[i]
    # poke depth: how far the crossing leg triangle reaches outside the robe face (outer faces face outward)
    depth = 0.0
    if hv.any():
        a, b, c = V[RT[i[hv], 0]], V[RT[i[hv], 1]], V[RT[i[hv], 2]]
        nrm = np.cross(b - a, c - a)
        nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
        out = ((V[LT[j[hv]]] - a[:, None]) * nrm[:, None]).sum(2).max(1)
        depth = float(out.max())
    DEPTHS.append(depth)
    return int(h.sum()), int(hv.sum()), [names[x] for x in LJ[j[hv]]]


DEPTHS = []


VIEWS = [('front', ecg.view_matrix(0.0, 0.0)), ('side', ecg.view_matrix(np.pi / 2, 0.0)),
         ('3/4 back', ecg.view_matrix(np.pi * 0.8, 0.3))]
clips = sys.argv[4:] or [a['name'] for a in m.glb.json['animations']]
rows, cell, nf, fail = [], 150, 8, 0
rverts = np.unique(RT)
for clip in clips:
    ts = ecg.frames(m, clip, 30)
    low, hit_frames, joints, worst, worst_all = 9.0, 0, [], 0, 0
    DEPTHS.clear()
    pick = set(np.linspace(0, len(ts) - 1, nf).round().astype(int).tolist())
    posed = {}
    for k, t in enumerate(ts):
        V = body.posed(clip, t)[0]
        low = min(low, float(V[rverts, 1].min()))
        n_all, n, js = crossings(V)
        worst_all = max(worst_all, n_all)
        if n:
            hit_frames += 1
            joints += js
            worst = max(worst, n)
        if k in pick:
            posed[k] = (t, V)
    top = sorted(set(joints), key=joints.count, reverse=True)[:3]
    bad = hit_frames > 0 or low < -0.005
    fail += bad
    dp = np.array(DEPTHS) * 100
    print(f'{clip:10s} robe_low {low:+.3f} visible hit_frames {hit_frames}/{len(ts)} worst {worst} '
          f'(all faces worst {worst_all}) poke cm max {dp.max():.1f} p90 {np.percentile(dp, 90):.1f} '
          f'joints {top} {"FAIL" if bad else "ok"}')
    for vname, R in VIEWS:
        Ps = [V @ R.T for _, V in posed.values()]
        allp = np.concatenate(Ps)
        lo, hi = allp.min(0), allp.max(0)
        lo[1] = min(lo[1], 0.0)
        scale = (cell - 16) / (max(hi[0] - lo[0], hi[1] - lo[1]) * 1.05)
        x0 = (lo[0] + hi[0]) / 2
        row = Image.new('RGB', (cell * nf + 90, cell), (255, 255, 255))
        ImageDraw.Draw(row).text((4, cell // 2), f'{clip}\n{vname}', fill=(0, 0, 0))
        for c, ((t, _), P) in enumerate(zip(posed.values(), Ps)):
            img = ecg.render(P, T, x0, lo[1], scale, cell, 0.0)
            ImageDraw.Draw(img).text((3, 3), f'{t - ts[0]:.2f}s', fill=(60, 60, 60))
            row.paste(img, (90 + c * cell, 0))
        rows.append(row)
sheet = Image.new('RGB', (rows[0].width, cell * len(rows)), (255, 255, 255))
for r, row in enumerate(rows):
    sheet.paste(row, (0, r * cell))
sheet.save(out_png)
print('ROBE GATE', 'FAIL' if fail else 'PASS', fail, 'clips failing')
