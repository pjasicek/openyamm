"""STOP B sheets from the game pictures: review/stop_b/old_new.png, game_faces.png, game_lods.png, game_fight.png"""
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; I = P / 'review/ingame'; O = P / 'review/stop_b'
def sheet(name, cells, cols, size, box):
    c = Image.new('RGB', (cols * size[0], -(-len(cells) // cols) * size[1]))
    for i, f in enumerate(cells): b = box if len(box) == 4 else box; c.paste(Image.open(I / f).convert('RGB').crop(b).resize(size, 3), ((i % cols) * size[0], i // cols * size[1]))
    c.save(O / name); print('SHEET', O / name, c.size)
sheet('old_new.png', ['old_final/01-close.png', 'installed/01-close.png', 'final_m406/01-close.png', 'final_back/01-close.png'], 2, (1200, 675), (0, 0, 1600, 900))
sheet('game_faces.png', ['final/04-face1.png', 'final/05-face2.png', 'final/06-face3.png'], 3, (800, 900), (400, 0, 1200, 900))
sheet('game_lods.png', ['final/02-near.png', 'final_lod1/02-near.png', 'final_lod2/02-near.png', 'final_lod3/02-near.png'], 2, (1200, 900), (400, 250, 1200, 850))
sheet('game_fight.png', [f'installed_fight/fight_{i:02d}.png' for i in (3, 7, 11, 15, 19, 23)], 3, (800, 600), (560, 330, 1160, 780))
