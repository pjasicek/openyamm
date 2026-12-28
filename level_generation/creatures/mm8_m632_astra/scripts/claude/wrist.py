"""Bend of the right wrist (forearm against the back of the hand) and roll of the hand against the forearm, per clip: smallest, largest, quickest change per frame. wrist.py [ROLL CARRY of the gaits to try]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pose as Q
if len(sys.argv) > 2: Q.ROLL, Q.CARRY = map(float, sys.argv[1:3])
for c in Q.lengths:
    o = []
    for t in np.linspace(0, Q.lengths[c], round(Q.lengths[c] * 60) + 1):
        m = Q.raw(c, t); a = m['B_R_ForearmTwist'][:3, :3]; h = m['B_R_Hand'][:3, :3]; f = -a[:, 2]; b = np.degrees(np.arccos(np.clip(f @ h[:, 1], -1, 1))); n = np.cross(h[:, 1], f); R = a.T @ h; o.append([b, *R.ravel()])
    o = np.array(o); R = o[:, 1:].reshape(-1, 3, 3); d = [np.degrees(np.arccos(np.clip((np.trace(R[i].T @ R[i + 1]) - 1) / 2, -1, 1))) for i in range(len(R) - 1)]
    print(f'{c:9s} bend {o[:,0].min():5.0f} to {o[:,0].max():4.0f}  quickest turn of the hand on the arm {max(d):5.1f} deg per frame at {np.argmax(d)/60:.2f}')
