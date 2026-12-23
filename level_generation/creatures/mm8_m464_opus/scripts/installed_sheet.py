"""installed_sheet.py [new attack frame] [new death frame] [new walk frame] [old attack] [old death] [old walk]: review/installed_old_new.png, the old | the installed model (runs of inst_shots.sh, same places and light, HUD off)"""
import sys; from pathlib import Path; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; G = P / 'review/ingame'; W = 1100; d = [8, 16, 8, 8, 16, 8]; a = [int(x) for x in sys.argv[1:]]; a += d[len(a):]; rows = []
def shot(run, n): f = [x for x in sorted((G / run).glob('*.png')) if x.stem == n or x.stem.split('-', 1)[-1] == n]; assert f, (run, n); return Image.open(f[0]).convert('RGB')
def cut(im, b): im = im.crop([round(b[0] * im.width), round(b[1] * im.height), round(b[2] * im.width), round(b[3] * im.height)]); return im.resize((W, round(W * im.height / im.width)), Image.LANCZOS)
def heads(s): o = Image.new('RGB', (W, 366)); [o.paste(cut(shot(f'inst_{s}_heads', f'head_{k}'), (.39, .27, .59, .627)).resize((366, 366)), (367 * i, 0)) for i, k in enumerate('abc')]; return o
for t, n, b in (('heads A, B, C', None, None), ('three tiers', ('day', 'close', 'close'), (.10, .33, .90, 1)), ('back', ('back', 'close', 'close'), (.10, .33, .90, 1)), ('middle distance', ('day', 'near', 'near'), (.28, .36, .72, .80)), ('walk', ('walk', f'clip_{a[5]:02d}', f'clip_{a[2]:02d}'), (.25, .28, .95, .90)), ('attack', ('attack', f'clip_{a[3]:02d}', f'clip_{a[0]:02d}'), (.25, .28, .95, .90)), ('death', ('death', f'clip_{a[4]:02d}', f'clip_{a[1]:02d}'), (.20, .45, .90, 1)), ('dark tomb', ('dark', 'close', 'close'), (.0, .15, 1, 1))):
    r = []
    for s in ('old', 'new'):
        im = heads(s) if n is None else cut(shot(f'inst_{s}_{n[0]}', n[1 if s == 'old' else 2]), b); lab = 'the old model had no attack clip: it walked' if t == 'attack' and s == 'old' else t; ImageDraw.Draw(im).text((12, 8), s.upper() + ', ' + lab, fill=(255, 255, 120), font_size=28, stroke_width=2, stroke_fill=(0, 0, 0)); r.append(im)
    rows.append(r)
o = Image.new('RGB', (2 * W + 8, sum(r[0].height + 8 for r in rows))); y = 0
for r in rows: o.paste(r[0], (0, y)); o.paste(r[1], (W + 8, y)); y += r[0].height + 8
o.save(P / 'review/installed_old_new.png'); print(P / 'review/installed_old_new.png', o.size)
