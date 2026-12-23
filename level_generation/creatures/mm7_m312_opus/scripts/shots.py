"""Sheets from the game shots: shots.py <run prefix> <out dir>"""
import sys
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; G = P / 'review/ingame'; n, O = sys.argv[1], Path(sys.argv[2]); O.mkdir(parents=True, exist_ok=True)
def sh(ns, out, crop, k, cols):
    ns = [x for x in ns if (G / x).exists()]; ims = [Image.open(G / x).convert('RGB').crop(crop) for x in ns]
    if not ims: return print('nothing for', out)
    w, h = int(ims[0].width * k), int(ims[0].height * k); s = Image.new('RGB', (w * cols, h * ((len(ims) + cols - 1) // cols)))
    for i, m in enumerate(ims): s.paste(m.resize((w, h), 3), (i % cols * w, i // cols * h))
    s.save(O / out); print(O / out, s.size)
sh([f'{n}_look/look_0{i}.png' for i in (1, 2, 3, 4)], 'game_look.png', (100, 300, 1500, 900), .75, 2)
sh([f'{n}_near/01-close.png', f'{n}_lod1/01-close.png', f'{n}_lod2/01-close.png', f'{n}_lod3/01-close.png'], 'game_lods.png', (200, 540, 1400, 900), .8, 2)
sh([f'{n}_{v}/01-close.png' for v in ('near', 'b', 'c')], 'game_nine.png', (200, 540, 1400, 900), 1.2, 1)
sh([f'{n}_baa/{k}_{i:02d}.png' for k, m in (('approach', 13), ('fight', 31)) for i in range(1, m, 1 if k == 'fight' else 3)], 'game_attack_baa.png', (500, 250, 1200, 800), .55, 6)
sh([f'{n}_face/01-face.png', f'{n}_face/02-bust.png'], 'game_heads.png', (250, 420, 1350, 900), 1.2, 1)
sh([f'{n}_grass/01-close.png', f'{n}_oldgrass/01-close.png'], 'game_beside_installed_grass.png', (200, 250, 1400, 800), .8, 2)
sh([f'{n}_dark/01-close.png', f'{n}_olddark/01-close.png'], 'game_beside_installed_dark.png', (200, 480, 1400, 900), .8, 2)
sh([f'{n}_grass/01-close.png', f'{n}_m406grass/01-close.png'], 'game_guard.png', (100, 100, 1500, 900), .7, 2)
sh([f'{n}_back/01-close.png'], 'game_back.png', (200, 500, 1400, 900), 1, 1)
