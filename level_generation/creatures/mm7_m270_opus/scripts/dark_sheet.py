"""dark_sheet.py: installed / before / after from the game runs i_ b_ q_ (dark_round.sh) -> review/dark/before_after_game.png (whole body and face, all tiers) and the share of dark pixels in the same crops (background included)."""
import numpy as np; from pathlib import Path; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; I = P / 'review/ingame'; NAME = dict(i='installed', b='before', q='after'); rows = {0: [], 1: [], 2: []}          # one row per tier
def cut(f, b, h): i = Image.open(f).convert('RGB'); W, H = i.size; return i.crop([int(x) for x in (b[0] * W, b[1] * H, b[2] * W, b[3] * H)]), h
for run, files, box, h in (('day', ['01-2m_a', '02-2m_b', '03-2m_c'], (.33, .02, .67, .99), 640), ('face', ['01-face_1', '02-face_2', '03-face_3'], (.34, .10, .66, .80), 640)):
    for k, f in enumerate(files):
        for v in 'ibq':
            i, _ = cut(I / f'{v}_{run}/{f}.png', box, h); a = np.asarray(i).max(2); i = i.resize((round(i.width * h / i.height), h), Image.LANCZOS); ImageDraw.Draw(i).text((8, 6), f'{NAME[v]}, tier {"ABC"[k]}', fill=(255, 235, 90), font_size=22); rows[k].append(np.asarray(i)); print(f'{run} {"ABC"[k]} {NAME[v]:9s} crop below 16: {np.mean(a < 16) * 100:5.2f} %  below 32: {np.mean(a < 32) * 100:5.2f} %')
Image.fromarray(np.vstack([np.hstack(rows[k]) for k in rows])).save(P / 'review/dark/before_after_game.png')
