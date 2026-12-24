"""Rough ideas for the plate's own mark: python3 rough.py <folder for the sheets>"""
import sys

from kit import *

TMP = Path(sys.argv[1])


def panel_fill(canvas, mask):
    canvas.over(np.array([20, 28, 20]) * (1 + 0.12 * noise(canvas.a.shape, 4 * S, 5))[..., None], mask)


def corner_piece(canvas, name, x, y):
    canvas.image(Image.open(FRAME / f'obsidian_frame_{name}.png').convert('RGBA'), x, y, CORNER, CORNER)


def lobe(mode, screen):
    """1: the frame's right side bulges round an enamel roundel."""
    c = Canvas((390, 40, 474, 142))
    cx, cy, r, fillet = 436.0, 90.6, 29.0, 9.0
    circle = np.hypot(c.x - cx, c.y - cy) - r
    rect = np.maximum(c.x - PLATE[2], np.maximum(PLATE[1] - c.y, c.y - PLATE[3]))
    blend = np.clip(0.5 + 0.5 * (circle - rect) / fillet, 0, 1)
    d = circle * (1 - blend) + rect * blend - fillet * blend * (1 - blend)
    zone = (c.x > 412.5) & (c.y > PLATE[1] + 18) & (c.y < PLATE[3] - 18)
    panel_fill(c, (d < -7) & zone)
    angle = np.arctan2(c.y - cy, c.x - cx)
    c2 = Canvas(c.box)
    bent_frame(c2, -d, np.where(circle < rect, angle * r, c.y) + 40)
    c.over(c2.rgb / np.maximum(c2.a, 1e-6)[..., None], c2.a * zone)
    inner = circle + 8.0
    enamel(c, mode, inner, cy - 21, cy + 21)
    ring = np.exp(-((inner - 0.3) / 0.75) ** 2)
    c.over(np.array([176, 138, 78]) * (0.85 + 0.35 * lighting(circle))[..., None], ring * (c.x < 428))
    place_motif(c, mode, (cx, cy), 34)
    corner_piece(c, 'tr', PLATE[2] - CORNER, PLATE[1])
    corner_piece(c, 'br', PLATE[2] - CORNER, PLATE[3] - CORNER)
    c.rgb *= (c.x > 412)[..., None]
    c.a *= c.x > 412
    paste(screen, c)


def cell(mode, screen):
    """2: the plate is longer by one heraldic cell, closed by the frame's own corners."""
    extra = 46.0
    c = Canvas((390, 40, 474, 142))
    right = PLATE[2] + extra
    body = (c.x > 390) & (c.x < right - 5) & (c.y > PLATE[1] + 4) & (c.y < PLATE[3] - 4)
    keep = (c.x > 411.8) | (c.y < 57) | (c.y > 136)
    d = np.maximum(np.maximum(417.5 - c.x, c.x - (right - 8)), np.maximum(PLATE[1] + 8 - c.y, c.y - (PLATE[3] - 8)))
    panel_fill(c, body)
    enamel(c, mode, d, 50, 131)
    top = Image.open(FRAME / 'obsidian_frame_top.png').convert('RGBA')
    bottom = Image.open(FRAME / 'obsidian_frame_bottom.png').convert('RGBA')
    side = Image.open(FRAME / 'obsidian_frame_right.png').convert('RGBA')
    c.image(top, right - CORNER - TILE, PLATE[1], TILE, CORNER)
    c.image(bottom, right - CORNER - TILE, PLATE[3] - CORNER, TILE, CORNER)
    c.image(side, right - CORNER, PLATE[1] + CORNER, CORNER, TILE)
    ridge = np.exp(-((c.x - 416.0) / 1.1) ** 2) * (np.abs(c.y - 90.6) < 41)
    c.over(np.array([150, 116, 66]) * (1.1 - 0.25 * (c.x - 416))[..., None], ridge)
    place_motif(c, mode, (440, 90.6), 36)
    corner_piece(c, 'tr', right - CORNER, PLATE[1])
    corner_piece(c, 'br', right - CORNER, PLATE[3] - CORNER)
    c.rgb *= keep[..., None]
    c.a *= keep
    paste(screen, c)


def strip(mode, screen, title=False):
    """3: the name's row is enamel, the figure inlaid at its right end; the class stands left of it."""
    before = np.asarray(screen.crop((146, 40, 420, 80)), float)
    c = Canvas((146, 40, 420, 80))
    d = np.maximum(np.maximum(150 - c.x, c.x - 414), np.maximum(50 - c.y, c.y - 75.5))
    e = Canvas(c.box)
    enamel(e, mode, d, 46, 80)
    fade = 0.35 + 0.65 * smooth(200, 380, c.x)
    c.over(e.rgb / np.maximum(e.a, 1e-6)[..., None], e.a * fade * 0.9)
    paste(screen, c)
    # The game's text and ornaments go back on top.
    after = np.asarray(screen.crop((146, 40, 420, 80)), float)
    panel = np.array([20, 28, 20], float)
    ink = np.clip((np.abs(before - panel).max(-1) - 14) / 40, 0, 1)[..., None]
    screen.paste(Image.fromarray((before * ink + after * (1 - ink)).astype('uint8')), (146, 40))
    c = Canvas((300, 40, 420, 80))
    place_motif(c, mode, (352, 63), 24)
    paste(screen, c)


def pennant(mode, screen):
    """4: a swallowtail pennant on a brass rod off the frame's right edge."""
    c = Canvas((416, 40, 474, 150))
    x0, x1, top, bottom, notch = 428.0, 462.0, 54.0, 132.0, 120.0
    tail = bottom - (bottom - notch) * (1 - np.abs(c.x - 445) / 17)
    d = np.maximum(np.maximum(x0 - c.x, c.x - x1), np.maximum(top - c.y, c.y - tail))
    enamel(c, mode, d - 0.0, top, bottom)
    fold = 1 + 0.16 * np.sin((c.x - x0) / 34 * 2 * np.pi * 1.5)
    c.rgb *= fold[..., None]
    c.over((168, 132, 72), np.exp(-((d + 2.2) / 0.6) ** 2) * (d < 0))
    place_motif(c, mode, (445, 87), 28)
    rod = np.maximum(np.abs(c.y - 52.5) - 2.0, np.maximum(418 - c.x, c.x - 466))
    c.over(np.array([190, 152, 90]) * (1 - 0.35 * (c.y - 52.5) / 2)[..., None], rod < 0)
    c.over((205, 170, 105), np.hypot(c.x - 466, c.y - 52.5) < 3.4)
    paste(screen, c)


def plaque(mode, screen):
    """5: an enamel title plaque let into the frame's top edge."""
    look_ = MODES[mode]
    face = font('title', 13.5 * S)
    width = face.getlength(look_['title']) / S
    x1 = 396.0
    x0 = x1 - width - 42
    c = Canvas((int(x0) - 6, 26, 404, 62))
    cy, half = 45.0, 9.0
    d = np.maximum(np.abs(c.y - cy) - half, np.maximum(x0 - c.x, c.x - x1) + 0.55 * np.abs(c.y - cy) * 0.9 - 3)
    c.over((0, 0, 0), smooth(2.5, -1, d) * 0.6)
    enamel(c, mode, d, cy - half, cy + half)
    c.over(np.array([172, 134, 74]) * (0.9 + 0.4 * lighting(d))[..., None], np.exp(-((d + 0.9) / 0.8) ** 2))
    place_motif(c, mode, (x0 + 13, cy), 22)
    text = Image.new('RGBA', (c.w, c.h))
    ImageDraw.Draw(text).text(((x0 + 28 - c.box[0]) * S, (cy - c.box[1]) * S), look_['title'], (236, 212, 150), face,
                              'lm')
    data = np.asarray(text, float)
    c.over((10, 6, 4), np.roll(data[..., 3], (S // 2, S // 2), (0, 1)) / 255)
    c.over(data[..., :3], data[..., 3] / 255)
    paste(screen, c)


def seal(mode, screen):
    """6: a wax seal on ribbon tails over the bottom right corner."""
    c = Canvas((390, 100, 470, 190))
    cx, cy = 424.0, 136.0
    for side in (-1, 1):
        t = (c.y - cy) / 38
        middle = cx + side * (5 + 9 * t)
        ribbon = np.maximum(np.abs(c.x - middle) - 5.5, np.maximum(cy - c.y, c.y - cy - 36 - side * 3
                                                                  + 5 * (1 - np.abs(c.x - middle) / 5.5)))
        enamel(c, mode, ribbon, cy, cy + 60)
    angle = np.arctan2(c.y - cy, c.x - cx)
    d = np.hypot(c.x - cx, c.y - cy) - 18 - 0.9 * np.sin(angle * 5 + 1) - 0.6 * np.sin(angle * 8)
    enamel(c, mode, d - 3.5, cy - 20, cy + 20)
    place_motif(c, mode, (cx, cy), 25)
    paste(screen, c)


def watermark(mode, screen):
    """7: the figure as a ghost on the panel, clipped by the row."""
    before = np.asarray(screen.crop((146, 40, 420, 80)), float)
    c = Canvas((200, 49, 411, 76))
    figure = motif(mode)
    height = 62
    c.image(figure, 250, 36, height * figure.width / figure.height, height)
    c.a *= 0.38
    c.rgb *= 0.38
    paste(screen, c)
    after = np.asarray(screen.crop((146, 40, 420, 80)), float)
    ink = np.clip((np.abs(before - np.array([20, 28, 20])).max(-1) - 14) / 40, 0, 1)[..., None]
    screen.paste(Image.fromarray((before * ink + after * (1 - ink)).astype('uint8')), (146, 40))


for mode in MODES:
    screens = []
    for idea in (lobe, cell, strip, pennant, plaque, seal, watermark):
        picture = native(mode)
        idea(mode, picture)
        screens.append(picture)
    screens.append(native(mode))
    look(screens, TMP / f'rough_{mode}.png')
