"""Makes the two finalists: python3 finals.py

final1  Corner medal: the name frame's outline swells into an enamel medal at its top right corner.
final2  End shield: the frame's right side ends in an enamel shield (Lone hero) or medal (Solo run), its brass recast."""
from kit import *
from rough import COL
from rough2 import BRASS, SILVER, panel_frame

METALS = {'lone': SILVER, 'solo': BRASS}


def leaves(c, r, medal):
    """The frame's own corner leaves, moved out along both edges so that they grow from under the medal."""
    for ox, oy in ((-8, 0), (0, 7)):
        rgba = stretch('tr', c, FRAME[2] - 29 + ox, FRAME[1] + oy)
        soft = ndimage.gaussian_filter(rgba[..., :3], (N * 0.35, N * 0.35, 0))
        ex, ey = (c.x - FRAME[2] + 29 - ox) / 29, (c.y - FRAME[1] - oy) / 29
        leaf = ((ex > 0.10) & (ex < 0.50) & (ey < 0.45)) if ox else ((ey > 0.38) & (ey < 0.88) & (ex > 0.66))
        c.put(rgba[..., :3], warm(soft) * leaf * rgba[..., 3] / 255 * (medal > -2))


def corner_medal(mode):
    c = Canvas((378, 4, 462, 92))
    centre, radius = (428, 38), 25
    m = disc(c, centre, radius)
    r = frame_rect(c)
    d = union(r, m, 10)
    corner = (c.y < 57) | (c.x > 411.5)
    c.put(COL, (d < 0) & (r > -20) & (c.x > 390) & (c.y < 78) & corner)
    b = Canvas(c.box)
    border(b, d, np.where(c.y < 60, c.x, c.y), 1)
    b.fade(corner * np.minimum(smooth((c.x - 386) / 8), smooth((82 - c.y) / 8)))
    c.put(b.rgb / np.maximum(b.a, 1e-6)[..., None], b.a)
    leaves(c, r, m)
    depth = border(c, m, around(c, centre, radius), 0.72, METALS[mode])
    enamel(c, m + depth, mode, centre, 20)
    glyph(c, mode, (centre[0], centre[1] + 0.3), 32 if mode == 'lone' else 34)
    return [c]


def end_shield(mode):
    metal = METALS[mode]
    layers = []
    for box in ((152, 40, 396, 54), (152, 134, 396, 141)):
        c = Canvas(box)
        panel_frame(c, metal)
        layers.append(c)
    c = Canvas((396, 36, 474, 144))
    centre = (444, 90)
    m = shield(c, (441, 87), 26, 30, 43) if mode == 'lone' else disc(c, centre, 29)
    r = frame_rect(c)
    d = union(r, m, 7)
    panel_frame(c, metal)
    c.fade(((c.y < 52.5) | (c.x > 412.5) | (c.y > 134.5)) * 1.0)
    # The stone runs out from the frame's side into the shield's; the frame's outer lip goes where they join.
    b = Canvas(c.box)
    border(b, d, c.y, 1, metal)
    joint = smooth((r + 2.6) / 0.8) * smooth((d - r + 0.02) / -0.3)
    c.put(b.rgb / np.maximum(b.a, 1e-6)[..., None], b.a * joint)
    c.put((4, 6, 5), 0.55 * smooth(1 - m / 2.2) * (r < 0) * (c.x > 412.5))
    depth = border(c, m, around(c, centre, 29), 0.8, metal)
    enamel(c, m + depth, mode, centre, 26)
    glyph(c, mode, (441, 84.5) if mode == 'lone' else (444, 90.3), 40 if mode == 'lone' else 41)
    return layers + [c]


if __name__ == '__main__':
    for number, draw in ((1, corner_medal), (2, end_shield)):
        for mode in MODES:
            image = native(mode)
            layers = draw(mode)
            for c in layers:
                image = c.over(image)
            image.save(HERE / f'final{number}_{mode}.png')
            layers[-1].at(4).save(HERE / f'final{number}_{mode}_piece.png')
            for name, c in zip(('top', 'bottom'), layers[:-1]):
                c.at(4).save(HERE / f'final{number}_{mode}_{name}_piece.png')
