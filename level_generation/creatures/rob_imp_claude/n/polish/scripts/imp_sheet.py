#!/usr/bin/env python3
"""Before/after sheet of the Imp texture polish: per camera (three-quarter, front, chest, arm, wing), the installed r9
viewer shot, the new one, and the matching crop of the HD master; Maestro's xm1076 frames along the bottom.
Usage: imp_sheet.py <new shots dir> <out png>"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

N = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/n')
REF = N.parent / 'references_hd'
new, out = Path(sys.argv[1]), Path(sys.argv[2])
H = 420
rows = [('q', 'three-quarter', REF / '00_three_quarter.png', None),
        ('f', 'front', REF / '01_front.png', None),
        ('chest', 'chest and belly', REF / '01_front.png', (430, 330, 1110, 800)),
        ('arm', 'arm and hand', REF / '01_front.png', (930, 380, 1230, 780)),
        ('wing', 'wing membrane', REF / '01_front.png', (930, 30, 1300, 520))]


def fit(im, h):
    return im.resize((max(1, round(im.width * h / im.height)), h), Image.LANCZOS)


tiles = []
for shot, label, master, box in rows:
    a = fit(Image.open(N / 'polish/shots_r9' / f'{shot}.png').convert('RGB'), H)
    b = fit(Image.open(new / f'{shot}.png').convert('RGB'), H)
    m = Image.open(master).convert('RGB')
    m = fit(m.crop(box) if box else m, H)
    row = Image.new('RGB', (a.width + b.width + m.width + 16, H + 26), (24, 24, 24))
    d = ImageDraw.Draw(row)
    x = 0
    for im, cap in ((a, f'installed r9: {label}'), (b, f'polish: {label}'), (m, 'HD master')):
        row.paste(im, (x, 26)); d.text((x + 6, 6), cap, fill=(230, 230, 230)); x += im.width + 8
    tiles.append(row)
maestro = Image.open(N / 'polish/look/master_maestro.png').convert('RGB')
W = max(t.width for t in tiles)
maestro = maestro.resize((W, round(maestro.height * W / maestro.width)), Image.LANCZOS)
sheet = Image.new('RGB', (W, sum(t.height + 8 for t in tiles) + maestro.height + 26), (24, 24, 24))
y = 0
for t in tiles:
    sheet.paste(t, (0, y)); y += t.height + 8
ImageDraw.Draw(sheet).text((6, y + 6), 'HD master and Maestro xm1076 (native frames)', fill=(230, 230, 230))
sheet.paste(maestro, (0, y + 26))
sheet.save(out)
print('SHEET', out, sheet.size)
