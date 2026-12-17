from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fire_elemental_claude/references_hd'
OUT = ROOT + '/reviews/work_r2'
TIERS = {'A': ROOT, 'B': ROOT + '/tier_b', 'C': ROOT + '/tier_c'}


def on_grey(p):
    im = Image.open(p).convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    return Image.alpha_composite(bg, im)


def sheet(name, items, scale):
    ims = [on_grey(p).crop(box) for p, box in items]
    ims = [i.resize((int(i.width * scale), int(i.height * scale)), Image.LANCZOS) for i in ims]
    w = sum(i.width for i in ims) + 10 * len(ims)
    h = max(i.height for i in ims)
    out = Image.new('RGB', (w, h), (40, 40, 40))
    x = 0
    for i in ims:
        out.paste(i.convert('RGB'), (x, 0))
        x += i.width + 10
    out.save(f'{OUT}/{name}.png')


# hands in front view, each tier
items = []
for t, d in TIERS.items():
    items.append((f'{d}/01_front.png', (140, 720, 280, 880)))
    items.append((f'{d}/01_front.png', (750, 720, 880, 880)))
sheet('hands_front', items, 2.0)
# hands in 3/4 and back
items = []
for t, d in TIERS.items():
    items.append((f'{d}/00_three_quarter.png', (200, 760, 300, 880)))
    items.append((f'{d}/00_three_quarter.png', (720, 740, 820, 860)))
    items.append((f'{d}/02_back.png', (160, 740, 260, 880)))
    items.append((f'{d}/02_back.png', (760, 740, 860, 880)))
sheet('hands_34_back', items, 2.0)
# side hands
items = []
for t, d in TIERS.items():
    items.append((f'{d}/03_left.png', (530, 720, 660, 860)))
    items.append((f'{d}/04_right.png', (320, 730, 430, 870)))
sheet('hands_side', items, 2.0)
# legs and feet in right view, A vs C (conformed) vs B
items = []
for t, d in TIERS.items():
    items.append((f'{d}/04_right.png', (400, 880, 650, 1510)))
sheet('legs_right', items, 1.0)
# faces
items = []
for t, d in TIERS.items():
    items.append((f'{d}/01_front.png', (430, 270, 590, 420)))
    items.append((f'{d}/00_three_quarter.png', (480, 270, 620, 420)))
sheet('faces', items, 2.0)
# feet front
items = []
for t, d in TIERS.items():
    items.append((f'{d}/01_front.png', (420, 1300, 600, 1480)))
sheet('feet_front', items, 2.0)
