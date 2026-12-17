from PIL import Image

W = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/references_hd/reviews/work_r2/'
crops = {
    'c01_wingL': ('01_front_white', (240, 250, 620, 560)),
    'c01_head': ('01_front_grey', (600, 220, 940, 520)),
    'c01_handR': ('01_front_grey', (320, 560, 620, 780)),
    'c01_handL': ('01_front_grey', (1000, 560, 1260, 780)),
    'c01_feet': ('01_front_grey', (430, 840, 1110, 980)),
    'c02_white': ('02_back_white', (0, 0, 1536, 1024)),
    'c02_head': ('02_back_grey', (600, 220, 940, 520)),
    'c02_feet': ('02_back_grey', (430, 840, 1110, 1010)),
    'c03_hands': ('03_left_grey', (400, 560, 720, 820)),
    'c03_head': ('03_left_grey', (360, 230, 680, 480)),
    'c04_hands': ('04_right_grey', (740, 560, 1160, 800)),
    'c04_head': ('04_right_grey', (860, 230, 1140, 480)),
    'c00_hands': ('00_three_quarter_grey', (420, 540, 1230, 800)),
    'c00_head': ('00_three_quarter_grey', (690, 220, 990, 440)),
}
for name, (src, box) in crops.items():
    im = Image.open(W + src + '.png').crop(box)
    if name != 'c02_white':
        im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
    im.save(W + name + '.png')
