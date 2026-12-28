"""review/dark/game.png: the game, before | after: face, day close, near and mid (1 to 10 m), corpse, tomb brightened 3 times"""
import numpy as np; from pathlib import Path; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; B, A = P / 'review/dark/before_game', P / 'review/ingame'; R = []
for n, f, b, g in (('day', '01-close.png', (300, 270, 1420, 860), 1), ('day', '02-near.png', (440, 330, 1240, 680), 1), ('day', '03-mid.png', (560, 360, 1080, 600), 1), ('back', '01-close.png', (300, 270, 1420, 860), 1), ('corpse', '03-front_close.png', (200, 300, 1500, 900), 1), ('dark', '01-close.png', (300, 270, 1420, 860), 3)):
    i = [Image.fromarray(np.clip(np.asarray(Image.open(d / f'{n}{k}' / f).convert('RGB').crop(b), float) * g, 0, 255).astype('u1')) for d, k in ((B, 11), (A, 12))]; h = round(i[0].height * 1000 / i[0].width); r = Image.new('RGB', (2004, h + 4))
    for k, (x, t) in enumerate(zip(i, ('before', 'after'))): x = x.resize((1000, h), Image.LANCZOS); ImageDraw.Draw(x).text((6, 4), f'{t}: {n} {f[3:-4]}' + (', brightened 3x' if g > 1 else ''), fill=(255, 255, 0), font_size=18); r.paste(x, (k * 1004, 0))
    R.append(r)
o = Image.new('RGB', (2004, sum(r.height for r in R))); y = 0
for r in R: o.paste(r, (0, y)); y += r.height
o.save(P / 'review/dark/game.png'); print(o.size)
