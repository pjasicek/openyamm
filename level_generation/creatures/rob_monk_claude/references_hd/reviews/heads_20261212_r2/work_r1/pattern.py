import numpy as np
from PIL import Image

R = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/'
OUT = R + 'reviews/heads_20261212_r2/work_r1/'
body = Image.open(R + 'tier_c/03_left.png').convert('RGBA')
a = np.array(body)[:, :, 3]
ys, xs = np.where(a > 127)
top = ys.min()
cols = np.where((a[top:top + 40] > 127).any(axis=0))[0]
print('body top', top, 'cols', cols.min(), cols.max(), 'height', ys.max() - top)
# body hood height in px vs head hood height: scale factor
hd = Image.open(R + 'head/tier_c/03_left.png').convert('RGBA')
hb = hd.getbbox()
print('head bbox', hb)
# crop a 200x200 patch from body hood upper area and the corresponding head patch scaled to body scale
bc = body.crop((cols.min() - 60, top + 60, cols.min() + 140, top + 260)).resize((400, 400), Image.NEAREST)
# estimate scale: head hood top-to-opening height vs body: use ratio of widths of hood top region
hc = hd.crop((600, 250, 900, 550)).resize((400, 400), Image.LANCZOS)
s = Image.new('RGB', (810, 400), 'white')
s.paste(bc.convert('RGB'), (0, 0))
s.paste(hc.convert('RGB'), (410, 0))
s.save(OUT + 'pattern_body_vs_head.png')
# piping colours: body front piping (bright yellow) vs head
for name, p in (('body C front', R + 'tier_c/01_front.png'), ('head C front', R + 'head/tier_c/01_front.png'),
                ('head C left', R + 'head/tier_c/03_left.png')):
    arr = np.array(Image.open(p).convert('RGB')).astype(int)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    m = (r > 170) & (g > 0.72 * r) & (b < 0.45 * r)
    print(name, 'piping px', m.sum(), 'mean', arr[m].mean(axis=0).round(), 'p90 lum',
          np.percentile(arr[m].mean(axis=1), 90).round())
