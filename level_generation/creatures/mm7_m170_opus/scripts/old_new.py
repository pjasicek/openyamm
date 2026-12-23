"""old_new.py: review/installed_old_new.png, the model before the install | the installed files: same place, light and game build, HUD off. Pictures by `work/inst.sh instold --old` and `work/inst.sh inst`.
In a fight the clerics walk about, so those pictures have their own cut (same size left and right); choose frames and cuts again after a new run."""
import sys; from pathlib import Path; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; G = P / 'review/ingame'
if sys.argv[1:] == ['contact']:      # all fight and dead frames small, to choose from
    for n in ('instold', 'inst'):
        f = sorted(p for k in ('fight', 'dead') for p in (G / f'{n}_{k}').glob('*_[0-9][0-9].png')); o = Image.new('RGB', (6 * 400, -(-len(f) // 6) * 225))
        for i, p in enumerate(f): im = Image.open(p).convert('RGB').resize((400, 225)); ImageDraw.Draw(im).text((5, 3), p.stem, fill=(255, 255, 0), font_size=18); o.paste(im, (i % 6 * 400, i // 6 * 225))
        o.save(P / f'review/x_{n}.png')
    sys.exit()
W = 1100; at = lambda x, y, w=640, h=360: (x, y, x + w, y + h); ROWS = eval((P / 'work/old_new_rows.txt').read_text()); o = Image.new('RGB', (2 * W + 8, 627 * len(ROWS)))
for i, (t, a, ab, b, bb) in enumerate(ROWS):
    for k, (s, f, c) in enumerate((('OLD', a, ab), ('NEW', b, bb))):
        im = Image.open(G / (f + '.png')).convert('RGB'); im = (im.crop(c) if c else im).resize((W, 619), Image.LANCZOS); ImageDraw.Draw(im).text((12, 8), s + ', ' + t, fill=(255, 255, 120), font_size=30, stroke_width=2, stroke_fill=(0, 0, 0)); o.paste(im, (k * (W + 8), 627 * i))
o.save(P / 'review/installed_old_new.png'); print(P / 'review/installed_old_new.png', o.size)
