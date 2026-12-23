"""The one picture before the freeze: compose_fz.py -> review/freeze_check.png. Rows: master, detailed and game mesh head; torso and boot; Running from the front."""
import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1]; src = (P / 'scripts/compose_a.py').read_text(); exec(src[src.index('def crop'):src.index('col([row')], globals().update(R=P / 'review', H=P / 'references_hd') or globals()); Z = P / 'work/tmp'
def lab(im, t): d = ImageDraw.Draw(im); d.text((14, 10), t, fill=(255, 255, 255), font=ImageFont.load_default(26), stroke_width=2, stroke_fill=(0, 0, 0)); return im
def cut(f, n, ks): im = Image.open(Z / f).convert('RGB'); w = im.width // n; return [im.crop((k * w, 0, (k + 1) * w, im.height)) for k in ks]
def head(f): im = Image.open(H / f).convert('RGB'); return crop(im)
side = lambda: head('10_head_right.png').transpose(Image.FLIP_LEFT_RIGHT)
W = 2400; fit = lambda r: r.resize((W, round(r.height * W / r.width)), Image.LANCZOS)
rows = [lab(row([head('06_head_front.png'), head('07_head_three_quarter.png'), side()], 640), 'master'), lab(fit(row(cut('z_hh.png', 3, (0, 1, 2)), 780)), 'detailed mesh'), lab(fit(row(cut('z_lh.png', 3, (0, 1, 2)), 780)), 'game mesh')]
rows += [lab(fit(row(cut('z_tor.png', 4, (0, 1, 2)) , 640)), 'game mesh, Standing: torso'), lab(fit(row(cut('z_boot.png', 4, (0, 1, 2, 3)), 560)), 'game mesh: boot'), lab(fit(row(cut('fz_run.png', 3, (0, 1, 2)), 760)), 'Running from the front, 0.07 / 0.20 / 0.40 s')]
o = col(rows); o.save(R / 'freeze_check.png'); print('BOARD', o.size)
