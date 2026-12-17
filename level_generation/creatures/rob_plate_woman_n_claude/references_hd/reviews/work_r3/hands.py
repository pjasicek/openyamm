from pathlib import Path
from PIL import Image

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_plate_woman_n_claude/references_hd')
WORK = ROOT / 'reviews' / 'work_r3'
# (view, box) for the open left hand and the sword fist
boxes = {
    '00_three_quarter': [(770, 600, 920, 800), (130, 590, 280, 770)],
    '01_front': [(770, 600, 920, 800), (120, 590, 270, 780)],
    '02_back': [(100, 590, 250, 790), (760, 580, 900, 760)],
    '03_left': [(500, 610, 680, 780), (300, 560, 440, 720)],
    '04_right': [(560, 600, 720, 790), (430, 580, 600, 760)],
}
tiles = []
for d in [ROOT, ROOT / 'tier_b', ROOT / 'tier_c']:
    row = []
    for v, bs in boxes.items():
        im = Image.open(d / f'{v}.png').convert('RGBA')
        bg = Image.new('RGBA', im.size, (90, 90, 90, 255))
        im = Image.alpha_composite(bg, im)
        for b in bs:
            row.append(im.crop(b).resize((300, int(300 * (b[3] - b[1]) / (b[2] - b[0])))))
    tiles.append(row)
w = sum(t.width for t in tiles[0])
h = max(t.height for t in tiles[0])
sheet = Image.new('RGB', (w, h * 3), (0, 0, 0))
for r, row in enumerate(tiles):
    x = 0
    for t in row:
        sheet.paste(t.convert('RGB'), (x, r * h))
        x += t.width
sheet.save(WORK / 'hands.png')
print(sheet.size)
