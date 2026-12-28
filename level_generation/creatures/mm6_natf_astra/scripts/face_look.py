"""The face large, front, three-quarter and eye. face_look.py <npz> <out>"""
import sys
from geo import *
from rast import portrait
from PIL import Image
m = Mesh.load(sys.argv[1]); V, F, C_ = m.tris(list(m.p)); k = V[F].mean(1)[:, 2] > 1.40; F, C_ = F[k], C_[k]
im = [Image.fromarray((portrait(V, F, C_, az, el, at=at, size=s, res=900, persp=1.2) * 255).astype('u1')) for az, el, at, s in ((0, 0, (0, -.1, 1.55), .24), (38, 0, (0, -.1, 1.55), .24), (15, 0, (.036, -.12, 1.576), .07))]
r = Image.open(P / 'references_head/front.png').convert('RGB'); w, h = r.size; q = .24 / (.283e-3 * 1.1159); cx, cy = 640, 556 - (1.55 - 1.549) / (.283e-3 * 1.1159); r = r.crop((int(cx - q / 2), int(cy - q / 2), int(cx + q / 2), int(cy + q / 2))).resize((900, 900))
o = Image.new('RGB', (1800, 1800)); [o.paste(x, (i % 2 * 900, i // 2 * 900)) for i, x in enumerate([r] + im)]; o.save(sys.argv[2])
