import numpy as np
from PIL import Image, ImageFilter, ImageChops

PROJ = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_angel_claude/references_hd'
BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m150_claude/references_hd/v2'
HEAD = PROJ + '/head'
HEADBASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/mm7_m150_v2'
OUT = PROJ + '/reviews/work_r3'


def onGrey(path):
    im = Image.open(path).convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    return Image.alpha_composite(bg, im).convert('RGB')


def pair(name, newPath, basePath, box, scale=2):
    n = onGrey(newPath).crop(box)
    b = onGrey(basePath).crop(box)
    w, h = n.size
    n = n.resize((w * scale, h * scale), Image.LANCZOS)
    b = b.resize((w * scale, h * scale), Image.LANCZOS)
    out = Image.new('RGB', (w * scale * 2 + 10, h * scale), (40, 40, 40))
    out.paste(b, (0, 0))
    out.paste(n, (w * scale + 10, 0))
    out.save(OUT + '/' + name + '.png')


def edgeOverlay(name, newPath, basePath):
    n = onGrey(newPath).convert('L').filter(ImageFilter.FIND_EDGES)
    b = onGrey(basePath).convert('L').filter(ImageFilter.FIND_EDGES)
    na = np.array(n).astype(float)
    ba = np.array(b).astype(float)
    rgb = np.zeros(na.shape + (3,), np.uint8)
    rgb[..., 0] = np.clip(ba * 3, 0, 255)
    rgb[..., 1] = np.clip(na * 3, 0, 255)
    Image.fromarray(rgb).save(OUT + '/' + name + '.png')


# body crops: face, hands, feet in front view
pair('front_head', PROJ + '/01_front.png', BASE + '/01_front.png', (660, 40, 880, 240))
pair('front_hands_l', PROJ + '/01_front.png', BASE + '/01_front.png', (430, 470, 560, 600))
pair('front_hands_r', PROJ + '/01_front.png', BASE + '/01_front.png', (980, 470, 1110, 600))
pair('front_chest', PROJ + '/01_front.png', BASE + '/01_front.png', (590, 180, 950, 470), 1)
pair('front_feet', PROJ + '/01_front.png', BASE + '/01_front.png', (520, 680, 1010, 990), 1)
pair('tq_head', PROJ + '/00_three_quarter.png', BASE + '/00_three_quarter.png', (640, 60, 860, 240))
pair('tq_hands', PROJ + '/00_three_quarter.png', BASE + '/00_three_quarter.png', (400, 360, 1070, 600), 1)
pair('back_head', PROJ + '/02_back.png', BASE + '/02_back.png', (660, 50, 880, 240))
pair('left_head', PROJ + '/03_left.png', BASE + '/03_left.png', (540, 50, 760, 240))
pair('right_head', PROJ + '/04_right.png', BASE + '/04_right.png', (720, 60, 940, 240))
pair('left_hand', PROJ + '/03_left.png', BASE + '/03_left.png', (700, 480, 840, 640))
pair('right_hand', PROJ + '/04_right.png', BASE + '/04_right.png', (700, 480, 840, 620))
for v in ['01_front', '02_back', '03_left', '04_right']:
    edgeOverlay('edges_head_' + v, HEAD + '/' + v + '.png', HEADBASE + '/' + v + '.png')
pair('headpair_front', HEAD + '/01_front.png', HEADBASE + '/01_front.png', (250, 150, 1000, 900), 1)
pair('headpair_left', HEAD + '/03_left.png', HEADBASE + '/03_left.png', (150, 100, 1100, 1000), 1)
