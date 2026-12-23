"""eye_walk_picture.py: review/eye_fix.png (head at LOD0-3 installed over candidate in the third look, then play distance in the game) and review/walk_strip.png (six moments of the walk: original, installed, candidate; front and side) from the pictures of work/viewer and review/ingame."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1]; F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 24); O = P / 'work/viewer'
def text(im, x, y, s): d = ImageDraw.Draw(im); d.rectangle(d.textbbox((x, y), s, font=F), fill=(20, 22, 26)); d.text((x, y), s, font=F, fill='white')
w = Image.new('RGB', (2000, 2 * 600 + 620), (30, 32, 36))
for l in range(4):
    a = Image.open(O / f'out/mm7_m312_t3_lod{l}.png').convert('RGB')
    for r, x in enumerate((262, 817)): w.paste(a.crop((x + 50, 95, x + 500, 583)).resize((500, 542)), (l * 500, r * 600 + 40)); text(w, l * 500 + 8, r * 600 + 6, f'LOD{l} ' + ('installed' if r == 0 else 'candidate'))
for i, (n, s) in enumerate((('eye_oldf3_L3', 'game, LOD3 forced, installed'), ('eye_f3_L3', 'game, LOD3 forced, candidate'))): w.paste(Image.open(P / f'review/ingame/{n}/01-face.png').convert('RGB').crop((300, 480, 1300, 820)).resize((666, 226)), (i * 667, 1260)); text(w, i * 667 + 8, 1226, s)
for i, (n, s) in enumerate((('eye_oldplay', 'play distance, installed'), ('eye_play', 'play distance, candidate'))): w.paste(Image.open(P / f'review/ingame/{n}/02-near.png').convert('RGB').crop((450, 430, 1150, 680)).resize((666, 238)), (i * 667, 1530)); text(w, i * 667 + 8, 1494, s)
w.paste(Image.open(P / 'review/ingame/eye_play/02-near.png').convert('RGB').crop((720, 430, 860, 670)).resize((308, 528)), (1510, 1262)); text(w, 1342, 1226, 'play distance x2.2, candidate')
w.save(P / 'review/eye_fix.png')
w = Image.new('RGB', (6 * 330, 6 * 440), (30, 32, 36))
for r, (v, i, m, s) in enumerate([(v, *q) for v in ('front', 'side') for q in (('orig', 'old', 'original'), ('mm7_m312', 'old', 'installed'), ('mm7_m312', 'new', 'candidate'))]):
    for k in range(6):
        a = Image.open(O / f'walk/{i}_w_{v}_{m}_{k}.png').convert('RGB'); w.paste(a.crop((390, 48, 920, 755)).resize((330, 440)), (k * 330, r * 440))
    text(w, 6, r * 440 + 6, f'{v}, {s}')
w.save(P / 'review/walk_strip.png')
