"""Five views of one native frame with a 10 px grid, x counted from the sprite's middle (column 128), y as height above row 256: native_five.py sa af ..."""
import sys
from native_sheets import *
for fr in sys.argv[1:]:
    c = []; z = 6
    for v in '01234':
        a = load(f'm628{fr}{v}'); b = [int(q) for q in box(a)]; r = (b[0] - 3, b[1] - 3, b[2] + 3, 256); im = Image.fromarray(a).crop(r); g = Image.new('RGB', im.size, (120, 120, 140)); g.paste(im, (0, 0), im); g = g.resize((im.width * z, im.height * z), 0); d = ImageDraw.Draw(g)
        for x in range((r[0] - 128) // 10 * 10, r[2] - 128, 10): X = (x + 128 - r[0]) * z; d.line([(X, 0), (X, g.height)], (255, 0, 255) if x == 0 else (90, 170, 200)); d.text((X + 2, 1), str(x), (255, 255, 0))
        for h in range(0, 256 - r[1], 10): Y = (256 - h - r[1]) * z; d.line([(0, Y), (g.width, Y)], (255, 0, 255) if h % 50 == 0 else (90, 170, 200)); d.text((1, Y - 11), str(h), (255, 255, 0))
        c.append(g)
    for k, part in enumerate((c[:3], c[3:])):
        S = Image.new('RGB', (sum(x.width + 8 for x in part), max(x.height for x in part))); X = 0
        for x in part: S.paste(x, (X, S.height - x.height)); X += x.width + 8
        S.save(P / f'work/tmp/five_{fr}_{k}.png'); print(fr, k, S.size)
