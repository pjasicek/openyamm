"""lodfaces.py <run>: rows tier A, tier C (close shot, columns LOD0 to LOD3), last row the near shot, four of A and four of C; every cut twice enlarged."""
import sys; from pathlib import Path; from PIL import Image
P = Path(__file__).resolve().parents[1]; S = 2; rows = [('01-close', (1200, 370, 1440, 590)), ('01-close', (240, 370, 460, 590)), ('02-near', (990, 340, 1110, 460)), ('02-near', (475, 340, 595, 460))]; c = Image.new('RGB', (1920, 2 * 440 + 240), (40, 40, 40))
for r, (f, b) in enumerate(rows):
    for l in range(4):
        a = Image.open(P / f'review/ingame/{sys.argv[1]}_lod{l}/{f}.png').convert('RGB').crop(b); c.paste(a.resize((a.width * S, a.height * S), 0), (l * 480, r * 440) if r < 2 else ((r - 2) * 960 + l * 240, 880))
c.save(P / 'review/stop_b/lod_faces.png'); print(P / 'review/stop_b/lod_faces.png', c.size)
