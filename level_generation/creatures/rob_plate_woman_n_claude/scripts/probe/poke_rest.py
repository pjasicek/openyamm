"""Rest (bind) positions of the vertices a skirt_gate_pw.py --dump marked as poking (lab 7) and tracked (lab 4).
Args: <glb> <dump npz>"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model

m = Model(Glb(sys.argv[1]))
X = np.concatenate([p['positions'] for p in m.primitives if p['skinned']])
lab = np.load(sys.argv[2])['lab']
print('POKE rest', X[lab == 7].round(4).tolist())
print('TRACKED rest', X[lab == 4].round(4).tolist())
