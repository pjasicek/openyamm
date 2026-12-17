import numpy as np
from PIL import Image

BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/rob_monk_hood/'
A = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/head/'
C = A + 'tier_c/'
OUT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/reviews/heads_20261212/work_r1/'

b = np.array(Image.open(BASE + '01_front.png').convert('L')).astype(float)
gy, gx = np.gradient(b)
e = np.hypot(gx, gy) > 12
box = (540, 460, 720, 700)
tiles = []
for p in (A, C):
    im = np.array(Image.open(p + '01_front.png').convert('RGB')).copy()
    im[e] = (0, 255, 0)
    t = Image.fromarray(im).crop(box)
    tiles.append(t.resize((t.size[0] * 4, t.size[1] * 4), Image.NEAREST))
w, h = tiles[0].size
s = Image.new('RGB', (w * 2 + 10, h), 'white')
s.paste(tiles[0], (0, 0))
s.paste(tiles[1], (w + 10, 0))
s.save(OUT + 'clay_edges_on_paint.png')
