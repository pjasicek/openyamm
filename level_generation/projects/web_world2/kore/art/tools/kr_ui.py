#!/usr/bin/env python3
"""Kore's pictures (lane T): star chart discs, choice-box pictures, item icons, loading pages.

  kr_ui.py discs                 kr_web_planet_signal, _kore, _fallow (256 x 256 RGBA, transparent outside the disc)
                                 cut from the paintings i01_signal, i02_kore, i03_fallow (art/raw/)
  kr_ui.py box NAME SOURCE X0 Y0 X1 Y1
                                 a choice-box picture (126 x 146) cropped from a painting (art/raw or views/raw): a
                                 first version until its painted one (inventory F)
  kr_ui.py boxes gen [NAME...] [--note TEXT] [--jobs 6]
                                 one Codex painting per choice-box picture (art/ui/raw/<name>_v<N>.png), square, from
                                 the concept paintings (BOXES: p02_seeds_fruit's fruit, p01_cradle, p03_station,
                                 r01_dock)
  kr_ui.py boxes cut [NAME...] [--pick NAME=N ...]
                                 raw -> finished/<name>.png (the middle at 126:146) + install/icons_x2/<name>.png
  kr_ui.py pages gen [NAME...] [--note TEXT] [--jobs 4]
                                 one Codex loading page (art/ui/raw/<name>_v<N>.png, landscape) from its place's
                                 intended views and concept paintings (PAGES); the lower fifth calm
  kr_ui.py pages finish [NAME...] [--pick NAME=N ...]
                                 raw -> finished/<name>.png (1280 x 960, the middle 4:3)
  kr_ui.py pages frame [NAME...] the progress bar's frame painted into the page, as MM7's and MM8's pages carry it
                                 (the engine draws only loadprog's segments at 640 x 480 (173, 459)):
                                 install/icons_x2/<name>.png
  kr_ui.py icons gen [ICON...] [--note TEXT] [--jobs 6]
                                 one Codex image per item icon (art/ui/raw/<icon>_v<N>.png): the item's own words
                                 (baseline/systems/items.yml notes), the like row's engine icon as pose reference
                                 (a weapon's or shield's icon is also drawn in the hand), the paintings p02_seeds_fruit
                                 and p06_loot as the look
  kr_ui.py icons cut [ICON...] [--pick ICON=N ...]
                                 raw -> finished/<icon>_master.png + install/icons_x2/<icon>.png, fitted into the like
                                 icon's own canvas
  kr_ui.py icons sheet           output/kore/review/T/icons_sheet.jpg: each icon at game size beside its like icon
  kr_ui.py tag gen|finish         the fault tag (K-25) for lane P's kr_fault_tag: Codex paints the enamel plate with
                                 an empty lamp socket (art/ui/raw/kr_fault_tag_v<N>.png); finish composites the cyan
                                 lamp at its exact place and writes art/ui/fault_tag/fault_tag_base.png and
                                 fault_tag_emit.png (512 x 640, the proportions of lane P's 256 x 320 placeholders)
  kr_ui.py snow                  art/textures/structures/snow_column.png (512 x 1024 RGBA, tiling both ways): the
                                 Fall's falling frozen air for lane P's kr_snow_column shells
  kr_ui.py petals                art/textures/structures/petal_storm.png (512 x 1024 RGBA, tiling both ways): D06's
                                 petal storm for lane P's scrolling shells on the crown
  kr_ui.py sheet                 output/kore/review/T/ui_sheet.jpg: every installed picture at game size

Everything installs into art/ui/install/icons_x2/ (lowercase, 0644); lane W's build copies art/ui/install into the
package root (worlds/kore/icons_x2/).
"""
import argparse
import os
import concurrent.futures
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage


# Temporary files are written here and renamed into place, never inside a delivery folder (lane W's build copies whole
# folders; lane O's build stopped on one of these temporaries vanishing mid-copy, 2026-12-05).
STAGING = Path(__file__).resolve().parents[1] / '.staging'


def staging_file(name):
    STAGING.mkdir(exist_ok=True)
    return STAGING / f'{name}.{os.getpid()}.tmp'


REPO = Path(__file__).resolve().parents[6]
ART = Path(__file__).resolve().parents[1]
KORE = ART.parent
UI = ART / 'ui'
INSTALL = UI / 'install/icons_x2'
FINISHED = UI / 'finished'
DISCS = {'kr_web_planet_signal': 'i01_signal', 'kr_web_planet_kore': 'i02_kore', 'kr_web_planet_fallow': 'i03_fallow'}
BOX = (126, 146)
SLOT = REPO / 'level_generation/creatures/claude_shared/codex_slot.sh'
ENGINE_ICONS = REPO / 'assets_dev/engine/icons_x2'
ITEMS = KORE / 'baseline/systems/items.yml'
LOOK_REFS = [ART / 'raw/p06_loot.png', ART / 'raw/p02_seeds_fruit.png']
ICON_STYLE = (
    'One painted fantasy RPG inventory item icon in the style of Might and Magic VII item art: richly painted, crisp, '
    'lit from the upper left, slight three-quarter view, the object alone and centred, filling the canvas without '
    'touching its edges. The first attached image is the look of this world\'s things (Kore, an Ancient nursery ship '
    'whose machines tend a garden): bone-white and cream ceramic-metal with thin inlaid lines, verdigris bronze, small '
    'cyan signal lights, living bark, pale wood, petals, wax, leaves and seeds, in restrained natural colour (matte '
    'gouache and oil, not candy, not neon). The second attached image is the classic item this one replaces in the '
    'game: match its pose, orientation and proportions, so it can be drawn in the same place in a character\'s hand '
    'or slot. Fully transparent background (PNG alpha), never a checkerboard, no floor, no shadow, no text, no frame.')
# What each kind of item looks like, beyond its own words (inventory E).
KIND_HINT = {
    'seed': 'A single seed, nut or pit, about the size of a fist in the icon, its colour hinting at its fruit '
            '({fruit}).',
    'typeseed': 'A pale seed held in a small brass clasp with a stamped plate.',
    'herb': 'A single harvested sprig or flower, natural and delicate.',
    'graft': 'A living implant: organic threads and nodes in a small bone-white alloy cradle, faintly glowing.',
}
WORKER = """You are an image-generation worker. Do exactly this and nothing else:
1. Call the built-in image_gen tool ONCE using the attached image(s) as reference images and the IMAGE PROMPT below.
   Output size: {size}.
2. Copy the generated PNG file unchanged to {target}.
3. Reply with only the absolute path of the copied file.
Do not read other files, do not inspect, edit, resize or retry the result.

IMAGE PROMPT:
{prompt}
"""


def save_icon(image, name):
    INSTALL.mkdir(parents=True, exist_ok=True)
    target = INSTALL / f'{name.lower()}.png'
    temporary = staging_file(f'{name.lower()}.png')
    image.save(temporary, format='PNG')
    temporary.replace(target)
    target.chmod(0o644)
    return target


def painting(name):
    for folder in (ART / 'raw', KORE / 'views/raw'):
        if (folder / f'{name}.png').exists():
            return Image.open(folder / f'{name}.png').convert('RGB')
    sys.exit(f'no painting {name}')


def disc_alpha(rgb):
    """The planet on black: the largest bright body with its holes filled is opaque; its glow (aurora, venting) fades
    by brightness; the black space is transparent."""
    luma = rgb @ np.array([0.2126, 0.7152, 0.0722])
    solid = ndimage.binary_fill_holes(ndimage.binary_opening(luma > 14, iterations=3))
    labels, count = ndimage.label(solid)
    if count:
        sizes = ndimage.sum(np.ones_like(labels), labels, range(1, count + 1))
        solid = labels == 1 + int(np.argmax(sizes))
    glow = np.clip((luma - 6) / 70.0, 0, 1)
    return np.maximum(ndimage.gaussian_filter(solid.astype(float), 1.2), glow), solid


def cmd_discs(_args):
    FINISHED.mkdir(parents=True, exist_ok=True)
    for name, source in DISCS.items():
        rgb = np.asarray(painting(source), float)
        alpha, solid = disc_alpha(rgb)
        ys, xs = np.nonzero(alpha > 0.05)
        # A square round the disc and its glow, centred on the disc, with a small margin.
        sy, sx = np.nonzero(solid)
        cy, cx = (sy.min() + sy.max()) / 2, (sx.min() + sx.max()) / 2
        half = max(cy - ys.min(), ys.max() - cy, cx - xs.min(), xs.max() - cx) * 1.03
        box = (int(cx - half), int(cy - half), int(cx + half), int(cy + half))
        rgba = np.dstack([rgb, alpha * 255]).astype(np.uint8)
        master = Image.fromarray(rgba, 'RGBA').crop(box)
        master.save(FINISHED / f'{name}.png')
        icon = master.convert('RGBa').resize((256, 256), Image.LANCZOS).convert('RGBA')
        print(name, 'from', source, '->', save_icon(icon, name))


def cmd_box(args):
    image = painting(args.source).crop((args.x0, args.y0, args.x1, args.y1))
    FINISHED.mkdir(parents=True, exist_ok=True)
    image.save(FINISHED / f'{args.name}.png')
    w, h = image.size
    aspect = BOX[0] / BOX[1]
    if w / h > aspect:
        nw = round(h * aspect)
        image = image.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else:
        nh = round(w / aspect)
        image = image.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    print(args.name, '->', save_icon(image.resize(BOX, Image.LANCZOS), args.name))


def cmd_sheet(_args):
    files = sorted(INSTALL.glob('*.png'))
    cell = 270
    sheet = Image.new('RGB', (cell * 6, (cell + 18) * ((len(files) + 5) // 6)), (34, 34, 38))
    draw = ImageDraw.Draw(sheet)
    for i, path in enumerate(files):
        image = Image.open(path).convert('RGBA')
        back = Image.new('RGBA', image.size, (34, 34, 38, 255))
        back.alpha_composite(image)
        x, y = (i % 6) * cell, (i // 6) * (cell + 18)
        sheet.paste(back.convert('RGB'), (x + (cell - image.width) // 2, y + 18 + (cell - image.height) // 2))
        draw.text((x + 4, y + 2), f'{path.stem} {image.width}x{image.height}', fill=(240, 220, 160))
    out = REPO / 'output/kore/review/T/ui_sheet.jpg'
    sheet.save(out, quality=90)
    print(out)


def item_rows():
    """icon -> (item, like icon name, the item's words) from the baseline items and the engine's items table."""
    import yaml
    items = yaml.safe_load(ITEMS.read_text())['items']
    pictures = {}
    lines = (REPO / 'assets_dev/engine/data_tables/items.txt').read_text(encoding='latin-1').split('\n')
    for line in lines[2:]:
        cells = line.split('\t')
        if len(cells) > 2 and cells[0].strip().isdigit():
            pictures[int(cells[0])] = cells[1].strip()
    rows = {}
    for key, item in items.items():
        words = re.sub(r'\s*\(.*\)\s*$', '', item.get('notes', '')).strip()
        icon = item['icon']
        kind = next((k for k in ('typeseed', 'seed', 'herb', 'graft') if icon.startswith(f'kr_{k}_')), None)
        hint = KIND_HINT.get(kind, '')
        if kind == 'seed':
            hint = hint.format(fruit=item.get('seed', {}).get('fruit_colour', 'its fruit'))
        rows[icon] = {'item': key, 'name': item['name'], 'like': pictures[int(item['like'])], 'words': words,
                      'hint': hint}
    return rows


def ui_state():
    path = UI / 'state.json'
    return json.loads(path.read_text()) if path.exists() else {}


def icons_gen(args):
    rows = item_rows()
    (UI / 'raw').mkdir(parents=True, exist_ok=True)
    data = ui_state()
    jobs = []
    for icon in args.icons or list(rows):
        row = rows[icon]
        like = Image.open(ENGINE_ICONS / f'{row["like"]}.png')
        size = '1024x1536 (portrait)' if like.height > like.width * 1.25 else (
            '1536x1024 (landscape)' if like.width > like.height * 1.25 else '1024x1024 (square)')
        prompt = f'{ICON_STYLE}\nThe item: {row["name"]}. {row["words"]} {row["hint"]}'.strip()
        if getattr(args, 'ref', []):
            prompt += ('\nThe third attached image is the creature this item comes from, as the game shows it: '
                       'match its material, colour and shape where the item is made from it.')
        if args.note:
            prompt += f'\nCorrection for this attempt: {args.note}'
        version = len(data.get(icon, [])) + 1
        data.setdefault(icon, []).append({'version': version, 'prompt': prompt, 'note': args.note})
        jobs.append((UI / 'raw' / f'{icon}_v{version}.png', prompt, size, ENGINE_ICONS / f'{row["like"]}.png'))
    (UI / 'state.json').write_text(json.dumps(data, indent=1) + '\n')

    def one(job):
        target, prompt, size, like = job
        command = [str(SLOT), 'codex', 'exec', '--json', '-s', 'workspace-write', '-C', str(UI),
                   '--skip-git-repo-check', '-i', str(LOOK_REFS[0]), '-i', str(like)]
        for extra in getattr(args, 'ref', []):
            command += ['-i', str(extra.resolve())]
        started = time.time()
        with open(target.with_suffix('.log'), 'w') as log:
            code = subprocess.run(command, input=WORKER.format(prompt=prompt, target=target, size=size), text=True,
                                  stdout=log, stderr=subprocess.STDOUT, timeout=1800).returncode
        return target.name, code == 0 and target.exists(), round(time.time() - started)

    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        for name, ok, seconds in pool.map(one, jobs):
            print(f'{name}: {"ok" if ok else "FAILED"} {seconds}s', flush=True)


def clean_alpha(rgba):
    """Keep the large opaque blobs (drops stray specks), firm up the soft fringe; a return without alpha (an opaque
    background) is keyed by its border colour."""
    alpha = rgba[..., 3]
    if alpha.min() > 0.95:
        border = np.concatenate([rgba[0, :, :3], rgba[-1, :, :3], rgba[:, 0, :3], rgba[:, -1, :3]])
        key = np.median(border, axis=0)
        distance = np.linalg.norm(rgba[..., :3] - key, axis=2)
        alpha = np.clip((distance - 0.06) / 0.12, 0, 1)
    labels, count = ndimage.label(alpha > 0.1)
    if count:
        sizes = ndimage.sum(np.ones_like(labels), labels, range(1, count + 1))
        keep = np.isin(labels, 1 + np.nonzero(sizes >= 0.02 * sizes.max())[0])
        alpha = alpha * ndimage.binary_dilation(keep, iterations=2)
    alpha = np.clip((alpha - 0.08) / 0.84, 0, 1)
    return np.dstack([rgba[..., :3], alpha])


def to_image(rgba):
    return Image.fromarray(np.clip(np.round(rgba * 255), 0, 255).astype(np.uint8), 'RGBA')


def premultiplied_resize(rgba, size):
    pre = np.dstack([rgba[..., :3] * rgba[..., 3:], rgba[..., 3:]])
    out = np.asarray(to_image(pre).resize(size, Image.LANCZOS), float) / 255.0
    alpha = out[..., 3:]
    rgb = np.where(alpha > 1e-4, out[..., :3] / np.maximum(alpha, 1e-4), 0)
    return np.dstack([np.clip(rgb, 0, 1), alpha[..., 0]])


def fit_into(rgba, canvas, margin=2):
    ys, xs = np.nonzero(rgba[..., 3] > 0.02)
    crop = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = crop.shape[:2]
    cw, ch = canvas
    scale = min((cw - 2 * margin) / w, (ch - 2 * margin) / h)
    nw, nh = max(1, round(w * scale)), max(1, round(h * scale))
    small = premultiplied_resize(crop, (nw, nh))
    small[..., 3][small[..., 3] < 0.03] = 0
    out = np.zeros((ch, cw, 4))
    x0, y0 = (cw - nw) // 2, (ch - nh) // 2
    out[y0:y0 + nh, x0:x0 + nw] = small
    return out


def icons_cut(args):
    rows = item_rows()
    data = ui_state()
    picks = {key: int(v) for key, v in (pick.split('=') for pick in args.pick)}
    FINISHED.mkdir(parents=True, exist_ok=True)
    for icon in args.icons or list(rows):
        version = picks.get(icon, len(data.get(icon, [])))
        raw = UI / 'raw' / f'{icon}_v{version}.png'
        if not raw.exists():
            print(icon, 'no raw', raw.name)
            continue
        master = clean_alpha(np.asarray(Image.open(raw).convert('RGBA'), float) / 255.0)
        ys, xs = np.nonzero(master[..., 3] > 0.02)
        master = master[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        to_image(master).save(FINISHED / f'{icon}_master.png')
        canvas = Image.open(ENGINE_ICONS / f'{rows[icon]["like"]}.png').size
        if icon.startswith('kr_herb_'):
            # A reagent is never drawn in the hand: its own shape, two inventory cells tall (the like reagents'
            # feather and horn canvases are 20 pixels wide).
            h, w = master.shape[:2]
            canvas = (min(64, 2 * round(45 * w / h)), 90)
        save_icon(to_image(fit_into(master, canvas)), icon)
        print(icon, f'v{version}', 'icon', canvas)


def icons_sheet(_args):
    rows = item_rows()
    cell_w, cell_h = 260, 200
    names = [i for i in rows if (INSTALL / f'{i}.png').exists()]
    cols = 6
    sheet = Image.new('RGB', (cols * cell_w, ((len(names) + cols - 1) // cols) * (cell_h + 16)), (40, 36, 32))
    draw = ImageDraw.Draw(sheet)
    for i, icon in enumerate(names):
        x, y = (i % cols) * cell_w, (i // cols) * (cell_h + 16)
        like = Image.open(ENGINE_ICONS / f'{rows[icon]["like"]}.png').convert('RGBA')
        mine = Image.open(INSTALL / f'{icon}.png').convert('RGBA')
        for j, image in enumerate((like, mine)):
            image = image.copy()
            image.thumbnail((cell_w // 2 - 6, cell_h - 4))
            back = Image.new('RGBA', image.size, (40, 36, 32, 255))
            back.alpha_composite(image)
            sheet.paste(back.convert('RGB'), (x + j * (cell_w // 2) + 2, y + 16 + (cell_h - image.height) // 2))
        draw.text((x + 3, y + 2), icon.replace('kr_', '')[:30], fill=(240, 220, 160))
    out = REPO / 'output/kore/review/T/icons_sheet.jpg'
    sheet.save(out, quality=90)
    print(out, len(names), 'icons')


# ------------------------------------------------------------------------------------------------ box pictures
# Inventory F (cradles.md 3.5): eleven pictures of 126 x 146, shown as a house shows a face. Each: what it shows, its
# references (art/raw paintings, optionally cropped: name or (name, x0, y0, x1, y1)).
FRUIT_ROW = {'ironwood': (0, 'a red-brown apple-like fruit, heavy and hard'), 'skyseed': (1, 'a dusky blue plum'),
             'pearl': (2, 'a pale pearl-white pear'), 'stonefruit': (3, 'a dark purple fig with a ridged skin'),
             'aimgrain': (4, 'a golden ear of grain in its husk, every kernel pointing the same way'),
             'quickpod': (5, 'a green gourd coiled tight like a snail shell'),
             'clover': (6, 'a silver-grey fruit of four rounded lobes')}
BOXES = {f'kr_box_fruit_{kind}': {
    'refs': [('p02_seeds_fruit', 44 + 212 * i, 520, 44 + 212 * i + 212, 900), 'p01_cradle'],
    'shows': f'{what}, ripe, hanging from a short leafy branch of its young tree, close up and large in the picture; '
             f'behind it, soft and out of focus, a Cradle\'s pale alloy bed and the garden under the built sky'}
    for kind, (i, what) in FRUIT_ROW.items()}
BOXES.update({
    'kr_box_cradle': {'refs': [('p01_cradle', 560, 420, 1000, 900), 'p01_cradle'],
                      'shows': 'one empty Cradle: a round bed of bone-white ceramic-metal filled with dark soil, a '
                               'folded jointed watering arm on its rim and a small cyan lamp on its side, seen from a '
                               'little above, large in the picture; the garden soft behind it'},
    'kr_box_typebed': {'refs': [('p01_cradle', 1150, 280, 1536, 900), 'p01_cradle'],
                       'shows': 'a type bed: a long low bed of bone-white ceramic-metal with a small engraved brass '
                                'plate on its front, a pale young tree with almost white bark and silvery leaves '
                                'growing in it, large in the picture; the garden soft behind it'},
    'kr_box_handcar': {'refs': [('p03_station', 380, 300, 1100, 1024), 'p05_kit'],
                       'shows': 'a small handcar on its rail at a halt\'s platform of bone-white ceramic-metal: a '
                                'flat car with a rail round it and a pump lever, a small signal lamp beside it, the '
                                'rail running away on slender arches over the garden; the handcar large in the '
                                'picture'},
    'kr_box_gate': {'refs': [('r01_dock', 0, 0, 900, 1024), 'r01_dock'],
                    'shows': 'the gate ring of the Web on the frozen hull: a tall cracked ring of bone-white '
                             'ceramic-metal standing on its pad, a band of cyan light round its inner rim, under a '
                             'black starry sky with a low green aurora, ice and snow round its foot; the ring large '
                             'and centred'},
})
BOX_STYLE = (
    'One small painted picture for a dialogue panel of a fantasy RPG, in the manner of the portraits in Might and Magic '
    'VII and VIII: a single subject, close and large, richly painted, a soft simple background. The world is Kore, an '
    'Ancient nursery ship whose machines tend a garden under a built sky (seams, hull ribs, a fixed lamp): bone-white '
    'and cream ceramic-metal with thin inlaid lines, verdigris bronze, small cyan signal lights, living bark and '
    'leaves. The attached images show its look and the subject as the art direction painted it. Matte gouache and '
    'oil, clean values, restrained natural colour with one accent; quiet, slightly eerie, nobody in it. Compose for a '
    'portrait frame: the subject in the middle two thirds of the width, nothing important near the left and right '
    'edges (they are cut). No people, no text, no letters, no frame or border, no watermark; not a photograph, not a '
    'glossy 3D render, no candy colour, no neon.')


def box_reference(ref, folder):
    if isinstance(ref, str):
        return ART / 'raw' / f'{ref}.png'
    name, x0, y0, x1, y1 = ref
    path = folder / f'{name}_{x0}_{y0}_{x1}_{y1}.png'
    if not path.exists():
        painting(name).crop((x0, y0, x1, y1)).save(path)
    return path


def boxes_gen(args):
    data = ui_state()
    refs_dir = UI / 'refs'
    refs_dir.mkdir(parents=True, exist_ok=True)
    jobs = []
    for name in args.names or list(BOXES):
        box = BOXES[name]
        prompt = f'{BOX_STYLE}\nShow: {box["shows"]}.'
        if args.note:
            prompt += f'\nCorrection for this attempt: {args.note}'
        version = len(data.get(name, [])) + 1
        data.setdefault(name, []).append({'version': version, 'prompt': prompt, 'note': args.note})
        jobs.append((UI / 'raw' / f'{name}_v{version}.png', prompt, [box_reference(r, refs_dir) for r in box['refs']]))
    (UI / 'state.json').write_text(json.dumps(data, indent=1) + '\n')

    def one(job):
        target, prompt, refs = job
        command = [str(SLOT), 'codex', 'exec', '--json', '-s', 'workspace-write', '-C', str(UI),
                   '--skip-git-repo-check']
        for ref in refs:
            command += ['-i', str(ref)]
        started = time.time()
        with open(target.with_suffix('.log'), 'w') as log:
            code = subprocess.run(command, input=WORKER.format(prompt=prompt, target=target, size='1024x1024 (square)'),
                                  text=True, stdout=log, stderr=subprocess.STDOUT, timeout=1800).returncode
        return target.name, code == 0 and target.exists(), round(time.time() - started)

    (UI / 'raw').mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        for name, ok, seconds in pool.map(one, jobs):
            print(f'{name}: {"ok" if ok else "FAILED"} {seconds}s', flush=True)


def boxes_cut(args):
    data = ui_state()
    picks = {key: int(v) for key, v in (pick.split('=') for pick in args.pick)}
    FINISHED.mkdir(parents=True, exist_ok=True)
    for name in args.names or list(BOXES):
        version = picks.get(name, len(data.get(name, [])))
        raw = UI / 'raw' / f'{name}_v{version}.png'
        if not raw.exists():
            print(name, 'no raw', raw.name)
            continue
        image = Image.open(raw).convert('RGB')
        w, h = image.size
        nw = min(w, round(h * BOX[0] / BOX[1]))
        image = image.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
        image.save(FINISHED / f'{name}.png')
        print(name, f'v{version}', '->', save_icon(image.resize(BOX, Image.LANCZOS), name))


# ------------------------------------------------------------------------------------------------ loading pages
# Inventory G: one page a map or tile set, 1280 x 960, first painted from the place's views (wave of its map), last a
# paint-over of an accepted capture (wave 5). References: views/raw or art/raw names.
PAGE_SIZE = (1280, 960)
PAGES = {
    'kr_load_rind': {'refs': ['r01_dock', 'rind_v4_antenna_field'], 'what': (
        'The Rind, the frozen outer hull of an Ancient nursery ship at night: the Web\'s gate ring of cracked '
        'bone-white ceramic-metal with a band of cyan light round its inner rim stands on its pad at the left, a '
        'dark heated track runs past it between ridges of blue glacier ice and wind-carved snow, tall antenna masts '
        'and a great dish rimed with icicles stand far off, black space full of hard stars above with the galaxy as '
        'a band and a low green aurora on the horizon, snow blowing across.')},
    'kr_load_stacks': {'refs': ['d02_cold_stacks', 'd02_v2_tube_gallery', 'd01_v1_outer_hatch'], 'what': (
        'Inside the Rime Alloy halls of an Ancient nursery ship, frozen for a thousand years: a long hall of '
        'bone-white ceramic-metal panels with rounded corners and thin inlaid lines, walls of frozen drawers with '
        'small cyan lights, hoar frost and short icicles framing the doorways, thin bars of cyan light along the '
        'walls and the ceiling slabs, a pressure hatch at the far end, a cool blue-grey light with cyan pools.')},
    'kr_load_firstleaf': {'refs': ['first_v1_arrival', 'f01_terrace', 's02_sky_firstleaf'], 'what': (
        'Firstleaf, the spring deck of an Ancient nursery ship: a green valley planted by machines and left feral '
        'for a thousand years seen from a mossy alloy terrace: flower meadows and clover lawns, blossom orchards, a '
        'river with a small sluice, the First Tree huge on its hill, pale hull walls round it all, under a built sky '
        'of pale blue panels with thin seams and great bone-white hull ribs arching over, the fixed lamp low in the '
        'east, petals drifting.')},
    'kr_load_glasshouse': {'refs': ['d04_v2_palm_house', 'd04_glasshouse', 'first_v3_glasshouse'], 'what': (
        'Inside the Glasshouse of an Ancient nursery ship: a tall nave of white iron ribs and clear panes, the built '
        'sky\'s seams and the lamp seen through the glass roof, palms, ferns and climbing plants rising from tiled '
        'planting beds with a white and green enamel dado, a tiled water channel down the middle, knee-deep mist over '
        'the floor, hanging baskets, soft warm daylight with green bounce from the leaves.')},
    # Wave 2 (2026-12-05).
    'kr_load_comb': {'refs': ['d05_v2_honey_hall', 'd05_v1_entrance_cleft', 'd05_apiary'], 'what': (
        'Inside the Comb, a giant wild bee hive grown over an Ancient machine for a thousand years: a long vaulted '
        'hall of golden beeswax, its walls rows of great hexagonal cells, capped cells glowing warm amber from '
        'within, arches of dark red-brown propolis like rough stone with threads of honey running down them, '
        'channels of glossy honey across a worn wax floor, one small cyan light in a bone-white alloy frame half '
        'buried in the wax, a warm deep amber light, quiet, empty.')},
    'kr_load_heartwood': {'refs': ['d06_v4_bough_hall', 'd06_v1_root_cellar', 'd06_heartwood'], 'what': (
        'Inside the Heartwood, a colossal living tree that the Ancients grew into halls and stairs a thousand years '
        'ago: a tall hall hollowed in the wood, deep ridged bark walls with tall windows of glowing amber sap, great '
        'roots arching overhead and down to a floor grown in one piece with swirling grain under soft green moss, '
        'shelf fungus stepping up a trunk, pale shafts of light from a high opening, warm amber and green, quiet, '
        'empty.')},
    # Wave 3 (2026-12-05).
    'kr_load_granary': {'refs': ['d08_v2_chute_hall', 'd08_v1_silo_floor', 'd08_granary'], 'what': (
        'Inside the Granary, the Ancient ship\'s threshing and storage halls left running for a thousand years: a tall '
        'hall of fluted cream ceramic pillars with verdigris brass collars, slatted vents high in the walls letting in '
        'warm amber late-afternoon light, a thin golden stream of grain falling from a brass chute into a floor hatch, '
        'ochre threshing tiles strewn with chaff and a few autumn leaves, sacks against a pillar, one small cyan lamp '
        'on a brass mount, dust hanging in the light, quiet, empty.')},
    'kr_load_rot': {'refs': ['d10_v4_glowcap_cathedral', 'd10_v1_mycelium_veils', 'd10_rot'], 'what': (
        'Inside the Rot, the Ancient ship\'s compost works left to the fungus for a thousand years: a dim cavern of '
        'dark brown loam and roots, giant pale mushrooms like pillars whose caps glow a soft pale green-white from '
        'beneath, pale lace veils of mycelium hanging between them, mounds of compost with a few small bones, damp '
        'mist low over the floor, the caps the only light, dim brown and pale green, never black and never neon, '
        'quiet, empty.')},
    'kr_load_lastleaf': {'refs': ['last_v1_arrival', 'last_v6_gold_fields', 'l01_gold_fields'], 'what': (
        'Lastleaf, the autumn deck of an Ancient nursery ship held forever at late afternoon: a wide plain of standing '
        'golden grain under a built sky, an amber vault crossed by faint panel seams and pale curved hull ribs, a '
        'mown swath running straight to a great pale machine far off, rows of tall poplars turning gold, a wood of red '
        'and gold autumn trees, falling leaves drifting on the air, the low sun warm from the west, quiet, empty.')},
    # Wave 4 (2026-12-05): D13 and D14.
    'kr_load_sunworks': {'refs': ['d14_v2_calendar_hall', 'd13_v2_rail_gantries', 'd14_midsummer'], 'what': (
        'Inside the Sunworks, the Ancient ship\'s lamp works out in the hull\'s black space: a round domed hall of warm '
        'cream alloy panels inlaid with thin softly glowing gold seams, a great polished brass orrery ring with gear '
        'teeth hanging from the dome on brass rods, a floor of perforated gantry plates with a gold inlaid circle, '
        'a few brass pedestals, an arched doorway at the far end opening onto a long glass-floored gantry over black '
        'space full of hard stars, warm gold light, a little green moss in the joints, quiet, empty.')},
}
PAGE_STYLE = (
    'One loading-screen painting for a first-person fantasy RPG in the lineage of Might and Magic VI-VIII, landscape, '
    'a wide establishing view of one place. The world is Kore, an Ancient nursery ship whose machines tend a garden: '
    'the attached images show the place as the art direction painted it; keep their look, palette and light. Matte '
    'gouache and oil, a hand-painted animation background\'s clean values and soft confident brushwork, restrained '
    'natural colour with one or two accents, quiet and slightly eerie, nobody in it. Keep the lower fifth of the '
    'picture calm, simple and fairly dark, with no important detail (the game draws a progress bar there). No people, '
    'no text, no letters, no frame or border, no watermark; not a photograph, not a glossy 3D render, no candy or '
    'pastel colour, no neon, no lens flares.')


def page_reference(name):
    for folder in (KORE / 'views/raw', ART / 'raw'):
        if (folder / f'{name}.png').exists():
            return folder / f'{name}.png'
    sys.exit(f'no painting {name}')


def pages_gen(args):
    data = ui_state()
    jobs = []
    for name in args.names or list(PAGES):
        page = PAGES[name]
        prompt = f'{PAGE_STYLE}\nThe place: {page["what"]}'
        if args.note:
            prompt += f'\nCorrection for this attempt: {args.note}'
        version = len(data.get(name, [])) + 1
        data.setdefault(name, []).append({'version': version, 'prompt': prompt, 'note': args.note})
        jobs.append((UI / 'raw' / f'{name}_v{version}.png', prompt, [page_reference(r) for r in page['refs']]))
    (UI / 'state.json').write_text(json.dumps(data, indent=1) + '\n')

    def one(job):
        target, prompt, refs = job
        command = [str(SLOT), 'codex', 'exec', '--json', '-s', 'workspace-write', '-C', str(UI),
                   '--skip-git-repo-check']
        for ref in refs:
            command += ['-i', str(ref)]
        started = time.time()
        with open(target.with_suffix('.log'), 'w') as log:
            code = subprocess.run(command, input=WORKER.format(prompt=prompt, target=target,
                                                               size='1536x1024 (landscape)'),
                                  text=True, stdout=log, stderr=subprocess.STDOUT, timeout=1800).returncode
        return target.name, code == 0 and target.exists(), round(time.time() - started)

    (UI / 'raw').mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        for name, ok, seconds in pool.map(one, jobs):
            print(f'{name}: {"ok" if ok else "FAILED"} {seconds}s', flush=True)


def pages_finish(args):
    data = ui_state()
    picks = {key: int(v) for key, v in (pick.split('=') for pick in args.pick)}
    FINISHED.mkdir(parents=True, exist_ok=True)
    for name in args.names or list(PAGES):
        version = picks.get(name, len(data.get(name, [])))
        raw = UI / 'raw' / f'{name}_v{version}.png'
        if not raw.exists():
            print(name, 'no raw', raw.name)
            continue
        image = Image.open(raw).convert('RGB')
        w, h = image.size
        nw = min(w, round(h * 4 / 3))
        image = image.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h)).resize(PAGE_SIZE, Image.LANCZOS)
        image.save(FINISHED / f'{name}.png')
        print(name, f'v{version}', '->', FINISHED / f'{name}.png')


# The engine draws loadprog's segments (598 x 28 at 640 x 480 (173, 459): LoadingOverlayScreen.cpp); in the page's
# pixels its rectangle is LOAD_BAR. Kore's frame: a rounded rail of bone-white ceramic-metal with a thin verdigris
# inlay, a dark well round the segments, a small cyan signal lamp on a bronze mount at each end.
LOAD_BAR = (346, 918, 944, 946)
LOAD_WINDOW = (341, 913, 947, 949)
LOAD_RAIL = 7


def rounded_box_sdf(x, y, box, radius):
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    hx, hy = (box[2] - box[0]) / 2 - radius, (box[3] - box[1]) / 2 - radius
    qx, qy = np.abs(x - cx) - hx, np.abs(y - cy) - hy
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - radius


def lit(nx, ny, nz):
    light = np.array([-0.35, -0.62, 0.70])
    light = light / np.linalg.norm(light)
    lambert = np.clip(nx * light[0] + ny * light[1] + nz * light[2], 0, 1)
    half = light + np.array([0, 0, 1.0])
    half = half / np.linalg.norm(half)
    spec = np.clip(nx * half[0] + ny * half[1] + nz * half[2], 0, 1) ** 24
    return 0.15 + 0.7 * lambert + 0.3 * spec


def alloy(light):
    stops = np.array([[40, 38, 36], [104, 98, 88], [176, 168, 150], [222, 214, 196], [246, 240, 226]], float)
    pos = np.clip(light, 0, 1) * (len(stops) - 1)
    low = np.floor(pos).astype(int).clip(0, len(stops) - 2)
    f = (pos - low)[..., None]
    return stops[low] * (1 - f) + stops[low + 1] * f


def page_frame_layer(width, height, scale=4):
    """The frame as straight-alpha RGBA over a region of the page, plus its soft shadow and the opening's mask."""
    x0, y0, x1, y1 = LOAD_WINDOW
    outer = (x0 - LOAD_RAIL, y0 - LOAD_RAIL, x1 + LOAD_RAIL, y1 + LOAD_RAIL)
    cy = (outer[1] + outer[3]) / 2
    region = (outer[0] - 34, outer[1] - 14, outer[2] + 34, height)
    rw, rh = region[2] - region[0], region[3] - region[1]
    yy, xx = np.mgrid[0:rh * scale, 0:rw * scale]
    x = region[0] + (xx + 0.5) / scale
    y = region[1] + (yy + 0.5) / scale
    rgb = np.zeros(x.shape + (3,))
    alpha = np.zeros(x.shape)
    radius_out = 10.0
    sd_out = rounded_box_sdf(x, y, outer, radius_out)
    sd_in = rounded_box_sdf(x, y, LOAD_WINDOW, radius_out - LOAD_RAIL)
    # The end mounts: a bronze disc under each lamp, outside the rail's ends.
    for side in (-1, 1):
        mx = (outer[0] - 13) if side < 0 else (outer[2] + 13)
        d = np.hypot(x - mx, y - cy)
        mount = d < 13
        nzm = np.sqrt(np.clip(1 - (d / 13) ** 2, 0, 1))
        bronze = np.array([70, 112, 92], float) * (0.45 + 0.75 * lit((x - mx) / 13, (y - cy) / 13, nzm))[..., None]
        rgb = np.where(mount[..., None], bronze, rgb)
        alpha = np.maximum(alpha, np.clip((13 - d) * scale / 1.5, 0, 1))
        lamp = d < 7.5
        core = np.clip(1 - np.hypot(x - mx + 2, y - cy + 2) / 6.0, 0, 1)
        glass = np.array([60, 190, 200], float) * (0.7 + 0.3 * np.clip(1 - d / 7.5, 0, 1))[..., None]
        glass = glass + np.array([160, 60, 50], float) * (core ** 2)[..., None]
        rgb = np.where(lamp[..., None], glass, rgb)
    rail = (sd_out < 0) & (sd_in > 0)
    gy, gx = np.gradient(sd_out)
    norm = np.hypot(gx, gy) + 1e-9
    s = np.clip(1 + 2 * sd_out / LOAD_RAIL, -1, 1)
    nx, ny = gx / norm * s, gy / norm * s
    nz = np.sqrt(np.clip(1 - s ** 2, 0, 1))
    tube = alloy(lit(nx, ny, nz))
    inlay = np.exp(-((sd_out + LOAD_RAIL / 2) / 0.6) ** 2)[..., None]
    tube = tube * (1 - 0.55 * inlay) + np.array([70, 112, 92]) * 0.55 * inlay
    outline = (np.clip(1 - (-sd_out) / 1.0, 0, 1) + np.clip(1 - sd_in / 1.0, 0, 1)).clip(0, 1)[..., None]
    tube = tube * (1 - 0.7 * outline)
    rgb = np.where(rail[..., None], tube, rgb)
    alpha = np.maximum(alpha, np.where(sd_in > 0, np.clip(-sd_out * scale / 1.5, 0, 1), 0))

    def down(a):
        return a.reshape((rh, scale, rw, scale) + a.shape[2:]).mean(axis=(1, 3))

    premul = down(rgb * alpha[..., None])
    a = down(alpha)
    colour = premul / np.maximum(a, 1e-6)[..., None]
    shadow = ndimage.gaussian_filter(np.roll(a, 2, axis=0), 2.5)
    opening = down((sd_in <= 0).astype(float))
    inner = down(np.clip(1 - (-sd_in) / 4.0, 0, 1) * (sd_in <= 0) * ((y - y0) < 4))
    return region, colour, a, shadow, opening, inner


def pages_frame(args):
    names = args.names or list(PAGES)
    layer = None
    for name in names:
        page = np.asarray(Image.open(FINISHED / f'{name}.png').convert('RGB'), float)
        if page.shape[:2] != (PAGE_SIZE[1], PAGE_SIZE[0]):
            sys.exit(f'{name}: page is not {PAGE_SIZE}')
        if layer is None:
            layer = page_frame_layer(*PAGE_SIZE)
        (rx0, ry0, rx1, ry1), colour, a, shadow, opening, inner = layer
        part = page[ry0:ry1, rx0:rx1]
        part = part * (1 - 0.5 * shadow[..., None])
        well = part * 0.3 + np.array([16, 20, 24], float) * 0.7
        well = well * (1 - 0.5 * inner[..., None])
        part = part * (1 - opening[..., None]) + well * opening[..., None]
        part = part * (1 - a[..., None]) + colour * a[..., None]
        out = page.copy()
        out[ry0:ry1, rx0:rx1] = part
        print(name, 'framed ->', save_icon(Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8)), name))


TAG_SIZE = (512, 640)
TAG_LAMP = (0.5, 0.18, 8 / 96)   # centre (u, v from the top) and radius (fraction of the width): lane P's LAMP_V 0.82
TAG_PROMPT = (
    'A flat front view of one small enamel plate for a fantasy RPG prop texture, filling the whole portrait canvas '
    'edge to edge (the canvas is the plate): smooth bone-white vitreous enamel over metal, slightly domed, a thick '
    'verdigris-bronze rim along all four edges, small chips in the enamel showing dark metal, a faint crazing. In the '
    'middle of the plate a large stamped symbol: a broken ring (a thick circle with one clean gap at its upper right), '
    'pressed into the enamel and filled with dark verdigris. Near the top, centred, a small empty round socket ringed '
    'in bronze (a lamp will be fitted there): leave it dark and plain. The look of the attached reference (the same '
    "ship's bone-white ceramic-metal and verdigris bronze): matte gouache and oil, hand-painted, even light, no "
    'perspective, no shadow, no text, no letters, no numbers, no frame beyond the plate\'s own rim.')


def tag_guide():
    """The layout guide (2026-12-05, round 2: the first return put the socket 9 % from the top, lane P's lamp is at
    18 %): a pale plate, a verdigris rim, the socket's dark disc where the lamp sits and the broken ring below it."""
    from PIL import ImageDraw
    w, h = 1024, 1280
    guide = Image.new('RGB', (w, h), (226, 218, 198))
    draw = ImageDraw.Draw(guide)
    draw.rectangle([0, 0, w - 1, h - 1], outline=(70, 110, 90), width=40)
    cx, cy, r = TAG_LAMP[0] * w, TAG_LAMP[1] * h, TAG_LAMP[2] * w
    draw.ellipse([cx - r * 1.25, cy - r * 1.25, cx + r * 1.25, cy + r * 1.25], fill=(150, 120, 70))
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(30, 30, 30))
    ring_c, ring_r = (0.5 * w, 0.6 * h), 0.3 * w
    draw.arc([ring_c[0] - ring_r, ring_c[1] - ring_r, ring_c[0] + ring_r, ring_c[1] + ring_r], start=-20, end=300,
             fill=(60, 100, 80), width=60)
    path = UI / 'refs' / 'kr_fault_tag_guide.png'
    path.parent.mkdir(parents=True, exist_ok=True)
    guide.save(path)
    return path


def tag_gen(_args):
    (UI / 'raw').mkdir(parents=True, exist_ok=True)
    data = ui_state()
    version = len(data.get('kr_fault_tag', [])) + 1
    data.setdefault('kr_fault_tag', []).append({'version': version, 'prompt': TAG_PROMPT})
    (UI / 'state.json').write_text(json.dumps(data, indent=1) + '\n')
    target = UI / 'raw' / f'kr_fault_tag_v{version}.png'
    reference = ART / 'textures/finished/kr_radoor.png'
    prompt = TAG_PROMPT + (' Reference 2 is the LAYOUT GUIDE: the plate fills the canvas as it does there; keep the '
                           'round socket exactly where its dark disc is (centred, 18 percent of the height from the '
                           'top, that size) and the broken ring where the guide puts it (below the socket, its gap at '
                           'the upper right). Paint over the guide completely; do not keep its flat colours.')
    data['kr_fault_tag'][-1]['prompt'] = prompt
    (UI / 'state.json').write_text(json.dumps(data, indent=1) + '\n')
    command = [str(SLOT), 'codex', 'exec', '--json', '-s', 'workspace-write', '-C', str(UI), '--skip-git-repo-check',
               '-i', str(reference), '-i', str(tag_guide())]
    with open(target.with_suffix('.log'), 'w') as log:
        code = subprocess.run(command, input=WORKER.format(prompt=prompt, target=target,
                                                           size='1024x1536 (portrait)'),
                              text=True, stdout=log, stderr=subprocess.STDOUT, timeout=1800).returncode
    print(target.name, 'ok' if code == 0 and target.exists() else 'FAILED')


def tag_finish(args):
    data = ui_state()
    version = args.version or len(data['kr_fault_tag'])
    raw = Image.open(UI / 'raw' / f'kr_fault_tag_v{version}.png').convert('RGB')
    w, h = raw.size
    aspect = TAG_SIZE[0] / TAG_SIZE[1]
    if w / h > aspect:
        nw = round(h * aspect)
        raw = raw.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else:
        nh = round(w / aspect)
        raw = raw.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    base = np.asarray(raw.resize(TAG_SIZE, Image.LANCZOS), float)
    yy, xx = np.mgrid[:TAG_SIZE[1], :TAG_SIZE[0]]
    cx, cy, r = TAG_LAMP[0] * TAG_SIZE[0], TAG_LAMP[1] * TAG_SIZE[1], TAG_LAMP[2] * TAG_SIZE[0]
    # Codex never puts the socket exactly where lane P's lamp is: find the painted socket (the dark disc near the
    # top middle) and move its patch onto the lamp's spot, filling what it leaves with the enamel beside it.
    luma = base @ np.array([0.2126, 0.7152, 0.0722])
    region = (xx > 0.3 * TAG_SIZE[0]) & (xx < 0.7 * TAG_SIZE[0]) & (yy > 0.02 * TAG_SIZE[1]) & (yy < 0.35 * TAG_SIZE[1])
    dark = region & (luma < 70)
    if dark.sum() > 50:
        sy, sx = yy[dark].mean(), xx[dark].mean()
        dy, dx = int(round(cy - sy)), int(round(cx - sx))
        # Soft round masks: the socket with its bronze ring is about 1.5 lamp radii across.
        socket = np.clip((1.75 * r - np.hypot(xx - sx, yy - sy)) / (0.3 * r), 0, 1)[..., None]
        moved = np.roll(base, (dy, dx), axis=(0, 1))
        enamel = np.roll(base, (0, int(3.2 * r)), axis=(0, 1))   # the plain enamel beside the socket
        target = np.clip((1.75 * r - np.hypot(xx - cx, yy - cy)) / (0.3 * r), 0, 1)[..., None]
        base = base * (1 - socket) + enamel * socket
        base = base * (1 - target) + moved * target
        print(f'socket found at ({sx:.0f}, {sy:.0f}), moved by ({dx}, {dy}) onto the lamp at ({cx:.0f}, {cy:.0f})')
    d = np.hypot(xx - cx, yy - cy) / r
    # The lamp's glass: cyan, a bright core high on the left, a darker rim; the emissive map is the same disc.
    core = np.clip(1 - np.hypot(xx - (cx - 0.25 * r), yy - (cy - 0.25 * r)) / (0.7 * r), 0, 1)
    glass = np.array([60, 190, 200], float)[None, None, :] * (0.75 + 0.25 * np.clip(1 - d, 0, 1))[..., None]
    glass = glass + np.array([170, 60, 50], float) * core[..., None] ** 2
    disc = np.clip((1.0 - d) * r / 1.5, 0, 1)[..., None]
    rim = np.clip(1 - np.abs(d - 1.06) * r / 2.5, 0, 1)[..., None]
    out = base * (1 - disc) + glass * disc
    out = out * (1 - 0.6 * rim) + np.array([70, 92, 74]) * 0.6 * rim
    emit = (np.array([95, 224, 230], float)[None, None, :] * disc * (0.8 + 0.2 * core[..., None]))
    folder = UI / 'fault_tag'
    folder.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.clip(np.rint(out), 0, 255).astype(np.uint8)).save(folder / 'fault_tag_base.png')
    Image.fromarray(np.clip(np.rint(emit), 0, 255).astype(np.uint8)).save(folder / 'fault_tag_emit.png')
    print('fault tag', f'v{version}', '->', folder)


def cmd_snow(_args):
    """Streaks of falling snow, soft flakes and a thin mist, white on transparent, wrapping in both directions (the
    shells scroll it downward). Drawn so that it tiles exactly."""
    w, h = 512, 1024
    rng = np.random.default_rng(12)
    alpha = np.zeros((h, w))
    yy, xx = np.mgrid[:h, :w]
    for _ in range(900):
        x0, y0 = rng.uniform(0, w), rng.uniform(0, h)
        length = rng.uniform(6, 60)
        width = rng.uniform(0.8, 2.6)
        strength = rng.uniform(0.25, 0.9)
        dx = (xx - x0 + w / 2) % w - w / 2
        dy = (yy - y0 + h / 2) % h - h / 2
        box = (np.abs(dx) < 4 * width) & (np.abs(dy) < length)
        if not box.any():
            continue
        alpha[box] = np.maximum(alpha[box], strength * np.exp(-(dx[box] / width) ** 2)
                                * np.clip(1 - np.abs(dy[box]) / length, 0, 1) ** 0.7)
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.fftfreq(w)[None, :]
    mist = np.fft.ifft2(np.fft.fft2(rng.standard_normal((h, w))) * np.exp(-((fx * w / 6) ** 2 + (fy * h / 3) ** 2))).real
    mist = np.clip((mist - mist.mean()) / mist.std() * 0.08 + 0.12, 0, 0.3)
    alpha = np.clip(alpha + mist, 0, 1)
    rgb = np.dstack([np.full((h, w), 236.0), np.full((h, w), 244.0), np.full((h, w), 250.0)])
    folder = ART / 'textures/structures'
    folder.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.dstack([rgb, alpha * 255]).astype(np.uint8), 'RGBA').save(folder / 'snow_column.png')
    print('snow column ->', folder / 'snow_column.png')


def cmd_petals(_args):
    """D06's petal storm for lane P's scrolling shells (an indoor open sky rains or snows only, dungeons.yml D06):
    pale dusty-pink and white blossom petals tumbling on transparent, a little blurred along their fall, wrapping in
    both directions so the shells may scroll it any way. 512 x 1024 RGBA, colour bled under alpha 0."""
    w, h = 512, 1024
    rng = np.random.default_rng(6)
    colour = np.zeros((h, w, 3))
    alpha = np.zeros((h, w))
    yy, xx = np.mgrid[:h, :w].astype(float)
    # Restrained blossom colours (STYLE.md: never candy pink): pale pink, white-pink, dusty rose, a few browning.
    palette = [((232, 190, 198), 0.42), ((244, 228, 228), 0.3), ((212, 164, 174), 0.2), ((198, 168, 140), 0.08)]
    tones = np.array([c for c, _ in palette], float)
    weights = np.array([p for _, p in palette])
    fall = np.array([-0.35, 1.0]) / np.hypot(0.35, 1.0)
    for _ in range(300):
        x0, y0 = rng.uniform(0, w), rng.uniform(0, h)
        length = rng.uniform(7, 16)
        width = length * rng.uniform(0.45, 0.7)
        angle = rng.uniform(0, np.pi)
        tone = tones[rng.choice(len(tones), p=weights)] * rng.uniform(0.9, 1.04)
        blur = rng.uniform(0.0, 0.5)
        dx = (xx - x0 + w / 2) % w - w / 2
        dy = (yy - y0 + h / 2) % h - h / 2
        box = (np.abs(dx) < length * 2.2) & (np.abs(dy) < length * 2.2)
        if not box.any():
            continue
        bx, by = dx[box], dy[box]
        # A short smear along the fall reads as motion; the petal itself an ellipse with a soft notch at one end.
        along = bx * fall[0] + by * fall[1]
        smear = np.clip(along, -blur * length, 0)
        bx, by = bx - smear * fall[0], by - smear * fall[1]
        u = (bx * np.cos(angle) + by * np.sin(angle)) / length
        v = (-bx * np.sin(angle) + by * np.cos(angle)) / width
        r = u ** 2 + v ** 2
        notch = np.exp(-((u - 0.95) ** 2 + (v * 1.6) ** 2) / 0.02)
        a = np.clip((1.0 - r) * 4.0, 0, 1) * (1 - notch) * (1 - 0.45 * blur)
        shade = 0.88 + 0.16 * np.clip(-v, -1, 1) + 0.06 * (1 - r)
        take = a > alpha[box]
        colour[box] = np.where(take[:, None], np.clip(tone[None, :] * shade[:, None], 0, 255), colour[box])
        alpha[box] = np.maximum(alpha[box], a)
    folder = ART / 'textures/structures'
    folder.mkdir(parents=True, exist_ok=True)
    rgba = np.dstack([colour, alpha * 255]).round().clip(0, 255).astype(np.uint8)
    from scipy import ndimage
    opaque = rgba[..., 3] > 0
    _, (iy, ix) = ndimage.distance_transform_edt(~opaque, return_indices=True)
    rgba[..., :3] = rgba[iy, ix, :3]
    temporary = staging_file('petal_storm.png')
    Image.fromarray(rgba, 'RGBA').save(temporary, format='PNG')
    os.replace(temporary, folder / 'petal_storm.png')
    print('petal storm ->', folder / 'petal_storm.png', f'{opaque.mean():.1%} covered')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('discs')
    box = sub.add_parser('box')
    box.add_argument('name')
    box.add_argument('source')
    for corner in ('x0', 'y0', 'x1', 'y1'):
        box.add_argument(corner, type=int)
    sub.add_parser('sheet')
    sub.add_parser('snow')
    sub.add_parser('petals')
    tag = sub.add_parser('tag')
    tag.add_argument('step', choices=['gen', 'finish'])
    tag.add_argument('--version', type=int)
    boxes = sub.add_parser('boxes')
    boxes.add_argument('step', choices=['gen', 'cut'])
    boxes.add_argument('names', nargs='*')
    boxes.add_argument('--note', default='')
    boxes.add_argument('--jobs', type=int, default=6)
    boxes.add_argument('--pick', action='append', default=[])
    pages = sub.add_parser('pages')
    pages.add_argument('step', choices=['gen', 'finish', 'frame'])
    pages.add_argument('names', nargs='*')
    pages.add_argument('--note', default='')
    pages.add_argument('--jobs', type=int, default=4)
    pages.add_argument('--pick', action='append', default=[])
    icons = sub.add_parser('icons')
    icons.add_argument('step', choices=['gen', 'cut', 'sheet'])
    icons.add_argument('icons', nargs='*')
    icons.add_argument('--note', default='')
    icons.add_argument('--jobs', type=int, default=6)
    icons.add_argument('--pick', action='append', default=[])
    icons.add_argument('--ref', action='append', default=[], type=Path,
                       help='gen: an extra reference image after the like icon (the accepted boss body of a relic)')
    args = parser.parse_args()
    if args.command == 'tag':
        {'gen': tag_gen, 'finish': tag_finish}[args.step](args)
        return
    if args.command == 'pages':
        {'gen': pages_gen, 'finish': pages_finish, 'frame': pages_frame}[args.step](args)
        return
    if args.command == 'boxes':
        {'gen': boxes_gen, 'cut': boxes_cut}[args.step](args)
        return
    if args.command == 'icons':
        {'gen': icons_gen, 'cut': icons_cut, 'sheet': icons_sheet}[args.step](args)
        return
    {'discs': cmd_discs, 'box': cmd_box, 'sheet': cmd_sheet, 'snow': cmd_snow, 'petals': cmd_petals}[args.command](args)


if __name__ == '__main__':
    main()
