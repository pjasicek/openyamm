"""Wing gate per clip at 30 fps: lowest wing point (floor rule: >= -0.005), frames where a wing triangle crosses a body
triangle that is not on the spine (the root plate sits on B_Spine*), the body joints hit, and a strip (front, side,
3/4 from behind; 8 frames per clip). LOD0's first two primitives are body and wings (splice_bd.py).
Usage: wing_gate.py <glb> <strip png> [clip ...]"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
import extra_clip_gates as ecg  # noqa: E402

body = ecg.Body(sys.argv[1])
out_png = sys.argv[2]
m = body.model
nb = len(m.primitives[0]['positions'])
nw = len(m.primitives[1]['positions'])
T = body.tris
is_w = (T >= nb).all(1) & (T < nb + nw).all(1)
is_b = (T < nb).all(1)
names = body.names
tj = body.tri_joint
body_ok = is_b & np.array([not names[j].startswith('B_Spine') for j in tj])
WT, BT = T[is_w], T[body_ok]
BJ = tj[body_ok]


def wing_hits(V):
    cw, cb = V[WT].mean(1), V[BT].mean(1)
    rw = np.linalg.norm(V[WT] - cw[:, None], axis=2).max(1)
    rb = np.linalg.norm(V[BT] - cb[:, None], axis=2).max(1)
    tree = cKDTree(cb)
    lists = tree.query_ball_point(cw, float(rw.max() + rb.max()))
    i = np.repeat(np.arange(len(WT)), [len(x) for x in lists])
    j = np.concatenate([np.array(x, int) for x in lists]) if len(i) else np.zeros(0, int)
    if not len(i):
        return 0, []
    ok = np.linalg.norm(cw[i] - cb[j], axis=1) <= rw[i] + rb[j]
    i, j = i[ok], j[ok]
    hit = ecg.seg_tri(V, WT[i], BT[j]) | ecg.seg_tri(V, BT[j], WT[i])
    return int(hit.sum()), [names[x] for x in BJ[j[hit]]]


VIEWS = [('front', ecg.view_matrix(0.0, 0.0)), ('side', ecg.view_matrix(np.pi / 2, 0.0)),
         ('3/4 back', ecg.view_matrix(np.pi * 0.8, 0.3))]
clips = sys.argv[3:] or [a['name'] for a in m.glb.json['animations']]
rows, cell, nf = [], 150, 8
fail = 0
for clip in clips:
    ts = ecg.frames(m, clip, 30)
    low, frames_hit, joints = 9.0, 0, []
    posed = {}
    pick = set(np.linspace(0, len(ts) - 1, nf).round().astype(int).tolist())
    for k, t in enumerate(ts):
        V = body.posed(clip, t)[0]
        low = min(low, float(V[nb:nb + nw, 1].min()))
        n, js = wing_hits(V)
        if n:
            frames_hit += 1
            joints += js
        if k in pick:
            posed[k] = (t, V)
    top = sorted(set(joints), key=joints.count, reverse=True)[:3]
    bad = frames_hit > 0 or low < -0.005
    fail += bad
    print(f'{clip:10s} wing_low {low:+.3f} hit_frames {frames_hit}/{len(ts)} joints {top} {"FAIL" if bad else "ok"}')
    for vname, R in VIEWS:
        Ps = [V @ R.T for _, V in posed.values()]
        allp = np.concatenate(Ps)
        lo, hi = allp.min(0), allp.max(0)
        lo[1] = min(lo[1], 0.0)
        span = max(hi[0] - lo[0], hi[1] - lo[1]) * 1.05
        scale = (cell - 16) / span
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
print('WING GATE', 'FAIL' if fail else 'PASS', fail, 'clips failing')
