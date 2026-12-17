from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_plate_woman_n_claude/references_hd'
OUT = f'{ROOT}/reviews/work_r1'
# (tier dir, view, box) left hand and right (sword) hand crops, 3x
crops = []
for t, d in (('A', ''), ('B', 'tier_b/'), ('C', 'tier_c/')):
    for v, lbox, rbox in (('00_three_quarter', (770, 600, 920, 800), (130, 590, 280, 770)),
                          ('01_front', (770, 600, 920, 800), (130, 590, 280, 770)),
                          ('02_back', (100, 600, 250, 800), (750, 580, 900, 760))):
        im = Image.open(f'{ROOT}/{d}{v}.png').convert('RGBA')
        for name, box in (('L', lbox), ('R', rbox)):
            c = im.crop(box)
            bg = Image.new('RGBA', c.size, (90, 90, 100, 255))
            bg.alpha_composite(c)
            crops.append(bg.resize((c.width * 2, c.height * 2), Image.LANCZOS))
cols = 6
w, h = crops[0].size
sheet = Image.new('RGB', (w * cols, h * ((len(crops) + cols - 1) // cols)), (40, 40, 40))
for i, c in enumerate(crops):
    sheet.paste(c.convert('RGB'), ((i % cols) * w, (i // cols) * h))
sheet.save(f'{OUT}/hands_sheet.png')
print(sheet.size)
