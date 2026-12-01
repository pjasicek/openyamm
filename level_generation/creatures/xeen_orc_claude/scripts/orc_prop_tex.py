#!/usr/bin/env python3
"""Cut the orc prop textures from the HD prop references (references_hd/05_spear, 06_shield, 07_sword, 08_staff,
09_skull_helm) and write the per-column silhouette profiles the mesh builder (orc_props.py) needs.
Long props (lying horizontally in the reference): the alpha bounding box is cut, bled (transparent texels take the
nearest opaque colour so filtering never pulls in the background) and resized to a 1024-wide strip; per column of the
reference the top and bottom alpha rows -> textures/props/<name>_profile.json.
Shield: the left (outer face) and right (inner face) discs -> shield_front.png / shield_back.png (512 x 512 each,
the disc's bounding box stretched to fill). Helm: front and side views -> helm_front.png / helm_side.png (1024 x 1024
crops with their boxes in helm_boxes.json)."""
import json, os
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda *p: os.path.join(HERE, *p)
OUT = R('textures', 'props')


def bleed(rgba, rounds=60):
    a = np.array(rgba).astype(np.float32)
    rgb, al = a[:, :, :3], a[:, :, 3] > 128
    for _ in range(rounds):
        if al.all():
            break
        acc = np.zeros_like(rgb); cnt = np.zeros(al.shape, np.float32)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            m = np.roll(np.roll(al, dy, 0), dx, 1); c = np.roll(np.roll(rgb, dy, 0), dx, 1)
            acc += c * m[:, :, None]; cnt += m
        new = (~al) & (cnt > 0)
        rgb[new] = acc[new] / cnt[new][:, None]; al = al | new
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))


LONG = {'spear': '05_spear', 'sword': '07_sword', 'staff': '08_staff'}
for name, f in LONG.items():
    im = Image.open(R('references_hd', f + '.png')).convert('RGBA')
    A = np.array(im)[:, :, 3] > 128
    cols = np.where(A.any(0))[0]; rows = np.where(A.any(1))[0]
    x0, x1, y0, y1 = int(cols.min()), int(cols.max()) + 1, int(rows.min()) - 2, int(rows.max()) + 3
    crop = im.crop((x0, y0, x1, y1))
    h = 256 if name == 'sword' else 64
    bleed(crop).resize((1024, h), Image.LANCZOS).save(os.path.join(OUT, name + '.png'))
    prof = {}
    for x in range(x0, x1):
        r = np.where(A[:, x])[0]
        if len(r):
            prof[x] = [int(r.min()), int(r.max()) + 1]
    json.dump({'box': [x0, y0, x1, y1], 'cols': prof}, open(os.path.join(OUT, name + '_profile.json'), 'w'))
    print('PROPTEX', name, 'box', [x0, y0, x1, y1], 'tex', (1024, h))
sh = Image.open(R('references_hd', '06_shield.png')).convert('RGBA')
A = np.array(sh)[:, :, 3] > 128
boxes = {}
for name, (xa, xb) in (('shield_front', (0, 768)), ('shield_back', (768, 1536))):
    sub = A[:, xa:xb]; cols = np.where(sub.any(0))[0] + xa; rows = np.where(sub.any(1))[0]
    box = (int(cols.min()), int(rows.min()), int(cols.max()) + 1, int(rows.max()) + 1); boxes[name] = box
    bleed(sh.crop(box)).resize((512, 512), Image.LANCZOS).save(os.path.join(OUT, name + '.png'))
    print('PROPTEX', name, 'box', box)
hm = Image.open(R('references_hd', '09_skull_helm.png')).convert('RGBA')
A = np.array(hm)[:, :, 3] > 128
for name, (xa, xb) in (('helm_front', (0, 836)), ('helm_side', (836, 1536))):
    sub = A[:, xa:xb]; cols = np.where(sub.any(0))[0] + xa; rows = np.where(sub.any(1))[0]
    box = (int(cols.min()), int(rows.min()), int(cols.max()) + 1, int(rows.max()) + 1); boxes[name] = box
    c = hm.crop(box)
    bleed(c).resize((1024, 1024), Image.LANCZOS).save(os.path.join(OUT, name + '.png'))
    print('PROPTEX', name, 'box', box)
json.dump(boxes, open(os.path.join(OUT, 'boxes.json'), 'w'))
at = Image.new('RGB', (1024, 512))
at.paste(Image.open(os.path.join(OUT, 'shield_front.png')), (0, 0)); at.paste(Image.open(os.path.join(OUT, 'shield_back.png')), (512, 0))
at.save(os.path.join(OUT, 'shield_atlas.png'))
at = Image.new('RGB', (2048, 1024))
at.paste(Image.open(os.path.join(OUT, 'helm_front.png')), (0, 0)); at.paste(Image.open(os.path.join(OUT, 'helm_side.png')), (1024, 0))
at.resize((1024, 512), Image.LANCZOS).save(os.path.join(OUT, 'helm_atlas.png'))
print('PROPTEX atlases shield 1024x512, helm 1024x512')
# staff crystal glow mask (cyan texels of the crystal end, the first 14 % of the strip)
st = np.asarray(Image.open(os.path.join(OUT, 'staff.png')).convert('RGB')).astype(np.int32)
cyan = (st[..., 2] > st[..., 0] + 40) & (st[..., 1] > st[..., 0] + 20)
cyan[:, int(0.14 * st.shape[1]):] = False
Image.fromarray((cyan * 255).astype(np.uint8), 'L').save(os.path.join(OUT, 'staff_emission_mask.png'))
print('PROPTEX staff crystal texels', int(cyan.sum()))
