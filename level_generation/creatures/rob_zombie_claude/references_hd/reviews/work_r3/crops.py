from PIL import Image

W = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_zombie_claude/references_hd/reviews/work_r3/'
B = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m438_claude/references_hd/'
R = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_zombie_claude/references_hd/'


def grey(path):
    im = Image.open(path).convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    return bg.convert('RGB')


def pair(name, box, out, scale=2):
    a = grey(R + name).crop(box)
    b = grey(B + name).crop(box)
    w, h = a.size
    sheet = Image.new('RGB', (w * 2 * scale + 10, h * scale), (255, 255, 255))
    sheet.paste(a.resize((w * scale, h * scale), Image.LANCZOS), (0, 0))
    sheet.paste(b.resize((w * scale, h * scale), Image.LANCZOS), (w * scale + 10, 0))
    sheet.save(W + out)


pair('03_left.png', (360, 20, 660, 260), 'crop_03_head.png')
pair('04_right.png', (380, 20, 680, 260), 'crop_04_head.png')
pair('01_front.png', (380, 20, 640, 300), 'crop_01_head.png')
pair('04_right.png', (380, 1040, 720, 1500), 'crop_04_legs.png', 1)
pair('03_left.png', (360, 1040, 700, 1500), 'crop_03_legs.png', 1)
pair('01_front.png', (560, 1040, 800, 1460), 'crop_01_boot.png', 1)
pair('02_back.png', (220, 1040, 440, 1470), 'crop_02_boot.png', 1)
