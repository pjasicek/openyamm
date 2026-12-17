from PIL import Image

work = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_bear_claude/references_hd/reviews/work_r1/'
jobs = [
    ('01_front', 'paw_imgleft', (570, 800, 730, 900)),
    ('01_front', 'paw_imgright', (805, 800, 965, 900)),
    ('02_back', 'pawsz', (540, 760, 1000, 880)),
    ('03_left', 'pawsz', (410, 770, 720, 870)),
    ('04_right', 'pawsz', (760, 800, 1000, 910)),
]
for n, tag, box in jobs:
    im = Image.open(work + n + '_grey.png')
    c = im.crop(box)
    s = 4 if c.width < 200 else 2
    c = c.resize((c.width * s, c.height * s), Image.LANCZOS)
    c.save(work + 'z_' + n + '_' + tag + '.png')
