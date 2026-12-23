"""old_new.py: review/installed_old_new.png, the model before the install | the installed files: same place, light and game build, HUD off. Pictures by shoot.sh (before_old* and inst_before* = old, inst_old* = installed)."""
import sys; from pathlib import Path; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; G = P / 'review/ingame'; W = 1100; rows = []; pick = dict(a.split('=') for a in sys.argv[1:])
baa = (400, 300, 1200, 750); dead = (600, 500, 1200, 838)
for t, o, n, b in (('close', 'before_oldnear/01-close', 'inst_oldnear/01-close', (200, 450, 1400, 900)), ('face', 'before_oldface/01-face', 'inst_oldface/01-face', (250, 440, 1350, 900)),
                   ('back', 'before_oldback/01-close', 'inst_oldback/01-close', (200, 450, 1400, 900)), ('grass', 'before_oldgrass/01-close', 'inst_oldgrass/01-close', (200, 250, 1400, 800)),
                   ('Rise of Baa, attack', 'inst_beforebaa/fight_' + pick.get('ao', '07'), 'inst_oldbaa/fight_' + pick.get('an', '07'), baa),
                   ('Rise of Baa, attack', 'inst_beforebaa/fight_' + pick.get('bo', '14'), 'inst_oldbaa/fight_' + pick.get('bn', '14'), baa),
                   ('dead', 'inst_beforefight/death_' + pick.get('do', '05'), 'inst_oldfight/death_' + pick.get('dn', '06'), dead)):
    r = []
    for s, f in (('OLD', o), ('NEW', n)):
        im = Image.open(G / (f + '.png')).convert('RGB').crop(b); im = im.resize((W, round(W * im.height / im.width)), Image.LANCZOS)
        ImageDraw.Draw(im).text((12, 8), s + ', ' + t, fill=(255, 255, 120), font_size=30, stroke_width=2, stroke_fill=(0, 0, 0)); r.append(im)
    rows.append(r)
o = Image.new('RGB', (2 * W + 8, sum(r[0].height + 8 for r in rows))); y = 0
for r in rows: o.paste(r[0], (0, y)); o.paste(r[1], (W + 8, y)); y += r[0].height + 8
o.save(P / 'review/installed_old_new.png'); print(P / 'review/installed_old_new.png', o.size)
