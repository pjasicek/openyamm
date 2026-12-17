import numpy as np
from PIL import Image

W = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/reviews/heads_20261212_r2/work_r2/'
BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/rob_monk_hood/'
A = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/head/'
clay = np.asarray(Image.open(BASE + '01_front.png').convert('RGB')).astype(float)
a = np.asarray(Image.open(A + '01_front.png').convert('RGB')).astype(float)
# clay eye: edges of the socket; overlay clay gradient edges on A
g = clay.mean(axis=2)
gy, gx = np.gradient(g)
mag = np.hypot(gx, gy)
out = a.copy()
out[mag > 9] = [0, 255, 255]
for x in range(540, 725, 10):
    out[470:525, x] = [255, 0, 0]
for y in range(470, 525, 10):
    out[y, 540:725] = [255, 0, 0]
crop = out[465:530, 535:725].astype(np.uint8)
Image.fromarray(crop).resize((crop.shape[1] * 4, crop.shape[0] * 4), Image.NEAREST).save(W + 'eyes_A_on_clay.png')
# clay eye almonds: bright region inside socket. measure white-of-eye extents in A (sclera: bright, low sat)
for name, (x0, x1) in (('L', (545, 600)), ('R', (660, 720))):
    sub = a[485:512, x0:x1]
    s = sub.max(axis=2) - sub.min(axis=2)
    v = sub.mean(axis=2)
    dark = v < 70
    ys, xs = np.where(dark)
    print(name, 'A iris/dark centroid', x0 + xs.mean(), 485 + ys.mean())
    csub = mag[485:512, x0:x1]
    ys, xs = np.where(csub > 9)
    print(name, 'clay socket edge centroid', x0 + xs.mean(), 485 + ys.mean(), 'x range', x0 + xs.min(), x0 + xs.max())
