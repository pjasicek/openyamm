"""The review sheets of STOP B from the game round <prefix>_*: sheets_b.py h  -> review/stopB/"""
import sys
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; k = sys.argv[1]; I = P / 'review/ingame'; O = P / 'review/stopB'; op = lambda r, n: Image.open(I / f'{k}_{r}/{n}.png').convert('RGB')
def put(name, w, h, cells):
    s = Image.new('RGB', (w, h), (20, 20, 20)); [s.paste(im.resize(sz, Image.LANCZOS if sz[0] < 1.2 * im.width else Image.NEAREST), at) for im, at, sz in cells]; s.save(O / name); print(name, s.size)
b = (180, 340, 1560, 900); lead = Image.open(P / 'work/film/lead/stopB/installed_above_new_below.png').convert('RGB'); nat = Image.open(P / 'review/lead_native/stand.png').convert('RGB'); m = op('mm7', '01-close').crop(b); lh = round(lead.height * 1380 / lead.width); H = lh + 560
put('1_day_installed_stopB_now_native.png', 1390 + round(nat.width * H / nat.height), H, [(lead, (0, 0), (1380, lh)), (m, (0, lh), (1380, 560)), (nat, (1390, 0), (round(nat.width * H / nat.height), H))])
f = lambda r, n: op(r, n).crop((480, 130 if r == 'darkface' else 190, 1120, 850 if r == 'darkface' else 900)); put('2_heads_1m_day_and_dungeon.png', 1920, 1440, [(f(r, f'0{i + 1}-face_{i + 1}'), (i * 640, j * 720), (640, 710)) for j, r in enumerate(('face', 'darkface')) for i in range(3)])
put('3b_spell_from_crystal_day.png', 2000, 940, [(op('cast', f'cast_{n:02d}').crop((640, 330, 940, 670)), ((i % 5) * 400, (i // 5) * 470), (396, 450)) for i, n in enumerate((8, 20, 22, 24, 26, 27, 28, 29, 31, 34))])
put('4_back.png', 1600, 560, [(op('back', '01-close').crop((100, 340, 1500, 830)), (0, 0), (1600, 560))]); put('5_dungeon_5m.png', 1600, 620, [(op('dark', 'look_01').crop((150, 280, 1500, 900)), (0, 0), (1350, 620))])
put('6_corpse.png', 1600, 900, [(op('corpse', '03-front_close').crop((0, 200, 1600, 740)), (0, 0), (1600, 540)), (op('corpse', '04-behind_close').crop((0, 340, 1600, 880)), (0, 545), (1052, 355))])
put('7_mail_5_10_20m_step_apart.png', 1800, 1500, [(op('day', '01-close').crop((680, 600, 1380, 900)), (0, 0), (1390, 596))] + [(op('steps', n).crop(c), ((i % 2) * 900, 600 + (i // 2) * 450), (890, 445)) for i, (n, c) in enumerate((('01-10m', (640, 380, 1000, 560)), ('02-10m_step', (640, 380, 1000, 560)), ('03-20m', (690, 405, 890, 505)), ('04-20m_step', (690, 405, 890, 505))))])
