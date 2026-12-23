"""Skin numbers by part and dye mask, not by colour: face, ears+neck, hands: median colour, sd, fine detail kept against the raw painting."""
import sys; from pathlib import Path
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts'))
import numpy as np, raster; from PIL import Image; from scipy.ndimage import gaussian_filter as G
N = np.array([str(x) for x in np.load(P / 'work/rig.npz')['parts']]); L = np.array([.2126, .7152, .0722])
def det(a, m): l = a @ L; k = m.astype('f4'); return (l - G(l * k, 3) / np.maximum(G(k, 3), .05))[m].std()
for s, stem, parts in (('Head', 'm274_head', ('Skin',)), ('Body', 'm274', ('Hand.L', 'Hand.R'))):
    o = np.asarray(Image.open(P / f'work/maps/{stem}_basecolor.png').convert('RGB').resize((2048, 2048), Image.LANCZOS), 'f4'); k = np.load(P / f'work/repaint/paint_{s}.npz'); raw = k['col']; raw = (raw * 255).clip(0, 255); raw = np.asarray(Image.fromarray(raw.astype('u1')).resize((o.shape[0] // (2 if s == 'Head' else 1),) * 2, Image.BOX).resize((2048, 2048), Image.LANCZOS), 'f4'); mk = np.asarray(Image.open(P / f'work/maps/{stem}_region_mask.png').convert('RGB').resize((2048, 2048)), 'f4').max(2); R = raster.load(s, 2048); p = R['pos']
    for x in parts:
        m0 = (R['part'] == list(N).index(x)) & (mk < 12) & (k['best'] > .35); zones = [('face', (p[..., 1] < -.075) & (p[..., 2] > 1.645)), ('ears, temples', (abs(p[..., 0]) > .068) & (p[..., 2] > 1.66)), ('neck', p[..., 2] < 1.61)] if s == 'Head' else [(x, True)]
        for n, z in zones:
            m = m0 & z
            if m.sum() > 400: q = o[m]; print(f'{n:14s} texels {m.sum():7d} median {np.median(q, 0).round().tolist()} luma sd {(q @ L).std():.1f} fine detail {det(o, m):.2f}, raw painting {det(raw, m):.2f}, kept {100 * det(o, m) / det(raw, m):.0f} %')
