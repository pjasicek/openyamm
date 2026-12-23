"""old_new.py: review/installed_old_new.png, the model before the install | the installed files: same place, light and game build, HUD off. Pictures by work/inst.sh instold and inst.
The mages walk about in a fight, so each fight and dead picture has its own cut (same size left and right); choose frames and cuts again after a new run."""
from pathlib import Path; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; G = P / 'review/ingame'; W = 1100; rows = []; H = (520, 292)
at = lambda x, y, w=520, h=292: (x, y, x + w, y + h)
for t, o, ob, n, nb in (('close', 'instold_near/01-close', None, 'inst_near/01-close', None), ('near', 'instold_near/02-near', at(400, 300, 800, 450), 'inst_near/02-near', at(400, 300, 800, 450)),
                        ('back', 'instold_back/01-close', None, 'inst_back/01-close', None),
                        ('ranged attack', 'instold_fight/fight_13', at(180, 330), 'inst_fight/approach_08', at(1050, 370)), ('ranged attack', 'instold_fight/fight_06', at(700, 270), 'inst_fight/approach_05', at(1080, 370)),
                        ('cast', 'instold_fight/approach_08', at(960, 400, 640, 360), 'inst_fight/approach_09', at(0, 230, 640, 360)), ('cast', 'instold_fight/approach_08', at(960, 400, 640, 360), 'inst_fight/fight_06', at(380, 220, 640, 360)),
                        ('falling', 'instold_dead/dead_01', at(420, 300, 800, 450), 'inst_dead/dead_03', at(420, 250, 800, 450)), ('dead', 'instold_dead/dead_04', at(420, 300, 800, 450), 'inst_dead/dead_05', at(420, 300, 800, 450))):
    r = []
    for s, f, b in (('OLD', o, ob), ('NEW', n, nb)):
        im = Image.open(G / (f + '.png')).convert('RGB'); im = (im.crop(b) if b else im).resize((W, 619), Image.LANCZOS)
        ImageDraw.Draw(im).text((12, 8), s + ', ' + t, fill=(255, 255, 120), font_size=30, stroke_width=2, stroke_fill=(0, 0, 0)); r.append(im)
    rows.append(r)
o = Image.new('RGB', (2 * W + 8, 627 * len(rows)))
for i, r in enumerate(rows): o.paste(r[0], (0, 627 * i)); o.paste(r[1], (W + 8, 627 * i))
o.save(P / 'review/installed_old_new.png'); print(P / 'review/installed_old_new.png', o.size)
