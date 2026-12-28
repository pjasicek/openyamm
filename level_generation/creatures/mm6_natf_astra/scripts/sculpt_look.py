"""The bake source in grey, rest pose: sculpt_look.py <out prefix>"""
import sys
from geo import *
from stage import board
m = Mesh.load(P / 'work/detail_low.npz'); V, F, _ = m.tris(); N = vnorm(V, F)
def row(at, size, az, out, wh=1.): board([view(V, F, (.728, .689, .644), az=a, el=e, at=at, size=size, res=620, wh=wh, ss=2, n=N) for a, e in az], 3, out)
row((0, 0, 1.60), .44, [(0, 0), (-40, 0), (-90, 0), (180, 0), (40, 0), (0, 40)], sys.argv[1] + '_head.png'); row((0, 0, 1.12), .9, [(0, 0), (-60, 0), (180, 0)], sys.argv[1] + '_body.png'); row((0, 0, .5), 1.05, [(0, 0), (-90, 0), (180, 0)], sys.argv[1] + '_legs.png')
