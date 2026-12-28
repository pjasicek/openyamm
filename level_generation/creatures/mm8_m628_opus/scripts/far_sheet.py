"""far_sheet.py: game pictures with forced levels under each other at the largest size the game shows the level -> review/far/1_<what>_<distance>.png (LOD0, the level above, the level), 2_tomb_*, 2_shadows_*; whole pixels, enlarged 1 / 2 / 5 times"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; I = P / 'review/ingame'; O = P / 'review/far'
B = {345: ((0, 220, 1600, 900), 1, (0, 1)), 855: ((500, 300, 1140, 620), 2, (0, 1, 2)), 2130: ((660, 380, 960, 520), 5, (0, 2, 3)), 230: ((0, 520, 1600, 900), 1, (0, 1)), 570: ((280, 395, 1290, 590), 2, (0, 1, 2)), 1420: ((590, 320, 1020, 400), 4, (0, 2, 3))}
for pre, name, gain in (('far', '1_day', 1), ('farattack', '1_attack', 1), ('farrun', '1_run', 1), ('farcorpse', '1_corpse', 1), ('fartomb', '2_tomb', 3), ('farshadow', '2_shadows', 1)):
    for d, (b, z, lv) in B.items():
        f = {l: next(iter(sorted((I / f'{pre}_{l}').glob(f'*d{d:05d}.png'))), None) for l in lv}
        if None in f.values(): continue
        im = {l: Image.open(f[l]).convert('RGB').crop(b) for l in lv}; w, h = (b[2] - b[0]) * z, (b[3] - b[1]) * z; s = Image.new('RGB', (w, h * len(lv)))
        for i, l in enumerate(lv): x = Image.fromarray(np.clip(np.asarray(im[l], float) * gain, 0, 255).astype('u1')).resize((w, h), 0); ImageDraw.Draw(x).text((6, 4), f'LOD{l}  {d} units, enlarged {z}x' + (f', brightened {gain}x' if gain > 1 else ''), fill=(255, 255, 0)); s.paste(x, (0, i * h))
        s.save(O / f'{name}_{d}.png'); g = [np.asarray(im[l], float) for l in lv]; q = [np.abs(g[-1] - g[-2]).mean(2), np.abs(g[-2] - g[0]).mean(2)]; print(f'{name}_{d}', f'LOD{lv[-1]} against LOD{lv[-2]}: mean {q[0].mean():.2f}, 99 % {np.percentile(q[0], 99):.0f}', s.size)
