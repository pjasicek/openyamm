"""Reviewer 2: Maestro head crops (nearest neighbour) and master/input close-ups."""
from pathlib import Path
from PIL import Image

HEAD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_executioner_claude/references_hd/head')
NATIVE = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native/xm1024/stand')
OUT = HEAD / 'reviews' / 'work_r2'


def on_grey(im):
    im = im.convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    return bg.convert('RGB')


for name in ('xm1024sa0', 'xm1024sa1', 'xm1024sa2'):
    im = Image.open(NATIVE / f'{name}.png')
    print(name, im.size, im.mode)
    crop = im.crop((30, 25, 210, 145))
    crop = on_grey(crop) if crop.mode in ('RGBA', 'P', 'LA') else crop.convert('RGB')
    crop.resize((crop.width * 5, crop.height * 5), Image.NEAREST).save(OUT / f'maestro_{name}_x5.png')

# Close-ups of masters vs inputs side by side
boxes = {
    '01_front': [(380, 480, 680, 800)],
    '00_three_quarter': [(380, 480, 780, 800)],
    '03_left': [(270, 500, 600, 800)],
    '04_right': [(420, 470, 760, 800)],
    '02_back': [(290, 540, 730, 800)],
}
for view, bl in boxes.items():
    m = on_grey(Image.open(HEAD / f'{view}.png'))
    r = on_grey(Image.open(HEAD / 'input_renders' / f'{view}.png'))
    for i, b in enumerate(bl):
        a = m.crop(b)
        c = r.crop(b)
        w, h = a.size
        s = 2
        sheet = Image.new('RGB', (w * s * 2 + 10, h * s), (40, 40, 40))
        sheet.paste(c.resize((w * s, h * s), Image.NEAREST), (0, 0))
        sheet.paste(a.resize((w * s, h * s), Image.NEAREST), (w * s + 10, 0))
        sheet.save(OUT / f'close_{view}_{i}.png')
