"""even.py: is one material painted darker on undersides, inner sides or under the arms? Median luma of the final base colour over the direction of the surface (bind pose) and by place, visible faces only -> table; a share under .85 of the material's own median is marked."""
import numpy as np
from PIL import Image
from pathlib import Path
import raster
WD = Path(__file__).resolve().parents[2] / 'work'; L = np.array([.2126, .7152, .0722])
for w, st, S in (('Body', 'ratman', 2048), ('Head', 'ratman_head', 1024)):
    q = np.load(WD / f'frozen/geo_{w}.npz'); R = raster.load(w, 2048); a = np.asarray(Image.open(WD / f'maps/{st}_basecolor.png').convert('RGB').resize((2048, 2048), Image.NEAREST), 'f4') / 255; f = R['face']; ok = (f >= 0) & ~(q['lin'] | q['hid'])[f]; z = np.load(WD / f'{w}_mat.npz'); mn = z['names'].astype(str); mat = z['mat']; pt = q['part'].astype(str)[f]; n, p, l = R['nor'], R['pos'], a @ L
    dirs = dict(up=n[..., 2] > .6, down=n[..., 2] < -.6, front=n[..., 1] < -.6, back=n[..., 1] > .6, out=n[..., 0] * np.sign(p[..., 0]) > .6, inside=n[..., 0] * np.sign(p[..., 0]) < -.6)
    for m in ('fur', 'skin', 'vest', 'pants', 'boot', 'toe', 'tail'):
        k = ok & (mat == list(mn).index(m)) & ~((m == 'fur') & (w == 'Head') & (np.abs(p[..., 0]) > .5))
        if k.sum() < 500: continue
        md = np.median(l[k]); print(f'{w:5s}{m:6s} median {md:.3f}', '  '.join(f"{d} {np.median(l[k & x]) / md:.2f}{'<<' if np.median(l[k & x]) / md < .85 else ''} ({(k & x).sum() / k.sum():.0%})" for d, x in dirs.items() if (k & x).sum() > 400))
