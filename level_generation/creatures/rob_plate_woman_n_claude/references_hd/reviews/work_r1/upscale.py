import sys
from PIL import Image

NAT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native'
OUT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_plate_woman_n_claude/references_hd/reviews/work_r1'
for s in ('xm1055', 'xm1056', 'xm1057'):
    im = Image.open(f'{NAT}/{s}/standing_views.png').convert('RGBA')
    w, h = im.size
    bg = Image.new('RGBA', im.size, (90, 90, 100, 255))
    bg.alpha_composite(im)
    # split into the left 2.5 views and right half
    half = bg.crop((0, 0, w // 2 + 40, h)).resize(((w // 2 + 40) * 3, h * 3), Image.LANCZOS)
    half.convert('RGB').save(f'{OUT}/maestro_{s}_left.png')
    half2 = bg.crop((w // 2 - 40, 0, w, h)).resize(((w - w // 2 + 40) * 3, h * 3), Image.LANCZOS)
    half2.convert('RGB').save(f'{OUT}/maestro_{s}_right.png')
    print(s, im.size)
