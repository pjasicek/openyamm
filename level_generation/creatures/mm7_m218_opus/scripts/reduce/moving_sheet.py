"""moving_sheet.py: the installed reduced model in motion (review/ingame/red_look, red_walk, red_fight, LOD2 forced) -> work/reduce/sheets/moving_L2.png"""
from pathlib import Path; from PIL import Image
P = Path(__file__).resolve().parents[2]; I = P / 'review/ingame'; rows = []
def row(run, names, box, w): r = [Image.open(I / run / (n + '.png')).convert('RGB') for n in names]; r = [x.crop([int(b * s) for b, s in zip(box, x.size * 2)]) for x in r]; r = [x.resize((w, int(x.height * w / x.width)), Image.LANCZOS) for x in r]; o = Image.new('RGB', (sum(x.width for x in r), r[0].height)); [o.paste(x, (k * w, 0)) for k, x in enumerate(r)]; rows.append(o)
row('red_look', ['look_01', 'look_04'], (.2, .3, .8, .75), 1000)
row('red_walk', ['clip_02', 'clip_05', 'clip_08', 'clip_11'], (.2, .1, .8, .65), 500)
row('red_fight', ['death_01', 'death_03', 'death_05', 'death_12'], (.3, .1, .7, .7), 500)
row('red_fight', ['approach_02', 'approach_06', 'approach_10', 'fight_02'], (.1, .1, .9, .9), 500)
row('red_fight', ['fight_06', 'fight_12', 'fight_18', 'fight_26'], (.1, .0, .9, 1.), 500)
o = Image.new('RGB', (2000, sum(r.height for r in rows))); y = 0
for r in rows: o.paste(r, (0, y)); y += r.height
o.save(P / 'work/reduce/sheets/moving_L2.png'); print(o.size)
