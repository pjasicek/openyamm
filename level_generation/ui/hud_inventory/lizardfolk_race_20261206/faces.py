"""Union bbox of each face set, and a cropped contact sheet with MM8 pc01/pc02 rows for comparison."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

src = Path(sys.argv[1])
out = Path(sys.argv[2])
icons = Path('/home/pjasicek/github/OpenYAMM/assets_dev/engine/icons_x2')
TW, TH = 118, 158

for folder, ref in [('lizman 1', 'pc01'), ('lizman 2', 'pc01'), ('lizwoman 1', 'pc02'), ('lizwoman 2', 'pc02')]:
    files = sorted(p for p in (src / folder).iterdir() if p.stem.lower().startswith('face_'))
    boxes = [Image.open(p).getbbox() for p in files]
    u = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))
    print(folder, len(files), 'union bbox', u, 'size', u[2] - u[0], u[3] - u[1])
    sheet = Image.new('RGB', (14 * (TW + 4), 8 * (TH + 4) + 8), (40, 40, 40))
    for i, p in enumerate(files[:56]):
        img = Image.open(p).convert('RGBA').crop(u)
        img.thumbnail((TW, TH))
        ref_img = Image.open(icons / f'{ref}-{i + 1:02d}.png').convert('RGBA')
        col, row = i % 14, (i // 14) * 2
        x = col * (TW + 4)
        sheet.paste(ref_img, (x, row * (TH + 4)), ref_img)
        bg = Image.new('RGBA', (TW, TH), (40, 40, 40, 255))
        bg.alpha_composite(img, ((TW - img.width) // 2, (TH - img.height) // 2))
        sheet.paste(bg, (x, (row + 1) * (TH + 4)))
        ImageDraw.Draw(sheet).text((x + 2, row * (TH + 4) + 2), str(i + 1), fill=(255, 255, 0))
    sheet.save(out / f"{folder.replace(' ', '')}_faces_vs_{ref}.png")
