"""The two finalists of the portrait study: python3 finals.py
finalN_<mode>.png the 1600x900 capture with the design, finalN_<mode>_piece.png the art at 4x (its box starts at the
screen's top left corner), check.png the sheet they were judged on."""
from kit import *

FUR = (186, 180, 172)


def distance(mask):
    """Signed distance in screen pixels, negative inside."""
    return np.where(mask > 0.5, -distance_transform_edt(mask > 0.5), distance_transform_edt(mask <= 0.5)) / N


def smooth_union(a, b, fillet):
    blend = np.clip(0.5 + 0.5 * (b - a) / fillet, 0, 1)
    return b * (1 - blend) + a * blend - fillet * blend * (1 - blend)


def band(d, inner, outer):
    """The strip between two offsets of an outline, antialiased."""
    return np.clip((d - inner) * N + 0.5, 0, 1) * np.clip((outer - d) * N + 0.5, 0, 1)


def oval(c):
    c.save()
    c.translate(CX, CY)
    c.scale(RX, RY)
    c.arc(0, 0, 1, 0, 2 * math.pi)
    c.restore()
    c.fill()


def tangent(theta, sign):
    t = (at(theta + 0.5) - at(theta - 0.5)) * sign
    return t / np.hypot(*t)


def branch(c, start, end, step, piece):
    """Calls piece(theta, sign, share) from the tip of a branch to its root, so that each covers the one behind it."""
    sign = 1 if end > start else -1
    count = int(abs(end - start) / step)
    for k in range(count, -1, -1):
        piece(start + sign * k * step, sign, k / max(1, count))


def laurel(c, start, end, step=7.5, length=10.5, width=5.0):
    def leaf(th, sign, share):
        size = 1 - 0.25 * share
        o, t = outward(th), tangent(th, sign)
        for side, lean, tone in ((-1, 0.42, 0.78), (1, 0.62, 1.0)):
            m = c.mask(blade(at(th + (2 if side < 0 else 0) * sign, 0.8 * side), t + o * lean * side,
                             length * size * (0.8 if side < 0 else 1), width * size))
            c.shadow(m, 0.35, 0.2, 0.5, 0.55)
            c.metal(m, np.array(GOLD) * tone, 1.9, 1.0, 0.55, 0.45)
    branch(c, start, end, step, leaf)


def fur(c, start, end, bristle=0.6, grow=1.0):
    """The wolf's mane: ragged locks that sweep along the rim from the figure and thin out."""
    rng = np.random.default_rng(7)

    def lock(th, sign, share):
        size = (1 - 0.4 * share) * grow
        o, t = outward(th), tangent(th, sign)
        for off, lean, tone in ((-1.4, -0.3, 0.7), (1.6, 0.75, 0.86), (0.4, 0.3, 1.0)):
            lean = lean * bristle / 0.6 if lean > 0 else lean
            lean += rng.uniform(-0.1, 0.12)
            long = 14 * size * rng.uniform(0.85, 1.2)
            m = c.mask(blade(at(th + rng.uniform(-1, 1), off * size), t + o * lean, long, 4.6 * size,
                             -sign * 2.2 * size))
            c.shadow(m, 0.35, 0.2, 0.5, 0.6)
            c.metal(m, np.array(FUR) * tone, 2.6, 0.9, 0.35, 0.5)
    branch(c, start, end, 4.6, lock)


def rim(c, outlines, mode):
    """The medallion's rim along one or more outlines at once, so that they meet without a seam. Lone hero: the shield's
    own frame, iron between two gilt edges. Solo run: gold."""
    def strip(inner, outer):
        return np.max([band(d, inner, outer) for d in outlines], axis=0)

    if mode == 'lone':
        c.metal(strip(-2.4, 2.2), (184, 146, 80), 1.0, 1.0, 0.35, 0.3)
        c.metal(strip(-1.4, 1.1), (98, 96, 102), 1.1, 0.9, 0.5, 0.2)
    else:
        c.metal(strip(-2.3, 2.1), GOLD, 2.1, 1.0, 0.5, 0.35)


def shield(c):
    """The Lone hero's shield, flat along the screen's edge: the rim's middle line."""
    left, right, top = CX - 17, CX + 17, 2.6
    c.move_to(left, top)
    c.line_to(right, top)
    c.line_to(right, top + 15)
    c.curve_to(right, top + 27, CX + 9, top + 34, CX, top + 40)
    c.curve_to(CX - 9, top + 34, left, top + 27, left, top + 15)
    c.close_path()
    c.fill()


def disc(c):
    c.arc(CX, 19.8, 17.2, 0, 2 * math.pi)
    c.fill()


def crest(mode):
    """1: the rim rises at its crown and closes round the emblem."""
    c = Canvas()
    ring_d = distance(c.mask(oval))
    if mode == 'lone':
        fur(c, -68, -22, 1.0, 0.8)
        fur(c, -112, -140, 1.0, 0.8)
        plate, field = distance(c.mask(shield)), np.array([134, 10, 16], float)
    else:
        laurel(c, -65, -22)
        laurel(c, -115, -140)
        plate, field = distance(c.mask(disc)), np.array([14, 78, 68], float)
    union = smooth_union(ring_d, plate, 7.0)
    c.shadow((plate < 1.8).astype(float), 1.4, 0.4, 1.2, 0.7)
    # The corners between the oval and the emblem, then the emblem's field, lit from the upper left.
    c.over(field * 0.35, np.clip(-union * N, 0, 1) * (ring_d > -1))
    y, x = np.mgrid[0:c.h, 0:c.w] / N
    glow = np.clip(1.25 - 0.022 * (x - CX + 17) - 0.016 * y, 0.5, 1.3) * (1 - 0.5 * np.clip((plate + 5) / 4, 0, 1))
    c.over(field * glow[..., None], np.clip(-plate * N, 0, 1))
    rim(c, [union, np.where(ring_d < 6, plate, 99.0)], mode)
    if mode == 'lone':
        c.image(cut_figure('lone', 'a'), CX - 13.6, 5.2, 27, shadow=0.8)
    else:
        c.image(cut_figure('solo', 'a'), CX - 15.2, 1.4, 25.5, shadow=0.8)
    return c


def beast(mode):
    """2: the rim turns into the mane of the wolf, or the laurel of the gauntlet, that sits on its lower right."""
    c = Canvas()
    ring_d = distance(c.mask(oval))
    rim(c, [ring_d], mode)
    if mode == 'lone':
        fur(c, 30, -24)
        fur(c, 62, 122)
        c.image(cut_figure('lone', 'b'), 95.5, 122, 50, flip=True, shadow=0.75)
    else:
        laurel(c, 18, -24)
        laurel(c, 70, 122)
        c.image(cut_figure('solo', 'a'), 96, 107, 43, shadow=0.75)
    return c


def main():
    shots = []
    for number, design in ((1, crest), (2, beast)):
        for mode in ('lone', 'solo'):
            c = design(mode)
            c.pieces().convert('RGBA').save(HERE / f'final{number}_{mode}_piece.png')
            c.cut(sockets_keep(c))
            shot = composite(c.pieces(), mode)
            shot.save(HERE / f'final{number}_{mode}.png')
            shots.append(shot)
    sheet = Image.new('RGB', (4 * 540, 810))
    for i, shot in enumerate(shots):
        sheet.paste(shot.crop((0, 0, 180, 190)).resize((540, 570), Image.LANCZOS), (540 * i, 0))
        sheet.paste(shot.crop((0, 0, 520, 200)), (540 * i, 600))
    sheet.save(HERE / 'check.png')


if __name__ == '__main__':
    main()
