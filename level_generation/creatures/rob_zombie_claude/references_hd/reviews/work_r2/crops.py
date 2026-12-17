from pathlib import Path
from PIL import Image, ImageDraw

W = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_zombie_claude/references_hd/reviews/work_r2')
jobs = [
    ('03_left', (330, 1000, 720, 1500), (490, 1080, 640, 1455)),
    ('04_right', (330, 1000, 720, 1500), (430, 1080, 600, 1455)),
    ('01_front', (520, 1000, 820, 1500), (600, 1075, 730, 1450)),
    ('02_back', (200, 1000, 500, 1500), (255, 1075, 410, 1450)),
    ('01_front', (380, 20, 640, 330), (400, 30, 590, 198)),
    ('03_left', (360, 0, 660, 300), (380, 10, 600, 140)),
    ('04_right', (360, 0, 660, 300), (400, 20, 600, 145)),
    ('02_back', (380, 20, 640, 330), (410, 30, 600, 200)),
]
for i, (v, box, mbox) in enumerate(jobs):
    tiles = []
    for p in ['b', 'm', 'u']:
        f = W / f'{p}_{v}.png'
        im = Image.open(f).crop(box)
        d = ImageDraw.Draw(im)
        if p == 'm':
            d.rectangle((mbox[0] - box[0], mbox[1] - box[1], mbox[2] - box[0], mbox[3] - box[1]), outline=(0, 255, 255))
        tiles.append(im)
    w, h = tiles[0].size
    s = Image.new('RGB', (w * 3 + 20, h), (40, 40, 40))
    for k, t in enumerate(tiles):
        s.paste(t, (k * (w + 10), 0))
    s.save(W / f'crop_{i}_{v}.png')
