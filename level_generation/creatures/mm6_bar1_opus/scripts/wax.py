"""Skin of the runtime maps by place: median colour (head and body must be one skin), brightness spread, fine detail (texel against a 3 px blur), strength of the normals. Targets: body sd >= 14, head sd >= 20, head fine >= 4.5, normals >= 1.5 / 1.8."""
import os; os.environ.setdefault('UVDIR', 'frozen')
import numpy as np
from PIL import Image, ImageFilter
import raster
from uvsets import *
M = P / 'work/maps'; L = np.array([.299, .587, .114]); PT = [str(x) for x in np.load(D / 'rig.npz')['parts']]
def fine(l): return np.abs(l - np.asarray(Image.fromarray(l.clip(0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(3)), 'f4'))
for stem, w, k in (('bar1', 'Body', 2048), ('bar1_head', 'Head', 1024)):
    R = raster.load(w, 2048); s = 2048 // k; part, pos = R['part'][::s, ::s], R['pos'][::s, ::s]; c = np.asarray(Image.open(M / f'{stem}_basecolor.png').convert('RGB'), 'f4'); b = c @ L; n = np.asarray(Image.open(M / f'{stem}_normal.png').convert('RGB'), 'f4')[..., :2]; dev = np.abs(n - 128).mean(2); f = fine(b); ao = np.asarray(Image.open(D / f'{w}_ao.png').convert('L').resize((k, k)), 'f4') / 255
    x, y, h = np.abs(pos[..., 0]), pos[..., 1], pos[..., 2]; sk = (part == PT.index(w)) & (ao > .55)
    for name, m in (dict(chest=(x < .12) & (y < 0) & (h > 1.24) & (h < 1.40), belly=(x < .10) & (y < 0) & (h > 1.0) & (h < 1.12), arms=(x > .2) & (h > 1.0) & (h < 1.4), thighs=(h > .50) & (h < .75), knees=(h > .42) & (h < .50), back=(x < .12) & (y > 0) & (h > 1.0) & (h < 1.4)) if w == 'Body' else dict(face=(y < -.07) & (h > 1.46) & (h < 1.62), cheek=(y < -.06) & (x > .03) & (h > 1.49) & (h < 1.54), forehead=(y < -.06) & (x < .05) & (h > 1.58) & (h < 1.61), neck=(h > 1.36) & (h < 1.43))).items():
        m = m & sk
        if m.sum() > 300: print(f'{name:9s} texels {m.sum():7d} rgb {np.median(c[m], 0).astype(int).tolist()} luma {b[m].mean():5.0f} sd {b[m].std():5.1f} fine {f[m].mean():.2f} normal {dev[m].mean():.1f}')
