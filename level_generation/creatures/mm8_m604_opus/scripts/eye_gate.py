"""eye_gate.py [<geo_Head.npz> <geo_Body.npz>]: eyelids and eyeballs of LOD0 (they are rigid with the head, so every look angle is a direction of view in the head's own frame): from yaw -90..90 and -45..60 degrees up, the pixels round the eyes where one looks through the skin (hole),
and the parts of the lids that have the eyeball in front of them (along the lid's normal and along the line of sight from the front)."""
import sys
from geo import *
import rast
q = np.load(sys.argv[1] if len(sys.argv) > 1 else P / 'work/frozen/geo_Head.npz'); v, f, lab = q['v'].astype(float), q['f'].astype(int), q['lab'].astype(str); L = np.char.partition(lab, '.')[:, 0]; eye = np.isin(lab, ('Eye.L', 'Eye.R')); lid = L == 'Lid'; vis = f[eye | lid | (L == 'Head')]; bad = 0; worst = []
b = np.load(sys.argv[2] if len(sys.argv) > 2 else P / 'work/frozen/geo_Body.npz')['f']; allf = np.vstack([f, b]); ne = len(f)
for y in range(-90, 91, 10):
    for e in range(-45, 61, 15):
        n = 0
        for x in (-.0415, .0415):
            im = rast.view(v, allf, (.4, .6, .4), y, e, (x, -.236, 1.8865), .064, 200, ss=1, cull=True); n += int(((im[..., 0] > .9) & (im[..., 1] < .1)).sum())      # magenta: a left-out back face lies clearly before what is then seen
        worst.append((n, y, e)); bad += n
worst.sort(reverse=True); print('holes round the eyes, pixels of 80,000 per view:', worst[:6], 'views with more than 8:', sum(w[0] > 8 for w in worst), 'of', len(worst))
for s in 'LR' if lid.any() else '':
    T = Tree(v, f[lab == f'Eye.{s}']); g = f[lab == f'Lid.{s}']; BA = np.array([(a, c, 6 - a - c) for a in range(1, 5) for c in range(1, 6 - a)]) / 6; p = np.einsum('sk,fkc->fsc', BA, v[g]); fn = un(np.cross(v[g[:, 1]] - v[g[:, 0]], v[g[:, 2]] - v[g[:, 0]])); band = np.arange(len(g)) // 40; w = band[:, None].repeat(len(BA), 1)
    t = T.ray((p + fn[:, None] * 1e-5).reshape(-1, 3), np.repeat(fn, len(BA), 0), .004)[0]; k = np.isfinite(t) & (w.ravel() > 0); t2 = T.ray(p.reshape(-1, 3), (0, -1, 0), .02)[0]; k2 = np.isfinite(t2) & (w.ravel() > 0); m = np.isfinite(T.ray(p.reshape(-1, 3), (0, 1, 0), .02)[0]); dd = T.near(p.reshape(-1, 3), .05)[0]; print(f'Lid.{s}: samples with the eyeball before them along the normal {int(k.sum())}, seen from the front {int(k2.sum())} of {k.size}; lid over the eyeball {int(m.sum())} samples, nearest {dd[m].min() * 1e3 if m.any() else -1:.2f} mm')
