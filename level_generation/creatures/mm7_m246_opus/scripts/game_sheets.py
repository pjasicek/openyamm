"""game_sheets.py <run>: comparison sheets from the game shots -> review/game_*.png. Rows: installed model, new model, town guard mm7_m406."""
import sys, glob; from pathlib import Path; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; G = P / 'review/ingame'; n = sys.argv[1]
def sheet(name, cells, cols, box, w):
    h = round(w * (box[3] - box[1]) / (box[2] - box[0])); o = Image.new('RGB', (cols * w, -(-len(cells) // cols) * h))
    for i, (t, f) in enumerate(cells):
        im = Image.open(G / f).convert('RGB').crop(box).resize((w, h), Image.LANCZOS); ImageDraw.Draw(im).text((8, 6), t, fill=(255, 255, 120), font_size=22); o.paste(im, (i % cols * w, i // cols * h))
    o.save(P / f'review/{name}.png'); print(P / f'review/{name}.png', o.size)
OLD = {'near': 'old_near', 'grass': 'ref_oldgrass', 'dark': 'ref_olddark'}; GU = {'near': 'm406_near', 'grass': 'ref_m406grass', 'dark': 'ref_m406dark'}
for v in ('near', 'grass', 'dark'):
    sheet(f'game_{v}', [(t + ', ' + s, f'{r}/{s}.png') for s in ('01-close', '02-near') for t, r in (('OLD', OLD[v]), ('NEW', f'{n}_{v}'), ('mm7_m406', GU[v]))], 3, (100, 330, 1600, 900) if v != 'grass' else (100, 200, 1600, 900), 1000)
sheet('game_mid', [(t, f'{r}/03-mid.png') for t, r in (('OLD', 'old_near'), ('NEW', f'{n}_near'), ('OLD, grass', 'ref_oldgrass'), ('NEW, grass', f'{n}_grass'))], 2, (450, 280, 1150, 630), 1000)
sheet('game_lod', [(f'{t} LOD {l}, {s}', f'{r}lod{l}/{s}.png') for l in (2, 3) for t, r in (('OLD', 'ref_old'), ('NEW', f'{n}_')) for s in ('02-near',)] + [(f'NEW LOD {l}, mid', f'{n}_lod{l}/03-mid.png') for l in (2, 3)], 2, (400, 330, 1200, 700), 1000)
sheet('game_fight', [(f'{k} {i}', f'{n}_fight/{k}_{i:02d}.png') for k, i in [('approach', 4), ('approach', 8), ('approach', 12)] + [('fight', i) for i in range(1, 13)] + [('death', i) for i in (1, 2, 3, 4, 5, 6)]], 3, (400, 300, 1200, 800), 800)
sheet('game_look', [(f'head turn {i}', f'{n}_look/look_{i:02d}.png') for i in range(1, 5)], 2, (200, 420, 1600, 900), 1200)
