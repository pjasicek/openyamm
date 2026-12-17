import numpy as np
from PIL import Image
from scipy import ndimage

HEAD = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head'
BODY = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd'

for view in ['01_front', '00_three_quarter', '03_left', '04_right', '02_back']:
    M = np.asarray(Image.open(f'{HEAD}/{view}.png').convert('RGBA')).astype(np.int32)
    a = M[..., 3]
    mask = a > 0
    lab, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    main = np.argmax(sizes) + 1
    dist = ndimage.distance_transform_edt(lab != main)
    far = []
    maxa = []
    for i in range(1, n + 1):
        if i == main:
            continue
        sel = lab == i
        far.append(dist[sel].min())
        maxa.append(a[sel].max())
    far = np.array(far)
    maxa = np.array(maxa)
    print('%-17s comps %d; small comps with gap >2px from main: %d (opaque ones: %d); max gap %.1f' %
          (view, n - 1, int((far > 2).sum()), int(((far > 2) & (maxa == 255)).sum()), far.max() if len(far) else 0))
    # yellow/gold outside the eye fire: candidate earrings
    r, g, b = M[..., 0], M[..., 1], M[..., 2]
    gold = (a > 128) & (r > 150) & (g > 110) & (b < 90) & (r - g < 90)
    fire = (a > 128) & (r > 200) & (b < 120) & ((r - b) > 120)
    firezone = ndimage.binary_dilation(fire, iterations=25)
    stray_gold = gold & ~firezone
    ys, xs = np.nonzero(stray_gold)
    print('   gold px outside fire zone: %d' % stray_gold.sum(), ('bbox x %d-%d y %d-%d' % (xs.min(), xs.max(), ys.min(), ys.max())) if len(xs) else '')

# skin colour: median of red-dominant opaque px, head masters vs body masters
def skin_stats(path):
    M = np.asarray(Image.open(path).convert('RGBA')).astype(np.int32)
    r, g, b, a = M[..., 0], M[..., 1], M[..., 2], M[..., 3]
    s = (a > 200) & (r > 70) & (r > 1.8 * g) & (r > 1.8 * b) & (r < 250)
    return np.median(M[s][:, :3], axis=0), int(s.sum())

for p in [f'{HEAD}/01_front.png', f'{HEAD}/00_three_quarter.png', f'{HEAD}/04_right.png',
          f'{BODY}/01_front.png', f'{BODY}/00_three_quarter.png']:
    med, n = skin_stats(p)
    print('skin median', p.split('references_hd/')[1], med, n)
