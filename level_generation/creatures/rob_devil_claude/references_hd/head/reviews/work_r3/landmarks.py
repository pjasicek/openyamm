import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_devil_claude/references_hd/head/'
for n in ['01_front', '00_three_quarter', '03_left', '04_right']:
    a = np.array(Image.open(ROOT + n + '.png')).astype(int)
    al, r, g, b = a[..., 3], a[..., 0], a[..., 1], a[..., 2]
    teeth = (al > 250) & (r > 140) & (g > 130) & (b > 100) & (abs(r - g) < 40)
    teeth[:600] = False
    teeth[800:] = False
    ty, tx = np.nonzero(teeth)
    eye = (al > 200) & (r > 200) & (g > 170) & (b < 120)
    ey, ex = np.nonzero(eye)
    crown = np.nonzero((al > 128) & (r > 120) & (g < 100))[0].min()
    sil = al > 128
    res = {'crown': crown, 'eye': int(ey.mean()), 'teeth': int(ty.mean()) if len(ty) else None, 'teeth_n': len(ty)}
    if n == '03_left':
        xs = [np.nonzero(sil[y])[0].min() for y in range(560, 760)]
        res['nose_tip_y'] = 560 + int(np.argmin(xs))
        xs2 = [np.nonzero(sil[y])[0].min() for y in range(780, 960)]
        res['chin_y'] = 780 + int(np.argmin(xs2))
    if n == '04_right':
        xs = [np.nonzero(sil[y])[0].max() for y in range(520, 720)]
        res['nose_tip_y'] = 520 + int(np.argmax(xs))
        xs2 = [np.nonzero(sil[y])[0].max() for y in range(740, 920)]
        res['chin_y'] = 740 + int(np.argmax(xs2))
    e = res['eye'] - crown
    res['teeth_rel'] = round((res['teeth'] - crown) / e, 3) if res['teeth'] else None
    if 'chin_y' in res:
        res['chin_rel'] = round((res['chin_y'] - crown) / e, 3)
        res['nose_rel'] = round((res['nose_tip_y'] - crown) / e, 3)
    print(n, res)
