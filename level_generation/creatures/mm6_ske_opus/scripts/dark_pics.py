"""dark_pics.py: from review/ingame/dk_* -> review/dark/game_heads.png (1 m, day and tomb, before / now, all tiers, real pixels x 2), review/reduce/levels_real_size.png (every switch at real size: the level before above the level after, by day, attack, tomb, corpse) and numbers of the switch: light and dark share inside a fixed crop"""
import numpy as np; from pathlib import Path; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; I = P / 'review/ingame'; pic = lambda n, k: Image.open(sorted((I / n).glob('*.png'))[k]).convert('RGB')
W = 420; rows = []
for n, t in (('dk_before_1', 'before'), ('dk_sky', 'now'), ('dk_tbefore_1', 'before'), ('dk_tsky', 'now')):
    r = []
    for k in range(3): a = pic(n, k); a = a.crop((a.width // 2 - 150, a.height // 2 - 190, a.width // 2 + 150, a.height // 2 + 150)).resize((600, 680), Image.LANCZOS); ImageDraw.Draw(a).text((8, 6), f'{t} {"ABC"[k]}', fill=(255, 225, 120), font_size=22); r.append(np.asarray(a))
    rows.append(np.hstack(r))
Image.fromarray(np.vstack([np.hstack(rows[:2]), np.hstack(rows[2:])])).save(P / 'review/dark/game_heads.png')
# crop per scene and switch: centre x, centre y, width, height as shares of the picture (the three stand there)
B = dict(dk_far=[(.49, .62, .68, .74), (.51, .52, .28, .29), (.505, .465, .15, .12)], dk_att=[(.52, .60, .66, .74), (.51, .51, .30, .31), (.505, .465, .15, .12)], dk_tfar=[(.48, .64, .68, .72), (.50, .55, .28, .30), (.50, .52, .16, .13)], dk_corpse=[(.72, .92, .50, .16), (.50, .71, .42, .16), (.49, .57, .18, .08)]); out = []
for name in B:
    pair = []
    for sw, (cx, cy, cw, ch) in enumerate(B[name]):
        c = []
        for l in (sw, sw + 1): a = pic(f'{name}_{l}', sw); w, h = a.size; b = a.crop((int((cx - cw / 2) * w), int((cy - ch / 2) * h), int((cx + cw / 2) * w), int(min(cy + ch / 2, 1) * h))); c.append(np.asarray(b).copy())
        A, E = [x.astype(float).mean() for x in c]; dk = [(x.max(2) < 32).mean() * 100 for x in c]; print(f'{name:10s} LOD{sw} -> LOD{sw + 1}: crop light {A:.1f} -> {E:.1f} ({(E / A - 1) * 100:+.1f} %), pixels under 32: {dk[0]:.2f} -> {dk[1]:.2f} %')
        for k, x in enumerate(c): im = Image.fromarray(x); ImageDraw.Draw(im).text((4, 2), f'LOD{sw + k}', fill=(255, 225, 120), font_size=16); c[k] = np.asarray(im)
        pair.append(c)
    pad = lambda x, h, w: np.pad(x, ((0, h - x.shape[0]), (0, w - x.shape[1]), (0, 0)), constant_values=30)
    big = np.hstack([np.pad(x, ((0, 0), (0, 6), (0, 0)), constant_values=30) for x in pair[0]]); small = np.hstack([np.pad(x, ((0, max(p.shape[0] for q in pair[1:] for p in q) - x.shape[0]), (0, 6), (0, 0)), constant_values=30) for q in pair[1:] for x in q]); W = max(big.shape[1], small.shape[1]); out += [pad(big, big.shape[0] + 6, W), pad(small, small.shape[0] + 14, W)]
W = max(o.shape[1] for o in out); A = np.vstack([np.pad(o, ((0, 0), (0, W - o.shape[1]), (0, 0)), constant_values=30) for o in out]); Image.fromarray(A).save(P / 'review/reduce/levels_real_size.png'); print(A.shape)
