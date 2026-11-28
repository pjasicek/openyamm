#!/usr/bin/env python3
"""Hesper Implants art: thirteen inventory icons, the Obsidian overlay toggle button and the overlay's body schematic.

  hh_implants_art.py gen icons|icons2|icons3|button [--note TEXT]
                                                      Codex image (art/ui/raw/hh_implants_<what>_v<N>.png)
  hh_implants_art.py icons|icons2|icons3 [--version N] [--pick KEY=N ...]
                                                      raw icon sheet -> finished/ masters + install/icons_x2/*.png
                                                      (--pick cuts one icon from another attempt's sheet)
  hh_implants_art.py button [--version N]             raw button -> assets_source/engine/icons_x2/obsidian_action_implants
  hh_implants_art.py body                             procedural -> assets_source/engine/icons_x2/obsidian_implants_body
  hh_implants_art.py sheet                            finished/implants_sheet.png (contact sheet for review)
  hh_implants_art.py sheet2                           finished/implants_sheet2.png (all thirteen icons, 1x and 2x)
  hh_implants_art.py sheet3                           finished/implants_sheet3.png (thirteen in-game implants, named)

`icons` is the first nine (one 3x3 sheet); `icons2` the second set of four (one 2x2 sheet, made with the accepted
nine-icon sheet as the style reference); `icons3` the third set of four (one 2x2 sheet, made with the accepted nine and
the accepted second four as the style references).
Prompts and notes of every attempt are kept in art/ui/state.json (keys hh_implants_icons / hh_implants_icons2 /
hh_implants_icons3 / hh_implants_button).
Cook the two engine PNGs afterwards with tools/cook_ui_textures.py (it cooks only new and changed Obsidian art).
"""
import argparse
import concurrent.futures
import json
import math
import subprocess
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

REPO = Path(__file__).resolve().parents[5]
ART = Path(__file__).resolve().parents[1]
UI = ART / 'ui'
CONCEPT = ART.parent / 'concept/art/raw'
SLOT = REPO / 'level_generation/creatures/claude_shared/codex_slot.sh'
ENGINE_ICONS = REPO / 'assets_source/engine/icons_x2'

# Sheet order, row by row (3x3).
ICONS = [
    ('ember_lattice', 'a flexible dermal mesh: a small square-ish lattice of overlapping black chitin scales joined by '
                      'thin glowing ember-orange veins, the edges ragged like a patch of living skin armour'),
    ('chitin_graft', 'a curved chitin armour plate the size of a palm, glossy dark plum-purple with darker triangular '
                     'tessellation ridges, two small bone-ivory hooks curling from its inner edge to grip flesh'),
    ('ichor_filter', 'a small organ-like filter: a translucent oxblood-red fleshy sac with darker veins, held inside a '
                     'slim cage of pale grey-white Ancient alloy bands with tiny cold blue lights on the bands'),
    ('kreegan_heart', 'a dark red demonic heart with bulging bruise-violet veins, half wrapped in a cracked black-plum '
                      'chitin shell, a faint ember glow from within as if beating'),
    ('rage_gland', 'a swollen glossy flesh-red gland, pear shaped, with a hot ember-orange glow pulsing through thin '
                   'skin, short severed ducts at its top'),
    ('neural_loom', 'a woven lattice of very fine glowing violet-blue filaments, like a small net of nerves, gathered '
                    'into one small polished pale grey-white alloy node with a cold blue light'),
    ('reflex_mesh', 'a short curved segment of artificial spine: five pale grey-white alloy vertebrae linked by fine '
                    'mesh, a thin line of cold blue light running through the segments'),
    ('hunters_eye', 'an alien ocular implant: an amber eyeball with a vertical black slit pupil, set in a pale grey-'
                    'white alloy ring with tiny cold blue lights, short dark nerve stalks behind it'),
    ('hive_whisper', 'a small horned crown-node: a dark plum chitin knot with three short curved bone-ivory horns, a '
                     'violet glowing core gem in its centre, slender trailing nerve tendrils'),
]

# Second set, sheet order row by row (2x2).
ICONS2 = [
    ('soul_wick', 'a slender black chitin spindle, slightly curved and tapering, with a small glowing violet-blue '
                  'wick-flame of soul light burning at its tip, a faint violet glow on the chitin just below the flame'),
    ('blood_siphon', 'a curved siphon of bone-ivory and pale grey-white Ancient alloy: a translucent oxblood-red '
                     'fleshy bladder with darker veins held in the curve, ending in a fine sharp needle'),
    ('mirror_carapace', 'a polished, mirror-like dark plum chitin plate, slightly domed, with a bright silvery sheen '
                        'across its surface and faint reflected highlights, thin darker segment ridges at its rim'),
    ('kinetic_coil', 'a tight coil of pale grey-white Ancient alloy wire wound around a dark plum chitin core, small '
                     'cold blue sparks crackling between the turns of the coil'),
]

# Third set (Berserker's Seed, Converter, Mana Gland, Adrenaline Gland), sheet order row by row (2x2).
ICONS3 = [
    ('berserkers_seed', 'a seed-shaped pod of near-black obsidian chitin with faint plum highlights, its husk split '
                        'open lengthwise into two curled halves, a glowing blood-red core with an ember-orange heart '
                        'inside, and four or five thin dark barbed tendrils with tiny thorns whipping out from the '
                        'split'),
    ('converter', 'a compact funnel-shaped node of pale grey-white Ancient alloy bound with dark plum chitin bands: '
                  'five thin glowing filaments of different colours (red, green, gold, blue, violet) fan into its wide '
                  'end and leave its narrow end merged into one single thick bright white-gold channel of light'),
    ('mana_gland', 'a swollen pear-shaped gland of the same shape family as the flesh-red rage gland in the centre of '
                   'the attached nine-icon sheet (short severed ducts at its top), but its translucent membrane glows '
                   'a cool blue-violet with mana light inside, a pale grey-white Ancient alloy clasp ring around its '
                   'neck with tiny cold blue lights'),
    ('adrenaline_gland', 'a small taut round gland of hot yellow-amber light held in a cage of curved dark plum chitin '
                         'ribs, three or four thin pale alloy needles and tubes jutting outward from the cage, tiny '
                         'jittery yellow sparks and motion flickers around it as if it is trembling'),
]

SETS = {'icons': (ICONS, 3), 'icons2': (ICONS2, 2), 'icons3': (ICONS3, 2)}

ICON_STYLE = (
    'Painted game inventory item icons in the style of Might and Magic VI-VIII item art and the attached Hesper relic '
    'icons: each a single painted object in three-quarter view, soft top-left lighting, rich but dark colours, crisp '
    'readable silhouette that still reads when shrunk to 60 pixels, slight hand-painted texture, no cast shadow on the '
    'ground. The world is Hesper, a Kreegan hive planet (palette: obsidian black, bruise violet, chitin plum, oxblood, '
    'flesh red, ember orange, lava yellow, bone ivory); the things are ancient alien bio-tech grafts, part demon flesh '
    'and chitin, part the Ancients\' pale grey-white alloy with cold blue light. Fully transparent background (PNG '
    'alpha), never a checkerboard, never a backdrop or floor. No text, no letters, no labels, no frames, no borders, '
    'no grid lines.')

BUTTON_STYLE = (
    'One painted game UI action icon that must sit in a set with the attached icons (a brass magnifying glass, a '
    'treasure chest, a spell orb): exactly the same painting style, lighting from the upper left, materials (polished '
    'black obsidian stone with dark green-grey veining and worn aged-brass/bronze fittings and rims), level of detail '
    'and contrast. Centred, filling about 80 percent of a square canvas, three-quarter view, fully transparent '
    'background (PNG alpha), never a checkerboard, no ground, no shadow, no text, no frame.')

BUTTON_WHAT = (
    'The motif: a body implant socket. A rounded heart-shaped node of polished black obsidian set in an aged-brass '
    'socket ring with three short brass clamp prongs, a small glowing cold blue (a little violet) core gem in its '
    'centre like the spell orb\'s light, and two or three short braided brass-and-dark cables trailing down from the '
    'socket like nerves. Compact, symmetrical-ish, readable at 33 pixels wide.')

WORKER = """You are an image-generation worker. Do exactly this and nothing else:
1. Call the built-in image_gen tool ONCE using the attached image(s) as reference images and the IMAGE PROMPT below.
   Output size: {size}. Background: transparent.
2. Copy the generated PNG file unchanged to {target}.
3. Reply with only the absolute path of the copied file.
Do not read other files, do not inspect, edit, resize or retry the result.

IMAGE PROMPT:
{prompt}
"""


def icons_prompt():
    lines = [ICON_STYLE, 'A sheet of nine separate icons in a 3 by 3 grid, each object centred in its own third of the '
             'canvas with generous empty transparent space around it, none touching another, all at a similar scale '
             'and finish so they read as one set. Row by row, left to right:']
    lines += [f'{i + 1}. {what}.' for i, (_, what) in enumerate(ICONS)]
    return '\n'.join(lines)


def icons2_prompt():
    lines = [ICON_STYLE, 'These four icons extend the attached sheet of nine implant icons (the first attached image) '
             'and must match it exactly: the same painting style, outline, three-quarter view, top-left lighting, '
             'saturation, level of detail and object scale relative to its cell. A sheet of four separate icons in a '
             '2 by 2 grid, each object centred in its own quarter of the canvas with generous empty transparent space '
             'around it, none touching another, all at a similar scale. Row by row, left to right:']
    lines += [f'{i + 1}. {what}.' for i, (_, what) in enumerate(ICONS2)]
    return '\n'.join(lines)


def icons3_prompt():
    lines = [ICON_STYLE, 'These four icons extend the attached sheets of implant icons (the first attached image is '
             'the set of nine, the second the set of four made after it) and must match them exactly: the same painting '
             'style, outline, three-quarter view, top-left lighting, saturation, level of detail and object scale '
             'relative to its cell. Each must read at 60 pixels like the attached icons and differ clearly from them '
             'and from each other in silhouette and colour. A sheet of four separate icons in a 2 by 2 grid, each '
             'object centred in its own quarter of the canvas with generous empty transparent space around it, none '
             'touching another, all at a similar scale. Row by row, left to right:']
    lines += [f'{i + 1}. {what}.' for i, (_, what) in enumerate(ICONS3)]
    return '\n'.join(lines)


def state():
    path = UI / 'state.json'
    return json.loads(path.read_text()) if path.exists() else {}


def cmd_gen(args):
    (UI / 'raw').mkdir(parents=True, exist_ok=True)
    data = state()
    key = f'hh_implants_{args.what}'
    if args.what == 'icons':
        prompt = icons_prompt()
        refs = [UI / 'raw/hh_boss_relics_v1.png', CONCEPT / 's02_kit.png']
    elif args.what == 'icons2':
        prompt = icons2_prompt()
        refs = [UI / 'raw/hh_implants_icons_v2.png', UI / 'raw/hh_boss_relics_v1.png', CONCEPT / 's02_kit.png']
    elif args.what == 'icons3':
        prompt = icons3_prompt()
        refs = [UI / 'raw/hh_implants_icons_v2.png', UI / 'raw/hh_implants_icons2_v5.png',
                UI / 'raw/hh_boss_relics_v1.png', CONCEPT / 's02_kit.png']
    else:
        prompt = BUTTON_STYLE + '\n' + BUTTON_WHAT
        refs = [ENGINE_ICONS / f'obsidian_action_{n}.png' for n in ('magnifier', 'chest', 'cast')]
    if args.note:
        prompt += f'\nCorrection for this attempt: {args.note}'
    jobs = []
    for _ in range(args.count):
        version = len(data.get(key, [])) + 1
        data.setdefault(key, []).append({'version': version, 'prompt': prompt, 'note': args.note})
        jobs.append(UI / 'raw' / f'{key}_v{version}.png')
    (UI / 'state.json').write_text(json.dumps(data, indent=1) + '\n')

    def one(target):
        command = [str(SLOT), 'codex', 'exec', '--json', '-s', 'workspace-write', '-C', str(UI), '--skip-git-repo-check']
        for ref in refs:
            command += ['-i', str(ref)]
        started = time.time()
        with open(target.with_suffix('.log'), 'w') as log:
            code = subprocess.run(command, input=WORKER.format(prompt=prompt, target=target, size='1024x1024 (square)'),
                                  text=True, stdout=log, stderr=subprocess.STDOUT, timeout=1800).returncode
        return target.name, code == 0 and target.exists(), round(time.time() - started)

    with concurrent.futures.ThreadPoolExecutor(len(jobs)) as pool:
        for name, ok, seconds in pool.map(one, jobs):
            print(f'{name}: {"ok" if ok else "FAILED"} {seconds}s', flush=True)


def load_rgba(path):
    """RGBA with straight alpha; an opaque return is keyed against its flat corner colour."""
    image = Image.open(path)
    if image.mode == 'RGBA' and np.asarray(image)[..., 3].min() < 250:
        return np.asarray(image, float) / 255.0
    rgb = np.asarray(image.convert('RGB'), float) / 255.0
    corners = np.concatenate([rgb[:8, :8].reshape(-1, 3), rgb[:8, -8:].reshape(-1, 3), rgb[-8:, :8].reshape(-1, 3),
                              rgb[-8:, -8:].reshape(-1, 3)])
    background = np.median(corners, axis=0)
    distance = np.linalg.norm(rgb - background, axis=2)
    alpha = np.clip((distance - 0.06) / 0.10, 0, 1)
    return np.dstack([rgb, alpha])


def clean_alpha(rgba):
    """Drop faint specks, harden the fringe a little and recolour edge pixels from the opaque interior (no halo)."""
    alpha = rgba[..., 3].copy()
    alpha[alpha < 0.06] = 0
    solid = alpha > 0.5
    labels, count = ndimage.label(ndimage.binary_dilation(alpha > 0.05, iterations=2))
    if count > 1:
        sizes = ndimage.sum(np.ones_like(labels), labels, range(1, count + 1))
        keep = np.isin(labels, 1 + np.nonzero(sizes >= 0.02 * sizes.max())[0])
        alpha *= keep
        solid &= keep
    alpha = np.clip((alpha - 0.08) / 0.84, 0, 1)
    rgb = rgba[..., :3].copy()
    if solid.any():
        _, (iy, ix) = ndimage.distance_transform_edt(~solid, return_indices=True)
        fringe = alpha < 0.98
        rgb[fringe] = rgb[iy[fringe], ix[fringe]]
    return np.dstack([rgb, alpha])


def to_image(rgba):
    return Image.fromarray(np.clip(rgba * 255 + 0.5, 0, 255).astype(np.uint8), 'RGBA')


def premultiplied_resize(rgba, size):
    """Resize in premultiplied space so transparent colour never bleeds into the edges."""
    pre = np.dstack([rgba[..., :3] * rgba[..., 3:4], rgba[..., 3]])
    out = np.asarray(to_image(pre).resize(size, Image.LANCZOS), float) / 255.0
    alpha = out[..., 3]
    rgb = np.where(alpha[..., None] > 1e-3, out[..., :3] / np.maximum(alpha[..., None], 1e-3), 0)
    return np.dstack([np.clip(rgb, 0, 1), alpha])


def fit_icon(rgba, limit=58, canvas=None):
    """Tight-crop, scale the longer side to `limit` and centre on a canvas 2 px larger (1 px margin)."""
    ys, xs = np.nonzero(rgba[..., 3] > 0.02)
    crop = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = crop.shape[:2]
    scale = limit / max(h, w)
    nw, nh = max(1, round(w * scale)), max(1, round(h * scale))
    small = premultiplied_resize(crop, (nw, nh))
    small[..., 3][small[..., 3] < 0.03] = 0
    cw, ch = canvas or (nw + 2, nh + 2)
    out = np.zeros((ch, cw, 4))
    x0, y0 = (cw - nw) // 2, (ch - nh) // 2
    out[y0:y0 + nh, x0:x0 + nw] = small
    return out


def blacken_chitin(rgba):
    """The lattice's plates came back plum-red; the brief asks for black chitin with ember veins. Darken and desaturate
    everything except the hot seams (bright orange), so the veins carry the colour."""
    rgb = rgba[..., :3]
    hot = np.clip((rgb[..., 0] - 0.45) / 0.25, 0, 1) * np.clip((rgb[..., 1] - 0.15) / 0.2, 0, 1)
    return darken_except(rgba, hot)


def blacken_wick(rgba):
    """The spindle came back plum-red with orange edges; the brief asks for black chitin. Keep only the violet-blue soul
    flame (blue above red) and its glow, darken and desaturate the rest."""
    rgb = rgba[..., :3]
    hot = np.clip((rgb[..., 2] - rgb[..., 0] + 0.02) / 0.15, 0, 1) * np.clip((rgb[..., 2] - 0.3) / 0.2, 0, 1)
    return darken_except(rgba, hot)


def darken_except(rgba, hot):
    rgb = rgba[..., :3]
    hot = ndimage.gaussian_filter(hot, 1.0)
    luma = (rgb @ np.array([0.2126, 0.7152, 0.0722]))[..., None]
    cold = (luma + (rgb - luma) * 0.45) * 0.62 + np.array([0.012, 0.0, 0.018])
    out = rgb * hot[..., None] + cold * (1 - hot[..., None])
    return np.dstack([np.clip(out, 0, 1), rgba[..., 3]])


def latest(key):
    return len(state().get(key, []))


def cmd_icons(args):
    items, grid = SETS[args.command]
    version = args.version or latest(f'hh_implants_{args.command}')
    picks = {key: int(v) for key, v in (pick.split('=') for pick in args.pick)}
    finished = UI / 'finished'
    install = UI / 'install/icons_x2'
    finished.mkdir(exist_ok=True)
    install.mkdir(parents=True, exist_ok=True)
    sheets = {}
    for index, (key, _) in enumerate(items):
        v = picks.get(key, version)
        if v not in sheets:
            sheet = load_rgba(UI / 'raw' / f'hh_implants_{args.command}_v{v}.png')
            # Cell of each object: the blobs nearest each grid-cell centre (objects may stray across the grid lines).
            blobs, count = ndimage.label(ndimage.binary_dilation(sheet[..., 3] > 0.1, iterations=6))
            sizes = ndimage.sum(np.ones_like(blobs), blobs, range(1, count + 1))
            centres = ndimage.center_of_mass(np.ones_like(blobs), blobs, range(1, count + 1))
            sheets[v] = sheet, blobs, count, sizes, centres
        sheet, blobs, count, sizes, centres = sheets[v]
        h, w = sheet.shape[:2]
        cy, cx = (index // grid + 0.5) * h / grid, (index % grid + 0.5) * w / grid
        mine = [i for i in range(count) if sizes[i] > 400 and abs(centres[i][0] - cy) < h / (2 * grid)
                and abs(centres[i][1] - cx) < w / (2 * grid)]
        mask = np.isin(blobs, [i + 1 for i in mine])
        master = sheet * mask[..., None]
        master = clean_alpha(master)
        if key == 'ember_lattice':
            master = blacken_chitin(master)
        elif key == 'soul_wick':
            master = blacken_wick(master)
        ys, xs = np.nonzero(master[..., 3] > 0.02)
        master = master[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        to_image(master).save(finished / f'hh_implant_{key}_master.png')
        icon = fit_icon(master, args.limit)
        to_image(icon).save(install / f'hh_implant_{key}.png')
        print(key, f'v{v}', 'master', master.shape[1::-1], 'icon', icon.shape[1::-1])


def cmd_button(args):
    version = args.version or latest('hh_implants_button')
    raw = clean_alpha(load_rgba(UI / 'raw' / f'hh_implants_button_v{version}.png'))
    reference = np.asarray(Image.open(ENGINE_ICONS / 'obsidian_action_magnifier.png'), float) / 255.0
    ry, rx = np.nonzero(reference[..., 3] > 0.02)
    ref_w, ref_h = rx.max() + 1 - rx.min(), ry.max() + 1 - ry.min()
    ref_cx, ref_cy = (rx.min() + rx.max() + 1) / 2, (ry.min() + ry.max() + 1) / 2
    ys, xs = np.nonzero(raw[..., 3] > 0.02)
    crop = raw[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = crop.shape[:2]
    scale = min(ref_w / w, ref_h / h)
    nw, nh = round(w * scale), round(h * scale)
    small = premultiplied_resize(crop, (nw, nh))
    out = np.zeros((256, 256, 4))
    x0, y0 = round(ref_cx - nw / 2), round(ref_cy - nh / 2)
    out[y0:y0 + nh, x0:x0 + nw] = small
    (UI / 'finished').mkdir(exist_ok=True)
    to_image(raw).save(UI / 'finished/obsidian_action_implants_master.png')
    to_image(out).save(ENGINE_ICONS / 'obsidian_action_implants.png')
    print('button', (nw, nh), 'at', (x0, y0), 'magnifier box', (ref_w, ref_h))


# Panel geometry in logical px (the PNG is 2x).
SOCKETS = {'cranial': (68, 22), 'optic': (122, 38), 'dermal': (14, 132), 'cardiac': (68, 112), 'neural': (122, 132),
           'spinal': (68, 196)}
PANEL = (176, 345)
BUTTON_CLEAR = (137, 277, 170, 327)


def cmd_body(args):
    """A faint engraved front-view silhouette: double cut lines in muted ivory with a dark inner groove, so it reads as
    carved into the obsidian reading surface, and brass dotted guide lines from the side sockets."""
    s = 4  # supersample over the 2x output
    W, H = PANEL[0] * 2 * s, PANEL[1] * 2 * s

    def p(x, y):  # logical -> supersampled pixels
        return (x * 2 * s, y * 2 * s)

    line = Image.new('L', (W, H), 0)
    groove = Image.new('L', (W, H), 0)
    brass = Image.new('L', (W, H), 0)
    dl, dg, db = ImageDraw.Draw(line), ImageDraw.Draw(groove), ImageDraw.Draw(brass)
    cx = 88  # body centre line, logical (sockets cranial/cardiac/spinal are centred at x 88)

    def outline():
        """Closed front-view silhouette: head, neck, shoulders, arms to mid-forearm, torso to the hips."""
        pts = []
        # Head (ellipse around the cranial socket centre (88, 42)), drawn separately; body from the neck down.
        right = [(cx + 9, 69), (cx + 10, 77), (cx + 14, 82), (cx + 30, 88), (cx + 42, 94), (cx + 47, 104),
                 (cx + 49, 124), (cx + 52, 150), (cx + 55, 176), (cx + 58, 204), (cx + 60, 222),
                 (cx + 52, 223), (cx + 47, 200), (cx + 41, 172), (cx + 38, 150), (cx + 35, 132),
                 (cx + 33, 158), (cx + 30, 190), (cx + 31, 214), (cx + 34, 236), (cx + 36, 250),
                 (cx + 26, 262), (cx + 0, 266)]
        pts = right + [(2 * cx - x, y) for x, y in reversed(right[:-1])]
        return pts

    body = [p(x, y) for x, y in outline()]
    width = int(1.1 * 2 * s)
    for draw, w_scale, offset in ((dg, 1.0, 1.2), (dl, 1.0, 0.0)):
        shifted = [(x + offset * s, y + offset * s) for x, y in body]
        draw.line(shifted + [shifted[0]], fill=255, width=width, joint='curve')
        head = (p(cx - 23, 12)[0] + offset * s, p(0, 12)[1] + offset * s, p(cx + 23, 0)[0] + offset * s,
                p(0, 71)[1] + offset * s)
        draw.ellipse(head, outline=255, width=width)
    # Inner anatomy, thinner: collarbones, sternum, ribs, spine, pelvis arc.
    thin = int(0.7 * 2 * s)

    def stroke(points, draw=dl, w=thin):
        draw.line([p(x, y) for x, y in points], fill=255, width=w, joint='curve')

    for sign in (1, -1):
        stroke([(cx + sign * 4, 90), (cx + sign * 16, 88), (cx + sign * 30, 92)])
        for i, y in enumerate((104, 114, 124, 134, 144)):
            reach = 26 - i * 0.6
            stroke([(cx + sign * 3, y), (cx + sign * reach * 0.6, y - 3), (cx + sign * reach, y + 2),
                    (cx + sign * (reach - 2), y + 8)])
        stroke([(cx + sign * 4, 238), (cx + sign * 18, 236), (cx + sign * 28, 246), (cx + sign * 22, 256)])
    stroke([(cx, 92), (cx, 148)])  # sternum
    # Spine: a dotted vertebra column below the ribs, behind the spinal socket.
    for y in range(152, 252, 7):
        dl.ellipse([p(cx - 2.2, y), p(cx + 2.2, y + 4)], outline=255, width=thin)
    # Heart outline behind the cardiac socket (centre 88, 132), slightly left of the body's centre as seen.
    heart = []
    for t in np.linspace(0, 2 * math.pi, 80):
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        heart.append((cx + 1 + x * 1.55, 131 + y * 1.5))
    stroke(heart + [heart[0]])
    # Brain fold hints inside the head.
    stroke([(cx - 10, 32), (cx - 3, 28), (cx + 4, 31), (cx + 10, 28)])
    stroke([(cx - 11, 42), (cx - 4, 38), (cx + 3, 42), (cx + 11, 39)])
    # Brass leader lines from the side sockets to their organs: optic -> the eye, neural -> a nerve, dermal -> the arm.
    def dotted(a, b, step=3.2):
        (x0, y0), (x1, y1) = a, b
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        for i in range(n + 1):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
            db.ellipse([p(x - 0.55, y - 0.55), p(x + 0.55, y + 0.55)], fill=255)

    dotted((122, 58), (cx + 7, 46))      # optic socket -> right eye
    db.ellipse([p(cx + 3, 43), p(cx + 11, 49)], outline=255, width=thin)
    db.ellipse([p(cx - 11, 43), p(cx - 3, 49)], outline=255, width=thin)
    dotted((122, 152), (cx + 38, 148))   # neural socket -> the right arm's nerve
    stroke([(cx + 6, 96), (cx + 22, 104), (cx + 36, 126), (cx + 44, 160), (cx + 50, 196)], draw=db, w=thin)
    dotted((54, 152), (cx - 40, 152))    # dermal socket -> the left arm's skin
    for y in range(140, 200, 8):          # scale hatching along the left forearm
        db.line([p(cx - 44 - (y - 140) * 0.1, y), p(cx - 37 - (y - 140) * 0.1, y + 4)], fill=255, width=thin)
    # Socket seats: faint engraved rings behind each 40x40 socket.
    for x, y in SOCKETS.values():
        dg.ellipse([p(x - 1, y - 1), p(x + 41, y + 41)], outline=255, width=width)
        dl.ellipse([p(x - 2, y - 2), p(x + 42, y + 42)], outline=255, width=thin)
    # Keep the button corner and socket interiors clear.
    for img in (line, groove, brass):
        d = ImageDraw.Draw(img)
        d.rectangle([p(BUTTON_CLEAR[0] - 2, BUTTON_CLEAR[1] - 2), p(BUTTON_CLEAR[2] + 2, BUTTON_CLEAR[3] + 2)], fill=0)
        for x, y in SOCKETS.values():
            d.ellipse([p(x + 1, y + 1), p(x + 39, y + 39)], fill=0)

    size = (PANEL[0] * 2, PANEL[1] * 2)
    a_line = np.asarray(line.resize(size, Image.LANCZOS), float) / 255.0
    a_groove = np.asarray(groove.resize(size, Image.LANCZOS), float) / 255.0
    a_brass = np.asarray(brass.resize(size, Image.LANCZOS), float) / 255.0
    glow = ndimage.gaussian_filter(a_line + a_brass, 3.0)
    ivory = np.array([0.86, 0.80, 0.68])
    brass_c = np.array([0.72, 0.56, 0.30])
    dark = np.array([0.0, 0.0, 0.0])
    # Composite: dark groove under, ivory and brass lines over, a faint warm glow around the lines.
    layers = [(dark, a_groove * 0.45), (ivory, glow * 0.10), (ivory, a_line * 0.34), (brass_c, a_brass * 0.38)]
    rgb = np.zeros(size[::-1] + (3,))
    alpha = np.zeros(size[::-1])
    for colour, a in layers:
        a = np.clip(a, 0, 1)
        out_a = a + alpha * (1 - a)
        rgb = np.where(out_a[..., None] > 1e-4,
                       (colour * a[..., None] + rgb * alpha[..., None] * (1 - a[..., None])) /
                       np.maximum(out_a[..., None], 1e-4), 0)
        alpha = out_a
    to_image(np.dstack([rgb, alpha])).save(ENGINE_ICONS / 'obsidian_implants_body.png')
    print('body', size, 'max alpha', round(alpha.max(), 3), 'covered', round((alpha > 0.02).mean(), 3))


def over(base, top, x, y):
    base.alpha_composite(top, (x, y))


def cmd_sheet(args):
    install = UI / 'install/icons_x2'
    icons = [Image.open(install / f'hh_implant_{key}.png') for key, _ in ICONS]
    W, H = 1900, 820
    sheet = Image.new('RGBA', (W, H), (24, 22, 26, 255))
    # Row of 1x icons on an inventory-cell grey and on black, then 2x.
    for i, icon in enumerate(icons):
        x = 20 + i * 78
        cell = Image.new('RGBA', (64, 64), (40, 36, 34, 255))
        over(cell, icon, (64 - icon.width) // 2, (64 - icon.height) // 2)
        over(sheet, cell, x, 20)
        over(sheet, icon, x + (64 - icon.width) // 2, 100 + (64 - icon.height) // 2)
        big = icon.resize((icon.width * 2, icon.height * 2), Image.NEAREST)
        over(sheet, big, 20 + i * 78 * 0 + (i % 5) * 140, 190 + (i // 5) * 140)
    # Masters for detail.
    for i, (key, _) in enumerate(ICONS):
        master = Image.open(UI / 'finished' / f'hh_implant_{key}_master.png')
        master.thumbnail((110, 110), Image.LANCZOS)
        over(sheet, master, 20 + (i % 5) * 140 + 0, 480 + (i // 5) * 130)
    # Button pair at 256 and at their drawn size (33x51 logical -> 66x102 x2) on the reading surface.
    surface = Image.open(ENGINE_ICONS / 'obsidian_reading_surface.png').convert('RGBA')
    magnifier = Image.open(ENGINE_ICONS / 'obsidian_action_magnifier.png')
    implants = Image.open(ENGINE_ICONS / 'obsidian_action_implants.png')
    pair = surface.crop((0, 0, 540, 300))
    over(pair, magnifier, 10, 10)
    over(pair, implants, 270, 10)
    over(sheet, pair, 720, 20)
    small = surface.crop((0, 0, 160, 110))
    over(small, magnifier.resize((66, 66), Image.LANCZOS), 6, 20)
    over(small, implants.resize((66, 66), Image.LANCZOS), 84, 20)
    over(sheet, small, 720, 330)
    tiny = small.resize((80, 55), Image.LANCZOS)
    over(sheet, tiny, 900, 330)
    # Body schematic over the reading surface with the six socket circles.
    body = Image.open(ENGINE_ICONS / 'obsidian_implants_body.png')
    panel = surface.crop((400, 100, 400 + body.width, 100 + body.height))
    over(panel, body, 0, 0)
    draw = ImageDraw.Draw(panel)
    for x, y in SOCKETS.values():
        draw.ellipse([x * 2, y * 2, x * 2 + 80, y * 2 + 80], outline=(150, 120, 80, 255), width=3)
        draw.ellipse([x * 2 + 6, y * 2 + 6, x * 2 + 74, y * 2 + 74], fill=(14, 13, 15, 200))
    draw.rectangle([BUTTON_CLEAR[0] * 2, BUTTON_CLEAR[1] * 2, BUTTON_CLEAR[2] * 2, BUTTON_CLEAR[3] * 2],
                   outline=(90, 90, 90, 255), width=2)
    over(panel, implants.resize((66, 66), Image.LANCZOS), BUTTON_CLEAR[0] * 2, BUTTON_CLEAR[1] * 2 + 18)
    over(sheet, panel, 1530, 20)
    plain = surface.crop((400, 100, 400 + body.width, 100 + body.height))
    over(plain, body, 0, 0)
    over(sheet, plain.resize((176, 345), Image.LANCZOS), 1300, 330)
    sheet.convert('RGB').save(UI / 'finished/implants_sheet.png')
    print('wrote', UI / 'finished/implants_sheet.png')


def cmd_sheet2(args):
    """All thirteen icons: 1x on an inventory-cell grey and on black, then 2x (nearest), the second set marked."""
    install = UI / 'install/icons_x2'
    keys = [key for key, _ in ICONS + ICONS2]
    icons = [Image.open(install / f'hh_implant_{key}.png') for key in keys]
    W, H = 20 + len(icons) * 136, 260
    sheet = Image.new('RGBA', (W, H), (24, 22, 26, 255))
    draw = ImageDraw.Draw(sheet)
    for i, icon in enumerate(icons):
        x = 20 + i * 136
        if i >= len(ICONS):
            draw.rectangle([x - 4, 8, x + 128, H - 8], outline=(70, 64, 80, 255), width=1)
        cell = Image.new('RGBA', (64, 64), (40, 36, 34, 255))
        over(cell, icon, (64 - icon.width) // 2, (64 - icon.height) // 2)
        over(sheet, cell, x, 20)
        over(sheet, icon, x + 64 + (64 - icon.width) // 2, 20 + (64 - icon.height) // 2)
        big = icon.resize((icon.width * 2, icon.height * 2), Image.NEAREST)
        over(sheet, big, x + 64 - icon.width, 110 + (128 - big.height) // 2)
    sheet.convert('RGB').save(UI / 'finished/implants_sheet2.png')
    print('wrote', UI / 'finished/implants_sheet2.png')


# The thirteen in-game implants (KI2) with their in-game names; the third set is marked on the sheet.
SHEET3 = [('neural_loom', 'Neural Loom'), ('berserkers_seed', "Berserker's Seed"), ('converter', 'Converter'),
          ('kreegan_heart', 'Kreegan Heart'), ('mana_gland', 'Mana Gland'), ('blood_siphon', 'Siphoner'),
          ('adrenaline_gland', 'Adrenaline Gland'), ('ember_lattice', 'Ember Lattice'),
          ('chitin_graft', 'Chitin Graft'), ('mirror_carapace', 'Mirror Carapace'), ('reflex_mesh', 'Reflex Mesh'),
          ('kinetic_coil', 'Kinetic Coil'), ('hunters_eye', "Hunter's Eye")]


def cmd_sheet3(args):
    """The thirteen in-game implants side by side: 1x on an inventory-cell grey and on black, 2x (nearest), name."""
    from PIL import ImageFont
    install = UI / 'install/icons_x2'
    new = {key for key, _ in ICONS3}
    icons = [Image.open(install / f'hh_implant_{key}.png') for key, _ in SHEET3]
    W, H = 20 + len(icons) * 136, 290
    sheet = Image.new('RGBA', (W, H), (24, 22, 26, 255))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype('DejaVuSans.ttf', 13)
    except OSError:
        font = ImageFont.load_default()
    for i, ((key, name), icon) in enumerate(zip(SHEET3, icons)):
        x = 20 + i * 136
        if key in new:
            draw.rectangle([x - 4, 8, x + 128, H - 8], outline=(110, 96, 130, 255), width=1)
        cell = Image.new('RGBA', (64, 64), (40, 36, 34, 255))
        over(cell, icon, (64 - icon.width) // 2, (64 - icon.height) // 2)
        over(sheet, cell, x, 20)
        over(sheet, icon, x + 64 + (64 - icon.width) // 2, 20 + (64 - icon.height) // 2)
        big = icon.resize((icon.width * 2, icon.height * 2), Image.NEAREST)
        over(sheet, big, x + 64 - icon.width, 110 + (128 - big.height) // 2)
        draw.text((x + 62, 256), name, fill=(220, 210, 196, 255), font=font, anchor='mm')
    sheet.convert('RGB').save(UI / 'finished/implants_sheet3.png')
    print('wrote', UI / 'finished/implants_sheet3.png')


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest='command', required=True)
    gen = sub.add_parser('gen')
    gen.add_argument('what', choices=['icons', 'icons2', 'icons3', 'button'])
    gen.add_argument('--note', default='')
    gen.add_argument('--count', type=int, default=1)
    for name in SETS:
        icons = sub.add_parser(name)
        icons.add_argument('--version', type=int)
        icons.add_argument('--limit', type=int, default=58)
        icons.add_argument('--pick', nargs='*', default=[], metavar='KEY=N')
    button = sub.add_parser('button')
    button.add_argument('--version', type=int)
    sub.add_parser('body')
    sub.add_parser('sheet')
    sub.add_parser('sheet2')
    sub.add_parser('sheet3')
    args = parser.parse_args()
    {'gen': cmd_gen, 'icons': cmd_icons, 'icons2': cmd_icons, 'icons3': cmd_icons, 'button': cmd_button,
     'body': cmd_body, 'sheet': cmd_sheet, 'sheet2': cmd_sheet2, 'sheet3': cmd_sheet3}[args.command](args)


if __name__ == '__main__':
    main()
