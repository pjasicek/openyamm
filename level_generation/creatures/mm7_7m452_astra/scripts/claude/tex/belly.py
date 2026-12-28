"""belly.py: broad and fine contrast of the tunic's front as rendered, STOP B against now (standard deviation of log light; belly .98-1.17 m, chest fold 1.12-1.26 m)."""
from glb import *
from scipy.ndimage import gaussian_filter as G
P = Path(__file__).resolve().parents[3]; r = {}
for n, d in (('STOP B', 'work/stop_b_state/ready'), ('now', 'next')):
    f = Fig(P / d / 'mm7_7m452.glb'); im = np.asarray(f.view(az=0, el=4, at=[0, -.1, 1.14], size=.30, w=900, h=900, look=7, ss=1).convert('RGB'), 'f4') / 255; l = np.log(np.maximum((im ** 2.2) @ [.2126, .7152, .0722], .003)); px = 3000 / 1000; a, b = G(l, 10 * px), G(l, 45 * px)
    r[n] = [(a - b)[y0:y1, 270:630].std() for y0, y1 in ((360, 880), (90, 510))] + [(l - G(l, 5 * px))[360:880, 270:630].std()]
for i, t in enumerate(('belly, broad', 'chest fold, broad', 'pattern, fine')): print(f"{t:18s} {r['STOP B'][i]:.3f} -> {r['now'][i]:.3f}  x{r['now'][i] / r['STOP B'][i]:.2f}")
