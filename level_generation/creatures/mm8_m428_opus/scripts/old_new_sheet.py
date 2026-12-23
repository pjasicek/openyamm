"""review/installed_old_new.png: the old installed model on the left, the new one on the right, same places and light, HUD off (review/ingame/old_* and inst_*, scripts/inst_shots.sh)."""
import glob; from pathlib import Path; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1] / 'review'
B = (180, 250, 1420, 900); M = (260, 260, 1300, 800); D = (260, 380, 1300, 920)
ROWS = [('front, three tiers', 'old_near/*close', 'inst_near/*close', B), ('back', 'old_back/*close', 'inst_back/*close', B), ('faces', 'old_look/*look_01', 'inst_look/*look_01', (0, 200, 1600, 900)), ('dark place', 'old_dark/*close', 'inst_dark/*close', (180, 280, 1420, 890)),
        ('walk', 'old_attack/clip_07', 'inst_walk/clip_07', M), ('attack (the old one had none, it walked)', 'old_attack/clip_11', 'inst_attack/clip_11', M), ('falling', 'old_death/clip_04', 'inst_death/clip_19', D), ('at the end of the fall', 'old_death/clip_13', 'inst_death/clip_10', D)]
g = lambda f, b: Image.open(sorted(glob.glob(f'{P}/ingame/{f}.png'))[0]).convert('RGB').crop(b); W = 1000; H = [W * (b[3] - b[1]) // (b[2] - b[0]) for *_, b in ROWS]; S = Image.new('RGB', (2 * W + 10, sum(H) + 10 * len(H))); d = ImageDraw.Draw(S); y = 0
for (t, a, b, box), h in zip(ROWS, H):
    for k, f in enumerate((a, b)): S.paste(g(f, box).resize((W, h), 3), (k * (W + 10), y)); d.text((k * (W + 10) + 10, y + 8), ('OLD: ' if k == 0 else 'NEW: ') + t, fill='white', font_size=28, stroke_width=2, stroke_fill='black')
    y += h + 10
S.save(P / 'installed_old_new.png'); print(S.size)
