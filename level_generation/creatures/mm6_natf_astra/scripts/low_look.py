"""The game head in clay with its edges off: portrait from the front, sides, three-quarter, below. low_look.py <npz> <out> [names...]"""
import sys
from geo import *
from rast import portrait
from PIL import Image
m = Mesh.load(sys.argv[1]); N = [n for n in m.p if n not in sys.argv[3:]]; V, F, C_ = m.tris(N); k = V[F].mean(1)[:, 2] > 1.30; F, C_ = F[k], C_[k]
im = [Image.fromarray((portrait(V, F, C_, az, el, at=(0, -.05, 1.56), size=.42, res=760, persp=1.6) * 255).astype('u1')) for az, el in ((0, 0), (35, 3), (90, 0), (-35, 3), (180, 0), (0, -25))]
o = Image.new('RGB', (2280, 1520)); [o.paste(q, (i % 3 * 760, i // 3 * 760)) for i, q in enumerate(im)]; o.save(sys.argv[2])
