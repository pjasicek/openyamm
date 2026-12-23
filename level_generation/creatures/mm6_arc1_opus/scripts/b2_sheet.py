"""Head sheet for the lead -> review/b2_head.png: installed (left) and new (right) in the game from the same places, below it master and model. b2_sheet.py <new run> <installed run> <front render of the head>"""
import sys; from pathlib import Path; from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1]; I = P / 'review/ingame'; new, old, front = sys.argv[1:4]; W = 760; F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 30); rows = []
def label(im, t): d = ImageDraw.Draw(im); d.rectangle((0, 0, 16 + d.textlength(t, font=F), 42), fill=(0, 0, 0)); d.text((8, 3), t, font=F, fill=(255, 255, 255)); return im
def cut(p, box, w, h): return Image.open(p).convert('RGB').crop(box).resize((w, h), 3)
def row(h, *q): r = Image.new('RGB', (4 * W, h)); [r.paste(label(cut(p, b, w, h), t), (x, 0)) for p, b, w, x, t in q]; rows.append(r)
wide = (200, 250, 1400, 900); H = int(2 * W * 650 / 1200)
row(H, (I / f'{old}_day/01-close.png', wide, 2 * W, 0, 'installed, play distance'), (I / f'{new}_day/01-close.png', wide, 2 * W, 2 * W, 'new, same place'))
for tier, i in (('A', 1), ('B', 5)):
    for a, b, x in (('head', 0, (560, 300, 1130, 840)), ('head34', 1, (560, 300, 1130, 840)), ('headl', 2, (600, 300, 1170, 840))):
        rows.append((tier, a, I / f'{old}_near/{i + b:02d}-{a}_{tier.lower()}.png', I / f'{new}_near/{i + b:02d}-{a}_{tier.lower()}.png', x))
near = [r for r in rows if isinstance(r, tuple)]; rows = [r for r in rows if not isinstance(r, tuple)]; h = int(W * 540 / 570); name = dict(head='front', head34='three-quarter', headl='side')
for m in ('grass', 'dark'): wide = (200, 60, 1400, 710) if m == 'grass' else (200, 250, 1400, 900); row(H, (I / f'f1old_{m}/01-close.png', wide, 2 * W, 0, f'installed, {m}'), (I / f'{new}_{m}/01-close.png', wide, 2 * W, 2 * W, f'new, {m}'))
for k in range(3): row(h, *[(p, near[k + 3 * j][4], W, (2 * j + s) * W, f'{("installed", "new")[s]}, tier {"AB"[j]}, {name[near[k][1]]}') for j in (0, 1) for s, p in enumerate(near[k + 3 * j][2:4])])
m = Image.open(P / 'review/b_head_master.png').convert('RGB'); r = Image.new('RGB', (4 * W, 2 * W)); r.paste(label(m.crop((0, 0, 900, 900)).resize((2 * W, 2 * W), 3), 'master'), (0, 0)); r.paste(label(Image.open(front).convert('RGB').resize((2 * W, 2 * W), 3), 'model (LOD0), tier A'), (2 * W, 0)); rows.append(r)
o = Image.new('RGB', (4 * W, sum(r.height for r in rows))); y = 0
for r in rows: o.paste(r, (0, y)); y += r.height
o.save(P / 'review/b2_head.png'); print(P / 'review/b2_head.png', o.size)
