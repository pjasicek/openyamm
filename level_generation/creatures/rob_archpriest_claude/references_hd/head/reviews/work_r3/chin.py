from pathlib import Path
from PIL import Image, ImageDraw

HEAD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_archpriest_claude/references_hd/head')
OUT = HEAD / 'reviews' / 'work_r3'
im = Image.open(HEAD / '01_front.png').convert('RGBA')
bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
c = Image.alpha_composite(bg, im).convert('RGB').crop((470, 640, 790, 820))
c = c.resize((640, 360), Image.LANCZOS)
d = ImageDraw.Draw(c)
for y in range(650, 820, 10):
    yy = (y - 640) * 2
    d.line([(0, yy), (40, yy)], fill=(255, 0, 0) if y % 50 == 0 else (0, 200, 255), width=1)
    d.text((44, yy - 5), str(y), fill=(255, 255, 0))
c.save(OUT / 'front_chin_x2.png')
