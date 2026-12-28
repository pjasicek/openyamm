"""closeup.py <glb> <out.jpg> <head|feet|shoulder|hand|back> : native bitmap beside the clay model, same scale, same directions."""
from ren import *
from scipy.spatial.transform import Rotation
fig = Fig(sys.argv[1], club=sys.argv[3] == 'shoulder'); what = sys.argv[3]; X, N = fig.pose(fig.at('Standing', 0)); body = np.arange(len(X)) < len(fig.v); lo, hi = X[body, 1].min(), X[body, 1].max(); HH = hi - lo
BOX = dict(head=(.66, 1.0), feet=(-.01, .30), shoulder=(.5, .88), hand=(.33, .60), back=(.5, .88))[what]; S = 760
def native(i):
    im = Image.open(P.parent / f'mm7_m302/native/m302sa{i}.png').convert('RGBA'); q = np.array(im); q[(q == q[0, 0]).all(-1), 3] = 0; im = Image.fromarray(q); im = im.crop(im.getbbox()); h = im.height; b = Image.new('RGB', (im.width + 80, h + 40), (196, 202, 206)); b.paste(im, (40, 20), im); y0, y1 = 20 + h * (1 - BOX[1]), 20 + h * (1 - BOX[0]); u = (y1 - y0); cx = b.width / 2 if len(sys.argv) < 5 else b.width / 2
    if what == 'head': m = np.array(im)[: int(h * .14), :, 3] > 0; cx = 40 + np.flatnonzero(m.any(0)).mean()
    w = u * (1.0 if what in ('head',) else 1.25); return b.crop((int(cx - w / 2), int(y0), int(cx + w / 2), int(y1))).resize((int(S * w / u), S), Image.NEAREST)
r1 = [native(i) for i in range(5)]; M = fig.at('Standing', 0); r2 = []
for i in range(5):
    az = -45 * i; tx = M['B_Head'][:3, 3] if what == 'head' else np.zeros(3); H = (BOX[1] - BOX[0]) * HH; c = cam(az, 0, (tx[0], lo + (BOX[0] + BOX[1]) / 2 * HH, tx[2]), H); r2.append(label(shot(X, N, fig.F, fig.col, c, r1[i].size), str(az)))
sheet([r1, r2], sys.argv[2])
