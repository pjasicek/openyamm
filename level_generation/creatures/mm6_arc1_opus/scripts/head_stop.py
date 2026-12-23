"""head_stop.py <headcmp png> <three-quarter close-up master crop or -> <out prefix>: labelled sheets for the lead. headcmp rows: old, installed, candidate, each painted then in clay, front, three-quarter, side, back at 640 px.
<prefix>_painted.png, <prefix>_untextured.png, <prefix>_master.png (old, master, candidate from the front and three-quarter in one size)."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1]; a = Image.open(P / sys.argv[1]).convert('RGB'); C = 640; F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26); W = a.width
def sheet(rows, out):
    o = Image.new('RGB', (max(r.width for _, r in rows), sum(r.height for _, r in rows))); d = ImageDraw.Draw(o); y = 0
    for n, r in rows: o.paste(r, (0, y)); d.text((14, y + 10), n, fill=(255, 255, 255), font=F, stroke_width=3, stroke_fill=(0, 0, 0)); y += r.height
    o.save(P / out); print('WROTE', P / out, o.size)
row = lambda i: a.crop((0, i * C, W, i * C + C)); N = ('old', 'installed', 'candidate')
sheet([(n, row(2 * i)) for i, n in enumerate(N)], sys.argv[3] + '_painted.png'); sheet([(n, row(2 * i + 1)) for i, n in enumerate(N)], sys.argv[3] + '_untextured.png')
M = Image.open(P / 'references_head/01_front.png').convert('RGBA'); b = Image.new('RGBA', M.size, (147, 154, 168, 255)); b.alpha_composite(M); print('front master', M.size, M.getbbox()); bx = M.getbbox(); k = float(sys.argv[4]) if len(sys.argv) > 4 else 1.72; s = round(C * k); cx = (bx[0] + bx[2]) // 2; m1 = Image.new('RGB', (s, s), (147, 154, 168)); m1.paste(b.convert('RGB'), (s // 2 - cx, round(90 * k) - bx[1])); m1 = m1.resize((C, C), Image.LANCZOS)
q = Image.open(P / 'references_hd/00_three_quarter.png').convert('RGB').crop((335, 5, 635, 305)).resize((C, C), Image.LANCZOS); o = Image.new('RGB', (3 * C, 2 * C)); d = ImageDraw.Draw(o)
for i, (n, im) in enumerate((('old', row(0).crop((0, 0, C, C))), ('master', m1), ('candidate', row(4).crop((0, 0, C, C))), ('old', row(0).crop((C, 0, 2 * C, C))), ('master', q.transpose(Image.FLIP_LEFT_RIGHT)), ('candidate', row(4).crop((C, 0, 2 * C, C))))): x, y = i % 3 * C, i // 3 * C; o.paste(im, (x, y)); d.text((x + 14, y + 10), n, fill=(255, 255, 255), font=F, stroke_width=3, stroke_fill=(0, 0, 0))
o.save(P / (sys.argv[3] + '_master.png')); print('WROTE', P / (sys.argv[3] + '_master.png'))
