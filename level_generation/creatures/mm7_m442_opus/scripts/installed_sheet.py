"""installed_sheet.py: review/installed_old_new.png, the backup | the installed files (runs inst_was* and inst_old* of shoot.sh: same places and light, HUD off)"""
from pathlib import Path; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; G = P / 'review/ingame'; W = 1200; rows = []
def one(tag, v, f, box): im = Image.open(G / f'inst_{tag}{v}/{f}.png').convert('RGB').crop(box); return im
def row(t, v, old, new, box):
    r = []
    for s, tag, fs in (('OLD', 'was', old), ('NEW', 'old', new)):
        q = [one(tag, v, f, box) for f in fs]; w = W // len(q); q = [i.resize((w, round(w * i.height / i.width)), Image.LANCZOS) for i in q]; o = Image.new('RGB', (W, q[0].height)); [o.paste(i, (k * w, 0)) for k, i in enumerate(q)]; ImageDraw.Draw(o).text((12, 8), s + ', ' + t, fill=(255, 255, 120), font_size=28, stroke_width=2, stroke_fill=(0, 0, 0)); r.append(o)
    rows.append(r)
import sys, json; K = json.loads((P / 'scripts/installed_frames.json').read_text()); B = (100, 320, 1500, 900)
row('three looks', 'near', ['01-close'], ['01-close'], B); row('back', 'back', ['01-close'], ['01-close'], B); row('middle distance', 'near', ['02-near'], ['02-near'], (450, 330, 1150, 650)); row('walking about', 'fall', *K['walk'], (350, 150, 1250, 800)); row('normal death', 'fall', *K['fall'], (400, 300, 1200, 850)); row('dark hall', 'dark', ['01-close'], ['01-close'], B); row('Rise of Baa, attack', 'baa', *K['baa'], (330, 250, 930, 800))
o = Image.new('RGB', (2 * W + 8, sum(r[0].height + 8 for r in rows))); y = 0
for r in rows: o.paste(r[0], (0, y)); o.paste(r[1], (W + 8, y)); y += r[0].height + 8
o.save(P / 'review/installed_old_new.png'); print(P / 'review/installed_old_new.png', o.size)
