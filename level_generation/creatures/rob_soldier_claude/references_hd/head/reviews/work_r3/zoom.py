from pathlib import Path
from PIL import Image

HEAD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_soldier_claude/references_hd/head')
OUT = HEAD / 'reviews/work_r3'
tiles = []
for folder in [HEAD, HEAD / 'tier_b', HEAD / 'tier_c']:
    for view, box in [('01_front', (300, 380, 420, 500)), ('03_left', (920, 560, 1040, 680)),
                      ('04_right', (840, 560, 960, 680))]:
        im = Image.open(folder / 'clean' / f'{view}.png').convert('RGBA').crop(box)
        bg = Image.new('RGBA', im.size, (40, 160, 220, 255))
        bg.alpha_composite(im)
        tiles.append(bg.convert('RGB').resize((360, 360), Image.NEAREST))
sheet = Image.new('RGB', (360 * 3, 360 * 3))
for i, t in enumerate(tiles):
    sheet.paste(t, ((i % 3) * 360, (i // 3) * 360))
sheet.save(OUT / 'edge_zoom.png')
