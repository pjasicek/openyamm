"""Waxy-skin check on the runtime maps, measured on the skin by part and place: brightness spread, fine detail (texel against a 3 px blur, as wax_probe.py), normal strength.
Targets: hands sd >= 14, face sd >= 20, face fine detail >= 4.5, normals >= 1.5 / 1.8. raw = the painted pictures before grading (keep 85 % of its fine detail)."""
import numpy as np
from pathlib import Path
from PIL import Image, ImageFilter
P = Path(__file__).resolve().parents[1]; M = P / 'work/maps'; L = np.array([.299, .587, .114])
def fine(l): return np.abs(l - np.asarray(Image.fromarray(l.clip(0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(3)), 'f4'))
PT = [str(x) for x in np.load(P / 'work/final.npz')['parts']]
for stem, w, k in (('m464', 'Body', 2048), ('m464_head', 'Head', 1024)):
    z = np.load(M / f'{stem}_part.npz'); s = 2048 // k; part, pos, ok = z['part'][::s, ::s], z['pos'][::s, ::s], z['cov'][::s, ::s]; b = np.asarray(Image.open(M / f'{stem}_basecolor.png').convert('RGB'), 'f4') @ L; n = np.asarray(Image.open(M / f'{stem}_normal.png').convert('RGB').resize((k, k), Image.BILINEAR), 'f4')[..., :2]; dev = np.abs(n - 128).mean(2); r = np.asarray(Image.open(P / f'work/repaint/paint_{w}.png').convert('RGB').resize((k, k), Image.LANCZOS), 'f4') @ L; f, fr = fine(b), fine(r); x, y, h = np.abs(pos[..., 0]), pos[..., 1], pos[..., 2]; sk = np.isin(part, [i for i, q in enumerate(PT) if q.split('.')[0] in ('Hand', 'Head')]) & ok
    R = dict(hands=h < 1.2) if w == 'Body' else dict(face=(y < -.05) & (h > 1.45) & (h < 1.60), cheek=(y < -.05) & (x > .025) & (h > 1.48) & (h < 1.525), forehead=(y < -.05) & (h > 1.57) & (h < 1.60), neck=(h < 1.44) & (h > 1.36))
    for name, m in R.items():
        m = m & sk; print(f'{name:9s} texels {m.sum():7d} luma {b[m].mean():5.0f} sd {b[m].std():5.1f} fine {f[m].mean():.2f} (raw {fr[m].mean() * b[m].mean() / r[m].mean():.2f} at the same brightness) normal {dev[m].mean():.1f}')
