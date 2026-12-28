"""Her sculpted face in the frame of the head master: front, left, three-quarter, beside the master. head_look.py [out]"""
import sys
from geo import *
from rast import portrait
from PIL import Image
m = Mesh.load(P / 'work/head.npz'); pl = json.loads((P / 'work/face_place.json').read_text()); S = json.loads((P / 'scripts/face.json').read_text()); sc = pl['sc']; V, F, C_ = m.tris(); keep = V[F].mean(1)[:, 2] > 1.38; F, C_ = F[keep], C_[keep]
px = sc * S['k']; cz = pl['ey'][2] + (443 - 577) * -px * -1       # row 577 of the frame sits in the middle of the picture
R = 700; size = R * px * 1.0; cells = []
for az, el in ((0, 0), (90, 0), (35, 4), (-20, -14)):
    cells.append(portrait(V, F, C_, az, el, at=(0, -.09, pl['ey'][2] - (577 - 443) * px), size=size, res=R, persp=2.2))
im = [Image.fromarray((c * 255).astype('u1')) for c in cells]; A = Image.open(P / 'references_head/front.png').crop((290, 227, 990, 927)); B = Image.open(P / 'references_head/left.png').crop((208, 227, 908, 927))
o = Image.new('RGB', (R * 3, R * 2)); [o.paste(q, (i % 3 * R, i // 3 * R)) for i, q in enumerate([A, im[0], im[2], B, im[1], im[3]])]; o.save(sys.argv[1] if len(sys.argv) > 1 else P / 'work/tmp/head_look.png')
