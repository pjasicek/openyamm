"""The unposed game mesh in clay: whole body from five sides, head and garments close. body_look.py <npz> <out prefix>"""
import sys
from geo import *
from rast import portrait
from PIL import Image
m = Mesh.load(sys.argv[1]); V, F, C_ = m.tris(list(m.p))
def shot(az, el, at, size, res): return Image.fromarray((portrait(V, F, C_, az, el, at=at, size=size, res=res, persp=2.2) * 255).astype('u1'))
def sheet(cells, cols, name):
    w, h = cells[0].size; o = Image.new('RGB', (w * cols, h * ((len(cells) + cols - 1) // cols))); [o.paste(q, (i % cols * w, i // cols * h)) for i, q in enumerate(cells)]; o.save(sys.argv[2] + name)
sheet([shot(a, 3, (0, -.03, 1.56), .46, 700) for a in (0, 40, 90, 180, -90, -40)], 3, '_head.png')
sheet([shot(a, 0, (0, -.03, .90), .75, 700) for a in (0, 45, 90, 180, -90, -45)], 3, '_hip.png')
sheet([shot(a, 5, (-.17, -.02, 1.30), .55, 700) for a in (0, -45, -90, 180, -135, 30)], 3, '_arm.png')
