import numpy as np
from PIL import Image

HEAD = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head'
M = np.asarray(Image.open(f'{HEAD}/01_front.png').convert('RGBA')).astype(int)
R = np.asarray(Image.open(f'{HEAD}/input_renders/01_front.png').convert('RGBA')).astype(int)
for y in range(420, 460, 4):
    row = []
    for x in range(340, 400, 6):
        row.append('%3d/%3d,%3d' % (M[y, x, 3], R[y, x, 3], M[y, x, :3].mean()))
    print(y, ' '.join(row))

# Look for near-white / near-grey flat pixels inside the alpha (background leak)
for v in ['01_front', '00_three_quarter', '03_left', '02_back', '04_right']:
    M = np.asarray(Image.open(f'{HEAD}/{v}.png').convert('RGBA')).astype(int)
    a = M[..., 3]
    rgb = M[..., :3]
    mx = rgb.max(axis=2)
    mn = rgb.min(axis=2)
    white = (a == 255) & (mn > 235)
    grey = (a == 255) & (mx - mn < 6) & (mx > 90) & (mx < 200)
    print(v, 'opaque near-white px', int(white.sum()), 'opaque flat grey px', int(grey.sum()))
    ys, xs = np.nonzero(white)
    if len(xs):
        print('   white bbox x %d-%d y %d-%d' % (xs.min(), xs.max(), ys.min(), ys.max()))
    # semi-alpha pixel colour: premultiplied-dark?
    semi = (a > 0) & (a < 255)
    print('   semi px mean lum %.1f vs opaque mean lum %.1f' % (rgb[semi].mean(), rgb[a == 255].mean()))
