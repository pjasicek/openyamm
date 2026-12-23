"""Tiles the pictures of picture_a2.sh with their labels."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1]; S = 760; T = 34; op = lambda n: Image.open(P / n).convert('RGB'); fit = lambda i: i.resize((S, S), Image.LANCZOS)
q = op('references_hd/00_three_quarter.png'); k = q.width / 1254; rows = [('master', [fit(op('references_head/01_front.png')), fit(q.crop((int(q.width * .5 - q.height * .11), int(q.height * .02), int(q.width * .5 + q.height * .11), int(q.height * .24)))), fit(op('references_head/02_left.png'))])]
for n, f in (('detailed mesh', 'z2_h'), ('game mesh', 'z2_l')): i = op(f'work/{f}.png'); w = i.height; rows.append((n, [fit(i.crop((c * w, 0, (c + 1) * w, w))) for c in range(3)]))
a, b = op('work/z2_a.png'), op('work/z2_b.png'); print('strips', a.size, b.size); rows_ = lambda i, n: [i.crop((0, r * i.height // n, i.width // 2, (r + 1) * i.height // n)) for r in range(n)]
h = [*rows_(a, 6), *rows_(b, 3)]; hands = [(l, h[j * 3 + s]) for s in (0, 1, 2) for j, l in enumerate(('Standing', 'Running', 'full draw'))]; f = ImageFont.load_default(24)
W = 6 * S; o = Image.new('RGB', (W, 3 * (S + T)), (20, 22, 26)); d = ImageDraw.Draw(o)
for r, (n, im) in enumerate(rows):
    for c, i in enumerate(im): o.paste(i, (c * S, r * (S + T) + T)); d.text((c * S + 8, r * (S + T) + 4), f'{n}, {("front", "three-quarter", "side")[c]}', font=f, fill='white')
HS = int(S * 1.5)
for j, (l, i) in enumerate(hands):
    m = min(i.size); i = i.crop(((i.width - m) // 2, (i.height - m) // 2, (i.width + m) // 2, (i.height + m) // 2)).resize((S, S), Image.LANCZOS); x, y = (3 + j % 3) * S, (j // 3) * (S + T); o.paste(i, (x, y + T)); d.text((x + 8, y + 4), f'bow hand, {l}, {("front", "thumb side", "knuckle side")[j // 3]}', font=f, fill='white')
o.save(P / 'review/a2_head_and_hand.png'); print(o.size)
