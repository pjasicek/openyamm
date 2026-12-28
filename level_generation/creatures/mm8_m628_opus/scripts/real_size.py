"""review/far/7_all_levels_real_size.png: the game itself, attack at full draw (frame 25), every level at the distance where it takes over (345 / 855 / 2130 units), beside LOD0 at the same place, pixels 1:1; below the same enlarged."""
from pathlib import Path; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; I = P / 'review/ingame'; B = {345: ((0, 200, 1600, 900), 1), 855: ((480, 300, 1120, 620), 2), 2130: ((680, 390, 920, 490), 6)}; R = []
for (d, (b, z)), l in zip(B.items(), (1, 2, 3)):
    i = [Image.open(next(iter(sorted((I / f'farattack_{k}').glob(f'*d{d:05d}.png'))))).convert('RGB').crop(b) for k in (0, l)]; w, h = i[0].size
    for q in ((1,) if z == 1 else (1, z)):
        s = Image.new('RGB', (2 * w * q + 6, h * q + 6)) if d != 345 else Image.new('RGB', (w, 2 * h + 6))
        for n, (x, k) in enumerate(zip(i, (0, l))): x = x.resize((w * q, h * q), 0); ImageDraw.Draw(x).text((6, 4), f'LOD{k}  {d} units' + (f'  {q}x' if q > 1 else '  real size'), fill=(255, 255, 0), font_size=16 if w * q > 300 else 11); s.paste(x, ((n * (w * q + 6), 0) if d != 345 else (0, n * (h + 6))))
        R.append(s)
o = Image.new('RGB', (max(r.width for r in R), sum(r.height for r in R)), (40, 40, 40)); y = 0
for r in R: o.paste(r, (0, y)); y += r.height
o.save(P / 'review/far/7_all_levels_real_size.png'); print(o.size)
