import sys
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native/'
OUT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_outlaw_claude/references_hd/nocloak_reviews/work_r2/'

for s in ('xm1208', 'xm1209'):
    im = Image.open(ROOT + s + '/standing_views.png').convert('RGBA')
    w, h = im.size
    print(s, im.size)
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    # top half (head to belt), upscale x3
    top = bg.crop((0, 0, w, h // 2)).resize((w * 2, h), Image.NEAREST)
    top.save(OUT + s + '_top_x2.png')
    bot = bg.crop((0, h // 2 - 40, w, h)).resize((w * 2, (h - h // 2 + 40) * 2), Image.NEAREST)
    bot.save(OUT + s + '_bot_x2.png')
