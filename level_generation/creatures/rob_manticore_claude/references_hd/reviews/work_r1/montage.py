import sys
from PIL import Image

OUT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_manticore_claude/references_hd/reviews/work_r1'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
for t in ['A', 'B', 'C']:
    ims = [Image.open(f'{OUT}/ovl_{t}_{v}.png') for v in VIEWS]
    w, h = 768, 512
    sheet = Image.new('RGB', (w * 3, h * 2), (255, 255, 255))
    for i, im in enumerate(ims):
        sheet.paste(im.resize((w, h), Image.LANCZOS), ((i % 3) * w, (i // 3) * h))
    sheet.save(f'{OUT}/ovl_sheet_{t}.png')


def crop(src, box, dst, scale=2):
    im = Image.open(src).convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    c = bg.crop(box).convert('RGB')
    c = c.resize((c.width * scale // 1, c.height * scale // 1), Image.LANCZOS)
    c.save(dst)


HD = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_manticore_claude/references_hd'
BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m278_claude/references_hd'
# head crops for side views to compare faces
for tag, d in [('base', BASE), ('A', HD), ('B', HD + '/tier_b'), ('C', HD + '/tier_c')]:
    crop(f'{d}/03_left.png', (150, 250, 550, 600), f'{OUT}/head_{tag}_03_left.png', 1)
    crop(f'{d}/04_right.png', (1050, 220, 1450, 570), f'{OUT}/head_{tag}_04_right.png', 1)
heads = []
for v in ['03_left', '04_right']:
    row = [Image.open(f'{OUT}/head_{tag}_{v}.png') for tag in ['base', 'A', 'B', 'C']]
    heads.append(row)
w, h = heads[0][0].size
sheet = Image.new('RGB', (w * 4, h * 2))
for r, row in enumerate(heads):
    for c, im in enumerate(row):
        sheet.paste(im, (c * w, r * h))
sheet.save(f'{OUT}/heads_side.png')
