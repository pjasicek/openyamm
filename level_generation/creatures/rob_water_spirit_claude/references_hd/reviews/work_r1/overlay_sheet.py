from PIL import Image

OUT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude/references_hd/reviews/work_r1'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
s = 0.33
w, h = int(1536 * s), int(1024 * s)
sheet = Image.new('RGB', (w * 5 + 40, h * 3 + 20), (60, 60, 60))
for r, tier in enumerate('ABC'):
    for c, v in enumerate(VIEWS):
        im = Image.open(f'{OUT}/{tier}_{v}_overlay.png').resize((w, h), Image.LANCZOS)
        sheet.paste(im, (c * (w + 10), r * (h + 10)))
sheet.save(OUT + '/overlay_sheet.png')
