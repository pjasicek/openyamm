from PIL import Image

W = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_cerberus_claude/references_hd/reviews/work_r1/'
crops = {
    '00_three_quarter': (40, 20, 560, 460),
    '01_front': (500, 0, 1040, 420),
    '02_back': (580, 20, 960, 330),
    '03_left': (0, 60, 520, 440),
    '04_right': (1100, 100, 1536, 460),
}
for v, box in crops.items():
    for kind in ('grey', 'base_grey'):
        im = Image.open(W + v + '_' + kind + '.png').crop(box)
        im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
        im.save(W + 'head_' + v + '_' + kind + '.png')
# feet / claws
for v, box in {'01_front': (490, 780, 1050, 1010), '03_left': (200, 780, 1300, 960)}.items():
    Image.open(W + v + '_grey.png').crop(box).save(W + 'feet_' + v + '.png')
