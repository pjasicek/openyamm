"""game_sheets.py <run>: comparison sheets of the game shots -> review/game_*.png (installed model, new model, mm7_m406)."""
import sys; from pathlib import Path; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; G = P / 'review/ingame'; n = sys.argv[1]
def sheet(name, cells, cols, box, w):
    h = round(w * (box[3] - box[1]) / (box[2] - box[0])); o = Image.new('RGB', (cols * w, -(-len(cells) // cols) * h))
    for i, (t, f) in enumerate(cells): im = Image.open(G / f'{f}.png').convert('RGB').crop(box).resize((w, h), Image.LANCZOS); ImageDraw.Draw(im).text((8, 6), t, fill=(255, 255, 120), font_size=22); o.paste(im, (i % cols * w, i // cols * h))
    o.save(P / f'review/{name}.png'); print(P / f'review/{name}.png')
sheet('game_near', [('INSTALLED', 'old_near/01-close'), ('NEW', f'{n}/01-close'), ('INSTALLED', 'old_near/02-near'), ('NEW', f'{n}/02-near')], 2, (100, 250, 1500, 900), 1000)
sheet('game_grass', [('INSTALLED', 'old_grass/01-close'), ('NEW', f'{n}_grass/01-close'), ('mm7_m406', 'm406_grass/01-close')], 3, (100, 200, 1500, 900), 900)
sheet('game_dark', [('INSTALLED', 'old_dark/01-close'), ('NEW', f'{n}_dark/01-close'), ('mm7_m406', 'm406_dark/01-close')], 3, (100, 200, 1500, 900), 900)
sheet('game_lod', [(f'LOD{l} {s}', f'{n}_lod{l}/{s}') for s in ('01-close', '02-near', '03-mid') for l in (1, 2, 3)], 3, (100, 250, 1500, 900), 900)
sheet('game_mid', [('INSTALLED', 'old_near/03-mid'), ('NEW', f'{n}/03-mid'), ('INSTALLED, grass', 'old_grass/03-mid'), ('NEW, grass', f'{n}_grass/03-mid')], 2, (450, 280, 1150, 630), 1000)
sheet('game_look', [(f'head turn {i}', f'{n}_look/look_{i:02d}') for i in range(1, 5)], 2, (200, 350, 1400, 900), 1000)
sheet('game_fight', [(f'{k} {i}', f'{n}_fight/{k}_{i:02d}') for k, i in [('death', i) for i in (1, 2, 3, 5)] + [('approach', i) for i in range(1, 13)] + [('fight', i) for i in range(1, 9)]], 4, (200, 200, 1400, 900), 700)
sheet('game_dead', [(f'{i}', f'{n}_dead/dead_{i:02d}') for i in (1, 2, 3, 4)], 2, (400, 300, 1200, 750), 1000)
