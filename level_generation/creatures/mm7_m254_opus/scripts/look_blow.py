"""Head cloth against collar and shoulders in the blow (f18 to f36) with the head turned: look_blow.py [clips.npz]: deepest mm per frame for yaw 0, 10, 20, 30 and the pitch limits."""
import sys
import numpy as np
from look import turned, through, like, skin
from motion import P
C = np.load(sys.argv[1] if len(sys.argv) > 1 else P / 'work/clips.npz')
for y in (0, 10, 20, 30):
    for q in (-12, 0, 12):
        o = []
        for f in range(18, 37, 2):
            m = 0
            for s in ((1, -1) if y else (1,)): a, b = turned(C['Attack|R'][f], C['Attack|p'][f], *np.radians([y * s, q])); x = skin(a[None], b[None])[0]; m = max(m, *(through(x, ['HeadCloth'], d)[1] for d in (['Collar'], like('ShoulderCap', 'UpperArm'))))
            o.append(round(float(m)))
        print('yaw', y, 'pitch', q, 'deepest mm f18, 20 .. 36', o)
