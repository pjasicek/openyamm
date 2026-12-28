"""far_sheet.py <out stem> <run prefix> [first]: game pictures of forced levels (review/ingame/<prefix>_<level>) beside each other: per distance LOD0, the level above and the level itself, in real size and three times; numbers inside the bodies' box"""
import sys; from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; I = P / 'review/ingame'; pre = sys.argv[2]
BOX = {345: (330, 60, 1290, 860), 855: (560, 260, 1110, 640), 2130: (690, 375, 930, 525)}
for d, lv in ((345, (0, 1)), (855, (0, 1, 2)), (2130, (0, 2, 3))):
    f = {l: next(iter(sorted((I / f'{pre}_{l}').glob(f'*d{d:05d}.png'))), None) for l in lv}
    if None in f.values(): continue
    b = BOX[d]; im = {l: Image.open(f[l]).convert('RGB').crop(b) for l in lv}; z = {345: 1, 855: 2, 2130: 4}[d]; w, h = b[2] - b[0], b[3] - b[1]; row = [x.resize((w * z, h * z), 0) for x in im.values()]
    for l, x in zip(lv, row): ImageDraw.Draw(x).text((6, 4), f'LOD{l}  {d} units, {z}x', fill=(255, 255, 0))
    s = Image.new('RGB', (w * z * (len(lv) if d != 345 else 2), h * z)); [s.paste(x, (i * w * z, 0)) for i, x in enumerate(row)]; s.save(f'{sys.argv[1]}_{d}.png'); a, c = (np.asarray(im[l], float) for l in lv[-2:]); q = np.abs(a - c).mean(2); print(d, f'LOD{lv[-1]} against LOD{lv[-2]}: mean {q[q > 6].mean():.1f} over {100 * (q > 6).mean():.1f} % of the box, 99 % {np.percentile(q, 99):.0f}', s.size)
