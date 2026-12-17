import numpy as np
from PIL import Image, ImageFilter

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
BASE = ROOT + 'rise_of_baa/work_l1/head_bases/rob_monk_hood/'
SETS = {'A': ROOT + 'rob_monk_claude/references_hd/head/',
        'C': ROOT + 'rob_monk_claude/references_hd/head/tier_c/'}
WORK = ROOT + 'rob_monk_claude/references_hd/reviews/heads_20261212_r2/work_r3/'
VIEWS = ['01_front', '02_back', '03_left', '04_right']

for v in VIEWS:
    b = Image.open(BASE + v + '.png').convert('RGBA')
    bl = np.array(b.convert('L')).astype(float)
    ed = np.array(b.convert('L').filter(ImageFilter.FIND_EDGES)).astype(float)
    ba = np.array(b)[..., 3]
    ed[ba < 128] = 0
    edm = ed > 25
    for s, p in SETS.items():
        a = np.array(Image.open(p + v + '.png').convert('RGBA'))
        rgb = a[..., :3].copy()
        rgb[a[..., 3] < 128] = (40, 40, 40)
        o = rgb.copy()
        o[edm] = (0, 255, 0)
        Image.fromarray(o).save(WORK + 'edges_%s_%s.png' % (s, v))
        # opaque near-black map
        lum = a[..., :3].astype(float).mean(axis=2)
        m = np.zeros_like(rgb)
        m[a[..., 3] >= 128] = (80, 80, 80)
        m[(a[..., 3] >= 128) & (lum < 12)] = (255, 0, 255)
        Image.fromarray(m).save(WORK + 'black_%s_%s.png' % (s, v))

# front face crops, side by side base | A | C, with grid
crops = []
box = (440, 400, 820, 800)
for path in [BASE + '01_front.png', SETS['A'] + '01_front.png', SETS['C'] + '01_front.png']:
    im = Image.open(path).convert('RGBA')
    bg = Image.new('RGBA', im.size, (60, 60, 60, 255))
    bg.alpha_composite(im)
    c = np.array(bg.crop(box).convert('RGB'))
    for y in range(0, c.shape[0], 20):
        c[y, :] = (c[y, :] * 0.5 + np.array([0, 200, 255]) * 0.5).astype(np.uint8)
    for x in range(0, c.shape[1], 20):
        c[:, x] = (c[:, x] * 0.5 + np.array([0, 200, 255]) * 0.5).astype(np.uint8)
    crops.append(Image.fromarray(c).resize((c.shape[1] * 2, c.shape[0] * 2), Image.NEAREST))
w = sum(c.width for c in crops)
sheet = Image.new('RGB', (w, crops[0].height))
x = 0
for c in crops:
    sheet.paste(c, (x, 0))
    x += c.width
sheet.save(WORK + 'face_grid.png')

# blend base and painted front 50/50
for s in SETS:
    b = Image.open(BASE + '01_front.png').convert('RGB')
    a = Image.open(SETS[s] + '01_front.png').convert('RGB')
    Image.blend(b, a, 0.5).crop(box).resize((760, 800)).save(WORK + 'blend_front_%s.png' % s)
