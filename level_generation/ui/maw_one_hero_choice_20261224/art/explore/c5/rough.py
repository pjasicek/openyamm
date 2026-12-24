"""Rough ideas side by side: python3 rough.py <output folder>"""
import sys

from kit import *

OUTDIR = Path(sys.argv[1] if len(sys.argv) > 1 else '.')
COL = np.array([19, 28, 20], float)


def medal(c, mode, centre, half, up, down):
    return shield(c, centre, half, up, down) if mode == 'lone' else disc(c, centre, (half + (up + down) / 2) / 2)


def end_cap(mode):
    c = Canvas((404, 30, 484, 150))
    centre = (440, 88)
    m = medal(c, mode, centre, 29, 34, 40)
    r = frame_rect(c)
    d = union(r, m, 7)
    near = smooth((c.x - 413) / 3)
    c.put(COL, (d < 0) * near)
    along = np.where(m < r + 2, around(c, centre, 32), c.y)
    q = 0.8
    depth = border(c, np.maximum(d, m) if False else m, around(c, centre, 32), q)
    outer = (d < 0) & (r > -9) & (m > 0)
    e = Canvas(c.box)
    border(e, d, c.y, 1)
    c.put(np.where(outer[..., None], e.rgb, c.rgb), outer * near)
    enamel(c, m + depth, mode, centre, 26)
    glyph(c, mode, (centre[0], centre[1] + (0 if mode == 'lone' else 0)), 44)
    return c


def corner(mode):
    c = Canvas((380, 4, 464, 88))
    centre = (425, 41)
    m = disc(c, centre, 25)
    r = frame_rect(c)
    d = union(r, m, 10)
    c.put(COL, (d < 0) & (r > -20) & (c.x > 390) & (c.y < 70) & ((c.x > 411) | (c.y < 57)))
    along = np.where(m < r + 1, around(c, centre, 25), np.where(c.y < 60, c.x, c.y))
    b = Canvas(c.box)
    depth = border(b, d, along, 1)
    c.put(b.rgb, b.a)
    depth = border(c, m, around(c, centre, 25), 0.72) if True else depth
    enamel(c, m + depth, mode, centre, 20)
    glyph(c, mode, centre, 32)
    keep = (m < 1) | (c.y < 57) | (c.x > 411)
    c.fade(keep * np.where(m < 1, 1, np.minimum(smooth((c.x - 384) / 8), smooth((84 - c.y) / 8))))
    return c


def crest(centre, half=19):
    def draw(mode):
        c = Canvas((int(centre[0]) - 36, max(0, int(centre[1]) - 36), int(centre[0]) + 36, int(centre[1]) + 36))
        m = medal(c, mode, centre, half, half + 1, half + 4)
        depth = border(c, m, around(c, centre, 20), 0.55)
        enamel(c, m + depth, mode, centre, 20)
        glyph(c, mode, centre, half * 1.6)
        return c
    return draw


IDEAS = {'cap': end_cap, 'corner': corner, 'foot': crest((75, 163)), 'pediment': crest((285, 40))}
if __name__ == '__main__':
    sheet = Image.new('RGB', (1050, 210 * len(IDEAS)))
    big = Image.new('RGB', (1800, 700))
    for row, (name, draw) in enumerate(IDEAS.items()):
        for i, mode in enumerate(MODES):
            c = draw(mode)
            image = c.over(native(mode))
            sheet.paste(image.crop((0, 0, 520, 200)), (i * 530, row * 210))
            p = c.at(4)
            x = (c.box[0] + c.box[2]) // 2 - 45
            y = max(0, (c.box[1] + c.box[3]) // 2 - 70)
            big.paste(image.crop((x, y, x + 90, y + 140)).resize((225, 350), Image.LANCZOS), (row * 450, i * 350))
            p = p.resize((225, 225 * p.height // p.width), Image.LANCZOS)
            big.paste(p, (row * 450 + 225, i * 350), p)
    sheet.save(OUTDIR / 'rough_1x.png')
    big.save(OUTDIR / 'rough_big.png')
