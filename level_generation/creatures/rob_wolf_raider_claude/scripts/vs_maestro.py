"""Sheet: Maestro (rise_of_baa/native/xm1075) above our viewer shots. Row 1 Maestro's standing views, row 2 ours
(front, quarter, left, rear, back; Standing 0 s), row 3 Maestro's attack strip, row 4 our AttackMelee (quarter) at
0, 0.16, 0.3, 0.37, 0.414, 0.5, 0.64 s, row 5 Maestro's death (direction 1), row 6 our Death at 0.2, 0.5, 0.9,
1.4 and Dead.
Viewer shots are cropped to their 3D area (the controls bar cut). Usage: python3 vs_maestro.py <out png>"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

N = Path(__file__).resolve().parents[1]
S = N / 'review' / 'shots'
M = N.parents[0] / 'rise_of_baa' / 'native' / 'xm1075'
W = 2400


def shot(name):
    im = Image.open(S / f'{name}.png').convert('RGB')
    return im.crop((0, 0, im.width, im.height - 30))


def row(images, h, label):
    ims = [i.resize((max(1, int(i.width * h / i.height)), h), Image.LANCZOS) for i in images]
    w = sum(i.width for i in ims)
    if w > W:
        s = W / w
        ims = [i.resize((max(1, int(i.width * s)), max(1, int(i.height * s))), Image.LANCZOS) for i in ims]
    out = Image.new('RGB', (W, max(i.height for i in ims) + 22), (20, 22, 26))
    x = 0
    for i in ims:
        out.paste(i, (x, 22))
        x += i.width
    ImageDraw.Draw(out).text((6, 4), label, fill=(255, 230, 90))
    return out


rows = [row([Image.open(M / 'standing_views.png').convert('RGB')], 360, 'Maestro xm1075: standing views'),
        row([shot(n) for n in ('front', 'Standing_0_q', 'left', 'rear', 'back')], 360,
            'ours r3: Standing 0 s, front / quarter / left / rear / back')]
att = M / 'attack_front.png'
if att.exists():
    rows.append(row([Image.open(att).convert('RGB')], 300, 'Maestro: attack (front)'))
rows.append(row([shot(f'AttackMelee_{t}_q') for t in ('0', '0p16', '0p3', '0p37', '0p414', '0p5', '0p64')], 300,
                'ours: AttackMelee quarter at 0, 0.16, 0.30, 0.37, 0.414 (bite and blow), 0.50, 0.64 s'))
die = sorted((M / 'die').glob('*.png'))
if die:
    pick = [p for p in die if p.stem.endswith('1')][:8] or die[:8]
    rows.append(row([Image.open(p).convert('RGB') for p in pick], 220, 'Maestro: die (direction 1, three-quarter)'))
rows.append(row([shot(n) for n in ('Death_0p2_q', 'Death_0p5_q', 'Death_0p9_q', 'Death_1p4_q', 'Dead_0p5_q')], 300,
                'ours: Death at 0.2, 0.5, 0.9, 1.4 s and Dead (quarter)'))
H = sum(r.height for r in rows)
sheet = Image.new('RGB', (W, H), (20, 22, 26))
y = 0
for r in rows:
    sheet.paste(r, (0, y))
    y += r.height
sheet.save(sys.argv[1])
print(sys.argv[1], sheet.size)
