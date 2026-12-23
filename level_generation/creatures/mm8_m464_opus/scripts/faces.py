"""The painted face at full size: faces.py <out.png> : front, three-quarter, side, next to the master's head."""
import sys; sys.argv.append('paint')
from relief import *
c = [shot(a, e, at, s, 900) for a, e, at, s in [(0, 0, (0, 0, 1.535), .20), (-38, 0, (0, -.01, 1.535), .20), (38, 0, (0, -.01, 1.535), .20)]]
Image.fromarray((np.concatenate(c, 1) * 255).astype('u1')).save(P / sys.argv[1])
