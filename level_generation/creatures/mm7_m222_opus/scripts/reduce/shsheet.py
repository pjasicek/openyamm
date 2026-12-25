"""shsheet.py <out.png>: shadows at 15:00, quality 3, contrast raised: rows LOD0..LOD3, per view old | new"""
import sys; from PIL import Image, ImageOps, ImageDraw
D = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m222_opus/work/reduce/film/'; V = ('sf', 'ss', 'rn', 'au', 'bs'); s = 260; out = Image.new('RGB', (len(V) * 2 * s, 4 * s)); d = ImageDraw.Draw(out)
for r, (l, px, t) in enumerate(((0, 1000, '15'), (1, 500, 'n'), (2, 200, '15'), (3, 200, 'n'))):
    for i, v in enumerate(V):
        for k, w in enumerate(('old', 'new')):
            im = Image.open(f'{D}s3{w}_{t}/{v}_{px}_L{l}.png').convert('RGB'); a, b = im.size; q = im.crop((int(a * .2), int(b * .3), int(a * .75), int(b * .85))).resize((s - 3, s - 3), Image.LANCZOS).point(lambda x: min(255, int(255 * (x / 255) ** .6 * 1.15))); out.paste(q, ((2 * i + k) * s, r * s)); d.text(((2 * i + k) * s + 4, r * s + 3), f'{w} LOD{l} {v}', fill=(255, 255, 0))
out.save(sys.argv[1])
