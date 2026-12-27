"""The rejected attack against the new one: attack_strip.py -> review/attack2_side.png and attack2_player.png (every second frame, old above, new below, frame numbers on the picture) and review/attack2_film.gif
(30 frames a second; left old, right new; above the side, below the player's eye). Old clip: work/clips_attack1.npz."""
from trace import *
from PIL import Image, ImageDraw
A, B = dict(np.load(P / 'work/clips_attack1.npz')), dict(np.load(P / 'work/clips.npz')); nA, nB = len(A['attack|t']), len(B['attack|t'])
def side(c, f, px): return Image.fromarray((255 * fast.draw(*full(c, 'attack', f), -90, 0, (0, -.45, .98), 2.3, px, 2)).astype('u1'))
def eye(c, f, px): x = full(c, 'attack', f); return Image.fromarray((255 * fast.draw(seen(x[0]), x[1], x[2], 0, 0, (0, 1.9, -.36), 3.0, px, 2)).astype('u1'))
def strip(fn, out, px=430, cols=9):
    fr = list(range(0, nB, 2)); parts = [fr[i:i + cols] for i in range(0, len(fr), cols)]; im = Image.new('RGB', (cols * px, len(parts) * 2 * px + 12 * len(parts)), (20, 20, 20)); d = ImageDraw.Draw(im)
    for a, p in enumerate(parts):
        for i, f in enumerate(p):
            for row, (c, n, w) in enumerate(((A, nA, 'old'), (B, nB, 'new'))):
                y = a * (2 * px + 12) + row * px; im.paste(fn(c, min(f, n - 1), px), (i * px, y)); d.text((i * px + 8, y + 8), f'{w} {f}  {f / 30:.2f} s' + ('  next to the hit (23)' if f in (22, 24) else ''), fill=(255, 255, 120) if row else (255, 170, 150), font_size=20)
    im.save(P / 'review' / out); print('PICTURE', P / 'review' / out, im.size)
if __name__ == '__main__':
    strip(side, 'attack2_side.png'); strip(eye, 'attack2_player.png'); fr = []
    for f in range(nB):
        im = Image.new('RGB', (960, 960))
        for x, (c, n) in enumerate(((A, nA), (B, nB))): im.paste(side(c, min(f, n - 1), 480), (x * 480, 0)); im.paste(eye(c, min(f, n - 1), 480), (x * 480, 480))
        d = ImageDraw.Draw(im); d.text((8, 8), 'old', fill=(255, 170, 150), font_size=22); d.text((488, 8), 'new', fill=(255, 255, 120), font_size=22); fr.append(im)
    d = [30 if i % 3 else 40 for i in range(nB)]; d[-1] = 500; fr[0].save(P / 'review/attack2_film.gif', save_all=True, append_images=fr[1:], duration=d, loop=0); print(nB, 'frames')
