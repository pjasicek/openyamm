"""face_map.py <maps dir> <out.png> [grid]: the painted face seen flat from the front, 10 px a mm (x -65..65, z 1.505..1.66 m), to judge and measure paint. Prints the centre line and thickness of both brows."""
import sys, numpy as np; from pathlib import Path; from PIL import Image, ImageDraw; from scipy.spatial import cKDTree
M = Path(sys.argv[1]); q = np.load(M / 'arc1_head_part.npz'); f = q['fams'].astype(str)[q['fam']]; m = q['cov'] & ~q['inner'] & np.isin(f, ('Face',)) & (q['pos'][..., 1] < -.05); p = q['pos'][m]
c = np.asarray(Image.open(M / 'arc1_head_basecolor.png').convert('RGB').resize(m.shape[::-1], 3), 'f4')[m]; S = 8; x = np.arange(-.065, .065, .001 / S); z = np.arange(1.66, 1.505, -.001 / S); X, Z = np.meshgrid(x, z); d, j = cKDTree(p[:, [0, 2]]).query(np.c_[X.ravel(), Z.ravel()], k=3); w = 1 / (d + 1e-5)
im = ((c[j] * w[..., None]).sum(1) / w.sum(1)[:, None]).reshape(*X.shape, 3); lum = im @ [.2126, .7152, .0722]
for s in (-1, 1):
    r = []
    for a in range(8, 56, 4):
        k = int(round((s * a / 1000 + .065) * 1000 * S)); b = (z > 1.603) & (z < 1.634); v = lum[:, max(k - 4, 0):k + 4].mean(1)[b]; zz = z[b]; base = np.percentile(v, 80); q_ = np.clip(1 - v / base - .25, 0, 1); r.append((a, round(float((q_ * zz).sum() / max(q_.sum(), 1e-6) * 1000 - 1600), 1) if q_.sum() > .5 else None, round(float((q_ > .1).sum() / S), 1)))
    print('brow', 'left' if s > 0 else 'right', '(mm out, height over 1600, thickness)', r)
o = Image.fromarray(im.clip(0, 255).astype('u1'))
if len(sys.argv) > 3:
    D = ImageDraw.Draw(o)
    for t in range(-60, 61, 10): D.line([((t + 65) * S, 0), ((t + 65) * S, o.height)], fill=(0, 255, 255)); D.text(((t + 65) * S + 2, 2), str(t), fill=(255, 0, 0))
    for t in range(1510, 1660, 10): D.line([(0, (1660 - t) * S), (o.width, (1660 - t) * S)], fill=(0, 255, 255)); D.text((2, (1660 - t) * S + 1), str(t), fill=(255, 0, 0))
o.save(sys.argv[2])
