"""Where the seams of the trial unwrap run: seams.py [folder] -> review/a2_seams.png. Skin with the planned vines, seams as red tubes (yellow where one crosses a vine), and both atlases."""
import sys
import vines
from vines import *
from PIL import Image, ImageDraw
D = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'work/uv_trial'; g = {s: np.load(D / f'geo_{s}.npz') for s in ('Head', 'Body')}; V = g['Body']['v']; r = np.load(P / 'work/rig.npz'); F = r['F']; part = np.array([str(x) for x in r['parts']])[r['part']][F[:, 0]]; m = np.nonzero(part == 'skin')[0]
col = np.tile([.62, .50, .43], (len(m), 1)); near = np.load(P / 'work/vines.npz')['near']; col[near > 0] = (.10, .42, .10); T = [(V, F[m], col)]
for s in ('Head', 'Body'):
    for a, b, on in np.load(D / f'seams_{s}.npz')['e']: C = V[[a, b]]; q = tube(C, .0016, 5); T.append((q[0], np.asarray(tri(q[1])), np.tile((.95, .85, .1) if on else (.80, .08, .06), (len(np.asarray(tri(q[1]))), 1))))
n = 0; vv, ff, cc = [], [], []
for v, f, c in T: vv.append(v); ff.append(np.asarray(f) + n); cc.append(c); n += len(v)
s = (np.vstack(vv), np.vstack(ff), np.vstack(cc)); W = 1000; im = [np.asarray(fast.draw(*s, a, 0, (0, 0, .88), 1.80, W, 2)) for a in (0, -45, -90, 180, 135, 0)]; im = [(np.clip(i, 0, 1) * 255).astype('u1')[:, 170:830] for i in im[:5]]
for k in ('Body', 'Head'):
    a = Image.new('RGB', (W, W), (40, 44, 50)); d = ImageDraw.Draw(a)
    for t, q, nn in zip(g[k]['uv'], g[k]['part'], g[k]['near']): d.polygon([(float(x) * W, float(1 - y) * W) for x, y in t], fill=(40, 120, 40) if nn > 0 else {'skin': (190, 150, 130)}.get(q, (120, 120, 160)), outline=(90, 80, 80))
    im.append(np.asarray(a))
Image.fromarray(np.hstack(im)).save(P / 'review/a2_seams.png'); print('PICTURE', P / 'review/a2_seams.png')
