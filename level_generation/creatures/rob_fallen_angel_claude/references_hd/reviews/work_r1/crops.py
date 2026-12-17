from PIL import Image

HD = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fallen_angel_claude/references_hd/'
WORK = HD + 'reviews/work_r1/'


def on_grey(path):
    im = Image.open(path).convert('RGBA')
    bg = Image.new('RGBA', im.size, (90, 90, 90, 255))
    bg.alpha_composite(im)
    return bg.convert('RGB')


crops = [
    ('00_three_quarter', (560, 100, 960, 480), 'c00_upper'),
    ('00_three_quarter', (460, 480, 980, 990), 'c00_lower'),
    ('00_three_quarter', (760, 330, 900, 480), 'c00_patch'),
    ('01_front', (580, 160, 960, 480), 'c01_upper'),
    ('01_front', (480, 480, 1060, 1000), 'c01_lower'),
    ('02_back', (500, 60, 1040, 640), 'c02_upper'),
    ('03_left', (580, 100, 900, 640), 'c03_upper'),
    ('04_right', (680, 100, 980, 700), 'c04_upper'),
    ('04_right', (680, 600, 980, 980), 'c04_lower'),
    ('03_left', (560, 600, 860, 990), 'c03_lower'),
]
for v, box, name in crops:
    img = on_grey(HD + v + '.png').crop(box)
    img = img.resize((img.width * 2, img.height * 2), Image.LANCZOS) if img.width < 400 else img
    img.save(WORK + name + '.png')
