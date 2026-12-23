"""Share of texels no painted view sees well (best < .35), per part; writes tier 'w' textures (red = weak) for view.py."""
import sys; from pathlib import Path
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts'))
import numpy as np, raster; from PIL import Image
N = np.array([str(x) for x in np.load(P / 'work/rig.npz')['parts']])
for s, stem, n in (('Head', 'm312_head', 1024), ('Body', 'm312', 2048)):
    b = np.load(P / f'work/repaint/paint_{s}.npz')['best']; R = raster.load(s, 2048); pt = R['part']; m = pt >= 0; w = m & (b < .35); print(s, 'weak share %.1f %%' % (100 * w.sum() / m.sum()), 'per part', {x: round(100 * float(w[pt == i].mean())) for i, x in enumerate(N) if (pt == i).any() and w[pt == i].mean() > .05})
    a = np.asarray(Image.open(P / f'work/maps/tier_{stem}_m312_a1.png').convert('RGB').resize((2048, 2048)), 'f4'); g = a.mean(2, keepdims=True) * [.9, .9, .9] + 25; g[w] = [255, 20, 20]; Image.fromarray(g.clip(0, 255).astype('u1')).resize((n, n)).save(P / f'work/maps/tier_{stem}_m312_w.png')
