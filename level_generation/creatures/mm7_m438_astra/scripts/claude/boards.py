"""boards.py: review boards of STOP E from the game captures, original sprite / installed model / candidate one above the other, day and dungeon, and three moments of the fight."""
from pathlib import Path
from PIL import Image, ImageDraw
R = Path(__file__).resolve().parents[2] / 'review/claude/stopE'; J = lambda r, n: Image.open(R / 'game' / r / n).convert('RGB')
for w in ('day', 'dungeon'):
    im = Image.new('RGB', (1600, 2040)); d = ImageDraw.Draw(im)
    for k, (s, t) in enumerate((('_sprite', 'original sprite x1'), ('_before', 'installed model'), ('', 'candidate, STOP E'))): im.paste(J(w + s, '01-close.png').crop((0, 220, 1600, 900)), (0, 680 * k)); d.text((12, 680 * k + 10), t, fill=(255, 255, 0), font_size=26)
    im.save(R / f'game_{w}.jpg', quality=90)
im = Image.new('RGB', (1600, 1800))
for k, n in enumerate(('approach_12', 'fight_04', 'fight_08', 'death_12')): im.paste(J('fight', n + '.png').resize((800, 900 * 800 // 1600)), (k % 2 * 800, k // 2 * 450))
im.crop((0, 0, 1600, 900)).save(R / 'game_fight.jpg', quality=90)
if (R / 'game/day_back/01-close.png').exists():
    im = Image.new('RGB', (1600, 2720)); d = ImageDraw.Draw(im)
    for k, (r, t) in enumerate((('day_back_sprite', 'day, sprite from behind'), ('day_back', 'day, candidate'), ('dungeon_back_sprite', 'dungeon, sprite from behind'), ('dungeon_back', 'dungeon, candidate'))): im.paste(J(r, '01-close.png').crop((0, 220, 1600, 900)), (0, 680 * k)); d.text((12, 680 * k + 10), t, fill=(255, 255, 0), font_size=26)
    im.save(R / 'game_behind.jpg', quality=90)
