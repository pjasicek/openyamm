"""Mean highest visible point of the Standing clip (model units, metres): for the binding's scale against MonList.
Args: <glb> [clip]"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
m = Model(Glb(sys.argv[1])); clip = sys.argv[2] if len(sys.argv) > 2 else 'Standing'
keys = m.clip_times(clip)
hs = [m.highest(clip, float(t)) for t in np.linspace(0, keys[-1], 13)]
print('HEIGHT %s mean %.3f min %.3f max %.3f' % (clip, float(np.mean(hs)), min(hs), max(hs)))
