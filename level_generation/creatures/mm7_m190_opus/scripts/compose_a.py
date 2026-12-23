"""Boards for STOP A: compose_a.py. Master beside the clay, same height; heads; hands."""
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; R = P / 'review'; H = P / 'references_hd'
def crop(im, bg=None):
    im = im.convert('RGB'); px = im.getpixel((2, 2)); from PIL import ImageChops; d = ImageChops.difference(im, Image.new('RGB', im.size, px)).convert('L').point(lambda v: 255 if v > 24 else 0); b = d.getbbox(); return im.crop(b)
def mid(im, w): c = im.width / 2; h = w * im.width / 2; return im.crop((round(c - h), 0, round(c + h), im.height))
def row(ims, h, gap=20, bg=(60, 64, 70)):
    ims = [i.resize((round(i.width * h / i.height), h), Image.LANCZOS) for i in ims]; w = sum(i.width for i in ims) + gap * (len(ims) + 1); o = Image.new('RGB', (w, h + 2 * gap), bg); x = gap
    for i in ims: o.paste(i, (x, gap)); x += i.width + gap
    return o
def split(f, n): im = Image.open(R / f).convert('RGB'); w = im.width // n; return [im.crop((k * w, 0, (k + 1) * w, im.height)) for k in range(n)]
def col(rows, bg=(60, 64, 70)):
    o = Image.new('RGB', (max(r.width for r in rows), sum(r.height for r in rows)), bg); y = 0
    for r in rows: o.paste(r, (0, y)); y += r.height
    return o
col([row([crop(Image.open(H / f)) for f in ('01_front.png', '03_left.png', '02_back.png', '00_three_quarter.png')], 760), row([mid(i, w) for i, w in zip(split('stopa_body_raw.png', 4), (.66, .46, .66, .62))], 860)]).save(R / 'stopa_turnaround.png')
col([row([crop(Image.open(H / f)) for f in ('06_head_front.png', '07_head_three_quarter.png')], 700), row(split('stopa_head_raw.png', 3), 900)]).save(R / 'stopa_head.png')
col([row(split('stopa_handr_raw.png', 4), 560), row(split('stopa_handl_raw.png', 4), 560)]).save(R / 'stopa_hands.png'); print('boards done')
