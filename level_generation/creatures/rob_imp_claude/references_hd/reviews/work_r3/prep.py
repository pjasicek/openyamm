from PIL import Image
import numpy as np

W = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/references_hd/reviews/work_r3/'
N = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native/xm1076/'
H = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/references_hd/'

sv = Image.open(N + 'standing_views.png').convert('RGBA')
w = sv.width // 5
for i in range(5):
    c = sv.crop((i * w, 0, (i + 1) * w, sv.height))
    c = c.resize((c.width * 4, c.height * 4), Image.NEAREST)
    bg = Image.new('RGBA', c.size, (200, 200, 200, 255))
    bg.alpha_composite(c)
    bg.convert('RGB').save(W + f'native_v{i}.png')

for f in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
    im = Image.open(H + f + '.png')
    print(f, im.size, im.mode)
    a = np.array(im.convert('RGBA'))
    al = a[..., 3]
    ys, xs = np.nonzero(al > 8)
    print('  bbox x', xs.min(), xs.max(), 'y', ys.min(), ys.max(),
          'margins L', xs.min(), 'R', im.width - 1 - xs.max(), 'T', ys.min(), 'B', im.height - 1 - ys.max())
    semi = ((al > 8) & (al < 247)).sum()
    print('  opaque', (al >= 247).sum(), 'semi', semi, 'zero', (al <= 8).sum())
    # light fringe: semi-transparent or edge pixels that are near-white
    rgb = a[..., :3].astype(int)
    bright = (rgb.min(axis=2) > 200) & (al > 8)
    print('  bright(>200) visible px', bright.sum())
    # composite on magenta for halo inspection
    bg = Image.new('RGBA', im.size, (255, 0, 255, 255))
    bg.alpha_composite(im.convert('RGBA'))
    bg.convert('RGB').save(W + f + '_on_magenta.png')
