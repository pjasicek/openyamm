"""Share of texels no painted view sees well (best < .35), per part, of the texels light reaches (occlusion above .35); writes tier 'w' textures (red = weak) for view.py."""
import sys; from pathlib import Path
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts'))
import numpy as np, raster; from PIL import Image
N = np.array([str(x) for x in np.load(P / 'work/frozen/rig.npz')['parts']])
for s, stem, n in (('Head', 'm424_head', 1024), ('Body', 'm424', 2048)):
    b = np.load(P / f'work/repaint/paint_{s}.npz')['best']; R = raster.load(s, 2048); pt = R['part']; m = pt >= 0; ao = np.asarray(Image.open(P / f'work/{s}_ao.png').convert('L').resize((2048, 2048)), 'f4') / 255; w = m & (b < .35); v = m & (ao > .35)
    print(s, 'weak share %.1f %%, of what light reaches %.1f %%' % (100 * w.sum() / m.sum(), 100 * (w & v).sum() / v.sum()), 'per part', {str(x): round(100 * float(w[v & (pt == i)].mean())) for i, x in enumerate(N) if (v & (pt == i)).sum() > 200 and w[v & (pt == i)].mean() > .10})
    f = P / f'work/maps/tier_{stem}_m424_a.png'; a = np.asarray(Image.open(f if f.exists() else P / f'work/maps/{stem}_basecolor.png').convert('RGB').resize((2048, 2048)), 'f4'); g = a.mean(2, keepdims=True) * [.9, .9, .9] + 25; g[w & v] = [255, 20, 20]; Image.fromarray(g.clip(0, 255).astype('u1')).resize((n, n)).save(P / f'work/maps/tier_{stem}_m424_w.png')
