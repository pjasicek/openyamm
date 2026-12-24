"""game_sheets.py <run>: the sheets review/B_ingame_*.png from review/ingame/<run>*"""
import os, sys; from pathlib import Path; from PIL import Image
P = Path(__file__).resolve().parents[1]; R = P / 'review/ingame'; n = sys.argv[1]; g = lambda a, f: Image.open(R / a / f).convert('RGB'); ls = lambda a, k: sorted(x.name for x in (R / a).glob(k + '*.png'))
def sheet(im, cols, name, size=None):
    im = [x.resize(size, 3) if size else x for x in im]; w, h = im[0].size; s = Image.new('RGB', (w * cols, h * -(-len(im) // cols))); [s.paste(x, (k % cols * w, k // cols * h)) for k, x in enumerate(im)]; s.save(P / f'review/B_ingame_{name}.png'); print(P / f'review/B_ingame_{name}.png')
low = (0, 330, 1600, 900)
sheet([g(a, '01-close.png').crop(low) for a in (n, 'before', 'm406')], 1, 'close'); sheet([g(a, '02-near.png').crop((200, 200, 1400, 875)) for a in (n, 'before')], 1, 'near'); sheet([g(a, '03-mid.png').crop((400, 250, 1200, 700)).resize((1600, 900), 3) for a in (n, 'before')], 1, 'mid')
sheet([g(a, '01-close.png').crop(low) for a in (n, n + '_lod1', n + '_lod2', n + '_lod3')], 1, 'lods'); sheet([g(a, '01-close.png').crop(low) for a in (n + '_back',)], 1, 'back'); sheet([g(n + '_look', x) for x in ls(n + '_look', 'look')[:4]], 2, 'look', (1000, 562))
f = ls(n + '_fight', 'approach')[1:10] + ls(n + '_fight', 'fight')[:6]; sheet([g(n + '_fight', x).crop((300, 250, 1300, 900)) for x in f], 3, 'fight', (800, 520)); sheet([g(n + '_fight', x).crop((300, 250, 1300, 900)) for x in ls(n + '_fight', 'death')[:9]], 3, 'death', (800, 520))
sheet([g(n + '_dead', x) for x in ls(n + '_dead', '')[-4:]], 2, 'dead', (1000, 562))
