from PIL import Image

W = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_manticore_claude/references_hd/reviews/work_r2'
BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m278_claude/references_hd'
jobs = [
    ('faces', [(f'{BASE}/03_left.png', (150, 230, 650, 560)), (f'{W}/grey_A_03_left.png', (150, 230, 650, 560)),
               (f'{W}/grey_B_03_left.png', (150, 230, 650, 560)), (f'{W}/grey_C_03_left.png', (150, 230, 650, 560))]),
    ('paws', [(f'{BASE}/03_left.png', (200, 800, 760, 1000)), (f'{W}/grey_A_03_left.png', (200, 800, 760, 1000)),
              (f'{W}/grey_B_03_left.png', (200, 800, 760, 1000)), (f'{W}/grey_C_03_left.png', (200, 800, 760, 1000))]),
]
for name, items in jobs:
    ims = [Image.open(p).convert('RGB').crop(b) for p, b in items]
    w = max(i.width for i in ims)
    out = Image.new('RGB', (w, sum(i.height for i in ims)), 'white')
    y = 0
    for i in ims:
        out.paste(i, (0, y))
        y += i.height
    out.save(f'{W}/crop_{name}.png')
