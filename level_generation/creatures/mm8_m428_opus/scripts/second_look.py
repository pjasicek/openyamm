"""Second look at STOP A: second_look.py: sheets in review/second_look/ from the renders second_look.sh wrote there."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1]; O = P / 'review/second_look'; BG = (70, 74, 82); FT = ImageFont.load_default(26)
R, H = P / 'references_hd', P / 'references_head'
def flat(f):
    im = Image.open(f).convert('RGBA'); b = Image.new('RGBA', im.size, (*BG, 255)); b.alpha_composite(im); return b.convert('RGB')
def tile(f, n, i): im = Image.open(f).convert('RGB'); s = im.width // n; return im.crop((i * s, 0, (i + 1) * s, im.height))
def win(im, cx, cy, half, s=800):                         # a square window about a point, in the picture's own pixels
    b = Image.new('RGB', (int(2 * half),) * 2, BG); b.paste(im, (int(half - cx), int(half - cy))); return b.resize((s, s), Image.LANCZOS)
def sheet(rows, labels, out, s=800):
    im = Image.new('RGB', (s * max(map(len, rows)), s * len(rows)), BG); d = ImageDraw.Draw(im)
    for y, r in enumerate(rows):
        for x, t in enumerate(r): im.paste(t.resize((s, s), Image.LANCZOS) if t.size != (s, s) else t, (x * s, y * s))
        d.text((12, y * s + 10), labels[y], fill=(255, 255, 255), font=FT)
    im.save(O / out); print(O / out)
# head: the same pupil distance and eye line: .40 m window, .0612 m between the pupils, eyes .036 m over the middle
u = .0612; half = lambda k: .20 / u * k; dy = lambda k: .036 / u * k
M = [('00_front.png', 632, 443, 167), ('01_three_quarter.png', 752, 430, 151), ('02_profile.png', 640, 430, 160), ('03_back.png', 627, 445, 167)]
sheet([[win(flat(H / n), x if i != 2 else x + 25, y + dy(k), half(k)) for i, (n, x, y, k) in enumerate(M)], [tile(O / 'head_low.png', 4, i) for i in range(4)], [tile(O / 'head_high.png', 4, i) for i in range(4)]], ['head master', 'game mesh, clay with painted lips, brows and iris', 'detailed mesh (goes into the normal map)'], 'head_vs_master.png')
f, l, b = (flat(R / n) for n in ('01_front.png', '03_left.png', '02_back.png'))
sheet([[win(f, 760, 480, 215), win(l, 520, 480, 215), win(b, 265, 480, 215)], [tile(O / 'sleeve_low.png', 3, i) for i in range(3)], [tile(O / 'sleeve_high.png', 3, i) for i in range(3)]], ['master: her left sleeve, front, side, back', 'game mesh', 'detailed mesh'], 'sleeves.png')
sheet([[win(f, 512, 1300, 330), win(l, 512, 1300, 330), win(b, 512, 1300, 330)], [tile(O / 'hem_low.png', 3, i) for i in range(3)], [tile(O / 'hem_high.png', 3, i) for i in range(3)]], ['master: hem, front, side, back', 'game mesh', 'detailed mesh'], 'hem.png')
q = flat(R / '00_three_quarter.png'); c = [f, l, b, q]
sheet([[win(x, 512, 768, 800, 1000) for x in c], [tile(O / 'body_low.png', 4, i) for i in range(4)]], ['master', 'game mesh'], 'turnaround_vs_master.png', 1000)
