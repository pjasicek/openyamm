"""Flier rule amount: minus the lowest visible point over every key of the living clips (all but Death*, Dead and
GroundStand). Prints the number only. Args: <glb>"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
m = Model(Glb(sys.argv[1]))
lo = min(m.lowest(c, t) for c in m.clips if not c.startswith(('Death', 'Dead', 'GroundStand')) for t in m.clip_times(c))
print('%.4f' % -lo)
