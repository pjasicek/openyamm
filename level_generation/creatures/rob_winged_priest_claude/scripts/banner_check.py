#!/usr/bin/env python3
"""Banner checks on the tiers B and C runtime GLB, at every key of every clip (LOD0): each banner vertex is taken into
Socket_Back's rest frame and set against the posed body's back surface there (the smallest glTF z of the body
vertices in its 3 cm column, 3x3 cells widened); a banner vertex in front of that surface (inside the body or the
cape) counts as in front of it, by its depth. That heightfield is conservative: a banner under a flared cape edge
counts too, so banner_cross.py (real edge-triangle intersection) is the gate for cloth through the body; this script's
verdict is the floor (no banner point below y = 0) plus the heightfield numbers for reading. Also the lowest banner point against the floor (glTF y = 0), and the
largest jump of a banner vertex between neighbouring keys (a pop), and the loop seams (first against last key).
Usage: banner_check.py <glb> [--json out]"""
import json
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model

CELL, X0, X1, Y0, Y1 = 0.03, -0.9, 0.9, -0.3, 2.3
LOOPS = ('Standing', 'Walking', 'Running', 'Jog')
g = Glb(Path(sys.argv[1]))
m = Model(g)
names = [n.get('name') for n in g.json['nodes']]
sbi = names.index('Socket_Back')
W_rest = m.world({})[sbi]
nx, ny = int((X1 - X0) / CELL) + 1, int((Y1 - Y0) / CELL) + 1
out = {}
fails = 0
for clip in m.clips:
    worst = (0.0, None)
    low = (9.0, None)
    jump = 0.0
    prev = first = None
    count_through = 0
    for t in m.clip_times(clip):
        W = m.world(m.sample(clip, t))
        posed = m.skinned_positions(W)
        body, ban = posed[0][0], posed[1][0]
        S = W[sbi] @ np.linalg.inv(W_rest)
        Si = np.linalg.inv(S)
        qb = body @ Si[:3, :3].T + Si[:3, 3]
        qn = ban @ Si[:3, :3].T + Si[:3, 3]
        f = np.full((nx, ny), np.inf)
        ix = np.clip(((qb[:, 0] - X0) / CELL).astype(int), 0, nx - 1)
        iy = np.clip(((qb[:, 1] - Y0) / CELL).astype(int), 0, ny - 1)
        np.minimum.at(f, (ix, iy), qb[:, 2])
        f = ndimage.minimum_filter(f, size=3, mode='nearest')
        jx = np.clip(((qn[:, 0] - X0) / CELL).astype(int), 0, nx - 1)
        jy = np.clip(((qn[:, 1] - Y0) / CELL).astype(int), 0, ny - 1)
        depth = qn[:, 2] - f[jx, jy]
        depth = np.where(np.isfinite(depth), depth, -1)
        dmax = float(depth.max())
        count_through += int((depth > 0.005).sum())
        if dmax > worst[0]:
            worst = (dmax, t)
        y = float(ban[:, 1].min())
        if y < low[0]:
            low = (y, t)
        if prev is not None:
            jump = max(jump, float(np.linalg.norm(ban - prev, axis=1).max()))
        if first is None:
            first = ban.copy()
        prev = ban
    seam = float(np.linalg.norm(prev - first, axis=1).max()) if clip in LOOPS else None
    ok = low[0] >= 0.0
    fails += not ok
    out[clip] = {'through_body_cm': round(worst[0] * 100, 2), 'at_s': worst[1],
                 'vertex_keys_through_over_5mm': count_through, 'lowest_mm': round(low[0] * 1000, 1),
                 'lowest_at_s': low[1], 'max_key_jump_cm': round(jump * 100, 2),
                 'loop_seam_cm': None if seam is None else round(seam * 100, 2), 'ok': ok}
    print(f"{clip:9s} through body {worst[0]*100:5.2f} cm ({count_through} vertex-keys > 5 mm)  lowest "
          f"{low[0]*1000:7.1f} mm  max key jump {jump*100:5.2f} cm  seam "
          f"{'-' if seam is None else round(seam * 100, 2)}  floor {'ok' if ok else 'FAIL'}")
print('BANNER FLOOR', 'PASS' if not fails else f'{fails} clips below the floor')
if '--json' in sys.argv:
    json.dump(out, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1)
