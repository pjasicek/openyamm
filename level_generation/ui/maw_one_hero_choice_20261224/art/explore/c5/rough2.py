"""Second round: the corner medal's variants and the frame accents."""
import sys

from kit import *
from rough import COL, medal

OUTDIR = Path(sys.argv[1] if len(sys.argv) > 1 else '.')
SILVER = ((40, 43, 50), (150, 156, 166), (246, 248, 252))
BRASS = ((52, 34, 10), (188, 138, 58), (255, 226, 150))
CRIMSON = ((40, 2, 6), (176, 22, 30), (255, 140, 128))
TEAL = ((2, 26, 28), (10, 128, 122), (150, 240, 226))


def corner(mode, shape='disc', leaves=True, accents=False, colour=False):
    c = Canvas((378, 4, 460, 92))
    centre = (425, 41) if shape == 'disc' or mode == 'solo' else (425, 40)
    m = disc(c, centre, 25) if shape == 'disc' or mode == 'solo' else shield(c, centre, 22.5, 23, 29)
    metal = (SILVER if mode == 'lone' else BRASS) if accents else (CRIMSON if mode == 'lone' else TEAL) if colour \
        else None
    r = frame_rect(c)
    if metal is not None:
        panel_frame(c, metal)
        c.fade(((c.y < 52.5) | (c.x > 412.5)) * 1.0)
    d = union(r, m, 10)
    corner_zone = (r > -20) & (c.x > 390) & (c.y < 70) & ((c.x > 411) | (c.y < 57))
    c.put(COL, (d < 0) & corner_zone)
    b = Canvas(c.box)
    along = np.where(c.y < 60, c.x, c.y)
    border(b, d, along, 1, metal)
    zone = (c.x > 384) & (c.y < 84) & ((c.y < 57) | (c.x > 411))
    b.fade(zone * np.minimum(smooth((c.x - 386) / 8), smooth((82 - c.y) / 8)))
    c.put(b.rgb / np.maximum(b.a, 1e-6)[..., None], b.a)
    if leaves:
        for ox, oy, part in ((-17, 0, c.x < 414), (0, 17, c.y > 52)):
            rgba = stretch('tr', c, FRAME[2] - 29 + ox, FRAME[1] + oy)
            rgb = rgba[..., :3]
            soft = ndimage.gaussian_filter(rgb, (N * 0.35, N * 0.35, 0))
            ex, ey = (c.x - FRAME[2] + 29 - ox) / 29, (c.y - FRAME[1] - oy) / 29
            leaf = ((ex > 0.10) & (ex < 0.52) & (ey < 0.45)) if ox else ((ey > 0.48) & (ey < 0.88) & (ex > 0.55))
            w = warm(soft) * leaf * part
            if metal is not None:
                rgb = tint(rgb, metal)
            c.put(rgb, w * rgba[..., 3] / 255)
    depth = border(c, m, around(c, centre, 25), 0.72, metal)
    enamel(c, m + depth, mode, centre, 20)
    glyph(c, mode, centre, 32)
    return c


def strips(mode, metal, gems):
    """The recast frame in narrow canvases: what the game draws over the border (sockets, meters) stays."""
    out = []
    for box in ((152, 40, 396, 54), (396, 40, 426, 141), (152, 134, 396, 141)):
        c = Canvas(box)
        panel_frame(c, metal)
        if box[0] == 396:
            c.fade(((c.y < 52.5) | (c.x > 412.5) | (c.y > 134.5)) * 1.0)
            for p in gems:
                gem(c, mode, p, 5)
        out.append(c)
    return out


def show(mode, layers):
    image = native(mode)
    for layer in layers:
        image = layer.over(image)
    return image


def with_strips(mode, metals):
    return strips(mode, metals[mode], [(418.6, 133.9)]) + [corner(mode, accents=metals is METALS,
                                                                  colour=metals is COLOURS)]


METALS = {'lone': SILVER, 'solo': BRASS}
COLOURS = {'lone': CRIMSON, 'solo': TEAL}


IDEAS = {'plain': lambda m: [corner(m, leaves=False)], 'leaves': lambda m: [corner(m)],
         'shield': lambda m: [corner(m, 'shield')], 'metal': lambda m: with_strips(m, METALS),
         'colour': lambda m: with_strips(m, COLOURS),
         'trim': lambda m: strips(m, METALS[m], [(418.6, 46.3), (418.6, 133.9)])}
if __name__ == '__main__':
    sheet = Image.new('RGB', (1050, 210 * len(IDEAS)))
    big = Image.new('RGB', (1800, 900))
    for row, (name, draw) in enumerate(IDEAS.items()):
        for i, mode in enumerate(MODES):
            image = show(mode, draw(mode))
            sheet.paste(image.crop((0, 0, 520, 200)), (i * 530, row * 210))
            big.paste(image.crop((350, 5, 470, 155)).resize((360, 450), Image.LANCZOS),
                      ((row % 5) * 360, i * 450)) if row else None
    sheet.save(OUTDIR / 'rough2_1x.png')
    big.save(OUTDIR / 'rough2_big.png')
