"""old_new.py: review/installed_old_new.png from the runs was_* (the backup) and inst_* (the installed files): the same places and light, old left, new right."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1] / 'review'; F = ImageFont.load_default(26); g = (0, 330, 1600, 900); z = (560, 230, 1060, 510); a = (480, 330, 1120, 690)
R = [('close, day', 'near/01-close', 'near/01-close', (0, 380, 1600, 900), 0), ('grass', 'grass/01-close', 'grass/01-close', (0, 300, 1600, 900), 0), ('back and sides', 'back/01-close', 'back/01-close', (0, 300, 1600, 900), 0), ('dark place', 'dark/01-close', 'dark/01-close', (0, 300, 1600, 900), 0), ('coming on', 'walk/approach_01', 'walk/approach_05', (470, 330, 1070, 690), 0), ('attack', 'fight/fight_02', 'fight/fight_03', a, 0), ('death', 'walk/death_03', 'walk/death_03', (640, 540, 960, 760), 0)]
W = 1000; rows = []
for lab, o, n, box, _ in R:
    ims = []
    for run, who, f in (('was', 'old', o), ('inst', 'new', n)):
        v, s = f.split('/'); i = Image.open(P / f'ingame/{run}_{v}/{s}.png').convert('RGB').crop(box); i = i.resize((W, round(i.height * W / i.width)), Image.LANCZOS); d = ImageDraw.Draw(i); t = f'{who}: {lab}'; d.rectangle((0, 0, d.textlength(t, F) + 16, 36), fill=(0, 0, 0)); d.text((8, 3), t, (255, 255, 255), F); ims.append(i)
    r = Image.new('RGB', (2 * W + 6, ims[0].height + 6)); r.paste(ims[0], (0, 0)); r.paste(ims[1], (W + 6, 0)); rows.append(r)
o = Image.new('RGB', (2 * W + 6, sum(r.height for r in rows))); y = 0
for r in rows: o.paste(r, (0, y)); y += r.height
o.save(P / 'installed_old_new.png'); print(o.size)
