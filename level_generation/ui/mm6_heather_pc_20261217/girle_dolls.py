"""The girle paperdoll (MM6 NPC 157 as a player) on MM6 girla's doll geometry: references, registration, layer cuts.

Adapted from ../kreegan_race_20261216/dolls.py (same registration and layer cuts; one human set, no foot trim).

    python3 dolls.py prepare            # donor composites, Codex inputs for pose A, helmet zone
    python3 dolls.py arms <set>         # after pose A: arm crops (Kreegan body + human arm) for the arm job
    python3 dolls.py build <set>        # register pose A and the arms, cut the seven layers into doll/<set>/layers
    python3 dolls.py sheet <set>        # equipment test sheet review/<set>_states.png

Every Kreegan layer keeps the donor's geometry: the body's alpha is the donor body's (plus the horns, only inside
the helmet zone), each arm layer's alpha is the donor arm layer's, so every armour, helm, boot, cloak, belt, shield
and weapon picture of the doll type fits as on the donor. Colours come from the Codex paintings.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

REPO = Path('/home/pjasicek/github/OpenYAMM')
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO / 'tools/mm9_import_discovery'))
import render_paperdoll_equipment_preview as rp  # noqa: E402

TABLES = REPO / 'assets_dev/engine/data_tables'
ICONS = REPO / 'assets_dev/engine/icons_x2'
W, H = 350, 756
CODEX = (1024, 1536)
DOLLS = {
    'girle': dict(type=1, donor=39, title='MM6 woman 5'),
}
LAYERS = ('bod', 'rhd', 'rhu', 'rhb', 'lho', 'lhd', 'lhu')

doll_types = rp.read_doll_types(TABLES / 'doll_types.txt')
dolls = rp.read_character_dolls(TABLES / 'character_data.txt')
items = rp.read_items(TABLES / 'items.txt', 'engine')
complex_offsets = rp.read_complex_picture_offsets(TABLES / 'complex_item_pictures.txt')
assets = rp.AssetIndex(rp.declared_icon_roots())
raw_types = {}
for row in rp.read_tsv(TABLES / 'doll_types.txt')[1:]:
    if len(row) >= 28 and row[0].strip().isdigit():
        v = [int(x) for x in row[8:28]]
        raw_types[int(row[0])] = dict(off_hand=(v[12], -v[13]), main_hand=(v[14], -v[15]), bow=(v[16], -v[17]),
                                      shield=(v[18], -v[19]))


def anchors(type_id):
    """Layer -> logical top-left point (the engine's placement, GameplayPartyOverlayRenderer)."""
    dt = doll_types[type_id]
    return {'rhd': dt.right_hand_open, 'rhu': dt.right_hand_closed, 'rhb': dt.right_hand_fingers,
            'lho': dt.left_hand_fingers, 'lhd': dt.left_hand_closed, 'lhu': dt.left_hand_open}


POSES = {'A': ('rhd', 'lho'), 'B': ('rhu', 'rhb', 'lhu'), 'C': ('rhu', 'rhb', 'lhd')}


def donor(set_id):
    info = DOLLS[set_id]
    doll = dolls[info['donor']]
    get = lambda n: Image.open(assets.find(n)).convert('RGBA') if n not in ('none', '') else None
    layers = {'bod': get(doll.body_asset), 'rhd': get(doll.right_hand_open_asset),
              'rhu': get(doll.right_hand_hold_asset), 'lho': get(doll.left_hand_open_asset),
              'lhd': get(doll.left_hand_closed_asset), 'lhu': get(doll.left_hand_hold_asset),
              'rhb': get(doll.right_hand_fingers_asset)}
    points = dict(anchors(info['type']), bod=(doll.body_x, doll.body_y))
    return layers, points


def on_canvas(image, point):
    canvas = Image.new('RGBA', (W, H))
    canvas.alpha_composite(image, (point[0] * 2, point[1] * 2))
    return canvas


def compose(layers, points, pose):
    canvas = on_canvas(layers['bod'], points['bod'])
    for name in POSES[pose]:
        canvas.alpha_composite(on_canvas(layers[name], points[name]))
    return canvas


def alpha(image, threshold=16):
    return np.asarray(image.getchannel('A')) > threshold


def helmet_zone(type_id, stat='Helm'):
    """Fraction of helm (or boots) pictures of the doll type covering each x2 pixel."""
    count = np.zeros((H, W))
    total = 0
    for item in items.values():
        if item.equip_stat != stat or item.id not in complex_offsets:
            continue
        name, path, suffix = rp.resolve_item_asset(item, type_id, False, 'runtime', assets)
        if path is None or not suffix:
            continue
        layer = rp.load_layer(path, True, assets.tier(path))
        point = complex_offsets[item.id][type_id]
        count += alpha(on_canvas(layer, point), 40)
        total += 1
    return count / max(total, 1), total


def codex_frame(set_id):
    """The x2 canvas -> Codex canvas transform used for pose A: (scale, offset)."""
    layers, points = donor(set_id)
    box = Image.fromarray((alpha(compose(layers, points, 'A')) * 255).astype(np.uint8)).getbbox()
    scale = 1400 / (box[3] - box[1])
    width = (box[2] - box[0]) * scale
    offset = ((CODEX[0] - width) / 2 - box[0] * scale, (CODEX[1] - 1400) / 2 - box[1] * scale)
    return scale, offset


def to_codex(image, scale, offset, size=CODEX):
    big = image.resize((round(W * scale), round(H * scale)), Image.Resampling.LANCZOS)
    out = Image.new('RGBA', size)
    out.alpha_composite(big, (round(offset[0]), round(offset[1])))
    return out


def prepare():
    out = HERE / 'doll'
    out.mkdir(exist_ok=True)
    zones = {}
    for type_id in sorted({d['type'] for d in DOLLS.values()}):
        zone, total = helmet_zone(type_id)
        zones[type_id] = total
        np.save(out / f'helmet_zone_t{type_id}.npy', zone)
        Image.fromarray((np.clip(zone, 0, 1) * 255).astype(np.uint8)).save(out / f'helmet_zone_t{type_id}.png')
        boots, count = helmet_zone(type_id, 'Boots')
        np.save(out / f'boots_zone_t{type_id}.npy', boots)
        Image.fromarray((np.clip(boots, 0, 1) * 255).astype(np.uint8)).save(out / f'boots_zone_t{type_id}.png')
        zones[f'boots t{type_id}'] = count
    for set_id, info in DOLLS.items():
        folder = out / set_id
        folder.mkdir(exist_ok=True)
        layers, points = donor(set_id)
        scale, offset = codex_frame(set_id)
        for pose in POSES:
            compose(layers, points, pose).save(folder / f'donor_{pose}.png')
        donor_a = compose(layers, points, 'A')
        to_codex(donor_a, scale, offset).save(folder / 'input_pose.png')
        # Grey silhouette of the pose: the exact outline the painting must fill.
        sil = Image.new('RGBA', CODEX, (0, 0, 0, 0))
        mask = to_codex(donor_a, scale, offset).getchannel('A').point(lambda a: 255 if a > 40 else 0)
        sil.paste((150, 150, 150, 255), (0, 0), mask)
        sil.save(folder / 'input_silhouette.png')
        (folder / 'frame.json').write_text(json.dumps({'scale': scale, 'offset': offset}) + '\n')
    print('helmets per doll type', zones)


def fit(target, moving):
    """Similarity (scale, dx, dy) that best lays `moving`'s alpha over `target`'s, both on the same canvas."""
    small = 4
    t = alpha(target.resize((target.width // small, target.height // small)), 60)
    m_img = moving.resize((moving.width // small, moving.height // small))
    best = (0.0, 1.0, 0, 0)
    for scale in np.arange(0.94, 1.061, 0.01):
        w, h = round(m_img.width * scale), round(m_img.height * scale)
        m = alpha(m_img.resize((w, h)), 60)
        cy, cx = t.shape[0] / 2, t.shape[1] / 2
        for dy in range(-8, 9):
            for dx in range(-8, 9):
                canvas = np.zeros_like(t)
                oy, ox = round(cy - h / 2) + dy, round(cx - w / 2) + dx
                ys, xs = slice(max(oy, 0), min(oy + h, t.shape[0])), slice(max(ox, 0), min(ox + w, t.shape[1]))
                canvas[ys, xs] = m[ys.start - oy:ys.stop - oy, xs.start - ox:xs.stop - ox]
                iou = (canvas & t).sum() / max((canvas | t).sum(), 1)
                if iou > best[0]:
                    best = (iou, scale, dx * small, dy * small)
    # Refine at full resolution in 1 px steps around the coarse result.
    t_full = alpha(target, 60)
    _, scale0, dx0, dy0 = best
    for scale in np.arange(scale0 - 0.006, scale0 + 0.0061, 0.002):
        m_full = alpha(apply_fit(moving, scale, 0, 0), 60)
        for dy in range(dy0 - 4, dy0 + 5):
            for dx in range(dx0 - 4, dx0 + 5):
                shifted = np.roll(np.roll(m_full, dy, axis=0), dx, axis=1)
                iou = (shifted & t_full).sum() / max((shifted | t_full).sum(), 1)
                if iou > best[0]:
                    best = (iou, float(scale), dx, dy)
    return best


def fill_nearest(image, threshold=128):
    """RGB of every pixel from the nearest pixel the painting covers (alpha >= threshold)."""
    pixels = np.asarray(image)
    covered = pixels[..., 3] >= threshold
    if not covered.any():
        return pixels[..., :3].copy()
    _, (iy, ix) = ndimage.distance_transform_edt(~covered, return_indices=True)
    return pixels[iy, ix, :3]


def exact(image, donor_canvas):
    """The painting's colours inside the donor layer's exact alpha (its outline and antialiasing)."""
    rgb = fill_nearest(image)
    return Image.fromarray(np.dstack([rgb, np.asarray(donor_canvas.getchannel('A'))]).astype(np.uint8))


def apply_fit(image, scale, dx, dy):
    w, h = round(image.width * scale), round(image.height * scale)
    out = Image.new('RGBA', image.size)
    out.alpha_composite(image.resize((w, h), Image.Resampling.LANCZOS),
                       (round(image.width / 2 - w / 2) + dx, round(image.height / 2 - h / 2) + dy))
    return out


def from_codex(image, set_id):
    """A Codex-frame painting back on the x2 doll canvas."""
    frame = json.loads((HERE / 'doll' / set_id / 'frame.json').read_text())
    scale, (ox, oy) = frame['scale'], frame['offset']
    pad = 1200
    padded = Image.new('RGBA', (CODEX[0] + 2 * pad, CODEX[1] + 2 * pad))
    padded.paste(image, (pad, pad))
    box = (ox + pad, oy + pad, ox + pad + W * scale, oy + pad + H * scale)
    box = (pad + ox, pad + oy, pad + ox + W * scale, pad + oy + H * scale)
    return padded.convert('RGBa').resize((W, H), Image.Resampling.LANCZOS, box=box).convert('RGBA')


def registered(set_id, name, reference):
    """Painting `name` of the set fitted onto `reference` (Codex frame), then on the x2 canvas."""
    folder = HERE / 'doll' / set_id
    painting = Image.open(folder / name).convert('RGBA')
    if painting.size != CODEX:
        painting = painting.resize(CODEX, Image.Resampling.LANCZOS)
    iou, scale, dx, dy = fit(reference, painting)
    return from_codex(apply_fit(painting, scale, dx, dy), set_id), dict(iou=round(float(iou), 4), scale=round(
        float(scale), 3), dx=dx, dy=dy)


def dilate(mask, radius):
    return ndimage.binary_dilation(mask, iterations=radius) if radius else mask


def layer_masks(set_id):
    layers, points = donor(set_id)
    return {name: alpha(on_canvas(layers[name], points[name])) for name in LAYERS}, layers, points


def arms(set_id):
    """Inputs for the arm job: the Kreegan pose A with the donor's pose B / C arms pasted in, Codex frame."""
    folder = HERE / 'doll' / set_id
    frame = json.loads((folder / 'frame.json').read_text())
    masks, layers, points = layer_masks(set_id)
    body, report = registered(set_id, 'pose_a.png', Image.open(folder / 'input_pose.png'))
    pixels = np.asarray(body).copy()
    for name in ('rhd', 'lho'):
        pixels[dilate(masks[name] & ~masks['bod'], 2)] = 0
    info = DOLLS[set_id]
    zone = np.load(HERE / 'doll' / f'helmet_zone_t{info["type"]}.npy') >= 0.6
    pixels[~(dilate(masks['bod'], 3) | zone)] = 0
    base = Image.fromarray(pixels)
    for pose in ('B', 'C'):
        canvas = base.copy()
        for name in POSES[pose]:
            canvas.alpha_composite(on_canvas(layers[name], points[name]))
        to_codex(canvas, frame['scale'], frame['offset']).save(folder / f'input_arms_{pose.lower()}.png')
    print(set_id, 'pose A fit', report)


def clean(image, mask):
    pixels = np.asarray(image).copy()
    pixels[~mask] = 0
    return Image.fromarray(pixels)


def crop_at(image, point):
    """The x2-canvas image cut so its top-left sits on a logical point; trailing transparency trimmed."""
    sub = image.crop((point[0] * 2, point[1] * 2, W, H))
    box = sub.getbbox()
    return sub.crop((0, 0, box[2], box[3])) if box else sub


# Layers drawn together (GameplayPartyOverlayRenderer): one right arm (open or holding, holding with its fingers) and
# exactly one left arm (open, shield fist or hold) are always on the body.
SIDES = {'right': ('rhd', 'rhu'), 'left': ('lho', 'lhd', 'lhu')}
PARTNERS = {'bod': ('rhd', 'rhu', 'lho', 'lhd', 'lhu'), 'rhd': ('bod',), 'rhu': ('bod', 'rhb'), 'rhb': ('rhu',),
            'lho': ('bod',), 'lhd': ('bod',), 'lhu': ('bod',)}


def smooth_alpha(alpha_values, sigma=1.1, factor=4, level=127.5):
    """The outline as a smooth curve: supersample, blur, threshold at `level`, box down to coverage (0-255)."""
    big = np.asarray(Image.fromarray(alpha_values).resize((W * factor, H * factor), Image.Resampling.BILINEAR),
                     float)
    inside = ndimage.gaussian_filter(big, sigma * factor) >= level
    return (inside.reshape(H, factor, W, factor).mean(axis=(1, 3)) * 255).round().astype(np.uint8)


def seam_blend(body, arms, arm_masks, reach=6, contrast=50.0):
    """Ease the body's colour toward the arm's where they meet: the two are painted apart (the body's upper arm
    shaded darker underneath than the forearm starts), which shows as a crease at the elbow. Only next to every arm
    variant of the side, fading over `reach` px and only as far as the colours differ. Returns the pixels changed."""
    near = np.logical_and.reduce([ndimage.binary_dilation(m, iterations=reach) for m in arm_masks])
    arm_union = np.logical_or.reduce(arm_masks)
    band = near & (body[..., 3] > 0) & ~arm_union
    if not band.any():
        return 0
    target = np.zeros(body.shape[:2] + (3,))
    for arm, mask in zip(arms, arm_masks):
        solid = arm[..., 3] == 255
        distance, (iy, ix) = ndimage.distance_transform_edt(~solid, return_indices=True)
        target += arm[..., :3][iy, ix]
    target /= len(arms)
    distance = ndimage.distance_transform_edt(~arm_union)
    rgb = body[..., :3].astype(float)
    luma = np.array([0.3, 0.59, 0.11])
    differ = np.clip(np.abs((target - rgb) @ luma) / contrast, 0, 1)
    weight = np.clip(1 - distance / reach, 0, 1) * differ * band
    body[..., :3] = np.round(rgb * (1 - weight[..., None]) + target * weight[..., None]).astype(np.uint8)
    return int((weight > 0.02).sum())


def despeckle(layer, zone, size=9, darker=20.0):
    """Where an arm meets the body, replace pixels much darker than their neighbourhood (a painted crease or a dark
    fringe that ends at the cut and reads as a seam line) by the local median colour. Returns the pixels changed."""
    solid = layer[..., 3] > 127
    if not (zone & solid).any():
        return 0
    _, (iy, ix) = ndimage.distance_transform_edt(~solid, return_indices=True)
    rgb = layer[..., :3][iy, ix].astype(float)
    median = np.stack([ndimage.median_filter(rgb[..., c], size=size) for c in range(3)], axis=-1)
    luma = np.array([0.3, 0.59, 0.11])
    dark = zone & (layer[..., 3] > 0) & ((median - rgb) @ luma > darker)
    layer[..., :3][dark] = np.round(median[dark]).astype(np.uint8)
    return int(dark.sum())


def finish_edges(result, layers, points, join_px=3, sigma=1.5, level=190):
    """Smooth the native doll's 2 px stair-stepped outline and close the seams where the arms meet the body.

    - Outline: each layer's alpha is cut down to a smooth curve just inside its native outline (the stair tips go,
      nothing is added outside it), so every equipment picture still covers the doll. Edges within `join_px` of a layer drawn with it keep the native alpha:
      smoothing there would open a gap at the join.
    - Joins: the native body is see-through where the upper arm ends at the elbow (a faint ring under the forearm's
      soft top edge). The body becomes opaque inside the area every arm variant of that side covers, near the body,
      so whichever arm is drawn hides it and its soft edge blends over skin instead of the backdrop.
    """
    masks = {name: alpha(on_canvas(layers[name], points[name]), 0) for name in LAYERS}
    report = {'edge_smoothing': {}, 'body_px_closed_under_arms': 0}
    pixels = {name: np.asarray(image).copy() for name, image in result.items()}
    body = pixels['bod']
    body_solid = body[..., 3] == 255
    for side, names in SIDES.items():
        # Near every arm variant of this side, inside the native silhouette the body and that arm make together,
        # next to solid body: the native body's soft rim and its cut-out under the arm's soft top row.
        # Inside, not on, that silhouette: the outline keeps its antialiasing.
        under = np.logical_and.reduce([ndimage.binary_dilation(masks[n], iterations=2)
                                       & ndimage.binary_erosion(masks['bod'] | masks[n], iterations=1)
                                       for n in names])
        under &= ndimage.binary_dilation(body_solid, iterations=2)
        added = under & (body[..., 3] < 255)
        if added.any():
            # a soft rim pixel carries a dark fringe colour: solid, it takes the nearest solid body colour
            _, (iy, ix) = ndimage.distance_transform_edt(~body_solid, return_indices=True)
            body[..., :3][added] = body[..., :3][iy[added], ix[added]]
        body[..., 3][under] = 255
        report['body_px_closed_under_arms'] += int(added.sum())
        report['body_px_seam_blended'] = report.get('body_px_seam_blended', 0) + seam_blend(
            body, [pixels[n] for n in names], [masks[n] for n in names])
    # Each arm on its own: its soft rim pixels inside the silhouette it makes with the body, next to solid body,
    # become solid (the body's rim there is soft or cut away, so the backdrop showed through as a thin line).
    body_solid = body[..., 3] == 255
    report['arm_px_made_solid_at_body'] = {}
    for name in ('rhd', 'rhu', 'lho', 'lhd', 'lhu'):
        arm = pixels[name]
        inside = ndimage.binary_erosion(masks['bod'] | masks[name], iterations=1)
        rim = inside & (arm[..., 3] > 0) & (arm[..., 3] < 255) & ~body_solid
        rim &= ndimage.binary_dilation(body_solid, iterations=2)
        if rim.any():
            _, (iy, ix) = ndimage.distance_transform_edt(arm[..., 3] < 255, return_indices=True)
            arm[..., :3][rim] = arm[..., :3][iy[rim], ix[rim]]
            arm[..., 3][rim] = 255
        report['arm_px_made_solid_at_body'][name] = int(rim.sum())
    # The notch where the arm's outline steps out from the body's (the elbow): its concave corner is filled in the
    # arm layer, so a dark cloak behind the doll does not show through it as a line. Only in the contact zone.
    report['arm_px_notch_filled'] = {}
    for name in ('rhd', 'rhu', 'lho', 'lhd', 'lhu'):
        arm = pixels[name]
        both = (body[..., 3] > 0) | (arm[..., 3] > 0)
        closed = ndimage.binary_closing(np.pad(both, 4), structure=ndimage.generate_binary_structure(2, 1),
                                        iterations=3)[4:-4, 4:-4]
        near = ndimage.binary_dilation(masks[name], iterations=3) & ndimage.binary_dilation(body[..., 3] > 0,
                                                                                         iterations=3)
        frame = np.zeros_like(near)
        x0, y0 = points[name][0] * 2, points[name][1] * 2
        frame[y0:y0 + layers[name].height, x0:x0 + layers[name].width] = True
        notch = closed & ~both & near & frame
        if notch.any():
            source = arm[..., 3] == 255
            _, (iy, ix) = ndimage.distance_transform_edt(~source, return_indices=True)
            arm[..., :3][notch] = arm[..., :3][iy[notch], ix[notch]]
            arm[..., 3][notch] = 255
        report['arm_px_notch_filled'][name] = int(notch.sum())
    report['join_px_despeckled'] = {}
    contact = {n: ndimage.binary_dilation(masks[n], iterations=4) & ndimage.binary_dilation(masks['bod'], iterations=4)
               for n in ('rhd', 'rhu', 'lho', 'lhd', 'lhu')}
    zones = dict(contact, bod=np.logical_or.reduce(list(contact.values())))
    for name, zone in zones.items():
        report['join_px_despeckled'][name] = despeckle(pixels[name], zone)
    for name in LAYERS:
        current = pixels[name][..., 3]
        smooth = np.minimum(current, smooth_alpha(current, sigma=sigma, level=level))
        joins = np.zeros_like(masks[name])
        for partner in PARTNERS[name]:
            joins |= ndimage.binary_dilation(masks[partner], iterations=join_px)
        final = np.where(joins, current, smooth).astype(np.uint8)
        report['edge_smoothing'][name] = {'px_added_outside': int(((final > 0) & (current == 0)).sum()),
                                          'px_removed': int(((final == 0) & (current > 0)).sum())}
        pixels[name][..., 3] = final
    for name in result:
        result[name] = Image.fromarray(pixels[name])
    return report


def build(set_id, horn_cover=0.6, trim_feet=False):
    """Cut the seven layers. Each keeps the Kreegan painting's pixels inside the donor layer's outline (2 px slack)."""
    info = DOLLS[set_id]
    folder = HERE / 'doll' / set_id
    out = folder / 'layers'
    out.mkdir(exist_ok=True)
    masks, layers, points = layer_masks(set_id)
    report = {}
    a, report['A'] = registered(set_id, 'pose_a.png', Image.open(folder / 'input_pose.png'))
    b, report['B'] = registered(set_id, 'pose_b.png', Image.open(folder / 'input_arms_b.png'))
    c, report['C'] = registered(set_id, 'pose_c.png', Image.open(folder / 'input_arms_c.png'))
    zone = np.load(HERE / 'doll' / f'helmet_zone_t{info["type"]}.npy') >= horn_cover
    ka = alpha(a, 8)
    # The hanging arms of pose A never go into the body, so a raised arm leaves no ghost. Body pixels under them
    # (the elbow where the forearm joins) come from pose B, where that arm is raised; never where pose B's own
    # arm pieces lie.
    # Only where the arm layer keeps the pixels: a layer is cut at its logical origin, so its 2 px slack above or
    # left of that origin is lost and the body must keep those rows (else a 1 px gap shows at the elbow).
    def kept(name):
        window = np.zeros((H, W), bool)
        window[points[name][1] * 2:, points[name][0] * 2:] = True
        return dilate(masks[name], 2) & window
    arm_a = kept('rhd') | kept('lho')
    arm_b = dilate(masks['rhu'] | masks['rhb'] | masks['lhu'] | masks['lhd'], 1)
    # Feet: around the lower part of each boot (sides and below), only where at least half the boots pictures
    # cover, so no claw shows beside or under a boot; the shins above stay.
    boots = np.load(HERE / 'doll' / f'boots_zone_t{info["type"]}.npy') >= 0.5
    labels, count = ndimage.label(boots)
    feet = np.zeros_like(boots)
    for index in range(1, count + 1):
        ys, xs = np.where(labels == index)
        if len(ys) < 200:
            continue
        top = ys.min() + round(0.35 * (ys.max() - ys.min()))
        feet[top:min(ys.max() + 40, H), max(xs.min() - 30, 0):min(xs.max() + 30, W)] = True
    feet &= ~boots
    if not trim_feet:
        feet[:] = False
    body_a = (dilate(masks['bod'], 2) | (ka & zone)) & ~arm_a & ~feet
    report['feet_px_dropped'] = int((ka & dilate(masks['bod'], 2) & feet).sum())
    body_b = dilate(masks['bod'], 2) & arm_a & ~arm_b & alpha(b, 8)
    pixels = np.asarray(clean(a, body_a)).copy()
    pixels[body_b] = np.asarray(b)[body_b]
    result = {'bod': Image.fromarray(pixels)}
    report['body_px_from_b'] = int(body_b.sum())
    result['rhd'] = clean(a, dilate(masks['rhd'], 2))
    result['lho'] = clean(a, dilate(masks['lho'], 2))
    result['rhu'] = clean(b, dilate(masks['rhu'], 2))
    result['lhu'] = clean(b, dilate(masks['lhu'], 2))
    result['lhd'] = clean(c, dilate(masks['lhd'], 2))
    result['rhb'] = clean(b, masks['rhb'])  # the donor's own finger shape: it decides the weapon's grip
    # Every layer takes the donor layer's exact alpha: the fitting bench and every equipment picture then see the
    # donor's silhouette to the pixel. Donor pixels the painting leaves bare get the nearest painted colour.
    report['px_filled'] = {}
    for name in list(result):
        donor_canvas = on_canvas(layers[name], points[name])
        bare = alpha(donor_canvas, 0) & ~alpha(result[name], 127)
        report['px_filled'][name] = int(bare.sum())
        result[name] = exact(result[name], donor_canvas)
    report.update(finish_edges(result, layers, points))
    files = {}
    for name, image in result.items():
        point = points[name]
        if name == 'bod':
            # Keep the donor's body origin (the MM6 girls' 60, -47) when the new body fits below and right of it,
            # so the character row and the fitting bench use the same offsets as every other MM6 woman.
            visible = alpha(image, 16)
            report['body_px_cut_at_donor_origin'] = int(visible[:, :point[0] * 2].sum() + visible[:point[1] * 2].sum())
            report['body_xy'] = [point[0], -point[1]]
        # Every layer at the donor layer's own size and origin: the game draws a layer from its top-left, the
        # fitting bench centres an upload in the reference layer's frame (a trimmed layer would move there).
        layer = image.crop((point[0] * 2, point[1] * 2, point[0] * 2 + layers[name].width,
                            point[1] * 2 + layers[name].height))
        lost = int(alpha(image, 0).sum()) - int(alpha(layer, 0).sum())
        assert lost == 0, f'{name}: {lost} px outside the donor frame'
        layer.save(out / f'{set_id}{name}.png')
        files[name] = f'{set_id}{name}.png'
    report['files'] = files
    report['horn_px_outside_donor'] = int((ka & zone & ~dilate(masks['bod'], 2)).sum())
    (folder / 'build.json').write_text(json.dumps(report, indent=1) + '\n')
    print(set_id, json.dumps(report))


# (label, equipment): main/off hand items, armour, helm, boots, belt, cloak. Item ids from items.txt.
STATES = [
    ('unarmed', {}),
    ('sword + shield', dict(main=1, off=99)),
    ('two-handed sword', dict(main=6)),
    ('dagger', dict(main=21)),
    ('axe + shield', dict(main=31, off=99)),
    ('staff', dict(main=79)),
    ('spear', dict(main=42)),
    ('leather, mace', dict(armor=84, main=66, boots=132)),
    ('chain, helm, boots, axe, shield', dict(armor=89, helm=109, boots=132, main=31, off=99)),
    ('plate, cloak, belt, helm, two-hander', dict(armor=94, cloak=122, belt=117, helm=109, boots=132, main=6)),
    ('plate, cloak, belt, unarmed', dict(armor=94, cloak=122, belt=117, boots=132)),
]


def item_rows():
    rows = {}
    for path, encoding in ((TABLES / 'items.txt', 'cp1252'),):
        if path.exists():
            for row in rp.read_tsv(path, encoding):
                if row and row[0].strip().isdigit() and len(row) > 15:
                    rows[int(row[0])] = row
    return rows


ROWS = item_rows()


def icon(item_id, type_id, weapon_pose):
    row = ROWS[item_id]
    stat = row[4].strip()
    if stat in ('Armor', 'Helm', 'Belt', 'Boots', 'Cloak'):
        item = rp.Item(item_id, row[1].strip(), row[2], stat, 'engine')
        name, path, suffix = rp.resolve_item_asset(item, type_id, weapon_pose, 'runtime', assets)
        return rp.load_layer(path, True, assets.tier(path)) if path else None, stat
    path = assets.find(row[1].strip())
    return rp.load_layer(path, True, assets.tier(path)), stat


def render(layers, points, type_id, equipment, background=(52, 58, 52)):
    """The engine's paperdoll order: cloak, body, hands, armour and helm, boots and belt, weapons, fingers."""
    dt = doll_types[type_id]
    raw = raw_types[type_id]
    canvas = Image.new('RGBA', (W, H), background + (255,))
    main, off = equipment.get('main'), equipment.get('off')
    main_stat = ROWS[main][4].strip() if main else ''
    main_skill = ROWS[main][5].strip() if main else ''
    left_disabled = main is not None and off is None and (main_stat == 'Weapon2' or main_skill == 'Spear')

    def body_item(key):
        if equipment.get(key):
            image, _ = icon(equipment[key], type_id, main is not None)
            if image is not None:
                canvas.alpha_composite(image, tuple(v * 2 for v in complex_offsets[equipment[key]][type_id]))

    def put(name, point):
        if layers.get(name) is not None:
            canvas.alpha_composite(layers[name], (point[0] * 2, point[1] * 2))

    body_item('cloak')
    put('bod', points['bod'])
    put('rhu' if main else 'rhd', dt.right_hand_closed if main else dt.right_hand_open)
    if off is not None and ROWS[off][4].strip() == 'Shield':
        put('lhd', dt.left_hand_closed)
    elif off is None and not left_disabled:
        put('lho', dt.left_hand_fingers)
    for key in ('armor', 'helm', 'boots', 'belt'):
        body_item(key)
    if main:
        image, _ = icon(main, type_id, True)
        ex, ey = int(ROWS[main][14]), int(ROWS[main][15])
        ax = dt.right_hand_fingers[0] + round(layers['rhb'].width / 2 / 2)
        ay = dt.right_hand_closed[1] + raw['main_hand'][1]
        canvas.alpha_composite(image, ((ax - ex) * 2, (ay - ey) * 2))
    if off is not None:
        image, _ = icon(off, type_id, True)
        ex, ey = int(ROWS[off][14]), int(ROWS[off][15])
        canvas.alpha_composite(image, ((dt.left_hand_closed[0] + raw['shield'][0] - ex) * 2,
                                       (dt.left_hand_closed[1] + raw['shield'][1] - ey) * 2))
    if main:
        put('rhb', dt.right_hand_fingers)
    if left_disabled:
        put('lhu', dt.left_hand_open)
    return canvas


def new_layers(set_id):
    folder = HERE / 'doll' / set_id / 'layers'
    layers = {name: Image.open(folder / f'{set_id}{name}.png').convert('RGBA') for name in LAYERS}
    report = json.loads((HERE / 'doll' / set_id / 'build.json').read_text())
    _, points = donor(set_id)
    points['bod'] = (report['body_xy'][0], -report['body_xy'][1])
    return layers, points


def sheet(set_id):
    """Donor (top) and new doll (bottom) in every test state; review/<set>_states.png at full x2 size."""
    info = DOLLS[set_id]
    donor_layers, donor_points = donor(set_id)
    layers, points = new_layers(set_id)
    tile_w, label = W + 8, 22
    image = Image.new('RGB', (len(STATES) * tile_w, 2 * (H + label)), (18, 18, 20))
    draw = ImageDraw.Draw(image)
    for k, (name, equipment) in enumerate(STATES):
        for row, (lay, pts, who) in enumerate(((donor_layers, donor_points, dolls[info['donor']].body_asset),
                                              (layers, points, set_id))):
            image.paste(render(lay, pts, info['type'], equipment).convert('RGB'), (k * tile_w, row * (H + label) + label))
            draw.text((k * tile_w + 4, row * (H + label) + 5), f'{who}: {name}', fill=(235, 235, 235))
    out = HERE / 'review'
    out.mkdir(exist_ok=True)
    image.save(out / f'{set_id}_states.png')
    half = image.resize((image.width // 2, image.height // 2), Image.Resampling.LANCZOS)
    half.save(out / f'{set_id}_states_half.png')
    print('wrote', out / f'{set_id}_states.png')


if __name__ == '__main__':
    {'prepare': prepare, 'arms': arms, 'build': build, 'sheet': sheet}[sys.argv[1]](*sys.argv[2:])
