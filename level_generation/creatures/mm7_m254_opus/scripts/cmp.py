"""Clay model and raw sprite at equal height: cmp.py out.png [part,part|body] [views]. The sprite's 0..100 % (sole to crown rim) lies on 0..1.70 m; lines every 10 %."""
import sys
from nb import *
import shot
from PIL import Image, ImageDraw
H = 1.70; VW = {'0': ('front', (0, -1, .05)), '2': ('side', (-1, 0, .05)), '4': ('back', (0, 1, .05)), '1': ('q', (-.7, -.7, .05)), '3': ('qb', (-.7, .7, .05))}
def sprite(k, h):
    a = Image.open(P / f'review/lead_native/raw/m254sa{k}_a.png').convert('RGBA'); a = a.crop(a.getbbox()); s = h / a.height; a = a.resize((round(a.width * s), h), 0); return a
def board(ms, out, views='024', h=1000, extra=None):
    rows = []
    for k in views:
        d = VW[k][1]; m = int(h * 1.1); a = shot.small(shot.view(ms, d, h=2 * m, box=(-.62, .62, -.06, 1.81))); im = Image.fromarray(a); px = im.height / 1.87; sp = sprite(k, round(H * px)); c = Image.new('RGB', (sp.width + 60 + im.width, im.height), (104, 104, 104)); base = im.height - round(.06 * px); c.paste(sp, (30, base - sp.height), sp); c.paste(im, (sp.width + 60, 0)); dr = ImageDraw.Draw(c)
        for p in range(0, 101, 10): y = base - round(p / 100 * H * px); dr.line((0, y, c.width, y), fill=(190, 80, 80), width=1); dr.text((2, y - 11), str(p), fill=(255, 255, 255))
        rows.append(np.array(c))
    shot.save(shot.hcat(rows), out)
if __name__ == '__main__':
    n = sys.argv[2] if len(sys.argv) > 2 else 'body'; ms = [(lambda b: (b['v'], b['f'], 'steel'))(np.load(W / 'body.npz'))] if n == 'body' else [(p.lv, p.lf, p.lm) if '-low' in sys.argv else (p.v, p.f, p.m) for p in map(load, [f.stem for f in sorted((W / 'parts').glob('*.npz'))] if n == 'all' else n.split(','))]; board(ms, sys.argv[1], sys.argv[3] if len(sys.argv) > 3 else '024')
