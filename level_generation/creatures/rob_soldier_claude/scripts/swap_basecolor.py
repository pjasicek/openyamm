"""Write a copy of a static GLB whose first material's base-colour image is replaced by a PNG (for review renders of
composed or ramped paints on the Meshy return). Usage: swap_basecolor.py <in.glb> <basecolor.png> <out.glb>"""
import sys

from glb import Glb

src, png, dst = sys.argv[1:4]
g = Glb(src)
mat = g.doc['materials'][0]
tex = mat['pbrMetallicRoughness']['baseColorTexture']['index']
g.set_image(g.doc['textures'][tex]['source'], open(png, 'rb').read())
g.save(dst)
print('WROTE', dst)
