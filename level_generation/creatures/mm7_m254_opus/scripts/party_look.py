"""party_look.py out.npz: the blow with the head turned to a party at 45 degrees and its eye 12 lower, level, 12 higher (the views of the last review), as clips for txc.py: frame = 3 * index + pitch index; clips L and R."""
import sys
import numpy as np, look
from motion import *
C = dict(np.load(P / 'work/clips.npz')); o = {k: v for k, v in C.items()}
for s, x in (('L', 1), ('R', -1)):
    q = [look.turned(C['Attack|R'][f], C['Attack|p'][f], np.radians(30 * x), np.radians(p)) for f in (21, 23, 24, 25, 27, 29, 32, 35) for p in (-12, 0, 12)]; o[s + '|R'], o[s + '|p'] = (np.array([a[i] for a in q]) for i in (0, 1))
np.savez(sys.argv[1], **o)
