"""installed_sheet.py [new hit frame] [new cast frame] [old hit frame] [old cast frame]: review/installed_old_new.png, the backup | the installed files (runs of inst_shots.sh, same places and light)"""
import sys; from pathlib import Path; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; G = P / 'review/ingame'; W = 1100; a = [int(x) for x in sys.argv[1:]] + [14, 6, 9, 9][len(sys.argv) - 1:]; rows = []
for t, o, n, b in (('three tiers', '/01-close', '/01-close', (100, 320, 1500, 900)), ('back', '_back/01-close', '_back/01-close', (100, 320, 1500, 900)), ('middle distance', '/02-near', '/02-near', (500, 350, 1100, 650)), ('attack at 200 units, wind-up', f'_hit/strike_{a[2]:02d}', f'_hit/strike_{a[0]:02d}', (250, 200, 1350, 800)), ('attack at 200 units, release', f'_hit/strike_{a[2] + 1:02d}', f'_hit/strike_{a[0] + 1:02d}', (250, 200, 1350, 800)),
                   ('attack at 900 units', f'_cast/strike_{a[3]:02d}', f'_cast/strike_{a[1]:02d}', (500, 340, 1100, 640)), ('dead', '_dead/dead_02', '_dead/dead_02', (350, 130, 1350, 480)), ('dark hall', '_dark/01-close', '_dark/01-close', (100, 320, 1500, 900)), ('Xeen', '_xeen/01-close', '_xeen/01-close', (100, 320, 1500, 900))):
    r = []
    for s, f in (('OLD', 'inst_old' + o), ('NEW', 'inst_new' + n)): im = Image.open(G / (f + '.png')).convert('RGB').crop(b); im = im.resize((W, round(W * im.height / im.width)), Image.LANCZOS); ImageDraw.Draw(im).text((12, 8), s + ', ' + t, fill=(255, 255, 120), font_size=30, stroke_width=2, stroke_fill=(0, 0, 0)); r.append(im)
    rows.append(r)
o = Image.new('RGB', (2 * W + 8, sum(r[0].height + 8 for r in rows))); y = 0
for r in rows: o.paste(r[0], (0, y)); o.paste(r[1], (W + 8, y)); y += r[0].height + 8
o.save(P / 'review/installed_old_new.png'); print(P / 'review/installed_old_new.png', o.size)
