from PIL import Image

W = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fallen_angel_claude/references_hd/reviews/work_r2/'
JOBS = [
    ('mag_00_three_quarter.png', (470, 480, 980, 1000), 'z00_lower.png'),
    ('overlay_00_three_quarter.png', (470, 480, 980, 1000), 'z00_lower_ov.png'),
    ('mag_00_three_quarter.png', (600, 90, 960, 470), 'z00_head.png'),
    ('mag_01_front.png', (480, 480, 1060, 640), 'z01_hands.png'),
    ('mag_02_back.png', (480, 360, 1060, 660), 'z02_arms.png'),
    ('overlay_02_back.png', (480, 360, 1060, 660), 'z02_arms_ov.png'),
    ('mag_04_right.png', (680, 480, 960, 980), 'z04_lower.png'),
    ('mag_03_left.png', (560, 480, 880, 990), 'z03_lower.png'),
]
for src, box, out in JOBS:
    im = Image.open(W + src).crop(box)
    if im.width < 700:
        im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
    im.save(W + out)
