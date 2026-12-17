import numpy as np
from PIL import Image
from scipy import ndimage

W = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/reviews/heads_20261212_r2/work_r2/'
BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/rob_monk_hood/'
A = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/head/'
C = A + 'tier_c/'


def lum(p):
    return ndimage.gaussian_filter(np.asarray(Image.open(p).convert('L')).astype(float), 1.5)


imgs = {'clay': lum(BASE + '01_front.png'), 'A': lum(A + '01_front.png'), 'C': lum(C + '01_front.png')}


def argmin_box(L, x0, x1, y0, y1):
    sub = L[y0:y1, x0:x1]
    yy, xx = np.unravel_index(np.argmin(sub), sub.shape)
    return x0 + xx, y0 + yy


for k, L in imgs.items():
    lip_rows = L[615:675, 605:650].mean(axis=1)
    lip = 615 + int(np.argmin(lip_rows))
    nl = argmin_box(L, 595, 625, 570, 612)
    nr = argmin_box(L, 628, 662, 570, 612)
    el = argmin_box(L, 540, 595, 480, 515)
    er = argmin_box(L, 665, 715, 480, 515)
    # mouth corners: columns where the dark seam fades along lip row
    print(f'{k}: lip seam row {lip}; nostrils {nl} {nr}; eye darkest L {el} R {er}')

# side-by-side crops of features (clay | A | C), 3x zoom
boxes = {'eyes': (530, 465, 725, 530), 'nose': (580, 540, 680, 620), 'mouth': (580, 615, 680, 675)}
for name, box in boxes.items():
    tiles = []
    for p in (BASE + '01_front.png', A + '01_front.png', C + '01_front.png'):
        im = Image.open(p).convert('RGB').crop(box)
        im = im.resize((im.width * 3, im.height * 3), Image.NEAREST)
        a = np.asarray(im).copy()
        for gy in range(0, a.shape[0], 30):
            a[gy, :] = [0, 200, 255]
        tiles.append(a)
    Image.fromarray(np.concatenate(tiles, axis=0)).save(W + f'feat_{name}.png')
