"""Sheets for STOP B from review/ingame/<run>_* and the painted views: stopb.py <run>"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; R = P / 'review'; n = sys.argv[1]; T = P / 'work/tmp'
def shot(v, f, box=None, size=None):
    q = Image.open(R / f'ingame/{n}_{v}/{f}.png').convert('RGB'); q = q.crop(box) if box else q; return q.resize(size, Image.LANCZOS) if size else q
def sheet(name, rows, labels=None):
    w = max(sum(c.width for c in r) for r in rows); o = Image.new('RGB', (w, sum(r[0].height for r in rows)), (30, 30, 30)); y = 0; d = ImageDraw.Draw(o)
    for i, r in enumerate(rows):
        x = 0
        for c in r: o.paste(c, (x, y)); x += c.width
        if labels: d.rectangle((0, y, 9 * len(labels[i]) + 12, y + 20), fill=(0, 0, 0)); d.text((6, y + 5), labels[i], fill=(255, 255, 255))
        y += r[0].height
    o.save(R / name); print(R / name, o.size)
B = (150, 340, 1450, 900); Z = (1040, 448)
if (R / f'ingame/{n}_near/01-close.png').exists(): sheet('stopB_looks.png', [[shot(a, '01-close', B, Z), shot('old' + a, '01-close', B, Z)] for a in ('near', 'b', 'c')], ['A A, A B, A C from right to left; new model left half, installed right half', 'B A, B B, B C from right to left', 'C A, C B, C C from right to left'])
if (R / f'ingame/{n}_dark/01-close.png').exists(): sheet('stopB_places.png', [[shot(a, '01-close', None, (1040, 585)), shot('old' + a, '01-close', None, (1040, 585))] for a in ('grass', 'dark')], ['meadow: new left, installed right', 'castle hall'])
if (R / f'ingame/{n}_lod3back/01-close.png').exists(): sheet('stopB_lods.png', [[shot(v, '01-close', B, (1300, 560)), shot(v + 'back', '01-close', B, (1300, 560))] for v in ('lod2', 'lod3')], ['LOD2 forced', 'LOD3 forced'])
if (T / 'sb_heads.png').exists(): a, b = (Image.open(T / f'sb_{k}.png').convert('RGB') for k in ('heads', 'hands')); sheet('stopB_heads_hands.png', [[a], [b]])
