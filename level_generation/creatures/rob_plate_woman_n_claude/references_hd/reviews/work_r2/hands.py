from pathlib import Path
from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_plate_woman_n_claude/references_hd')
OUT = ROOT / 'reviews' / 'work_r2'
tiers = {'A': ROOT, 'B': ROOT / 'tier_b', 'C': ROOT / 'tier_c'}
# (view, crop box) for left (open) hand and sword hand
boxes = {
    '01_front': [(760, 600, 900, 800), (120, 560, 280, 780)],
    '00_three_quarter': [(780, 600, 900, 800), (120, 580, 280, 780)],
    '02_back': [(100, 620, 240, 800), (740, 560, 900, 780)],
}
W = 200
cells = []
for t, d in tiers.items():
    for v, bl in boxes.items():
        im = Image.open(d / f'{v}.png').convert('RGBA')
        for b in bl:
            bg = Image.new('RGBA', im.size, (128, 140, 128, 255))
            bg.alpha_composite(im)
            c = bg.crop(b).convert('RGB')
            c = c.resize((int(c.width * 2), int(c.height * 2)), Image.LANCZOS)
            cells.append(c)
cols = 6
cw = max(c.width for c in cells)
ch = max(c.height for c in cells)
sheet = Image.new('RGB', (cw * cols, ch * 3), (40, 40, 40))
for i, c in enumerate(cells):
    sheet.paste(c, ((i % cols) * cw, (i // cols) * ch))
sheet.save(OUT / 'hands_sheet.png')
