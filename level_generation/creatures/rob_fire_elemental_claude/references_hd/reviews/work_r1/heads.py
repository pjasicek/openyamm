"""Head crops of every tier and view on a grey card, plus B hands and feet."""
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fire_elemental_claude/references_hd'
WORK = ROOT + '/reviews/work_r1'
TIERS = {'A': ROOT, 'B': ROOT + '/tier_b', 'C': ROOT + '/tier_c'}
HEADS = {
    '00_three_quarter': (470, 280, 650, 460),
    '01_front': (420, 280, 600, 460),
    '02_back': (420, 300, 600, 480),
    '03_left': (370, 260, 550, 440),
    '04_right': (480, 260, 660, 440),
}
sheet = Image.new('RGB', (5 * 300, 3 * 300), (128, 128, 128))
for r, (t, d) in enumerate(TIERS.items()):
    for c, (v, box) in enumerate(HEADS.items()):
        im = Image.open(f'{d}/{v}.png').convert('RGBA')
        comp = Image.alpha_composite(Image.new('RGBA', im.size, (128, 128, 128, 255)), im)
        sheet.paste(comp.crop(box).convert('RGB').resize((300, 300)), (c * 300, r * 300))
sheet.save(f'{WORK}/heads.png')

feet = Image.new('RGB', (5 * 200, 3 * 300), (128, 128, 128))
FEET = {
    '00_three_quarter': (420, 1260, 620, 1500),
    '01_front': (410, 1260, 610, 1500),
    '02_back': (410, 1260, 610, 1500),
    '03_left': (380, 1260, 580, 1500),
    '04_right': (400, 1260, 600, 1500),
}
for r, (t, d) in enumerate(TIERS.items()):
    for c, (v, box) in enumerate(FEET.items()):
        im = Image.open(f'{d}/{v}.png').convert('RGBA')
        comp = Image.alpha_composite(Image.new('RGBA', im.size, (128, 128, 128, 255)), im)
        feet.paste(comp.crop(box).convert('RGB').resize((200, 240)), (c * 200, r * 300))
feet.save(f'{WORK}/feet.png')
