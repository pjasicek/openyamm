"""Native frames enlarged: whole body views and close-ups. python3 native_sheet.py"""
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
P = Path(__file__).resolve().parents[1]; N = P.parent / 'mm6_dwa1/native'
def im(n, box=None, s=4):
    a = Image.open(N / f'{n}.png').convert('RGBA')
    if box: a = a.crop(box)
    a = a.resize((a.width * s, a.height * s), Image.LANCZOS)
    bg = Image.new('RGBA', a.size, (105, 105, 115, 255)); bg.alpha_composite(a)
    x = (np.asarray(bg.convert('RGB')) / 255.) ** (1 / 1.4); return Image.fromarray((x * 255).astype('uint8'))
def row(items):
    W = sum(i.width for _, i in items); H = max(i.height for _, i in items); o = Image.new('RGB', (W, H)); x = 0; d = ImageDraw.Draw(o)
    for n, i in items: o.paste(i, (x, 0)); d.text((x + 4, 4), n, fill='white'); x += i.width
    return o
def bb(n): return Image.open(N / f'{n}.png').convert('RGBA').getbbox()
if __name__ == '__main__':
    r = P / 'review'
    row([(f'sta{k}', im(f'dwa1sta{k}', (max(0, bb(f"dwa1sta{k}")[0] - 3), 28, bb(f"dwa1sta{k}")[2] + 3, 256), 4)) for k in range(5)]).save(r / 'native_big.png')
    items = []
    for n, b in (('sta1', None), ('sta2', None), ('fic0', None), ('fib0', None), ('atb0', None), ('ate0', None), ('sta0', None), ('sta4', None)):
        g = bb('dwa1' + n); h = g[3] - g[1]
        items.append((n, im('dwa1' + n, (g[0], int(g[1] + h * (.45 if n[:3] == 'sta' else .0)), g[2], int(g[3] - h * (0 if n[:3] == 'sta' else .5))), 4)))
    a, b = row(items[:4]), row(items[4:]); o = Image.new('RGB', (max(a.width, b.width), a.height + b.height)); o.paste(a, (0, 0)); o.paste(b, (0, a.height)); o.save(r / 'native_parts.png')
    print({f: bb('dwa1' + f) for f in ('sta0', 'sta1', 'sta2', 'sta4')})
