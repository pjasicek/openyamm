from PIL import Image, ImageDraw

base = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/references_hd/'
work = base + 'reviews/work_r2/'
for n, tips in (('03_left', [52, 188, 457, 640, 902, 1002, 1193, 1341, 1484]),
                ('04_right', [43, 137, 333, 467, 733, 1046, 1359, 1485])):
    im = Image.open(base + n + '.png').convert('RGBA')
    bg = Image.new('RGBA', im.size, (210, 210, 210, 255))
    bg.alpha_composite(im)
    d = ImageDraw.Draw(bg)
    for i, x in enumerate(tips):
        d.text((x - 4, 985), str(i + 1), fill=(255, 0, 0, 255))
        d.line([(x, 960), (x, 1000)], fill=(255, 0, 0, 255), width=3)
    bg.convert('RGB').save(work + 'tips_' + n + '.png')
