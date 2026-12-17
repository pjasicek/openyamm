"""Side-by-side crops (render | master) of key regions, enlarged, on grey (reviewer 1)."""
import sys
from pathlib import Path

from PIL import Image

HEAD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head')
OUT = HEAD / 'reviews/work_r1'

# name: (view, x0, y0, x1, y1, scale)
REGIONS = {
    'front_horn_hair_L': ('01_front', 330, 420, 480, 620, 3),
    'front_horn_hair_R': ('01_front', 540, 420, 690, 620, 3),
    'front_eyes': ('01_front', 400, 480, 640, 720, 2),
    'front_jaw': ('01_front', 380, 640, 650, 790, 2),
    'front_ears': ('01_front', 300, 560, 720, 720, 2),
    'back_ears_L': ('02_back', 300, 560, 440, 750, 3),
    'back_ears_R': ('02_back', 590, 560, 730, 750, 3),
    'back_hair': ('02_back', 330, 370, 700, 720, 1),
    'tq_face': ('00_three_quarter', 520, 500, 800, 790, 2),
    'tq_ear': ('00_three_quarter', 380, 540, 560, 740, 2),
    'right_face': ('04_right', 560, 520, 750, 790, 2),
    'right_ear': ('04_right', 440, 550, 600, 740, 2),
    'left_face': ('03_left', 274, 520, 464, 790, 2),
    'left_ear': ('03_left', 424, 550, 584, 740, 2),
    'right_horn_end': ('04_right', 600, 470, 730, 620, 3),
    'tq_horns_far': ('00_three_quarter', 700, 380, 830, 620, 2),
    'left_horn_end': ('03_left', 294, 470, 424, 620, 3),
}


def on_grey(im: Image.Image) -> Image.Image:
    bg = Image.new('RGBA', im.size, (110, 110, 110, 255))
    bg.alpha_composite(im)
    return bg.convert('RGB')


names = sys.argv[1:] or list(REGIONS)
for name in names:
    view, x0, y0, x1, y1, s = REGIONS[name]
    pair = []
    for src in (HEAD / 'input_renders' / f'{view}.png', HEAD / f'{view}.png'):
        im = Image.open(src).convert('RGBA').crop((x0, y0, x1, y1))
        im = im.resize((im.width * s, im.height * s), Image.NEAREST)
        pair.append(on_grey(im))
    w, h = pair[0].size
    sheet = Image.new('RGB', (w * 2 + 8, h), (255, 255, 255))
    sheet.paste(pair[0], (0, 0))
    sheet.paste(pair[1], (w + 8, 0))
    sheet.save(OUT / f'crop_{name}.png')
    print(name, sheet.size)
