import os
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_wolf_raider_claude/references_hd'
WORK = os.path.join(ROOT, 'reviews', 'work_r1')


def crop(name, box, out, scale=2):
    im = Image.open(os.path.join(ROOT, name + '.png')).convert('RGBA')
    bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    c = bg.crop(box)
    c = c.resize((c.width * scale, c.height * scale), Image.LANCZOS)
    c.convert('RGB').save(os.path.join(WORK, out))


# tops (helmet spikes) side by side
tops = Image.new('RGB', (5 * 300, 160), 'white')
for i, (n, cx) in enumerate([('00_three_quarter', 700), ('01_front', 765), ('02_back', 765), ('03_left', 815),
                             ('04_right', 660)]):
    im = Image.open(os.path.join(ROOT, n + '.png')).convert('RGBA')
    bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    tops.paste(bg.crop((cx - 150, 0, cx + 150, 160)).convert('RGB'), (i * 300, 0))
tops.save(os.path.join(WORK, 'tops.png'))

# hands / arms of the rider
crop('03_left', (560, 250, 960, 520), '03_left_arms.png')
crop('04_right', (560, 250, 960, 520), '04_right_arms.png')
crop('01_front', (520, 280, 900, 520), '01_front_hands.png')
crop('00_three_quarter', (540, 280, 920, 520), '00_tq_hands.png')
crop('02_back', (580, 280, 980, 520), '02_back_hands.png')
# bottoms (paws)
bots = Image.new('RGB', (1536, 5 * 90), 'white')
for i, n in enumerate(['00_three_quarter', '01_front', '02_back', '03_left', '04_right']):
    im = Image.open(os.path.join(ROOT, n + '.png')).convert('RGBA')
    bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    bots.paste(bg.crop((0, 934, 1536, 1024)).convert('RGB'), (0, i * 90))
bots.save(os.path.join(WORK, 'bottoms.png'))
