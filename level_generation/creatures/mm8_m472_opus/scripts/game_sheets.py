"""game_sheets.py <run>: the sheets review/B_ingame_*.png from the shots of stop_b_game.sh"""
import os, sys
from pathlib import Path
from PIL import Image
P, n = Path(__file__).resolve().parents[1], sys.argv[1]; R = f'{P}/review/ingame/'; g = lambda a, f: Image.open(R + a + '/' + f).convert('RGB'); ls = lambda a, k='': sorted(x for x in os.listdir(R + a) if x.endswith('png') and x.startswith(k))
def sheet(im, cols, name, size=None):
    im = [x.resize(size, 3) if size else x for x in im]; w, h = im[0].size; s = Image.new('RGB', (w * cols, h * -(-len(im) // cols))); [s.paste(x, (k % cols * w, k // cols * h)) for k, x in enumerate(im)]; s.save(f'{P}/review/{name}.png'); print(name, s.size)
low = (0, 330, 1600, 900)
for f, o in (('01-close.png', 'close'), ('02-near.png', 'near'), ('03-mid.png', 'mid')): sheet([g(n, f), g('before', f)], 1, 'B_ingame_' + o)
sheet([g(n + '_face', x).crop((400, 50, 1200, 850)) for x in ls(n + '_face')[:3]], 3, 'B_ingame_faces'); sheet([g(n + '_look', x) for x in ls(n + '_look')[:4]], 2, 'B_ingame_look'); c = (150, 150, 1450, 881)
for k in ('attack', 'cast'): sheet([g(f'{n}_{k}', x).crop(c) for x in ls(f'{n}_{k}')[:16]], 4, 'B_ingame_' + k, (640, 360))
sheet([g(n + '_fight', x) for x in ls(n + '_fight', 'approach')[1:4] + ls(n + '_fight', 'fight')[:6] + ls(n + '_fight', 'death')[2:8:2]], 4, 'B_ingame_fight', (800, 450)); sheet([g(n + '_dead', x).crop((350, 280, 1250, 560)) for x in ls(n + '_dead')[:2]], 1, 'B_ingame_dead', (1800, 560))
sheet([g(a, '01-close.png').crop(low) for a in (n, n + '_lod1', n + '_lod2', n + '_lod3')], 1, 'B_ingame_lods'); sheet([g(a, x).crop((500, 150, 1100, 750)).resize((1200, 1200), 3) for a in (n + '_face2', n + '_face3') for x in ls(a)[:3]], 3, 'B_ingame_far_faces')
m = P.parent / 'mm7_m226_opus/review/ingame/m406/01-close.png'; sheet([g(n, '01-close.png').crop(low), g(n + '_back', '01-close.png').crop(low)] + ([Image.open(m).convert('RGB').crop(low)] if m.exists() else []), 1, 'B_ingame_back_m406')      # front, back, and the reference character mm7_m406 in the same frame
