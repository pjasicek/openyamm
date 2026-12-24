"""Waxy-skin check on the runtime maps, measured on the skin by part and place: brightness spread, fine detail (texel against a 3 px blur, as wax_probe.py), normal strength.
Targets: hands sd >= 14, face sd >= 20, face fine detail >= 4.5, normals >= 1.5 / 1.8. raw = the painted pictures before grading (keep 85 % of its fine detail)."""
import numpy as np
from pathlib import Path
from PIL import Image, ImageFilter
P = Path(__file__).resolve().parents[1]; M = P / 'work/maps'; L = np.array([.299, .587, .114])
def fine(l): return np.abs(l - np.asarray(Image.fromarray(l.clip(0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(3)), 'f4'))
PT = [str(x) for x in np.load(P / 'work/final.npz')['parts']]
for stem, w, k in (('m416', 'Body', 2048), ('m416_head', 'Head', 1024)):
    z = np.load(P / f'work/repaint/paint_{w}.npz'); s = 2048 // k; part, pos, ok = z['part'][::s, ::s], z['pos'][::s, ::s], z['own'][::s, ::s] & (z['see'][::s, ::s] > .35); b = np.asarray(Image.open(M / f'{stem}_basecolor.png').convert('RGB'), 'f4') @ L; n = np.asarray(Image.open(M / f'{stem}_normal.png').convert('RGB').resize((k, k), Image.BILINEAR), 'f4')[..., :2]; dev = np.abs(n - 128).mean(2); r = np.asarray(Image.fromarray((z['col'] * 255).clip(0, 255).astype('u1')).resize((k, k), Image.LANCZOS), 'f4') @ L; f, fr = fine(b), fine(r); x, y, h = np.abs(pos[..., 0]), pos[..., 1], pos[..., 2]; sk = np.isin(part, [i for i, q in enumerate(PT) if q.split('.')[0] in ('Arm', 'Head')]) & ok
    R = dict(hands=(h < 1.02) & (x > .3), arms=h > 1.05) if w == 'Body' else dict(face=(y < -.05) & (h > 1.505) & (h < 1.655), cheek=(y < -.05) & (x > .025) & (h > 1.535) & (h < 1.58), forehead=(y < -.05) & (h > 1.625) & (h < 1.655), neck=(h < 1.49) & (h > 1.41))
    for name, m in R.items():
        m = m & sk; print(f'{name:9s} texels {m.sum():7d} luma {b[m].mean():5.0f} sd {b[m].std():5.1f} fine {f[m].mean():.2f} (raw {fr[m].mean() * b[m].mean() / r[m].mean():.2f} at the same brightness) normal {dev[m].mean():.1f}')
