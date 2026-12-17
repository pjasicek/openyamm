from PIL import Image

D = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_blooddrinker_claude/references_hd/'
WORK = D + 'reviews/work_r1/'


def on_grey(path):
    im = Image.open(path).convert('RGBA')
    return Image.alpha_composite(Image.new('RGBA', im.size, (128, 128, 128, 255)), im)


r = on_grey(D + '04_right.png')
r.crop((380, 1000, 780, 1400)).convert('RGB').save(WORK + 'crop_right_legs.png')
r.crop((380, 580, 860, 840)).convert('RGB').save(WORK + 'crop_right_hands.png')
l = on_grey(D + '03_left.png')
l.crop((280, 40, 800, 600)).convert('RGB').save(WORK + 'crop_left_upper.png')
