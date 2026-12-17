#!/usr/bin/env python3
"""Track a prop node against a hand through a clip.   prop_track.py <glb> <clip> <prop node> <hand node>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plan import Posed  # noqa: E402

glb, clip, prop, hand = sys.argv[1:5]
P = Posed(glb)
kp = P.names.index(prop)
kh = P.names.index(hand)
pn = P.tree([kp])
dur = P.m.clips[clip] if hasattr(P.m, 'clips') and isinstance(P.m.clips, dict) else None
for t in np.linspace(0.0, float(sys.argv[5]) if len(sys.argv) > 5 else 1.7, 18):
    W, pts, mask = P.pose(clip, t)
    sel = np.isin(P.dom_all, list(pn))
    vis = (sel & mask).sum()
    c = pts[sel & mask].mean(0) if vis else np.full(3, np.nan)
    hp = W[kh][:3, 3]
    sc = np.linalg.norm(W[kp][:3, :3], axis=0)
    print(f't={t:.3f} visible={vis:5d} prop_centre={np.round(c, 3)} hand={np.round(hp, 3)} '
          f'dist={np.linalg.norm(c - hp):.3f} prop_node={np.round(W[kp][:3, 3], 3)} scale={np.round(sc, 3)}')
