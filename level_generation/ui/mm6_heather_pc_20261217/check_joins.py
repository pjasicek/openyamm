"""Doll seam and outline check: see-through pixels where the arms meet the body, per drawn hand pose, girle vs girla.

Writes review/joins_magenta.png (each join over magenta, girle left, native girla right).
"""
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
sys.argv = ['x']
HERE = __import__('pathlib').Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import girle_dolls as D

POSES = [('unarmed', ('bod', 'rhd', 'lho')), ('sword, empty left', ('bod', 'rhu', 'lho', 'rhb')),
         ('shield', ('bod', 'rhu', 'lhd', 'rhb')), ('two-hander', ('bod', 'rhu', 'lhu', 'rhb'))]
new = D.new_layers('girle')
old = D.donor('girle')


def composite(layers, names, background=(0, 0, 0, 0)):
    L, P = layers
    c = Image.new('RGBA', (350, 756), background)
    for n in names:
        c.alpha_composite(D.on_canvas(L[n], P[n]))
    return c


def seams(layers, names):
    L, P = layers
    a = np.asarray(composite(layers, names))[..., 3].astype(int)
    body = D.alpha(D.on_canvas(L['bod'], P['bod']), 0)
    rows = []
    for arm in names[1:]:
        if arm == 'rhb':
            continue
        m = D.alpha(D.on_canvas(L[arm], P[arm]), 0)
        # pixels where body and arm meet: both layers within 1 px; inside the union of the two native masks
        meet = ndimage.binary_dilation(body, iterations=1) & ndimage.binary_dilation(m, iterations=1) & (body | m)
        rows.append((arm, int((meet & (a < 250)).sum()), int(a[meet].min())))
    return rows


for pose, names in POSES:
    print(f'{pose:18s}', ' | '.join(f'{label}: ' + ', '.join(f'{arm} {n} soft (min {lo})' for arm, n, lo in seams(lay, names))
                                     for label, lay in (('girle', new), ('girla', old))))

Z = 6
tiles = []
for pose, names in POSES:
    for arm in names[1:]:
        if arm == 'rhb':
            continue
        L, P = new
        body = D.alpha(D.on_canvas(L['bod'], P['bod']), 0)
        am = D.alpha(D.on_canvas(L[arm], P[arm]), 0)
        j = ndimage.binary_dilation(body, iterations=2) & ndimage.binary_dilation(am, iterations=2)
        ys, xs = np.where(j)
        sel = ys < ys.min() + 30
        cy, cx = int(ys[sel].mean()) + 6, int(xs[sel].mean())
        box = (cx - 22, cy - 22, cx + 22, cy + 22)
        t = Image.new('RGB', (2 * 44 * Z + 10, 44 * Z + 20), (20, 20, 20))
        for i, lay in enumerate((new, old)):
            crop = composite(lay, names, (255, 0, 255, 255)).crop(box).resize((44 * Z, 44 * Z), Image.NEAREST)
            t.paste(crop.convert('RGB'), (i * (44 * Z + 10), 20))
        ImageDraw.Draw(t).text((4, 4), f'{pose}: {arm} join (left girle, right native girla)', fill=(255, 255, 0))
        tiles.append(t)
W = tiles[0].width
o = Image.new('RGB', (2 * W + 10, ((len(tiles) + 1) // 2) * (tiles[0].height + 6)))
for i, t in enumerate(tiles):
    o.paste(t, ((i % 2) * (W + 10), (i // 2) * (t.height + 6)))
o.save(HERE / 'review/joins_magenta.png')
