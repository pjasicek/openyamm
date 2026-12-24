"""stop_b_sheets.py <run>: contact sheets from the game pictures of stop_b_game.sh -> review/stop_b/game_*.png"""
import os, sys
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; n = sys.argv[1]; R = P / 'review/ingame'; O = P / 'review/stop_b'; O.mkdir(parents=True, exist_ok=True)
g = lambda a, f, c=None: (lambda i: i.crop(c) if c else i)(Image.open(R / a / f).convert('RGB')); ls = lambda a, k: sorted(x for x in os.listdir(R / a) if x.startswith(k) and x.endswith('.png'))
def sheet(im, cols, name, size=None):
    im = [x.resize(size, 3) if size else x for x in im]; w, h = im[0].size; s = Image.new('RGB', (w * cols, h * -(-len(im) // cols))); [s.paste(x, (k % cols * w, k // cols * h)) for k, x in enumerate(im)]; s.save(O / f'game_{name}.png'); print(O / f'game_{name}.png', s.size)
b = (0, 200, 1600, 900); sheet([g('before', '01-close.png', b), g(n, '01-close.png', b)], 1, 'old_new'); sheet([g(n + '_m406', '01-close.png', b), g(n + '_back', '01-close.png', b)], 1, 'm406_back'); sheet([g(n, f) for f in ('02-near.png', '03-mid.png')], 1, 'near_mid')
sheet([g(n, f'0{k + 4}-face_{k + 1}.png', (450, 150, 1150, 850)) for k in range(3)], 3, 'faces'); sheet([g(n + '_look', x) for x in ls(n + '_look', '')[:4]], 2, 'look', (1000, 562))
c = (250, 300, 1350, 900); sheet([g(n + '_attack', x, c) for x in ls(n + '_attack', 'clip')[:16]], 4, 'attack', (660, 360))
f = n + '_fight'; sheet([g(f, x) for x in ls(f, 'death')[:8] + ls(f, 'approach')[2:10:2] + ls(f, 'fight')[:12:3]], 4, 'fight', (640, 360))
sheet([g(a, x) for a in ('old_corpse', n + '_corpse') for x in ('01-front.png', '02-behind.png')], 2, 'dead', (1000, 562)); sheet([g(n + '_corpse', x) for x in ('03-front_close.png', '04-behind_close.png')], 1, 'dead_close')
sheet([x for l in range(4) for x in (g(f'{n}_lod{l}', '01-close.png', (150, 300, 1450, 900)), g(f'{n}_lod{l}', '04-face_1.png', (150, 150, 1450, 750)))], 2, 'lods', (1040, 480)); sheet([g(f'{n}_lod{l}', '02-near.png', (400, 250, 1200, 700)).resize((1600, 900), 3) for l in range(4)], 2, 'lods_near', (1000, 562))
for k in ('run', 'death'): sheet([g(f'{n}_{k}{l}', x, c) for l in (1, 2, 3) for x in ls(f'{n}_{k}{l}', 'clip')[1:16:3]], 5, f'far_{k}', (550, 300))
