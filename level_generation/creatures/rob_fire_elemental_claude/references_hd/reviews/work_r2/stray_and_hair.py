import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fire_elemental_claude/references_hd'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
TIERS = {'A': ROOT, 'B': ROOT + '/tier_b', 'C': ROOT + '/tier_c'}
OUT = ROOT + '/reviews/work_r2'

for tier, d in TIERS.items():
    for v in VIEWS:
        a = np.array(Image.open(f'{d}/{v}.png').convert('RGBA')).astype(np.int32)
        al = a[..., 3]
        solid = al >= 128
        lab, n = ndimage.label(solid)
        sizes = ndimage.sum(solid, lab, range(1, n + 1))
        main = lab == (int(np.argmax(sizes)) + 1)
        near = ndimage.binary_dilation(main, iterations=8)
        stray = (al > 0) & ~near
        stray_vis = stray & (al >= 16)
        print(f'{tier} {v}: stray px {int(stray.sum())}, alpha>=16 {int(stray_vis.sum())}, '
              f'alpha>=64 {int((stray & (al >= 64)).sum())}, max stray alpha {int(al[stray].max()) if stray.any() else 0}')
        # visualise stray alpha amplified on grey
        vis = np.full(al.shape + (3,), 128, np.uint8)
        vis[main] = (60, 60, 60)
        amp = np.clip(al * 8, 0, 255)
        vis[stray] = np.stack([amp[stray], np.zeros_like(amp[stray]), np.zeros_like(amp[stray])], axis=1)
        Image.fromarray(vis).resize((512, 768)).save(f'{OUT}/stray_{tier}_{v}.png')

# hair lateral lean in front/back: centroid of hair pixels above the head top vs neck x
for tier, d in TIERS.items():
    for v in ['01_front', '02_back']:
        a = np.array(Image.open(f'{d}/{v}.png').convert('RGBA')).astype(np.int32)
        al = a[..., 3]
        solid = al >= 128
        rows = []
        for y in range(0, 300, 30):
            xs = np.nonzero(solid[y])[0]
            if len(xs):
                rows.append((y, int(xs.min()), int(xs.max()), int(xs.mean())))
        ys, xs = np.nonzero(solid[600:900])
        body_cx = float(xs.mean())
        print(tier, v, 'body cx', round(body_cx), 'hair rows (y, xmin, xmax, xmean):', rows)
