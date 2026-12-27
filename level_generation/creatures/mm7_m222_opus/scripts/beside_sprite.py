"""beside_sprite.py: the native sprites (front, three-quarter, side, back) over the finished model in the game -> review/stop_b/beside_sprite.png"""
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; a = Image.open(P / 'review/lead_native/m222_stand.png').convert('RGB'); a = a.resize((2000, round(a.height * 2000 / a.width)), Image.LANCZOS); o = [a]
for f, h in (('game_old_new.png', (480, 960)), ('game_m406_back.png', (480, 960))):
    b = Image.open(P / 'review/stop_b' / f).convert('RGB').crop((0, h[0], 1200, h[1])); o.append(b.resize((2000, 800), Image.LANCZOS))
s = Image.new('RGB', (2000, sum(x.height for x in o))); y = 0
for x in o: s.paste(x, (0, y)); y += x.height
s.save(P / 'review/stop_b/beside_sprite.png'); print(P / 'review/stop_b/beside_sprite.png')
