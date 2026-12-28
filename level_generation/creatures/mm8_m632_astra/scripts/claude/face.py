"""Where the face looks: angle of the head against straight ahead (the victim), side and height, over Attack: face.py"""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from pose import *
for t in np.r_[np.arange(.5, 1.031, .1), 1.05, 1.1, 1.15, 1.2, 1.3, 1.4, 1.6, 1.9]:
    d = pose('Attack', float(t))[H][:3, :3] @ a([0, 1, 0.]); print('%.2f  to his left %5.1f  up %5.1f  whole angle %5.1f' % (t, np.degrees(np.arctan2(d[0], d[1])), np.degrees(np.arcsin(d[2])), np.degrees(np.arccos(d[1]))))
