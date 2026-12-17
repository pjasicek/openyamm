import numpy as np
from PIL import Image
from scipy import ndimage

W = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/reviews/heads_20261212_r2/work_r2/'
BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/rob_monk_hood/'
A = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/head/'
C = A + 'tier_c/'

b4 = np.asarray(Image.open(BASE + '01_front.png').convert('RGBA')).astype(np.int32)
b = b4[..., :3]
c = np.asarray(Image.open(C + '01_front.png').convert('RGB')).astype(np.int32)
warm = ((b[..., 0] - b[..., 2]) >= 2) & (b4[..., 3] > 200)
lab, n = ndimage.label(warm)
mask = lab == lab[560, 625]
mask = ndimage.binary_closing(mask, iterations=3)
np.save(W + 'claymask.npy', mask)
r, g, bl = c[..., 0], c[..., 1], c[..., 2]
gold = (r > 160) & (g > 110) & (bl < 100) & (g > 0.6 * r)
facey = (bl > 0.33 * r) & ~gold & (r > 25)
print('row | clayL clayR | goldL_inner goldR_inner | faceL faceR | face-outside-clay L R (px)')
for y in range(440, 760, 10):
    xs = np.where(mask[y])[0]
    gl = np.where(gold[y, 420:625])[0] + 420
    gr = np.where(gold[y, 625:830])[0] + 625
    gli = gl.max() if len(gl) else -1
    gri = gr.min() if len(gr) else -1
    fx = np.where(facey[y, 430:820])[0] + 430
    if len(xs) == 0:
        print(y, '| no clay mask |', gli, gri, '|', (fx.min(), fx.max()) if len(fx) else '-')
        continue
    cl, cr = xs.min(), xs.max()
    fl, fr = (fx.min(), fx.max()) if len(fx) else (-1, -1)
    print(y, '|', cl, cr, '|', gli, gri, '|', fl, fr, '|', cl - fl, fr - cr)
# overlay: clay mask outline in cyan onto C and A
for tag, d in (('A', A), ('C', C)):
    im = np.asarray(Image.open(d + '01_front.png').convert('RGB')).copy()
    edge = mask & ~ndimage.binary_erosion(mask, iterations=2)
    im[edge] = [0, 255, 255]
    Image.fromarray(im).crop((420, 400, 820, 800)).resize((800, 800), Image.NEAREST).save(W + f'crop_maskline_{tag}.png')
# face-paint outside clay mask: count px
outside = facey & ~ndimage.binary_dilation(mask, iterations=6)
roi = np.zeros_like(mask)
roi[420:760, 440:810] = True
o = outside & roi
print('C face-like px outside clay mask (+6px) in ROI:', o.sum())
vis = c.copy().astype(np.uint8)
vis[o] = [255, 0, 255]
Image.fromarray(vis).crop((420, 400, 820, 800)).resize((800, 800), Image.NEAREST).save(W + 'crop_outside_C.png')
