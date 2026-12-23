"""Waxy-skin check on the runtime maps: brightness spread, fine detail (texel against a 3 px blur) and normal strength of her skin by place. Targets: body sd >= 14, head sd >= 20, head fine >= 4.5, normals >= 1.5 / 1.8;
raw = the painted pictures before grading (keep 85 % of its fine detail)."""
import numpy as np
from PIL import Image, ImageFilter
from geo import P, PT
from raster import load
L = np.array([.299, .587, .114]); M = P / 'work/maps'
def fine(l): return np.abs(l - np.asarray(Image.fromarray(l.clip(0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(3)), 'f4'))
for w, stem in (('Body', 'm442'), ('Head', 'm442_head')):
    im = Image.open(M / f'{stem}_basecolor.png').convert('RGB'); k = im.size[0]; r_ = load(w, k); i = r_['face'] >= 0 if 'i' not in r_ else r_['i']; part = PT[r_['part']]; pos = r_['pos']; ok = r_['face'] >= 0
    b = np.asarray(im, 'f4') @ L; n = np.asarray(Image.open(M / f'{stem}_normal.png').convert('RGB').resize((k, k), Image.BILINEAR), 'f4')[..., :2]; dev = np.abs(n - 128).mean(2); r = np.asarray(Image.open(P / f'work/repaint/paint_{w}.png').convert('RGB').resize((k, k), Image.LANCZOS), 'f4') @ L; f, fr = fine(b), fine(r); x, y, h = np.abs(pos[..., 0]), pos[..., 1], pos[..., 2]
    R = dict(chest=(part == 'Skin') & (h > 1.0), handL=part == 'Hand.L', handR=part == 'Hand.R') if w == 'Body' else dict(face=(part == 'Skin') & (y < -.05), cheek=(part == 'Skin') & (y < -.05) & (x > .025) & (h > 1.41) & (h < 1.46), forehead=(part == 'Skin') & (y < -.05) & (h > 1.51), rest=(part == 'Skin') & (y > -.02))
    for name, m in R.items():
        m = m & ok
        if m.any(): print(f'{name:9s} texels {m.sum():7d} luma {b[m].mean():5.0f} sd {b[m].std():5.1f} fine {f[m].mean():.2f} (raw {fr[m].mean() * b[m].mean() / r[m].mean():.2f}) normal {dev[m].mean():.1f}')
