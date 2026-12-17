import sys
from PIL import Image, ImageDraw

HEAD = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head'
OUT = HEAD + '/reviews/work_r3'

# name, view, box (x0,y0,x1,y1), scale
JOBS = [
    ('front_hornbase', '01_front', (340, 420, 680, 620), 3),
    ('front_eyes', '01_front', (420, 490, 610, 700), 4),
    ('front_chin', '01_front', (380, 640, 650, 790), 3),
    ('front_ears', '01_front', (300, 560, 720, 720), 2),
    ('front_crest', '01_front', (360, 370, 680, 540), 2),
    ('tq_face', '00_three_quarter', (480, 500, 780, 790), 3),
    ('tq_hornbase', '00_three_quarter', (520, 440, 800, 620), 3),
    ('right_patch', '04_right', (560, 440, 760, 700), 4),
    ('right_face', '04_right', (440, 540, 760, 790), 3),
    ('left_face', '03_left', (270, 540, 590, 790), 3),
    ('back_low', '02_back', (300, 560, 730, 790), 2),
    ('back_crest', '02_back', (330, 370, 700, 560), 2),
]


def comp(im):
    bg = Image.new('RGBA', im.size, (110, 110, 110, 255))
    bg.alpha_composite(im)
    return bg.convert('RGB')


for name, view, box, s in JOBS:
    m = Image.open(f'{HEAD}/{view}.png').convert('RGBA').crop(box)
    r = Image.open(f'{HEAD}/input_renders/{view}.png').convert('RGBA').crop(box)
    w, h = m.size
    m = comp(m).resize((w * s, h * s), Image.NEAREST)
    r = comp(r).resize((w * s, h * s), Image.NEAREST)
    sheet = Image.new('RGB', (w * s * 2 + 10, h * s), (255, 255, 255))
    sheet.paste(r, (0, 0))
    sheet.paste(m, (w * s + 10, 0))
    sheet.save(f'{OUT}/crop_{name}.png')
    print(name, sheet.size)
