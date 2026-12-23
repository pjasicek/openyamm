"""Skin (or any npz of parts) beside the head masters in final size: skin_view.py out.png [npz ...]"""
from geo import *
import sys
m = json.loads((P / 'work/skin_map.json').read_text()); R = 720; M = Mesh()
for q in sys.argv[2:] or ['skin']:
    for k, x in Mesh.load(P / f'work/{q}.npz').p.items():
        if k != 'Torso': M.p[k] = x
def master(n): return np.asarray(Image.open(P / f'references_head/{n}.png').convert('RGB').resize((R, R), Image.LANCZOS)) / 255.
from PIL import Image
S = 1254 * .53e-3; Sp = -1254 * m['PZb']; zc = 1.3455 + (767 - 627) * .53e-3; f = M.view(0, 0, (0, 0, zc), S, R); p = M.view(90, 0, (0, m['PYa'] + m['PYb'] * 627, m['PZa'] + m['PZb'] * 627), Sp, R)[:, ::-1]; t = M.view(-32, 6, (0, -.05, zc), S, R)
m1, m2, m3 = map(master, ('01_front', '02_profile', '00_three_quarter')); mix = lambda a, b: a * .5 + b * .5
sheet([m1, f, mix(m1, f), m2, p, mix(m2, p), m3, t, M.view(0, 0, (0, -.1, 1.45), .42, R, persp=1.0)], 3, sys.argv[1])
