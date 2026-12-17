import numpy as np
from PIL import Image

P = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_angel_claude/references_hd/'
B = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m150_claude/references_hd/v2/'
HB = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/mm7_m150_v2/'
W = P + 'reviews/work_r2/'


def flat(path, bg=(128, 128, 128)):
    im = Image.open(path).convert('RGBA')
    g = Image.new('RGBA', im.size, bg + (255,))
    g.alpha_composite(im)
    return g.convert('RGB')


def pair(name, view, box, scale=2, base=B, new=P):
    a = flat(new + view + '.png').crop(box)
    b = flat(base + view + '.png').crop(box)
    w, h = a.size
    a = a.resize((w * scale, h * scale), Image.LANCZOS)
    b = b.resize((w * scale, h * scale), Image.LANCZOS)
    out = Image.new('RGB', (w * scale * 2 + 10, h * scale), (0, 0, 0))
    out.paste(b, (0, 0))
    out.paste(a, (w * scale + 10, 0))
    out.save(W + name + '.png')


pair('c02_head', '02_back', (640, 40, 900, 260), 3)
pair('c01_head', '01_front', (660, 40, 880, 220), 3)
pair('c01_hands', '01_front', (420, 440, 1100, 600), 2)
pair('c02_hands', '02_back', (420, 440, 1100, 600), 2)
pair('c03_feet', '03_left', (500, 650, 800, 1000), 2)
pair('c04_feet', '04_right', (700, 650, 1000, 1000), 2)
pair('c03_head', '03_left', (540, 40, 780, 260), 3)
pair('c04_head', '04_right', (700, 40, 940, 260), 3)
pair('c03_hand', '03_left', (700, 350, 850, 650), 2)
pair('c04_hand', '04_right', (690, 350, 850, 650), 2)
pair('c00_hands', '00_three_quarter', (400, 340, 1080, 600), 2)
pair('c00_head', '00_three_quarter', (640, 60, 860, 240), 3)

# head landmark blend: 50/50 of base and new, front and left
for v in ['01_front', '03_left', '02_back']:
    a = np.array(flat(P + 'head/' + v + '.png')).astype(float)
    b = np.array(flat(HB + v + '.png')).astype(float)
    # edges of each to compare feature placement
    out = Image.new('RGB', (1254 * 3, 1254))
    out.paste(Image.fromarray(b.astype(np.uint8)), (0, 0))
    out.paste(Image.fromarray(((a + b) / 2).astype(np.uint8)), (1254, 0))
    out.paste(Image.fromarray(a.astype(np.uint8)), (2508, 0))
    out = out.resize((1254 * 3 // 2, 1254 // 2), Image.LANCZOS)
    out.save(W + 'head_blend_' + v + '.png')
