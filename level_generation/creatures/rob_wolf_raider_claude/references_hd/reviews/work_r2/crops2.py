from PIL import Image

root = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_wolf_raider_claude/references_hd/'
out = root + 'reviews/work_r2/'
jobs = [
    ('03_left', (560, 130, 960, 480), 'shoulder_03'),
    ('04_right', (540, 130, 940, 480), 'shoulder_04'),
]
for name, box, tag in jobs:
    im = Image.open(root + name + '.png').convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    c = bg.crop(box)
    c = c.resize((c.width * 2, c.height * 2), Image.LANCZOS)
    c.convert('RGB').save(out + 'crop_' + tag + '.png')
# mirror of 04 next to 03 for side comparison
a = Image.open(root + '03_left.png').convert('RGBA')
b = Image.open(root + '04_right.png').convert('RGBA').transpose(Image.FLIP_LEFT_RIGHT)
sheet = Image.new('RGBA', (a.width * 2, a.height), (128, 128, 128, 255))
sa = Image.new('RGBA', a.size, (128, 128, 128, 255)); sa.alpha_composite(a)
sb = Image.new('RGBA', b.size, (128, 128, 128, 255)); sb.alpha_composite(b)
sheet.paste(sa, (0, 0)); sheet.paste(sb, (a.width, 0))
sheet.convert('RGB').resize((a.width, a.height // 2)).save(out + 'left_vs_mirrored_right.png')
