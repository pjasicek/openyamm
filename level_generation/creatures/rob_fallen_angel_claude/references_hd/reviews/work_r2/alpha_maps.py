import numpy as np
from PIL import Image
from scipy import ndimage

NEW = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fallen_angel_claude/references_hd/'
BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m150_claude/references_hd/'
OUT = NEW + 'reviews/work_r2/'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']

for v in VIEWS:
    a = np.array(Image.open(NEW + v + '.png').convert('RGBA'))
    al = a[..., 3]
    # alpha visualised: 0 black, semi red-scaled, 255 white
    vis = np.zeros(al.shape + (3,), np.uint8)
    vis[al == 255] = (255, 255, 255)
    semi = (al > 0) & (al < 255)
    vis[semi, 0] = 80 + (al[semi].astype(int) * 175 // 255)
    # far semi: semi pixels > 12 px from solid fg
    solid = al >= 200
    dist = ndimage.distance_transform_edt(~solid)
    far = (al > 0) & (dist > 12)
    vis[far] = (0, 255, 0)
    Image.fromarray(vis).save(OUT + 'alpha_' + v + '.png')
    hist = np.histogram(al[al > 0], bins=[1, 16, 64, 128, 200, 255, 256])[0]
    print(v, 'far_semi_px', int(far.sum()), 'far max alpha', int(al[far].max()) if far.any() else 0,
          'hist', hist.tolist())
    # composite over magenta
    rgb = a[..., :3].astype(float)
    alf = al[..., None] / 255.0
    comp = rgb * alf + np.array([255, 0, 255]) * (1 - alf)
    Image.fromarray(comp.astype(np.uint8)).save(OUT + 'mag_' + v + '.png')
    # overlay vs base: base outline red, new green
    b = np.array(Image.open(BASE + v + '.png').convert('RGBA'))[..., 3] >= 128
    n = al >= 128
    ov = np.zeros(al.shape + (3,), np.uint8)
    ov[b & n] = (128, 128, 128)
    ov[b & ~n] = (255, 0, 0)
    ov[n & ~b] = (0, 255, 0)
    Image.fromarray(ov).save(OUT + 'overlay_' + v + '.png')
    # edges per side: how many alpha>=128 px on the canvas border
    print('   border px L/R/T/B', int(n[:, 0].sum()), int(n[:, -1].sum()), int(n[0].sum()), int(n[-1].sum()),
          ' base', int(b[:, 0].sum()), int(b[:, -1].sum()), int(b[0].sum()), int(b[-1].sum()))
