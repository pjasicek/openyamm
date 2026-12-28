"""Game board of STOP E -> review/claude/e/8_game.png (day, dark, the blow, the corpse; the game's own pictures)"""
from pathlib import Path
from PIL import Image, ImageDraw
G = Path(__file__).resolve().parents[2] / 'review/claude/game'
L = [('day/01-close', 'day, 3D'), ('day/04-close_sprite', 'day, native sprite'), ('dark/01-close', 'dark, 3D'), ('dark/04-close_sprite', 'dark, native sprite')] + [(f'fight/fight_{k:02d}', 'blow') for k in (25, 26, 27, 28)] + [('fight/death_00', 'fall'), ('fight/death_01', 'fall'), ('fight/corpse', 'corpse'), ('day/03-one', 'day, one')]
w, h = 800, 450; o = Image.new('RGB', (w * 4, h * 3))
for i, (n, t) in enumerate(L): im = Image.open(G / f'{n}.png').convert('RGB'); im = im.crop((300, 200, 1500, 875)) if n.startswith('fight') else im; im = im.resize((w, h), Image.LANCZOS); ImageDraw.Draw(im).text((8, 6), f'{t} ({n})', fill=(255, 255, 0)); o.paste(im, (i % 4 * w, i // 4 * h))
o.save(G.parent / 'e/8_game.png'); print(G.parent / 'e/8_game.png')
