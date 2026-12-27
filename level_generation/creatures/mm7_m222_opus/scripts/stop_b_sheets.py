"""stop_b_sheets.py <run>: contact sheets from the game pictures of stop_b_game.sh -> review/stop_b/game_*.png"""
import os, sys
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; n = sys.argv[1]; R = P / 'review/ingame'; O = P / 'review/stop_b'; O.mkdir(parents=True, exist_ok=True)
g = lambda a, f, c=None: (lambda i: i.crop(c) if c else i)(Image.open(R / a / f).convert('RGB')); ls = lambda a, k='': sorted(x for x in os.listdir(R / a) if x.startswith(k) and x.endswith('.png'))
def sheet(im, cols, name, size=None):
    im = [x.resize(size, 3) if size else x for x in im]; w, h = im[0].size; s = Image.new('RGB', (w * cols, h * -(-len(im) // cols)))
    for k, x in enumerate(im): s.paste(x, (k % cols * w, k // cols * h))
    s.save(O / f'game_{name}.png'); print(O / f'game_{name}.png', s.size)
b = (200, 420, 1400, 900); c = (250, 300, 1350, 900); f = (550, 500, 990, 900)
sheet([g('old', '01-close.png', b), g(n, '01-close.png', b)], 1, 'old_new'); sheet([g(n + '_m406', '01-close.png', b), g(n + '_back', '01-close.png', b)], 1, 'm406_back')
sheet([g(n + '_dark', '01-close.png'), g(n, '02-near.png')], 1, 'dark_near'); sheet([g(a, f'0{k + 4}-face_{k + 1}.png', f) for a in (n, 'old') for k in range(3)], 3, 'faces', (660, 600))
sheet([g(n + '_look', x) for x in ls(n + '_look')[:4]], 2, 'look', (1000, 562)); sheet([g(n + '_attack', x, (450, 500, 1250, 860)) for x in ls(n + '_attack', 'clip')[:12]], 3, 'attack', (800, 360))
sheet([g(n + '_walk', x, c) for x in ls(n + '_walk', 'clip')[:8]] + [g(n + '_run', x, c) for x in ls(n + '_run', 'clip')[:8]], 4, 'walk_run', (660, 360)); sheet([g(n + '_fidget', x, c) for x in ls(n + '_fidget', 'clip')[:16]], 4, 'fidget', (660, 360))
q = n + '_fight'; sheet([g(q, x, (450, 380, 1250, 860)) for x in ls(q, 'fight')[:12]], 3, 'fight', (800, 480)); sheet([g(q, x, (550, 380, 1050, 730)) for x in ls(q, 'death')[:8]], 4, 'death', (600, 420)); sheet([g(n + '_corpse', x) for x in ls(n + '_corpse')[:4]], 2, 'corpse', (1000, 562))
sheet([x for l in range(4) for x in (g(f'{n}_lod{l}', '01-close.png', (150, 420, 1450, 900)), g(f'{n}_lod{l}', '04-face_1.png', (150, 420, 1450, 900)))], 2, 'lods', (1040, 384))
sheet([g(f'{n}_run{l}', x, c) for l in (2, 3) for x in ls(f'{n}_run{l}', 'clip')[:10:2]], 5, 'far_run', (550, 300))
