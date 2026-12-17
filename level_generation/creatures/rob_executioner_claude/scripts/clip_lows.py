"""Lowest visible point of one clip at its key times and at a fine step (how much the floor contact depends on the
sampling). Args: <glb> <clip> [step s]"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
m = Model(Glb(sys.argv[1])); clip = sys.argv[2]; step = float(sys.argv[3]) if len(sys.argv) > 3 else 1 / 60
keys = m.clip_times(clip)
print('KEYS', len(keys), ' '.join('%.3f:%+.3f' % (t, m.lowest(clip, t)) for t in keys))
print('FINE', ' '.join('%.3f:%+.3f' % (t, m.lowest(clip, float(t))) for t in np.arange(0, keys[-1] + 1e-6, step)))
