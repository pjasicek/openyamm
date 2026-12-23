"""Her head beside the head masters: face_cmp.py out [res] ; rows: front, 3/4, profile (master, clay, half mix for the front)"""
import sys
from PIL import Image
from geo import *
S = json.loads((P / 'scripts/face.json').read_text()); m = Mesh.load(P / 'work/head.npz'); R = int(sys.argv[2]) if len(sys.argv) > 2 else 800
for x in sys.argv[3:]: m.p |= Mesh.load(P / 'work' / (x + '.npz')).p
nm = [n for n in m.p if not n.startswith('Hand')]; sz = 700 * S['k']
def ma(n, box): i = Image.open(P / f'references_head/{n}.png').convert('RGBA'); return np.asarray(Image.alpha_composite(Image.new('RGBA', i.size, (110, 110, 110, 255)), i).convert('RGB').crop(box).resize((R, R), Image.LANCZOS)) / 255.
at = (0, -.05, S['z0'] - (490 - 556) * S['k']); a = m.view(0, 0, at, sz, R, names=nm); M = ma('front', (290, 140, 990, 840))
c = [M, a, M * .5 + a * .5, m.view(-35, 4, at, sz, R, names=nm), m.view(35, 4, at, sz, R, names=nm), m.view(90, 0, (0, -.045, at[2]), sz, R, names=nm), m.view(0, 35, at, sz, R, names=nm), m.view(-20, -20, at, sz, R, names=nm), ma('left', (180, 140, 880, 840))]
sheet(c, 3, P / sys.argv[1])
