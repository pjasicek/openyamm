from PIL import Image

root = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_wolf_raider_claude/references_hd/'
out = root + 'reviews/work_r2/'
jobs = [
    ('03_left', (520, 250, 1000, 600), 'arms_03'),
    ('04_right', (520, 250, 1000, 600), 'arms_04'),
    ('01_front', (500, 280, 1040, 560), 'hands_01'),
    ('00_three_quarter', (520, 280, 960, 560), 'hands_00'),
    ('01_front', (520, 0, 1020, 160), 'top_01'),
]
for name, box, tag in jobs:
    im = Image.open(root + name + '.png').convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    c = bg.crop(box)
    c = c.resize((c.width * 2, c.height * 2), Image.LANCZOS)
    c.convert('RGB').save(out + 'crop_' + tag + '.png')
