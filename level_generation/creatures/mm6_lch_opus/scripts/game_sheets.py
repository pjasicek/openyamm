"""game_sheets.py <run> [old run]: comparison sheets from review/ingame/<run>*: old and new, far, dead, LODs, fight"""
import sys
from pathlib import Path
from PIL import Image
R = Path(__file__).resolve().parents[1] / 'review'; n = sys.argv[1]; b = sys.argv[2] if len(sys.argv) > 2 else 'before'; o = lambda p, c: Image.open(R / 'ingame' / p).convert('RGB').crop(c)
def grid(out, L, w, h, c):
    S = Image.new('RGB', (w * c, h * ((len(L) + c - 1) // c)))
    for k, i in enumerate(L): S.paste(i.resize((w, h), 1), (k % c * w, k // c * h))
    S.save(R / out); print(R / out)
C, G = (100, 320, 1500, 900), (100, 100, 1500, 680)
grid('B_old_new_game.png', [o(f'{r}{s}/01-close.png', c) for s, c in (('', C), ('_grass', G), ('_dark', C)) for r in (b, n)], 1120, 464, 2)
grid('B_far_game.png', [o(f'{r}/{p}', c) for r in (b, n) for p, c in (('02-near.png', (500, 350, 1100, 650)), ('03-mid.png', (680, 390, 920, 510)))], 1200, 600, 2)
grid('B_dead_game.png', [o(f'{n}_dead/dead_{k:02d}.png', (350, 130, 1350, 400)) for k in (1, 2, 3, 4)], 1250, 338, 2)
grid('B_lods_game.png', [o(f'{n}{s}/01-close.png', (200, 320, 1450, 900)) for s in ('', '_lod1', '_lod2', '_lod3')], 1250, 580, 2)
grid('B_fight_game.png', [o(f'{n}_fight/{p}_{k:02d}.png', (0, 0, 1600, 900)) for p in ('approach', 'fight') for k in (1, 4, 7, 10)], 800, 450, 4)
