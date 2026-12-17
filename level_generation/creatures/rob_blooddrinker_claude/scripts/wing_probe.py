"""Wing probe per clip at 30 fps: lowest wing point, lowest body point, frames with intersecting triangles of far
joints (extra_clip_gates.Body) and the commonest joint pair. LOD0 only (the motion test has one mesh).
Usage: wing_probe.py <glb> [clip ...]"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
import extra_clip_gates as ecg  # noqa: E402

body = ecg.Body(sys.argv[1])
m = body.model
nb = len(m.primitives[0]['positions'])
clips = sys.argv[2:] or [a['name'] for a in m.glb.json['animations']]
for clip in clips:
    worst_w, worst_b, hits, pairs = 9.0, 9.0, 0, []
    for t in ecg.frames(m, clip, 30):
        V, low, _ = body.posed(clip, t)
        worst_w = min(worst_w, float(V[nb:, 1].min()))
        worst_b = min(worst_b, float(V[:nb, 1].min()))
        n, top = body.intersections(V)
        if n:
            hits += 1
            pairs.append(top)
    top = max(set(pairs), key=pairs.count) if pairs else None
    print(f'{clip:10s} wing_low {worst_w:+.3f} body_low {worst_b:+.3f} hit_frames {hits} top {top}')
