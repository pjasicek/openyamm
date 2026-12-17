"""Lowest visible point per clip (min over keys, and at the first and last key). Args: <glb>"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
m = Model(Glb(sys.argv[1]))
for c in m.clips:
    ts = m.clip_times(c)
    lo = [m.lowest(c, t) for t in ts[::2] + [ts[-1]]]
    print('LOW %-13s min %+.3f first %+.3f last %+.3f' % (c, min(lo), lo[0], lo[-1]))
