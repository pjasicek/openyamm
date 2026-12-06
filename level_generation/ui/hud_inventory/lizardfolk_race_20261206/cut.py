"""Cut lizard poses into OpenYAMM doll layers (x2) and render equipment test states beside the MM8 doll."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

REPO = Path('/home/pjasicek/github/OpenYAMM')
sys.path.insert(0, str(REPO / 'tools/mm9_import_discovery'))
import render_paperdoll_equipment_preview as rp  # noqa: E402

FIT = Path(sys.argv[1])
OUT = Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
W, H = 350, 756
TABLES = REPO / 'assets_dev/engine/data_tables'
ICONS = REPO / 'assets_dev/engine/icons_x2'

doll_types = rp.read_doll_types(TABLES / 'doll_types.txt')
dolls = rp.read_character_dolls(TABLES / 'character_data.txt')
items = rp.read_items(TABLES / 'items.txt', 'engine')
complex_offsets = rp.read_complex_picture_offsets(TABLES / 'complex_item_pictures.txt')
assets = rp.AssetIndex(rp.declared_icon_roots())

# raw doll-type extras not in rp.DollType (Y negated like the engine)
raw = {}
for row in rp.read_tsv(TABLES / 'doll_types.txt')[1:]:
    if len(row) >= 28 and row[0].strip().isdigit():
        v = [int(x) for x in row[8:28]]
        raw[int(row[0])] = dict(off_hand=(v[12], -v[13]), main_hand=(v[14], -v[15]), shield=(v[18], -v[19]))


def arr(path):
    return np.array(Image.open(path).convert('RGBA')).astype(np.int16)


def changed(x, y):
    return np.abs(x - y).max(axis=2) > 12


def dilate(mask, r):
    img = Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * r + 1))
    return np.array(img) > 0


def layer_from(src, mask, point):
    """src pixels on mask, as an image whose top-left sits at the logical point (x2)."""
    px, py = point[0] * 2, point[1] * 2
    out = src.copy()
    out[~mask] = 0
    clipped = int((mask[:, :px].sum() if px > 0 else 0) + (mask[:py, :].sum() if py > 0 else 0))
    sub = out[py:, px:]
    img = Image.fromarray(sub.astype(np.uint8))
    box = img.getbbox()
    if box:
        img = img.crop((0, 0, box[2], box[3]))
    return img, clipped


def cut(tag, doll_type_id, split_x=190):
    dt = doll_types[doll_type_id]
    a, b, c, d = (arr(FIT / f'{tag}_{p}.png') for p in ['posea', 'poseb', 'posec', 'posed'])
    yy, xx = np.mgrid[0:H, 0:W]
    ab, bc = changed(a, b), changed(b, c)
    right = dilate(ab & (xx < split_x), 2)
    left = dilate((ab | bc) & (xx >= split_x), 2)
    r_top = min(dt.right_hand_open[1], dt.right_hand_closed[1]) * 2
    r_left = min(dt.right_hand_open[0], dt.right_hand_closed[0]) * 2
    l_top = min(dt.left_hand_open[1], dt.left_hand_closed[1], dt.left_hand_fingers[1]) * 2
    l_left = min(dt.left_hand_open[0], dt.left_hand_closed[0], dt.left_hand_fingers[0]) * 2
    r_eff = right & (yy >= r_top) & (xx >= r_left)
    l_eff = left & (yy >= l_top) & (xx >= l_left)
    report = {
        'right arm px above/left of anchor (kept in body)': int((right & ~r_eff & ((a[:, :, 3] > 0) | (b[:, :, 3] > 0))).sum()),
        'left arm px above/left of anchor (kept in body)': int((left & ~l_eff & ((a[:, :, 3] > 0) | (c[:, :, 3] > 0))).sum()),
    }
    body = d.copy()
    body[r_eff | l_eff] = 0
    layers = {'bod': Image.fromarray(body.astype(np.uint8))}
    layers['rhd'], _ = layer_from(a, r_eff, dt.right_hand_open)
    layers['rhu'], _ = layer_from(b, r_eff, dt.right_hand_closed)
    layers['lho'], _ = layer_from(a, l_eff, dt.left_hand_fingers)   # open asset at "Left Hand Open"
    layers['lhd'], _ = layer_from(c, l_eff, dt.left_hand_closed)    # shield fist
    layers['lhu'], _ = layer_from(b, l_eff, dt.left_hand_open)      # hold asset at "Left Hand Hold"
    # fingers: MM8's own finger overlay shape, applied to the lizard fist
    ref = 'pc01rhb' if doll_type_id == 0 else 'pc02rhb'
    fm = np.array(Image.open(ICONS / f'{ref}.png').convert('RGBA'))[:, :, 3] > 20
    fx, fy = dt.right_hand_fingers[0] * 2, dt.right_hand_fingers[1] * 2
    fing = np.zeros((fm.shape[0], fm.shape[1], 4), np.int16)
    region = b[fy:fy + fm.shape[0], fx:fx + fm.shape[1]]
    fing[fm] = region[fm]
    layers['rhb'] = Image.fromarray(fing.astype(np.uint8))
    for k, img in layers.items():
        img.save(OUT / f'{tag}_{k}.png')
    return layers, report


def mm8_layers(char_id):
    doll = dolls[char_id]
    get = lambda n: Image.open(assets.find(n)).convert('RGBA') if n not in ('none', '') and assets.find(n) else None
    return doll, {'bod': get(doll.body_asset), 'rhd': get(doll.right_hand_open_asset),
                  'rhu': get(doll.right_hand_hold_asset), 'lho': get(doll.left_hand_open_asset),
                  'lhd': get(doll.left_hand_closed_asset), 'lhu': get(doll.left_hand_hold_asset),
                  'rhb': get(doll.right_hand_fingers_asset)}


def first_item(stat, dt_id, lo=84, hi=140):
    for iid in range(lo, hi):
        it = items.get(iid)
        if it and it.equip_stat == stat and iid in complex_offsets:
            name, path, suf = rp.resolve_item_asset(it, dt_id, True, 'runtime', assets)
            if suf:
                return iid
    return None


def body_item(canvas, iid, dt_id, weapon):
    it = items[iid]
    name, path, suf = rp.resolve_item_asset(it, dt_id, weapon, 'runtime', assets)
    if path is None:
        return
    pt = complex_offsets[iid][dt_id]
    canvas.alpha_composite(rp.load_layer(path, True, assets.tier(path)), (pt[0] * 2, pt[1] * 2))


def weapon_item(canvas, iid, dt_id, fingers_w, slot):
    it = items[iid]
    row = next(r for r in rp.read_tsv(TABLES / 'items.txt', 'cp1252') if r and r[0] == str(iid))
    ex, ey = int(row[14]), int(row[15])
    path = assets.find(it.icon_name)
    img = rp.load_layer(path, True, assets.tier(path))
    dt = doll_types[dt_id]
    rx = raw[dt_id]
    if slot == 'main':
        ax = dt.right_hand_fingers[0] + int(round(fingers_w / 2))
        ay = dt.right_hand_closed[1] + rx['main_hand'][1]
        canvas.alpha_composite(img, ((ax - ex) * 2, (ay - ey) * 2))
    else:  # shield
        ox = dt.left_hand_closed[0] + rx['shield'][0] - ex
        oy = dt.left_hand_closed[1] + rx['shield'][1] - ey
        canvas.alpha_composite(img, (ox * 2, oy * 2))


def render(layers, body_pos, dt_id, state, eq):
    dt = doll_types[dt_id]
    bg = Image.new('RGBA', (W, H), (52, 58, 52, 255))
    if eq.get('cloak'):
        body_item(bg, eq['cloak'], dt_id, state != 'naked')
    put = lambda k, pt: layers.get(k) is not None and bg.alpha_composite(layers[k], (pt[0] * 2, pt[1] * 2))
    put('bod', body_pos)
    main = state in ('sword', 'twohand')
    put('rhu' if main else 'rhd', dt.right_hand_closed if main else dt.right_hand_open)
    if state == 'sword':
        put('lhd', dt.left_hand_closed)
    elif state == 'naked':
        put('lho', dt.left_hand_fingers)
    for k in ('armor', 'helm'):
        if eq.get(k):
            body_item(bg, eq[k], dt_id, main)
    for k in ('boots', 'belt'):
        if eq.get(k):
            body_item(bg, eq[k], dt_id, main)
    fw = layers['rhb'].width // 2 if layers.get('rhb') is not None else 15
    if state == 'sword':
        weapon_item(bg, eq['sword'], dt_id, fw, 'main')
        weapon_item(bg, eq['shield'], dt_id, fw, 'shield')
    if state == 'twohand':
        weapon_item(bg, eq['twohand'], dt_id, fw, 'main')
    if main:
        put('rhb', dt.right_hand_fingers)
    if state == 'twohand':
        put('lhu', dt.left_hand_open)
    return bg


def main():
    sets = [('lizman1_on_pc01', 0, 1), ('lizman2_on_pc01', 0, 1), ('lizwoman1_on_pc02', 1, 2),
            ('lizwoman2_on_pc02', 1, 2)]
    for tag, dt_id, ref_char in sets:
        layers, report = cut(tag, dt_id)
        print(tag, report)
        eq_sets = {
            'naked': {},
            'leather': dict(armor=84, boots=first_item('Boots', dt_id), helm=first_item('Helm', dt_id)),
            'plate': dict(armor=95, boots=first_item('Boots', dt_id), helm=first_item('Helm', dt_id),
                          cloak=first_item('Cloak', dt_id), belt=first_item('Belt', dt_id)),
        }
        weapons = dict(sword=1, shield=101, twohand=6)
        print('  items', eq_sets['plate'], weapons)
        ref_doll, ref_layers = mm8_layers(ref_char)
        tiles = []
        for eq_name, state in [('naked', 'naked'), ('naked', 'sword'), ('naked', 'twohand'),
                               ('leather', 'sword'), ('plate', 'sword'), ('plate', 'twohand'), ('plate', 'naked')]:
            eq = dict(eq_sets[eq_name], **weapons)
            liz = render(layers, (0, 0), dt_id, state, eq)
            ref = render(ref_layers, (ref_doll.body_x, ref_doll.body_y), dt_id, state, eq)
            pair = Image.new('RGBA', (W * 2 + 6, H + 22), (20, 20, 20, 255))
            pair.paste(ref, (0, 22))
            pair.paste(liz, (W + 6, 22))
            ImageDraw.Draw(pair).text((6, 4), f'{eq_name} / {state}: MM8 {ref_doll.body_asset}  vs  {tag}',
                                      fill=(230, 230, 230, 255))
            tiles.append(pair)
        sheet = Image.new('RGBA', (tiles[0].width * 4 + 18, tiles[0].height * 2 + 6), (10, 10, 10, 255))
        for i, t in enumerate(tiles):
            sheet.paste(t, ((i % 4) * (t.width + 6), (i // 4) * (t.height + 6)))
        sheet.convert('RGB').save(OUT / f'{tag}_states.png')


main()
