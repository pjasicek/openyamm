"""Before / now / sprite sheets of the corrections: corrsheet.py out.png "cell,cell|spritekey:x0,y0,x1,y1" ... one row pair per argument. work/tmp/cb = STOP A, work/tmp/cn = now."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1]; T = P / 'work/tmp'; F = ImageFont.load_default(20); H = int(next((a[2:] for a in sys.argv if a.startswith('h=')), 520))
def spr(k, b):
    a = Image.open(P / f'review/lead_native/raw/m254{k}.png').convert('RGBA'); a = a.crop(a.getbbox()); w, h = a.size; a = a.crop((round(b[0] * w), round(b[1] * h), round(b[2] * w), round(b[3] * h))); i = Image.new('RGB', a.size, (104, 104, 104)); i.paste(a, (0, 0), a); return i.resize((round(i.width * H / i.height), H), 0)
def lab(i, t): d = ImageDraw.Draw(i); d.rectangle((0, 0, 11 * len(t) + 8, 26), fill=(0, 0, 0)); d.text((4, 2), t, fill=(255, 255, 0), font=F); return i
rows = []
for a in [a for a in sys.argv[2:] if not a.startswith('h=')]:
    cs, _, s = a.partition('|'); r = []
    for c in cs.split(','):
        for d, n in (('cb', 'STOP A'), ('cn', 'now')): i = Image.open(T / d / f'{c}.png'); r.append(lab(i.resize((round(i.width * H / i.height), H)), f'{n} {c}'))
    for q in [x for x in s.split(';') if x]: k, b = q.split(':'); r.append(lab(spr(k, list(map(float, b.split(',')))), 'sprite'))
    rows.append(r)
W = max(sum(i.width + 5 for i in r) for r in rows); o = Image.new('RGB', (W, len(rows) * (H + 5)), (60, 60, 60))
for y, r in enumerate(rows):
    x = 0
    for i in r: o.paste(i, (x, y * (H + 5))); x += i.width + 5
o.save(sys.argv[1]); print(sys.argv[1], o.size)
