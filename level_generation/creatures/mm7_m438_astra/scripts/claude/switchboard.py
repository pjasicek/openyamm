"""switchboard.py: the level switches in the game. The same three shots of the three zombies with the near level and LOD1, LOD2, LOD3 forced, and with the level the game chooses itself."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
O = Path(__file__).resolve().parents[2] / 'review/claude/stopE'; fo = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
R = [('day', 'near level'), ('far1', 'LOD1'), ('far2', 'LOD2'), ('far3', 'LOD3'), ('free', 'chosen by the game')]
F = sorted(x.name for x in (O / 'game/day').iterdir() if x.suffix.lower() in ('.png', '.jpg', '.bmp')); rows = []
for f in F:
    ims = [Image.open(O / 'game' / r / f).convert('RGB') for r, _ in R]; w, h = ims[0].size; box = (int(w * .2), int(h * .12), int(w * .8), int(h * .95)); rows.append([i.crop(box) for i in ims])
W_ = 620; H_ = round(W_ * rows[0][0].height / rows[0][0].width); im = Image.new('RGB', (len(R) * W_, len(F) * (H_ + 26)), (24, 26, 30)); d = ImageDraw.Draw(im)
for y, (f, row) in enumerate(zip(F, rows)):
    for x, i in enumerate(row): im.paste(i.resize((W_ - 4, H_), Image.LANCZOS), (x * W_, y * (H_ + 26) + 26)); d.text((x * W_ + 6, y * (H_ + 26) + 2), f'{R[x][1]}, {f.split(".")[0]}', fill=(255, 220, 120), font=fo)
im.save(O / 'switch.jpg', quality=92); print(im.size)
