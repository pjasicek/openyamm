from PIL import Image

W = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/references_hd/reviews/work_r3/'
H = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/references_hd/'
N = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native/xm1076/'


def crop(src, box, name, scale=1.0):
    im = Image.open(src).convert('RGBA')
    bg = Image.new('RGBA', im.size, (190, 190, 190, 255))
    bg.alpha_composite(im)
    c = bg.crop(box)
    if scale != 1.0:
        c = c.resize((int(c.width * scale), int(c.height * scale)), Image.LANCZOS)
    c.convert('RGB').save(W + name)


# hands (front)
crop(H + '01_front.png', (300, 520, 640, 780), 'h01_r.png', 2)
crop(H + '01_front.png', (900, 520, 1240, 780), 'h01_l.png', 2)
crop(H + '01_front.png', (420, 820, 1120, 990), 'f01.png', 1.5)
crop(H + '00_three_quarter.png', (400, 540, 640, 800), 'h00_r.png', 2)
crop(H + '00_three_quarter.png', (1000, 540, 1240, 800), 'h00_l.png', 2)
crop(H + '03_left.png', (400, 560, 760, 820), 'h03.png', 2)
crop(H + '04_right.png', (740, 560, 1160, 800), 'h04.png', 2)
crop(H + '01_front.png', (600, 220, 940, 470), 'head01.png', 2)
# native attack frames upscaled
a = Image.open(N + 'attack_front.png').convert('RGBA')
bg = Image.new('RGBA', a.size, (190, 190, 190, 255))
bg.alpha_composite(a)
w = a.width // 9
for i in (2, 5):
    c = bg.crop((i * w, 0, (i + 1) * w, a.height))
    c.resize((c.width * 4, c.height * 4), Image.NEAREST).convert('RGB').save(W + f'native_att{i}.png')
