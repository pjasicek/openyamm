"""Rough studies of the portrait's rim: python3 roughs.py  ->  roughs.png (five ideas, Lone hero above, Solo run below)."""
from PIL import ImageDraw
from kit import *


def emblem(name):
    e = Image.open(ROOT / 'assets' / f'emblem_{name}.png').convert('RGBA')
    return e.crop(e.getchannel('A').getbbox())


def cut_figure(name, letter):
    rgb, a = figure(name, letter)
    lab, count = label(a > 0.35)
    # The frame of the emblem is the component that spans most; the figure is the largest one inside it.
    best, size = 0, 0
    for k in range(1, count + 1):
        ys, xs = np.nonzero(lab == k)
        if xs.max() - xs.min() < 690 and len(ys) > size:
            best, size = k, len(ys)
    near = gaussian_filter((lab == best).astype(float), 2) > 0.05
    a = a * near
    ys, xs = np.nonzero(a > 0.1)
    return save_rgba(rgb, a, (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))


WOLF, WOLF_A = cut_figure('lone', 'b'), cut_figure('lone', 'a')
FIST = cut_figure('solo', 'a')


def leaves(c, colour, spans, out=1.2, length=9.5, width=4.6, step=8.5, lean=0.55, kind=blade, inner=True):
    for start, end in spans:
        sign = 1 if end > start else -1
        for k in range(int(abs(end - start) / step) + 1):
            th = start + sign * k * step
            tangent = (at(th + sign * 0.5) - at(th - sign * 0.5))
            tangent /= np.hypot(*tangent)
            o = outward(th)
            if inner:
                m = c.mask(kind(at(th, -0.6), tangent - o * lean * 0.8, length * 0.8, width * 0.85, 0))
                c.shadow(m, 0.4, 0.2, 0.5, 0.5)
                c.metal(m, np.array(colour) * 0.8, 1.6)
            m = c.mask(kind(at(th, out), tangent + o * lean, length, width, 0))
            c.shadow(m, 0.4, 0.2, 0.5, 0.5)
            c.metal(m, colour, 1.6)


def finish(c):
    c.cut(sockets_keep(c))
    return c.pieces()


def r1(mode):
    c = Canvas()
    if mode == 'lone':
        c.metal(c.mask(ring(4.4)), IRON, 1.8)
        for s in (1, -1):
            for k, (th, ln) in enumerate(((22, 8), (29, 10), (36, 9))):
                t = -90 + s * th
                tan = (at(t + 1) - at(t - 1)) * s
                c.metal(c.mask(fang(at(t, 0.5), outward(t) + tan / np.hypot(*tan) * 0.9, ln, 5, -s * 2)), IRON, 1.6)
        c.image(emblem('lone'), CX - 18.5, 0.6, 37)
    else:
        c.metal(c.mask(ring(4.4)), GOLD, 1.8)
        leaves(c, GOLD, [(-68, -30), (-112, -150)])
        c.image(emblem('solo'), CX - 19, 0.6, 38)
    return finish(c)


def r2(mode):
    c = Canvas()
    if mode == 'lone':
        c.metal(c.mask(ring(4.4)), IRON, 1.8)
        leaves(c, SILVER, [(-52, -20), (-122, -160)], length=11, width=5, step=7, lean=0.7, kind=fang)
        c.image(WOLF, CX - 22, 0.8, 42)
    else:
        c.metal(c.mask(ring(4.4)), GOLD, 1.8)
        leaves(c, GOLD, [(-78, -30), (-102, -150)], length=13, width=5, step=7, lean=0.5)
        c.image(FIST, CX - 21, 0.4, 32)
    return finish(c)


def r3(mode):
    c = Canvas()
    c.metal(c.mask(ring(4.2)), BRASS, 1.8)
    if mode == 'lone':
        leaves(c, IRON, [(65, 20), (113, 125)], kind=fang, inner=False)
        c.image(emblem('lone'), CX - 17, 139.5, 34)
    else:
        leaves(c, GOLD, [(65, 20), (113, 125)])
        c.image(emblem('solo'), CX - 18, 141, 36)
    return finish(c)


def r4(mode):
    c = Canvas()
    if mode == 'lone':
        for th in range(-150, 150, 15):
            c.metal(c.mask(fang(at(th, 1), outward(th), 7, 6, 1.5)), IRON, 1.8)
        c.metal(c.mask(ring(6.4)), IRON, 1.6)
        c.metal(c.mask(ring(2.4)), (150, 20, 22), 1.0)
    else:
        c.metal(c.mask(ring(6.4)), GOLD, 1.6)
        c.metal(c.mask(ring(2.4)), (18, 110, 98), 1.0)
        for th in range(-150, 150, 15):
            p = at(th, 0)
            c.metal(c.mask(lambda q: (q.arc(p[0], p[1], 2.8, 0, 7), q.fill())), GOLD, 2.4)
    return finish(c)


def r5(mode):
    c = Canvas()
    if mode == 'lone':
        c.metal(c.mask(ring(4.4)), IRON, 1.8)
        leaves(c, SILVER, [(20, -18), (60, 120)], length=12, width=5.5, step=7, lean=0.6, kind=fang)
        c.image(WOLF, 92, 122, 50, flip=True)
    else:
        c.metal(c.mask(ring(4.4)), GOLD, 1.8)
        leaves(c, GOLD, [(15, -18), (70, 120)])
        c.image(FIST, 101, 116, 40)
    return finish(c)


if __name__ == '__main__':
    ideas = [r1, r2, r3, r4, r5]
    sheet = Image.new('RGB', (5 * 480, 2 * 540 + 2 * 200))
    for i, f in enumerate(ideas):
        for j, mode in enumerate(('lone', 'solo')):
            shot = composite(f(mode), mode)
            sheet.paste(shot.crop((0, 0, 160, 180)).resize((480, 540), Image.LANCZOS), (480 * i, 540 * j))
            sheet.paste(shot.crop((0, 0, 440, 200)), (480 * i, 1080 + 200 * j))
    sheet.save(HERE / 'roughs.png')
