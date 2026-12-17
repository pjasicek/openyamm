import os
import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures'
HD = f'{ROOT}/rob_manticore_claude/references_hd'
BASE = f'{ROOT}/mm7_m278_claude/references_hd'
NAT = f'{ROOT}/rise_of_baa/native'
OUT = f'{HD}/reviews/work_r1'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
TIERS = {'A': HD, 'B': f'{HD}/tier_b', 'C': f'{HD}/tier_c'}


def on_grey(im, grey=(128, 128, 128)):
    bg = Image.new('RGBA', im.size, grey + (255,))
    bg.alpha_composite(im.convert('RGBA'))
    return bg.convert('RGB')


# Maestro sheets, on grey, scaled x2
for s in ['xm1097', 'xm1098', 'xm1099']:
    for f in ['standing_views', 'attack_front']:
        im = Image.open(f'{NAT}/{s}/{f}.png').convert('RGBA')
        im = im.resize((im.width * 2, im.height * 2), Image.NEAREST) if f == 'standing_views' else im
        on_grey(im).save(f'{OUT}/maestro_{s}_{f}.png')

# Alpha stats
def stats(path):
    im = Image.open(path)
    a = np.array(im.convert('RGBA'))[:, :, 3]
    h, w = a.shape
    corners = [int(a[0, 0]), int(a[0, -1]), int(a[-1, 0]), int(a[-1, -1])]
    opaque = a > 0
    ys, xs = np.nonzero(opaque)
    bbox = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())) if len(xs) else None
    semi = int(((a > 0) & (a < 255)).sum())
    full = int((a == 255).sum())
    edge = int(opaque[0, :].sum() + opaque[-1, :].sum() + opaque[:, 0].sum() + opaque[:, -1].sum())
    # count disconnected islands roughly: pixels with alpha>128 far from main body not computed here
    return f'{im.size} {im.mode} corners={corners} bbox={bbox} edgepx={edge} semi={semi} full={full} semi%={100*semi/max(1,full):.2f}'


lines = []
for t, d in TIERS.items():
    for v in VIEWS:
        lines.append(f'{t} {v}: {stats(f"{d}/{v}.png")}')
for v in ['00_three_quarter', '01_front', '02_back']:
    lines.append(f'prop {v}: {stats(f"{HD}/prop_wings/{v}.png")}')
for v in VIEWS:
    lines.append(f'base {v}: {stats(f"{BASE}/{v}.png")}')
open(f'{OUT}/alpha_stats.txt', 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines))

# Overlay: base alpha outline (red = base only, blue = tier only), per tier per view
for t, d in TIERS.items():
    for v in VIEWS:
        b = np.array(Image.open(f'{BASE}/{v}.png').convert('RGBA'))[:, :, 3] > 128
        n = np.array(Image.open(f'{d}/{v}.png').convert('RGBA'))[:, :, 3] > 128
        img = np.full(b.shape + (3,), 255, np.uint8)
        img[b & n] = (170, 170, 170)
        img[b & ~n] = (220, 30, 30)
        img[~b & n] = (30, 30, 220)
        iou = (b & n).sum() / max(1, (b | n).sum())
        Image.fromarray(img).save(f'{OUT}/ovl_{t}_{v}.png')
        print(t, v, f'raw IoU (no fit) {iou:.4f} base-only {int((b & ~n).sum())} tier-only {int((~b & n).sum())}')

# Side by side sheets base|A|B|C per view on grey, half size
for v in VIEWS:
    ims = [on_grey(Image.open(f'{BASE}/{v}.png').convert('RGBA'))]
    for t, d in TIERS.items():
        ims.append(on_grey(Image.open(f'{d}/{v}.png').convert('RGBA')))
    w, h = ims[0].size
    sheet = Image.new('RGB', (w * 2, h * 2))
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % 2) * w, (i // 2) * h))
    sheet.resize((w, h), Image.LANCZOS).save(f'{OUT}/cmp_{v}.png')
