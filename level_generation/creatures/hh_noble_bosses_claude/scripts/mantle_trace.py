#!/usr/bin/env python3
"""V-C2b-court4: trace sheets of the Hierarch with his mantle, every bound clip, from behind, 45 deg behind and the
side (world views, as the player sees him), legs green, everything else tan, mantle blue (numpy z-buffer).

    mantle_trace.py <glb> <mantle glb> <out dir> [fps] [clips...]
"""
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'level_generation/creatures/hh_lancer_claude/scripts'))
sys.path.insert(0, str(REPO / 'output/hesper_hive/V-C2/demonfix3/tools'))
from fistkit import Body, Prop, CI, rg  # noqa: E402
from rast import render, sheet  # noqa: E402

c45, s45 = np.cos(np.pi / 4), np.sin(np.pi / 4)
VIEWS = {'back': [[-1, 0, 0], [0, 0, 1], [0, 1, 0]], 'back_l': [[-c45, s45, 0], [0, 0, 1], [s45, c45, 0]],
         'side': [[0, -1, 0], [0, 0, 1], [-1, 0, 0]]}
BOUND = ['Noble_Flight', 'Noble_AttackMelee', 'Noble_AttackRanged', 'Noble_Hit', 'Noble_Cast', 'Noble_WingSpread',
         'Noble_Death', 'Noble_Dead']
b = Body(sys.argv[1]); m = b.mesh; F = m.faces; pr = Prop(sys.argv[2]); out = Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
fps = float(sys.argv[4]) if len(sys.argv) > 4 else 12.0
clips = sys.argv[5:] or BOUND
leg = m.weight(['B_*_Thigh*', 'B_*_Calf*', 'B_*_Foot*', 'B_*_Toe*'])[F].mean(1) > .5
ni = b.names['B_Spine2']
for clip in clips:
    t0, t1 = b.clip_range(clip); ts = np.arange(t0, t1 + 1e-6, 1 / fps); Ws = b.pose(clip, ts)
    panels = []
    for t, W in zip(ts, Ws):
        P = b.skin(W); Q = rg.transform(W[ni] @ CI, pr.rest); c = W[b.names['B_Spine1'], :3, 3]
        for vn, R in VIEWS.items():
            panels.append((render([(P, F[~leg], (200, 170, 130)), (P, F[leg], (40, 170, 40)), (Q, pr.faces, (110, 120, 200))],
                                  np.array(R, float), 220, 2.8, c), f'{t:.3f} {vn}'))
    sheet(panels, out / f'{clip}.png', cols=9)
    print('WROTE', out / f'{clip}.png', flush=True)
