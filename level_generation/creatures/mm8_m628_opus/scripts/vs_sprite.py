"""Frames of a film sheet (views side,front; one key) beside the sprite's side and front view at the same scale: vs_sprite.py <sheet.png> <cell WxH> <zoom m> <sprite frames> <out.png>"""
import sys
from native_sheets import *
sh, cell, zoom, fr, out = sys.argv[1:6]; W, H = map(int, cell.split('x')); k = H / float(zoom) * 1.2 / 140.87076500163997; G = Image.open(sh).convert('RGB'); fr = fr.split(','); S = Image.new('RGB', (W * len(fr), H * 4))
for r, v in enumerate('20'):
    for i, f in enumerate(fr):
        a = load(f'm628{f}{v}'); im = Image.fromarray(a); c = Image.new('RGB', (W, H), (148, 153, 160)); im = im.resize((int(256 * k), int(256 * k)), 0); dx = 0 if v == '2' else -3.1; base = H - int(.04 / float(zoom) * H); c.paste(im, (int(W / 2 + (dx - 128) * k), base - int(256 * k)), im); S.paste(c, (i * W, 2 * r * H)); S.paste(G.crop((i * W, r * H, (i + 1) * W, (r + 1) * H)), (i * W, (2 * r + 1) * H))
S.save(out); print(S.size)
