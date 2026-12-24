"""Checks of the finalists that the captures cannot show: other faces, the red danger glow, the rage arc, 720p.
python3 stress.py -> stress.png (run finals.py first)"""
from PIL import ImageDraw
from kit import *

ICONS = Path('/home/pjasicek/github/OpenYAMM/assets_dev/engine/icons_x2')
FACES = ['7pc01-01', '7pc05-01', '7pc13-01', '7pc19-01', '9pc04-01', '9pc12-01', '9pc24-01', '9pc41-01']
S = 4


def ellipse_mask(rx, ry):
    m = Image.new('L', (BOX_W * S, BOX_H * S))
    ImageDraw.Draw(m).ellipse([(CX - rx) * S, (CY - ry) * S, (CX + rx) * S, (CY + ry) * S], fill=255)
    return m


def shot(design, mode, face, glow=None, rage=False):
    capture = Image.open(ROOT / 'native' / ('play_fp.png' if mode == 'lone' else 'play_solo.png')).convert('RGB')
    base = capture.crop((0, 0, BOX_W, BOX_H)).resize((BOX_W * S, BOX_H * S), Image.LANCZOS)
    sockets = Image.new('L', base.size)
    for x, y, r in SOCKETS:
        ImageDraw.Draw(sockets).ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=255)
    original = base.copy()
    if glow:
        y, x = np.mgrid[0:BOX_H * S, 0:BOX_W * S] / S
        d = (np.hypot((x - CX) / RX, (y - CY) / RY) - 1) * 68
        a = np.where(d > 0, np.clip(1 - d / 15, 0, 1) ** 2, 0)[..., None]
        base = Image.fromarray((np.asarray(base) * (1 - a) + np.array(glow) * a).astype('uint8'))
    base.paste((12, 18, 19), mask=ellipse_mask(RX, RY))
    picture = Image.open(ICONS / f'{face}.png').convert('RGB').resize((round(109.8 * S), round(146 * S)), Image.LANCZOS)
    layer = Image.new('RGB', base.size)
    layer.paste(picture, (round((CX - 54.9) * S), round((CY - 73) * S)))
    base.paste(layer, mask=ellipse_mask(54.9, 73))
    if rage:
        out = 7.2
        box = [(CX - RX - out) * S, (CY - RY - out) * S, (CX + RX + out) * S, (CY + RY + out) * S]
        ImageDraw.Draw(base).arc(box, -80, 85, (20, 14, 12), 10 * S)
        ImageDraw.Draw(base).arc(box, 0, 85, (190, 50, 34), 6 * S)
    piece = Image.open(HERE / f'final{design}_{mode}_piece.png')
    base.paste(piece, mask=piece.getchannel('A'))
    base.paste(original, mask=sockets)
    return base


rows = []
for design in (1, 2):
    for mode in ('lone', 'solo'):
        row = [shot(design, mode, f) for f in FACES[:4] if True] if mode == 'lone' else \
            [shot(design, mode, f) for f in FACES[4:]]
        row.append(shot(design, mode, FACES[0], glow=(235, 40, 24)))
        row.append(shot(design, mode, FACES[4], rage=True))
        rows.append(row)
sheet = Image.new('RGB', (6 * 300, 4 * 327 + 170))
for j, row in enumerate(rows):
    for i, im in enumerate(row):
        sheet.paste(im.resize((300, 327), Image.LANCZOS), (300 * i, 327 * j))
for i, name in enumerate(('final1_lone', 'final1_solo', 'final2_lone', 'final2_solo')):
    small = Image.open(HERE / f'{name}.png').resize((1280, 720), Image.LANCZOS)
    sheet.paste(small.crop((0, 0, 400, 160)), (440 * i, 4 * 327 + 5))
sheet.save(HERE / 'stress.png')
