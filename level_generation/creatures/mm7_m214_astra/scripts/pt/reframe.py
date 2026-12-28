"""After a new freeze the parts that did not change keep their paintings, but the frame of a picture may move (the cut edge of a neighbour is another one). reframe.py <old frozen folder> <set ...>: moves the
pictures from the old layout into the new one, item by item; the originals go to references_repaint/old/<set>_frame/."""
import os, pickle, shutil, subprocess, sys
if sys.argv[1] == '--layout':
    from sets import *
    pickle.dump({s: layout(s) for s in sys.argv[3:]}, open(sys.argv[2], 'wb')); sys.exit()
from sets import *
from PIL import Image
from scipy import ndimage
old, names = Path(sys.argv[1]).resolve(), sys.argv[2:]; t = P / 'work/tmp/layout_old.pkl'; subprocess.run([sys.executable, __file__, '--layout', str(t), *names], env={**os.environ, 'PT_FROZEN': str(old)}, check=True); A = pickle.load(open(t, 'rb')); R_ = P / 'references_repaint'
for s in names:
    (La, sa), (Lb, sb) = A[s], layout(s); k_ = R_ / 'old' / f'{s}_frame'; k_.mkdir(parents=True, exist_ok=True)
    for v in Lb:
        f = R_ / f'{s}_{v}.png'
        if not (k_ / f.name).exists(): shutil.copy2(f, k_ / f.name)
        im = np.asarray(Image.open(k_ / f.name).convert('RGB'), float); n = im.shape[0]; y, x = np.mgrid[:n, :n] + .5; X, Y = (x / n - .5) * sb, (.5 - y / n) * sb; o = np.array([l['o'] for l in Lb[v]]); it = np.abs(X[..., None] - o).argmin(-1) if len(o) > 1 else np.zeros((n, n), int); u, w = np.zeros((n, n)), np.zeros((n, n)); mv = []
        for i, (a, b) in enumerate(zip(La[v], Lb[v])):
            m = it == i; W = b['c'] + ((X[m] - b['o']) / b['k'])[:, None] * b['r'] + (Y[m] / b['k'])[:, None] * b['u']; u[m] = (((W - a['c']) @ a['r']) * a['k'] + a['o']) / sa + .5; w[m] = .5 - ((W - a['c']) @ a['u']) * a['k'] / sa; mv.append(round(float(np.hypot(u[m] * n - x[m], w[m] * n - y[m]).mean()), 1))
        q = [ndimage.map_coordinates(im[..., c], [w * n - .5, u * n - .5], order=3, mode='nearest') for c in range(3)]; Image.fromarray(np.clip(np.stack(q, -1) + .5, 0, 255).astype('u1')).save(f); print(s, v, 'moved by px', mv, 'scale', round(sa / sb, 4))
