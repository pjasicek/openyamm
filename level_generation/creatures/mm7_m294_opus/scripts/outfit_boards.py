"""outfit_boards.py <full prefix> <pose run> [<out folder>]: boards of the costume from the game shots (outfit_shoot.sh <prefix>{0,35,90,180} --full --turn .., outfit_poses.sh <run>) -> review/outfit/."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1]; G = P / 'review/ingame'; O = P / (sys.argv[3] if len(sys.argv) > 3 else 'review/outfit'); O.mkdir(parents=True, exist_ok=True); F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 26); full, pose = sys.argv[1:3]
def tag(im, t): ImageDraw.Draw(im).text((10, 8), t, font=F, fill=(255, 235, 140), stroke_width=2, stroke_fill=(0, 0, 0)); return im
def shot(d, n, box, h, t=''): im = Image.open(next(x for x in sorted((G / d).glob('*.png')) if x.stem.split('-')[-1] == n)).convert('RGB').crop(box); return tag(im.resize((round(im.width * h / im.height), h), Image.LANCZOS), t)
def board(name, rows):
    o = Image.new('RGB', (max(sum(c.width for c in r) for r in rows), sum(r[0].height for r in rows)), (105, 110, 118)); y = 0
    for r in rows:
        x = 0
        for c in r: o.paste(c, (x, y)); x += c.width
        y += r[0].height
    o.save(O / name); print(O / name, o.size)
T = {0: 'front', 35: 'three-quarter', 90: 'side', 180: 'back'}; col = {'a': 1190, 'b': 795, 'c': 400}
nat = Image.open(P / 'review/inputs/original_bitmaps.png').convert('RGB'); cut = [(0, 0, 580, 1224), (580, 0, 1285, 1224), (1285, 0, 1800, 1224), (2290, 0, 2908, 1224)]
one = lambda t, k, h, s='': shot(f'{full}{t}', 'all', (col[k] - 185, 245, col[k] + 185, 790), h, s)
board('1_beside_original.png', [[tag(nat.crop(b).resize((round((b[2] - b[0]) * 1000 / 1224), 1000), Image.NEAREST), 'original bitmap') for b in cut], [one(t, 'a', 1000, f'new, {T[t]}') for t in T]])
board('2_tiers.png', [[one(t, k, 760, f'{k.upper()} {T[t]}') for t in T] for k in 'abc'])
board('3_trunk_tiers.png', [[shot(f'{full}{t}', 'trunk_' + k, (370, 0, 1230, 900), 860, f'{k.upper()} {T[t]}') for k in 'abc'] for t in (0, 35)])
C = (300, 0, 1300, 900); S = lambda n, t, b=C, h=900: shot(pose, n, b, h, t)
board('4_legs.png', [[S('legs', 'legs, front'), S('legsside', 'legs, side')], [S('legslow', 'from below', (400, 0, 1400, 900)), S('legsback', 'from behind')]])
board('5_arms.png', [[S('armr', 'right arm, outside', (500, 0, 1300, 720)), S('armrback', 'right arm, behind', (400, 0, 1200, 720))], [S('armrin', 'both arms, front', (600, 0, 1580, 882)), S('arml', 'left arm, outside', (200, 0, 1000, 720))]])
board('6_cast_walk.png', [[S('cast2', 'Cast, .35 s'), S('cast', 'Cast, .62 s')], [S('walk', 'Walking'), S('walk2', 'Walking, other step')]])
board('7_death_dead.png', [[S('death', 'Death, .8 s'), S('deathfeet', 'Death, from the feet')], [S('deadfront', 'Dead, from the front', (400, 0, 1600, 900), 750), S('deadfeet', 'Dead, from the feet', (200, 0, 1400, 900), 750)], [S('dead', 'Dead, from the side', (0, 0, 1200, 900), 750), S('deadfeetlow', 'Dead, from the feet, low', (200, 0, 1400, 900), 750)]])
board('8_headband.png', [[S('head', 'headband', (450, 0, 1350, 900))]])
