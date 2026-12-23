"""installed_sheet.py [new attack frame] [old attack frame] [dead frame]: review/installed_old_new.png, the backup | the installed files (runs of inst_shots.sh, same places and light)"""
import sys; from pathlib import Path; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; G = P / 'review/ingame'; W = 1100; a = [int(x) for x in sys.argv[1:]] + [12, 8, 2][len(sys.argv) - 1:]; rows = []; body = (100, 330, 1500, 900)
for t, o, n, b in (('three tiers', '/01-close', '/01-close', body), ('back', '_back/01-close', '_back/01-close', body), ('middle distance', '/02-near', '/02-near', (500, 350, 1100, 650)), ('face', '_face/01-face_1', '_face/01-face_1', (300, 50, 1300, 850)), ('walk', '_walk/clip_08', '_walk/clip_08', (100, 100, 1500, 900)), ('attack (forced)', f'_attack/clip_{a[1]:02d}', f'_attack/clip_{a[0]:02d}', (100, 100, 1500, 900)), ('dead', f'_dead/dead_{a[2]:02d}', f'_dead/dead_{a[2]:02d}', (400, 200, 1100, 480)), ('dark tomb', '_dark/01-close', '_dark/01-close', body)):
    r = []
    for s, f in (('OLD', 'inst_old' + o), ('NEW', 'inst_new' + n)): im = Image.open(G / (f + '.png')).convert('RGB').crop(b); im = im.resize((W, round(W * im.height / im.width)), Image.LANCZOS); ImageDraw.Draw(im).text((12, 8), s + ', ' + t, fill=(255, 255, 120), font_size=30, stroke_width=2, stroke_fill=(0, 0, 0)); r.append(im)
    rows.append(r)
o = Image.new('RGB', (2 * W + 8, sum(r[0].height + 8 for r in rows))); y = 0
for r in rows: o.paste(r[0], (0, y)); o.paste(r[1], (W + 8, y)); y += r[0].height + 8
o.save(P / 'review/installed_old_new.png'); print(P / 'review/installed_old_new.png', o.size)
