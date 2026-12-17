from PIL import Image

root = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/references_hd/'
work = root + 'reviews/work_r1/'
nat = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native/xm1076/'


def crop(src, box, out, scale=2):
    im = Image.open(src).convert('RGBA').crop(box)
    im = im.resize((im.width * scale, im.height * scale), Image.LANCZOS if scale < 3 else Image.NEAREST)
    bg = Image.new('RGBA', im.size, (150, 150, 150, 255))
    bg.alpha_composite(im)
    bg.convert('RGB').save(work + out)


crop(root + '01_front.png', (320, 520, 620, 800), 'f_hand_r.png')
crop(root + '01_front.png', (1000, 520, 1230, 800), 'f_hand_l.png')
crop(root + '01_front.png', (440, 780, 1100, 990), 'f_feet.png')
crop(root + '01_front.png', (580, 200, 960, 480), 'f_head.png')
crop(root + '00_three_quarter.png', (400, 520, 640, 800), 'tq_hand_r.png')
crop(root + '00_three_quarter.png', (1000, 520, 1230, 800), 'tq_hand_l.png')
crop(root + '03_left.png', (400, 560, 720, 830), 'l_hands.png')
crop(root + '04_right.png', (740, 560, 1150, 790), 'r_hands.png')
crop(nat + 'attack_front.png', (540, 0, 800, 273), 'nat_attack3.png', 3)
crop(nat + 'standing_views.png', (0, 0, 240, 266), 'nat_v0.png', 3)
crop(nat + 'standing_views.png', (470, 0, 720, 266), 'nat_v2.png', 3)
crop(nat + 'standing_views.png', (930, 0, 1171, 266), 'nat_v4.png', 3)
