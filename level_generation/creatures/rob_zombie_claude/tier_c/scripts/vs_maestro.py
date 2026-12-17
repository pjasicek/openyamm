"""review/vs_maestro.png: Maestro xm1231 rows (standing views, attack front, walk frames) beside the tier C shots of the
export (standing, walking, attack wind-up and blow, three-quarter / front / side), each row labelled. Usage: vs_maestro.py"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

C = Path(__file__).resolve().parents[1]
N = C.parents[1] / 'rise_of_baa/native/xm1231'
S = C / 'review/shots'
W = 2400
CHOP = '--chop' in sys.argv
BG = (40, 40, 40)


def crop(path):
    im = Image.open(path).convert('RGB')
    px = im.load()
    bg = px[0, 0]
    box = Image.eval(im, lambda v: v).getbbox()
    diff = Image.new('L', im.size)
    d = diff.load()
    for y in range(0, im.size[1]):
        for x in range(0, im.size[0]):
            p = px[x, y]
            d[x, y] = 255 if max(abs(p[i] - bg[i]) for i in range(3)) > 12 else 0
    box = diff.getbbox() or box
    return im.crop(box)


def row(images, height, label):
    ims = [i.resize((max(1, int(i.size[0] * height / i.size[1])), height)) for i in images]
    total = sum(i.size[0] for i in ims) + 20 * (len(ims) - 1)
    scale = min(1.0, (W - 40) / total)
    if scale < 1.0:
        ims = [i.resize((max(1, int(i.size[0] * scale)), int(height * scale))) for i in ims]
    out = Image.new('RGB', (W, ims[0].size[1] + 50), BG)
    x = 20
    for i in ims:
        out.paste(i, (x, 45))
        x += i.size[0] + 20
    ImageDraw.Draw(out).text((20, 12), label, fill=(230, 230, 230))
    return out


def small(path):
    im = Image.open(path).convert('RGB')
    return im.resize((im.size[0] // 2, im.size[1] // 2))


rows = [
    row([Image.open(N / 'standing_views.png').convert('RGB')], 420, 'Maestro xm1231: standing views'),
    row([crop(S / f'standing_{v}.png') for v in (315, 0, 90)], 420, 'Tier C export: Standing t=0 (315, 0, 90)'),
    row([Image.open(N / 'attack_front.png').convert('RGB')], 380, 'Maestro xm1231: attack, front'),
    *([row([crop(S / f'chop_{p}_0.png') for p in ('windup', 'top', 'blow', 'recovery')], 380,
            'Trial chop (not exported): front: wind-up 0.45 s, top 0.8 s, blow 1.10 s, recovery 1.5 s'),
       row([crop(S / f'chop_{p}_{v}.png') for p in ('top', 'blow') for v in (315, 90)], 380,
           'Trial chop (not exported): top and blow at 315 and 90')] if CHOP else
      [row([crop(S / f'attack_wind_{v}.png') for v in (315, 0, 90)] + [crop(S / f'attack_blow_{v}.png')
                                                                         for v in (315, 0, 90)],
           380, 'Tier C export: Attack wind-up 0.55 s (315, 0, 90), blow 0.95 s (315, 0, 90)')]),
    row([Image.open(N / 'walk' / f'xm1231w{c}{v}.png').convert('RGB') for v in (0, 2) for c in 'aceg'], 380,
        'Maestro xm1231: walk frames a, c, e, g (views 0 and 2)'),
    row([crop(S / f'walking_a_{v}.png') for v in (315, 0, 90)] + [crop(S / f'walking_b_{v}.png') for v in (315, 0, 90)],
        380, 'Tier C export: Walking at 25 % (315, 0, 90) and 75 % (315, 0, 90)'),
]
out = Image.new('RGB', (W, sum(r.size[1] for r in rows)), BG)
y = 0
for r in rows:
    out.paste(r, (0, y))
    y += r.size[1]
out.save(C / ('review/vs_maestro_chop_trial.png' if CHOP else 'review/vs_maestro.png'))
print('SHEET', out.size)
