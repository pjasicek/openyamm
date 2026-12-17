"""Floor check per clip on an actor GLB (floor_audit.py needs installed descriptors): lowest skinned point per frame
(min, max over the clip: a gait should touch y = 0 on every frame, a corpse should rest on it), the pelvis height, and
for the corpse clips the share of vertices within 5 cm of the floor. Args: <glb> [fps]"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
m = Model(Glb(sys.argv[1])); fps = float(sys.argv[2]) if len(sys.argv) > 2 else 24
names = [n.get('name') for n in m.glb.json['nodes']]; pel = names.index('Bip01 Pelvis')
for clip in m.clips:
    length = m.clip_times(clip)[-1]
    lows, pels, near = [], [], 0.0
    for t in np.arange(0, length + 1e-6, 1 / fps):
        W = m.world(m.sample(clip, float(t)))
        y = np.concatenate([p[:, 1] for p, _ in m.skinned_positions(W)])
        lows.append(y.min()); pels.append(W[pel][1, 3])
        near = float((y < y.min() + 0.05).mean())
    print('FLOOR %-13s lowest min %+.3f max %+.3f  pelvis %.2f..%.2f  last-frame share within 5 cm %.1f%%' % (
        clip, min(lows), max(lows), min(pels), max(pels), 100 * near))
