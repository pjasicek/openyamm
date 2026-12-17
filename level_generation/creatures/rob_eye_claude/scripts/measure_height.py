"""Figure height of the Eye in a clip: per frame (30 fps) the LOD0's top and bottom (m), then the mean extent over the
clip, the extremes and the floor-to-top height. Usage: measure_height.py <glb> <clip>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
import extra_clip_gates as ecg  # noqa: E402

body = ecg.Body(sys.argv[1])
clip = sys.argv[2]
tops, lows = [], []
for t in ecg.frames(body.model, clip, 30):
    V = body.posed(clip, t)[0]
    tops.append(float(V[:, 1].max()))
    lows.append(float(V[:, 1].min()))
tops, lows = np.array(tops), np.array(lows)
ext = tops - lows
print(f'{Path(sys.argv[1]).name} {clip}: figure extent mean {ext.mean():.3f} m (min {ext.min():.3f}, max {ext.max():.3f}); '
      f'top mean {tops.mean():.3f} m, lowest point mean {lows.mean():.3f} m')
