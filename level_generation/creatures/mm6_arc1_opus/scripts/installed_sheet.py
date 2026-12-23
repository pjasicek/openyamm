"""installed_sheet.py: review/installed_old_new.png, the installed files before | after (runs old_* and new_* of inst_shots.sh, new_shota = the shot in short steps), same places and light"""
from pathlib import Path; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; G = P / 'review/ingame'; W = 1100; rows = []
for t, o, n, b in (('three tiers', 'old_day/01-close', 'new_day/01-close', (200, 250, 1400, 900)), ('back', 'old_back/01-close', 'new_back/01-close', (200, 250, 1400, 900)), ('head, tier A', 'old_near/01-head_a', 'new_near/01-head_a', (440, 330, 1160, 800)), ('head, tier B', 'old_near/06-head34_b', 'new_near/06-head34_b', (440, 330, 1160, 800)), ('head, tier C', 'old_near/09-head_c', 'new_near/09-head_c', (440, 330, 1160, 800)),
                   ('walk', 'old_walk_attack/clip_06', 'new_walk_attack/clip_06', (300, 200, 1300, 900)), ('draw', 'old_strike/strike_22', 'new_shota/strike_25', (400, 250, 1200, 800)), ('the arrow leaves', 'old_strike/strike_23', 'new_shota/strike_44', (400, 250, 1200, 800)), ('the arrow comes', 'old_strike/strike_11', 'new_shota/strike_26', (400, 250, 1200, 800)),
                   ('dying', 'old_dead/dead_01', 'new_dead/dead_01', (300, 100, 1400, 700)), ('dead, tier C', 'old_dead/dead_04', 'new_dead/dead_04', (400, 180, 950, 400)), ('grass', 'old_grass/01-close', 'new_grass/01-close', (200, 60, 1400, 710)), ('dark tomb', 'old_dark/01-close', 'new_dark/01-close', (200, 250, 1400, 900))):
    r = []
    for s, f in (('OLD', o), ('NEW', n)): im = Image.open(G / (f + '.png')).convert('RGB').crop(b); im = im.resize((W, round(W * im.height / im.width)), Image.LANCZOS); ImageDraw.Draw(im).text((12, 8), s + ', ' + t, fill=(255, 255, 120), font_size=30, stroke_width=2, stroke_fill=(0, 0, 0)); r.append(im)
    rows.append(r)
o = Image.new('RGB', (2 * W + 8, sum(r[0].height + 8 for r in rows))); y = 0
for r in rows: o.paste(r[0], (0, y)); o.paste(r[1], (W + 8, y)); y += r[0].height + 8
o.save(P / 'review/installed_old_new.png'); print(P / 'review/installed_old_new.png', o.size)
