"""Fit each part image onto the matching unconformed body view (scale + shift by alpha-edge chamfer on
part colour regions), report scale, and save overlays (part outline drawn over the body master)."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

R = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_zombie_claude/references_hd/'
W = R + 'reviews/work_r3/'


def load(p):
    return np.array(Image.open(p).convert('RGBA'))


# same-view check: unconformed vs conformed alignment
for n in ['01_front', '02_back', '03_left', '04_right']:
    u = load(R + 'unconformed/' + n + '.png').astype(int)
    c = load(R + n + '.png').astype(int)
    m = np.array(Image.open(R + 'raw/conform_part_mask_' + n + '.png').convert('L')) < 128
    both = m & (u[..., 3] > 250) & (c[..., 3] > 250)
    d = np.abs(u[..., :3] - c[..., :3]).mean(axis=2)[both]
    print(n, 'unconformed vs conformed outside mask: mean diff', round(d.mean(), 2), 'px', both.sum())

# part list: (part file, body view, unconformed path or master)
pairs = [
    ('part_shirt/00_three_quarter.png', '00_three_quarter.png'),
    ('part_shirt/01_front.png', 'unconformed/01_front.png'),
    ('part_shirt/02_back.png', 'unconformed/02_back.png'),
    ('part_helmet/00_three_quarter.png', '00_three_quarter.png'),
    ('part_helmet/01_front.png', 'unconformed/01_front.png'),
    ('part_helmet/03_left.png', 'unconformed/03_left.png'),
    ('part_boot/00_three_quarter.png', '00_three_quarter.png'),
    ('part_boot/01_front.png', 'unconformed/01_front.png'),
    ('part_boot/03_left.png', 'unconformed/03_left.png'),
]

for part, body in pairs:
    p = load(R + part)
    b = load(R + body)
    pa = p[..., 3] > 128
    ys, xs = np.nonzero(pa)
    print(f'{part:34s} on {body:26s} part bbox x{xs.min()}-{xs.max()} y{ys.min()}-{ys.max()} '
          f'w{xs.max() - xs.min()} h{ys.max() - ys.min()}')
    # overlay as-is: body at 60 % + part outline in cyan
    bg = Image.new('RGBA', (1024, 1536), (128, 128, 128, 255))
    bg.alpha_composite(Image.fromarray(b))
    edge = pa ^ ndimage.binary_erosion(pa, iterations=3)
    arr = np.array(bg)
    arr[edge] = (0, 255, 255, 255)
    Image.fromarray(arr).convert('RGB').resize((512, 768)).save(
        W + 'asis_' + part.replace('/', '_'))
