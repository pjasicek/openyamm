"""Boards of STOP E from work/g/stills, work/lod/s0..s3 and review/claude/game -> review/claude/e/"""
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
P = Path(__file__).resolve().parents[2]; S = P / 'work/g/stills'; O = P / 'review/claude/e'; G = P / 'review/claude/game'
def board(names, cols, out, w, h, src=S):
    o = Image.new('RGB', (cols * w, -(-len(names) // cols) * h), (110, 120, 130))
    for i, n in enumerate(names): im = Image.open(src / f'{n}.png').convert('RGB').resize((w, h), Image.LANCZOS); ImageDraw.Draw(im).text((8, 6), n, fill=(20, 20, 20)); o.paste(im, (i % cols * w, i // cols * h))
    o.save(O / out); print(O / out)
pick = lambda k: sorted(q.stem for q in S.glob(f'{k}_*.png'))
board(['1_side', '1_above', '1_other', '1_landing'], 2, '1_corpse.png', 1100, 426); board(pick(2), 5, '2_wind_up.png', 500, 500)
for k, n in ((3, 'forearm_guard'), (4, 'hem_and_flap'), (5, 'club_hand_heel'), (6, 'paint')): board(pick(k), 3, f'{k}_{n}.png', 620, 560)
import sys
L = P / 'work/lod'; N = 'abcdef'; rows = []
mask = lambda a: np.abs(a.astype(int) - a[2, 2].astype(int)).sum(-1) > 24
for hi, lo, px in ((0, 1, 500), (1, 2, 200), (2, 3, 80)):          # the size at which the game changes from one level to the next
    k = px / 500; s = round(560 * k * 1.25); r = Image.new('RGB', (12 * 210, 230), (110, 120, 130)); D = []
    for i, n in enumerate(N):
        ims = [Image.open(L / f's{v}/{n}.png').convert('RGB').resize((s, s), Image.LANCZOS) for v in (hi, lo)]; a, b = (np.asarray(x) for x in ims); m, q = mask(a), mask(b); D.append(((m & q).sum() / (m | q).sum(), np.abs(a.astype(float) - b).mean(-1)[m | q].mean()))
        for j, x in enumerate(ims): c = x.crop((int(s * .1), int(s * .15), int(s * .9), int(s * .95))); c = c.resize((205, 205), Image.LANCZOS if c.width > 205 else Image.NEAREST); r.paste(c, ((2 * i + j) * 210, 22)); ImageDraw.Draw(r).text(((2 * i + j) * 210 + 4, 4), f'LOD{(hi, lo)[j]} at {px} px', fill=(255, 255, 255))
    rows.append(r); print(f'LOD{hi} to LOD{lo} at {px} px: outline overlap', [round(float(d[0]), 3) for d in D], 'mean colour difference of 255', [round(float(d[1]), 1) for d in D])
o = Image.new('RGB', (rows[0].width, 230 * 3 + 4 * 420), (110, 120, 130)); [o.paste(r, (0, 230 * i)) for i, r in enumerate(rows)]
for v in range(4):
    for i, n in enumerate(N): o.paste(Image.open(L / f's{v}/{n}.png').convert('RGB').resize((420, 420), Image.LANCZOS), (i * 420, 690 + 420 * v))
    ImageDraw.Draw(o).text((6, 696 + 420 * v), f'LOD{v} enlarged', fill=(20, 20, 20))
o.save(O / '7_switch.png'); print(O / '7_switch.png')
