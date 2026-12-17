import colorsys
import numpy as np
from PIL import Image

BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/rob_monk_hood/'
H = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/head/'
OUT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/reviews/heads_20261212_r2/work_r1/'

Image.open(H + 'tier_c/03_left.png').convert('RGB').crop((450, 200, 1000, 750)).save(OUT + 'zoom_c03_pattern.png')
# back: base vs C around flap tips and dark patches
tiles = [Image.open(p + '02_back.png').convert('RGB').crop((330, 780, 930, 1140)) for p in (BASE, H + 'tier_c/', H)]
s = Image.new('RGB', (600, 1100), 'white')
for i, t in enumerate(tiles):
    s.paste(t, (0, i * 370))
s.save(OUT + 'zoom_back_tips.png')
# blue/violet hue pixels in C views (hue 0.55-0.9, sat>0.2)
for v in ('01_front', '02_back', '03_left', '04_right'):
    arr = np.array(Image.open(H + 'tier_c/' + v + '.png').convert('RGBA')).astype(float) / 255
    m = arr[:, :, 3] > 0.5
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    blue = m & (b > r + 0.03) & (b > g + 0.03) & (arr[:, :, :3].max(axis=2) > 0.12)
    ys, xs = np.where(blue)
    print(v, 'blue/violet px', blue.sum(), (xs.min(), xs.max(), ys.min(), ys.max()) if blue.sum() else '')
