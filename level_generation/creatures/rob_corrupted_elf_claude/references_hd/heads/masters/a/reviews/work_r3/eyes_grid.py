from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_elf_claude/references_hd/heads')
OUT = ROOT / 'masters/a/reviews/work_r3'
X0, Y0, X1, Y1 = 500, 490, 840, 570
S = 3
rows = []
for p in ('masters/a/base', 'masters/a/head'):
    im = Image.open(ROOT / p / '01_front.png').convert('RGB').crop((X0, Y0, X1, Y1))
    im = im.resize((im.width * S, im.height * S), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    for x in range(X0, X1, 10):
        c = (255, 0, 0) if x % 50 == 0 else (0, 255, 255)
        d.line([((x - X0) * S, 0), ((x - X0) * S, 8 if x % 50 else 30)], fill=c, width=1)
        if x % 50 == 0:
            d.text(((x - X0) * S + 2, 30), str(x), fill=(255, 0, 0))
    rows.append(im)
sheet = Image.new('RGB', (rows[0].width, rows[0].height * 2 + 6), (0, 0, 0))
sheet.paste(rows[0], (0, 0))
sheet.paste(rows[1], (0, rows[0].height + 6))
sheet.save(OUT / 'eyes_grid.png')
