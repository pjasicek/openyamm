"""Waxy-skin check on the runtime maps, measured on the skin of each region by part and place (a colour mask would count hair and leather too): brightness spread, fine detail (texel against a 3 px blur, as wax_probe.py), normal strength.
Targets: body sd >= 14, head sd >= 20, head fine detail >= 4.5, normals >= 1.5 / 1.8. raw = the painted pictures before grading (keep 85 % of its fine detail)."""
import numpy as np
from pathlib import Path
from PIL import Image, ImageFilter
P = Path(__file__).resolve().parents[1]; M = P / 'work/maps'; L = np.array([.299, .587, .114])
def fine(l): return np.abs(l - np.asarray(Image.fromarray(l.clip(0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(3)), 'f4'))
PT = [str(x) for x in np.load(P / 'work/rig_split.npz')['parts']]
for stem, w, k in (('arc1', 'Body', 2048), ('arc1_head', 'Head', 1024)):
    z = np.load(M / f'{stem}_part.npz'); s = 2048 // k; part, pos, ok = z['part'][::s, ::s], z['pos'][::s, ::s], (z['cov'] & ~z['inner'])[::s, ::s]; b = np.asarray(Image.open(M / f'{stem}_basecolor.png').convert('RGB'), 'f4') @ L; n = np.asarray(Image.open(M / f'{stem}_normal.png').convert('RGB').resize((k, k), Image.BILINEAR), 'f4')[..., :2]; dev = np.abs(n - 128).mean(2); r = np.asarray(Image.open(P / f'work/repaint/paint_{w}.png').convert('RGB').resize((k, k), Image.LANCZOS), 'f4') @ L; f, fr = fine(b), fine(r); x, y, h = np.abs(pos[..., 0]), pos[..., 1], pos[..., 2]; sk = np.isin(part, [PT.index('Skin'), PT.index('Face')]) & ok
    R = dict(chest=(x < .16) & (y < 0) & (h > 1.0) & (h < 1.5), arms=(x > .24) & (h > .9) & (h < 1.45), hands=(x > .3) & (h < .9), legs=(h < .6)) if w == 'Body' else dict(face=(y < -.05) & (h > 1.53) & (h < 1.70), cheek=(y < -.06) & (x > .03) & (h > 1.57) & (h < 1.63), forehead=(y < -.06) & (h > 1.66) & (h < 1.71))
    for name, m in R.items():
        m = m & sk
        if m.sum() < 500: continue
        print(f'{name:9s} texels {m.sum():7d} luma {b[m].mean():5.0f} sd {b[m].std():5.1f} fine {f[m].mean():.2f} (raw {fr[m].mean() * b[m].mean() / r[m].mean():.2f} at the same brightness) normal {dev[m].mean():.1f}')
