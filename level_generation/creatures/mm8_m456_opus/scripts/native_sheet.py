"""Native m456 sprites enlarged, in the real colours of a tier (palettes 457, 458, 459: the raw bitmaps carry key colours for cloth). native_sheet.py -> review/native_*.png"""
from pathlib import Path
import sys
from PIL import Image
import numpy as np
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; S = R / 'assets_legacy/sprites_mm8_monsters_20261019/assets_dev/engine/sprites'
files = {f.stem.lower(): f for f in S.glob('m456*.bmp')}
def pal(n): return np.frombuffer((R / f'assets_dev/worlds/mm8/textures/Pal{n}.act').read_bytes()[:768], 'u1').reshape(256, 3)
def spr(n, p=None):
    im = Image.open(files[n]); a = np.array(im); q = pal(p) if p else np.array(im.getpalette()[:768], 'u1').reshape(256, 3); return q[a], a != 0
def sheet(out, cells, k, cols, crop=None, gain=1.0, bg=(96, 100, 108)):
    ims = []
    for n, p in cells:
        rgb, m = spr(n, p); rgb = np.clip(255 * (rgb / 255.) ** (1 / gain), 0, 255); a = np.where(m[..., None], rgb, bg).astype('u1'); y, x = np.nonzero(m); a = a[y.min():y.max() + 1, x.min():x.max() + 1]
        if crop: h = a.shape[0]; a = a[int(h * crop[0]):int(h * crop[1])]
        ims.append(Image.fromarray(a).resize((a.shape[1] * k, a.shape[0] * k), Image.LANCZOS))
    W, H = max(i.width for i in ims) + 10, max(i.height for i in ims) + 10; o = Image.new('RGB', (W * cols, H * ((len(ims) + cols - 1) // cols)), bg)
    for i, im in enumerate(ims): o.paste(im, ((i % cols) * W + (W - im.width) // 2, (i // cols) * H + H - im.height - 5))
    o.save(P / f'review/{out}.png'); print(out, o.size)
if __name__ == '__main__':
    sheet('native_stand', [(f'm456sa{v}', 457) for v in range(5)], 5, 5, gain=1.5)
    sheet('native_tiers', [(f'm456sa{v}', p) for p in (457, 458, 459) for v in (0, 2, 4)], 4, 3, gain=1.5)
    sheet('native_attack', [(f'm456a{c}{v}', 457) for v in (0, 2) for c in 'abcdefgh'], 3, 8, gain=1.5)
    sheet('native_walk', [(f'm456w{c}{v}', 457) for v in (0, 2) for c in 'abcdefgh'], 3, 8, gain=1.5)
    sheet('native_other', [(f'm456{x}{v}', 457) for v in (0, 2) for x in ('na', 'nb', 'nc', 'nd', 'ne', 'fa', 'fb', 'fc', 'fd', 'fe', 'da', 'db', 'xa')], 2, 13, gain=1.5)
