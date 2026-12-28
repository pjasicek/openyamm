"""Game boards of STOP C2 beside the original sprite in the same place: c2game.py. Reads and writes review/claude/stopE/."""
import glob; from pathlib import Path; from PIL import Image, ImageDraw
O = Path(__file__).resolve().parents[1] / 'review/claude/stopE'; G = O / 'game'
def strip(rows, box, sc, out):
    rows = [r for r in rows if (G / r[0]).exists()]; w, h = int((box[2] - box[0]) * sc), int((box[3] - box[1]) * sc); o = Image.new('RGB', (w, h * len(rows)))
    for i, (f, t) in enumerate(rows): a = Image.open(G / f).convert('RGB').crop(box).resize((w, h), Image.LANCZOS); ImageDraw.Draw(a).text((8, 6), t, fill='white'); o.paste(a, (0, i * h))
    if rows: o.save(O / out); print(out, o.size)
BX = (150, 330, 1450, 900)
strip([('origday/01-close.png', 'original sprites'), ('day/01-close.png', 'now')], BX, 1.4, 'game_day_front.png'); strip([('origbehind/01-close.png', 'original sprites'), ('behind/01-close.png', 'now')], BX, 1.4, 'game_day_behind.png')
strip([('origtomb/01-close.png', 'original sprites'), ('tomb/01-close.png', 'now')], (0, 250, 1600, 900), 1.2, 'game_tomb_front.png'); strip([('origtombback/01-close.png', 'original sprites'), ('tombback/01-close.png', 'now')], (0, 250, 1600, 900), 1.2, 'game_tomb_behind.png')
strip([('origday/03-mid.png', 'original sprites'), ('day/03-mid.png', 'now')], (680, 390, 920, 530), 6, 'game_day_far.png')
fs = [sorted(glob.glob(str(G / d / '*.png')))[:3] for d in ('origfaces', 'faces')]
strip([("origday/02-near.png", "original sprites"), ("day/02-near.png", "now")], (400, 340, 1200, 680), 2, "game_day_near.png"); strip([("origbehind/02-near.png", "original sprites"), ("behind/02-near.png", "now")], (400, 340, 1200, 680), 2, "game_day_near_behind.png")
if all(fs):
    o = Image.new('RGB', (2400, 1600))
    for r, d in enumerate(fs):
        for i, f in enumerate(d): o.paste(Image.open(f).convert('RGB').crop((620, 350, 980, 710)).resize((800, 800), Image.LANCZOS), (i * 800, r * 800))
    o.save(O / 'game_faces.png')
