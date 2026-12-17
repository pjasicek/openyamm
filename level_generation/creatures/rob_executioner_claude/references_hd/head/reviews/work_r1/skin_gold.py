"""Skin colour against the body masters and a gold/ring search on the ears (reviewer 1)."""
from pathlib import Path

import numpy as np
from PIL import Image

HEAD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head')
BODY = HEAD.parent


def skin_stats(m: np.ndarray, box: tuple) -> str:
    x0, y0, x1, y1 = box
    c = m[y0:y1, x0:x1].astype(int)
    r, g, b, a = c[..., 0], c[..., 1], c[..., 2], c[..., 3]
    sel = (a >= 200) & (r > g + 40) & (r > b + 30) & ~((r > 200) & (g > 60))
    px = c[sel][:, :3]
    if not len(px):
        return f'no skin px; alpha max {a.max()} mean rgb {c[..., :3].reshape(-1, 3).mean(axis=0).astype(int)}'
    return f'median {np.median(px, axis=0).astype(int)} p25 {np.percentile(px, 25, axis=0).astype(int)} ' \
           f'p75 {np.percentile(px, 75, axis=0).astype(int)} n {len(px)}'


bf = np.asarray(Image.open(BODY / '01_front.png').convert('RGBA'))
print('body 01_front face (x450-580 y150-260):', skin_stats(bf, (450, 150, 580, 260)))
bt = np.asarray(Image.open(BODY / '00_three_quarter.png').convert('RGBA'))
print('body 00_three_quarter face (x480-590 y150-280):', skin_stats(bt, (480, 150, 590, 280)))
for view, box in (('01_front', (400, 560, 640, 760)), ('00_three_quarter', (560, 560, 760, 770)),
                  ('04_right', (590, 560, 740, 720))):
    m = np.asarray(Image.open(HEAD / f'{view}.png').convert('RGBA'))
    print(f'head {view} face {box}:', skin_stats(m, box))

# Gold / pale ring search on the ear regions.
ears = {
    '01_front': [(310, 565, 400, 715), (625, 565, 715, 715)],
    '00_three_quarter': [(405, 560, 540, 725)],
    '03_left': [(450, 560, 570, 730)],
    '04_right': [(454, 560, 574, 730)],
    '02_back': [(310, 565, 410, 745), (615, 565, 715, 745)],
}
for view, boxes in ears.items():
    m = np.asarray(Image.open(HEAD / f'{view}.png').convert('RGBA')).astype(int)
    rr = np.asarray(Image.open(HEAD / 'input_renders' / f'{view}.png').convert('RGBA')).astype(int)
    out = []
    for (x0, y0, x1, y1) in boxes:
        for name, img in (('master', m), ('render', rr)):
            c = img[y0:y1, x0:x1]
            r, g, b, a = c[..., 0], c[..., 1], c[..., 2], c[..., 3]
            gold = (a == 255) & (r > 150) & (g > 120) & (b < 110) & (g > 0.6 * r)
            pale = (a == 255) & (r > 200) & (g > 200) & (b > 170)
            out.append(f'{name} gold {int(gold.sum())} pale {int(pale.sum())}')
    print(f'{view} ears: ' + '; '.join(out))
