from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
NEW = ROOT + 'rob_blooddrinker_claude/references_hd/'
WORK = NEW + 'reviews/work_r1/'


def on_grey(path):
    im = Image.open(path).convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    return Image.alpha_composite(bg, im)


def save(name, im, box, scale=1):
    c = im.crop(box)
    if scale != 1:
        c = c.resize((c.width * scale, c.height * scale), Image.LANCZOS)
    c.convert('RGB').save(WORK + name)


back = on_grey(NEW + '02_back.png')
save('crop_back_vest.png', back, (250, 180, 780, 600))
front = on_grey(NEW + '01_front.png')
save('crop_front_hands.png', front, (0, 580, 1024, 880))
save('crop_front_head.png', front, (380, 30, 650, 330), 2)
tq = on_grey(NEW + '00_three_quarter.png')
save('crop_tq_hands.png', tq, (0, 580, 1024, 850))
save('crop_feet_front.png', front, (180, 1320, 860, 1536))

# overlay sheet
ims = [Image.open(WORK + f'overlay_{v}.png').resize((341, 512)) for v in
       ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']]
sheet = Image.new('RGB', (341 * 5, 512))
for i, o in enumerate(ims):
    sheet.paste(o, (341 * i, 0))
sheet.save(WORK + 'overlay_sheet.png')
