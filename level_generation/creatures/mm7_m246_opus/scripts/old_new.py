"""old_new.py: review/installed_old_new.png, the model before the install | the installed files, same place, light and game build (runs inst_* of shoot.sh, MODE= )."""
from pathlib import Path; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; G = P / 'review/ingame'; W = 1100; rows = []
for t, o, n, b in (('close', 'inst_oldnear/01-close', 'inst_near/01-close', (0, 330, 1600, 900)), ('near', 'inst_oldnear/02-near', 'inst_near/02-near', (420, 360, 1180, 690)), ('dark hall', 'inst_olddark/01-close', 'inst_dark/01-close', (0, 330, 1600, 900)),
                   ('attack, wind-up', 'inst_oldfight/fight_03', 'inst_fight/fight_02', (350, 230, 1250, 800)), ('attack, blow', 'inst_oldfight/fight_04', 'inst_fight/fight_03', (350, 230, 1250, 800)), ('dead', 'inst_olddead/dead_03', 'inst_dead/dead_03', (400, 380, 1200, 640))):
    r = []
    for s, f in (('OLD', o), ('NEW', n)): im = Image.open(G / (f + '.png')).convert('RGB').crop(b); im = im.resize((W, round(W * im.height / im.width)), Image.LANCZOS); ImageDraw.Draw(im).text((12, 8), s + ', ' + t, fill=(255, 255, 120), font_size=30, stroke_width=2, stroke_fill=(0, 0, 0)); r.append(im)
    rows.append(r)
o = Image.new('RGB', (2 * W + 8, sum(r[0].height + 8 for r in rows))); y = 0
for r in rows: o.paste(r[0], (0, y)); o.paste(r[1], (W + 8, y)); y += r[0].height + 8
o.save(P / 'review/installed_old_new.png'); print(P / 'review/installed_old_new.png', o.size)
