from PIL import Image

base = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_bear_claude/references_hd/reviews/work_r2/'
jobs = [
    ('02_back_grey.png', (530, 720, 1010, 900), 'c_back_paws.png'),
    ('01_front_grey.png', (450, 760, 1090, 910), 'c_front_paws.png'),
    ('01_front_grey.png', (600, 180, 940, 480), 'c_front_face.png'),
    ('03_left_grey.png', (400, 720, 1260, 880), 'c_left_paws.png'),
    ('04_right_grey.png', (210, 760, 1120, 920), 'c_right_paws.png'),
    ('00_three_quarter_grey.png', (250, 760, 1130, 930), 'c_tq_paws.png'),
    ('00_three_quarter_grey.png', (980, 180, 1290, 480), 'c_tq_face.png'),
    ('02_back_grey.png', (640, 140, 900, 520), 'c_back_rump.png'),
]
for src, box, dst in jobs:
    im = Image.open(base + src).crop(box)
    w, h = im.size
    s = 2 if w < 700 else 1
    im.resize((w * s, h * s), Image.LANCZOS).save(base + dst)
