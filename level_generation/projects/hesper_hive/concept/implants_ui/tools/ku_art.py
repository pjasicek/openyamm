#!/usr/bin/env python3
"""Lane KU: the Implants overlay's art in three variants and the overlay button.

  ku_art.py guide                         guide/panel_guide.png (the paint-over layout: body, sockets, button corner)
  ku_art.py gen <job>... [--count N] [--note TEXT]
                                          Codex image generation; jobs: button, body_a|b|c, rims_a|b|c
                                          (raw/<job>_v<N>.png, prompts kept in state.json)
  ku_art.py button [--version N]          raw button -> variants/button/obsidian_action_implants.png
  ku_art.py body <a|b|c> [--version N]    raw painting -> variants/<v>/obsidian_implants_body.png (352x690)
  ku_art.py rims <a|b|c> [--version N]    raw rim sheet -> variants/<v>/obsidian_implant_socket_{locked,open,filled}.png
  ku_art.py glow                          variants/glow/obsidian_implant_socket_glow.png (procedural, tinted in game)
  ku_art.py install <a|b|c>               a variant (and the button, the glow) -> assets_source, cooked, linked into
                                          the Hesper root's engine package
  ku_art.py preview <a|b|c>               previews/<v>.png: the panel over the reading surface, sockets in all states
  ku_art.py final                         variants/final/: A with H-87's changes (C's closed iris inside A's locked rim,
                                          the open rim's ember line dimmed); install with `install final`
  ku_art.py sheets                        captures/<v>/side_by_side_<lang>.png (jewelry | implants empty | fitted) and
                                          captures/button_before_after.png from the game captures

Panel geometry is logical pixels of CharacterDollImplantsOverlayPanel (176 x 345); art is x2.
"""
import argparse
import concurrent.futures
import json
import os
import shutil
import subprocess
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
REPO = Path(__file__).resolve().parents[6]
HESPER = REPO / 'level_generation/projects/hesper_hive'
SLOT = REPO / 'level_generation/creatures/claude_shared/codex_slot.sh'
ENGINE_SOURCES = REPO / 'assets_source/engine/icons_x2'
ENGINE_COOKED = REPO / 'assets_dev/engine/icons_x2'
HESPER_PACKAGE = REPO / 'output/hesper_hive/W/engine_package/icons_x2'
RAW = HERE / 'raw'
VARIANTS = HERE / 'variants'

PANEL = (176, 345)
SOCKETS = {'cranial': (68, 22), 'optic': (122, 38), 'dermal': (14, 132), 'cardiac': (68, 112), 'neural': (122, 132),
           'spinal': (68, 196)}
SLOT_SIZE = 40
# The rim sprite is drawn RIM_SCALE x the slot, centred on it (GameplayPartyOverlayRenderer renderImplantsOverlay);
# the slot (the hit area) covers the opening and the inner half of the ring.
RIM_SCALE = 1.5
RIM_PX = 120          # sprite side at x2 (60 logical)
RIM_OUTER_PX = 104    # the ring's outer diameter at x2 (52 logical); its opening comes out about 34 logical, the
                      # implant's icon box (0.85 x the slot)
GLOW_SCALE = 1.7
GLOW_PX = 136
BUTTONS = (100, 277, 170, 327)  # implants + magnifier, logical, panel space
FRAME_CLEAR = 6                 # logical px at the edge kept transparent so the Obsidian frame shows

# Guide canvas: 1024 x 1536, the panel a centred column of the panel's aspect.
GUIDE_SIZE = (1024, 1536)
GUIDE_SCALE = GUIDE_SIZE[1] / PANEL[1]
GUIDE_X0 = (GUIDE_SIZE[0] - PANEL[0] * GUIDE_SCALE) / 2

WORKER = """You are an image-generation worker. Do exactly this and nothing else:
1. Call the built-in image_gen tool ONCE using the attached image(s) as described in the IMAGE PROMPT below.
   Output size: {size}. Background: {background}.
2. Copy the generated PNG file unchanged to {target}.
3. Reply with only the absolute path of the copied file.
Do not read other files, do not inspect, edit, resize or retry the result.

IMAGE PROMPT:
{prompt}
"""

COMMON_PANEL = (
    'Use case: game UI panel art (painted, not a screenshot). Attached image 1 is a LAYOUT GUIDE to paint over: keep its '
    'geometry exactly. The tall centre column between the two thin grey vertical lines is the panel; everything '
    'outside the column must be plain flat black (it is cut away). Inside the column: the white line figure is a '
    'standing human body seen from the front, from the head down to the upper thighs (keep its pose, size and place). '
    'The six solid black discs outlined in red are implant sockets: paint each as a plain, round, very dark recessed '
    'hollow at exactly that place and size, with nothing inside it and NO rim, ring or frame around it (the game draws '
    'the socket rims on top later). Thin leader lines may run from a socket to the body point it serves. The hatched '
    'rectangle at the lower right is where two round buttons sit: keep it calm and dark (only the faint grid there). '
    'Keep the whole panel simple, calm and readable at small size: one clear body outline, a few accents, much empty '
    'dark space; nothing busy, no clutter, no characters, no creatures. Absolutely no text, letters, numbers, labels, '
    'runes or glyphs anywhere, no logos, no watermark, no outer frame or border (the game frames it). '
    'It is a world of Might and Magic: the Kreegan demon hive planet Hesper, where the Kreegan have grafted their own '
    'flesh and chitin onto an Ancient (high-tech) medical schematic. Image 2 is the game\'s Obsidian UI surface (dark '
    'green-black polished stone, ivory and aged-gold accents) the panel sits beside: it must look like it belongs '
    'next to it. Image 3 is a material reference for Kreegan chitin and flesh only.')

BODY = {
    'a': ('Variant "Grafted Codex": an Ancient surgical schematic etched in thin glowing pale-ivory and warm aged-gold '
          'hairlines, like engraved light, on a dark obsidian ground that warms to a deep oxblood-black flesh tint '
          'around the body; a very faint fine square grid; small measured ruler ticks along the left and right edges '
          'and a few dimension tick marks at the shoulders and hips; the body outline crisp and continuous with a soft '
          'glow, a few faint anatomical hints (collarbones, ribs, spine) in thinner lines. Around each socket hollow a '
          'Kreegan graft: two or three small curved black chitin claws and a pale bone hook gripping the edge, a little '
          'dark flesh seam; the hollow itself plain dark.'),
    'b': ('Variant "Ancient Diagnostic": a cold, precise Ancient diagnostic hologram: the body outline and an '
          'orthographic fine grid in thin glowing cold cyan-blue light, concentric measuring arcs and short scale ticks '
          'around the head and chest, dashed alignment lines; the ground near-black blue-grey steel. The Kreegan have '
          'grafted onto it: dark red living flesh veins and bruise-violet chitin creep in from the bottom corners and '
          'gather around the six socket hollows like roots, staining the lower half with a dark flesh tint, so cold tech '
          'and hot flesh fight. Keep it sparse: most of the panel calm.'),
    'c': ('Variant "Hive Flesh Chart": organic and demonic: the panel is a stretched hide of dark oxblood flesh '
          'membrane, nearly black, with faint bruise-violet veins; the Ancient schematic is burned into it as thin '
          'glowing ember-orange lines like a brand still smouldering: the body outline, a faint scorched square grid, '
          'small measuring ticks along the edges; spine and ribs shown as thin bone-ivory lines. Around each socket '
          'hollow a ring of tiny bone teeth and black chitin plates set into the flesh (no full rim). Ember glow is '
          'strongest at the body outline and dies away to dark flesh at the edges.'),
}

COMMON_RIMS = (
    'Use case: game UI sprite sheet. Three separate circular implant-socket rims for a game panel, side by side in one '
    'row, each centred in its own third of the wide canvas with plenty of empty transparent space around it, none '
    'touching. Each rim is seen exactly from the front (a perfect circle, not tilted, no perspective), outer diameter '
    'about 70 percent of the canvas height; the rim band is fairly slim: the round opening in the middle is about '
    '77 percent of the outer diameter. The opening shows only a dark empty recess (no object inside). The three must '
    'be the same rim in three states, left to right: (1) LOCKED: cold and dark, unlit, dull, the opening closed by a '
    'dark sealed shutter; (2) OPEN: the same rim waiting, a warm ember-orange glow along its inner edge, the recess '
    'dark and empty; (3) FILLED: the same rim fully powered, a bright pale white-gold light along its inner edge and '
    'small lit notches, the recess dark and empty. Painted game UI in the style of Might and Magic VI-VIII and the '
    'attached Obsidian UI surface, light from the upper left, crisp silhouette that still reads 50 pixels wide. Fully '
    'transparent background (PNG alpha), never a checkerboard, no shadow, no text, no numbers, no frame.')

RIMS = {
    'a': 'Rim material: a machined aged-brass ring with fine engraved measuring ticks around it (the Ancient part), '
         'gripped at three points by small curved glossy black chitin claws and one pale bone hook (the Kreegan graft).',
    'b': 'Rim material: a pale grey-white Ancient alloy ring with small cold cyan indicator notches (the Ancient part), '
         'partly overgrown on one side by bruise-violet chitin and a few thin dark-red sinew strands (the graft). In '
         'the FILLED state the notches and inner edge glow white.',
    'c': 'Rim material: organic, a ring of fused bone-ivory vertebra segments and black-purple chitin plates with a row '
         'of tiny inward-pointing bone teeth, set in dark flesh (wholly Kreegan, no metal).',
}

BUTTON = (
    'Use case: game UI action icon. Attached image 1 is the existing brass magnifying-glass icon of the same set; the '
    'new icon is its partner and sits beside it in an identical small round button, so it must match it exactly in '
    'painting style, light from the upper left, materials (worn aged brass, polished dark obsidian), level of detail '
    'and, most important, visual weight: a light, airy shape, not a heavy solid emblem. It must NOT look like a '
    'magnifying glass: no handle, no lens, no glass. Motif, an implant socket: a round aged-brass ring (its rim as thin '
    'as the magnifier\'s lens ring) holding a glowing ember-red organic core with a dark vertical slit, gripped evenly '
    'by three small curved glossy black chitin claws from outside the ring; from the bottom of the ring two short thin '
    'dark nerve cables with tiny brass ferrules curl down and slightly apart like roots. Front view, symmetrical, '
    'compact (the whole icon about as wide as the magnifier\'s lens ring plus its claws). Centred, fully transparent '
    'background (PNG alpha), never a checkerboard, no ground, '
    'no shadow, no text, no frame. Must read clearly when shrunk to 46 pixels.')


def state():
    path = HERE / 'state.json'
    return json.loads(path.read_text()) if path.exists() else {}


def to_image(rgba):
    return Image.fromarray(np.clip(rgba * 255 + 0.5, 0, 255).astype(np.uint8), 'RGBA')


def load_rgba(path):
    return np.asarray(Image.open(path).convert('RGBA'), float) / 255.0


def premultiplied_resize(rgba, size):
    pre = np.dstack([rgba[..., :3] * rgba[..., 3:4], rgba[..., 3]])
    out = np.asarray(to_image(pre).resize(size, Image.LANCZOS), float) / 255.0
    alpha = out[..., 3]
    rgb = np.where(alpha[..., None] > 1e-3, out[..., :3] / np.maximum(alpha[..., None], 1e-3), 0)
    return np.dstack([np.clip(rgb, 0, 1), alpha])


def g(x, y):
    return GUIDE_X0 + x * GUIDE_SCALE, y * GUIDE_SCALE


def body_outline():
    """A front-view figure, head to upper thighs, logical panel coordinates (head drawn apart)."""
    right = [(96, 64), (98, 76), (112, 82), (128, 88), (136, 100), (140, 126), (146, 160), (150, 196), (154, 232),
             (150, 240), (142, 236), (136, 200), (128, 166), (124, 144), (120, 180), (118, 212), (124, 246),
             (122, 290), (100, 290), (92, 262), (88, 256)]
    left = [(176 - x, y) for x, y in reversed(right)]
    return right + left


def cmd_guide(args):
    out = HERE / 'guide'
    out.mkdir(parents=True, exist_ok=True)
    image = Image.new('RGB', GUIDE_SIZE, (0, 0, 0))
    draw = ImageDraw.Draw(image)
    x0, _ = g(0, 0)
    x1, _ = g(PANEL[0], 0)
    draw.rectangle([x0, 0, x1, GUIDE_SIZE[1]], fill=(18, 18, 18))
    draw.line([x0, 0, x0, GUIDE_SIZE[1]], fill=(110, 110, 110), width=3)
    draw.line([x1, 0, x1, GUIDE_SIZE[1]], fill=(110, 110, 110), width=3)
    bx0, by0 = g(BUTTONS[0], BUTTONS[1])
    bx1, by1 = g(BUTTONS[2], BUTTONS[3])
    hatch = Image.new('RGB', (round(bx1 - bx0), round(by1 - by0)), (18, 18, 18))
    hatch_draw = ImageDraw.Draw(hatch)
    for k in range(-hatch.height, hatch.width, 22):
        hatch_draw.line([k, 0, k + hatch.height, hatch.height], fill=(60, 60, 60), width=2)
    image.paste(hatch, (round(bx0), round(by0)))
    draw.rectangle([bx0, by0, bx1, by1], outline=(90, 90, 90), width=2)
    draw.line([g(*p) for p in body_outline()] + [g(*body_outline()[0])], fill=(235, 235, 235), width=5)
    hx, hy = g(88, 42)
    draw.ellipse([hx - 21 * GUIDE_SCALE, hy - 25 * GUIDE_SCALE, hx + 21 * GUIDE_SCALE, hy + 25 * GUIDE_SCALE],
                 outline=(235, 235, 235), width=5)
    for name, (sx, sy) in SOCKETS.items():
        cx, cy = g(sx + SLOT_SIZE / 2, sy + SLOT_SIZE / 2)
        r = SLOT_SIZE / 2 * GUIDE_SCALE
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(0, 0, 0), outline=(200, 30, 30), width=4)
    # Leader lines of the callout sockets.
    for a, b in (((142, 58), (96, 42)), ((34, 152), (56, 158)), ((142, 152), (120, 158))):
        draw.line([g(*a), g(*b)], fill=(150, 150, 150), width=2)
    image.save(out / 'panel_guide.png')
    print(out / 'panel_guide.png')


def references():
    surface = HERE / 'guide/obsidian_surface_ref.png'
    if not surface.exists():
        Image.open(ENGINE_SOURCES / 'obsidian_reading_surface.png').crop((300, 80, 800, 900)).save(surface)
    return surface, HESPER / 'concept/art/ref_mm6_hive.png'


def job_spec(job):
    surface, hive = references()
    if job == 'button':
        return BUTTON, [ENGINE_SOURCES / 'obsidian_action_magnifier.png'], '1024x1024 (square)', 'transparent'
    kind, variant = job.split('_')
    if kind == 'body':
        return (COMMON_PANEL + '\n' + BODY[variant], [HERE / 'guide/panel_guide.png', surface, hive],
                '1024x1536 (portrait)', 'opaque')
    return (COMMON_RIMS + '\n' + RIMS[variant], [surface, hive], '1536x1024 (landscape)', 'transparent')


def cmd_gen(args):
    RAW.mkdir(parents=True, exist_ok=True)
    data = state()
    jobs = []
    for job in args.jobs:
        prompt, refs, size, background = job_spec(job)
        if args.note:
            prompt += f'\nCorrection for this attempt: {args.note}'
        for _ in range(args.count):
            version = len(data.get(job, [])) + 1
            data.setdefault(job, []).append({'version': version, 'prompt': prompt, 'refs': [str(r) for r in refs]})
            jobs.append((RAW / f'{job}_v{version}.png', prompt, refs, size, background))
    (HERE / 'state.json').write_text(json.dumps(data, indent=1) + '\n')

    def one(spec):
        target, prompt, refs, size, background = spec
        command = [str(SLOT), 'codex', 'exec', '--json', '-s', 'workspace-write', '-C', str(HERE),
                   '--skip-git-repo-check']
        for ref in refs:
            command += ['-i', str(ref)]
        started = time.time()
        with open(target.with_suffix('.log'), 'w') as log:
            code = subprocess.run(command, input=WORKER.format(prompt=prompt, target=target, size=size,
                                                               background=background),
                                  text=True, stdout=log, stderr=subprocess.STDOUT, timeout=2400).returncode
        return target.name, code == 0 and target.exists(), round(time.time() - started)

    with concurrent.futures.ThreadPoolExecutor(len(jobs)) as pool:
        for name, ok, seconds in pool.map(one, jobs):
            print(f'{name}: {"ok" if ok else "FAILED"} {seconds}s', flush=True)


def latest(job):
    versions = sorted(int(p.stem.rsplit('_v', 1)[1]) for p in RAW.glob(f'{job}_v*.png'))
    return versions[-1]


def cmd_button(args):
    version = args.version or latest('button')
    raw = load_rgba(RAW / f'button_v{version}.png')
    raw[..., 3][raw[..., 3] < 0.05] = 0
    reference = load_rgba(ENGINE_SOURCES / 'obsidian_action_magnifier.png')
    ry, rx = np.nonzero(reference[..., 3] > 0.05)
    ref_w, ref_h = rx.max() + 1 - rx.min(), ry.max() + 1 - ry.min()
    ref_cx, ref_cy = (rx.min() + rx.max() + 1) / 2, (ry.min() + ry.max() + 1) / 2
    ys, xs = np.nonzero(raw[..., 3] > 0.05)
    crop = raw[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = crop.shape[:2]
    # The magnifier's long handle fills its box; a round glyph that filled the same box would weigh far more, so the
    # glyph's longer side is a share of the magnifier's (--share) and it sits at the plate's centre.
    scale = args.share * max(ref_w, ref_h) / max(w, h)
    ref_cx, ref_cy = 128, 128
    nw, nh = round(w * scale), round(h * scale)
    small = premultiplied_resize(crop, (nw, nh))
    out = np.zeros((256, 256, 4))
    x0, y0 = round(ref_cx - nw / 2), round(ref_cy - nh / 2)
    out[y0:y0 + nh, x0:x0 + nw] = small
    target = VARIANTS / 'button'
    target.mkdir(parents=True, exist_ok=True)
    to_image(out).save(target / 'obsidian_action_implants.png')
    coverage = (out[..., 3] > 0.5).mean(), (reference[..., 3] > 0.5).mean()
    print('button', (nw, nh), 'at', (x0, y0), 'magnifier box', (ref_w, ref_h), 'opaque cover new/magnifier',
          [round(c, 3) for c in coverage])


def cmd_body(args):
    version = args.version or latest(f'body_{args.variant}')
    raw = Image.open(RAW / f'body_{args.variant}_v{version}.png').convert('RGB')
    sx = raw.width / GUIDE_SIZE[0]
    sy = raw.height / GUIDE_SIZE[1]
    x0, _ = g(0, 0)
    x1, _ = g(PANEL[0], 0)
    crop = raw.crop((round(x0 * sx), 0, round(x1 * sx), raw.height)).resize((PANEL[0] * 2, PANEL[1] * 2),
                                                                             Image.LANCZOS)
    rgb = np.asarray(crop, float) / 255.0
    h, w = rgb.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    edge = np.minimum.reduce([xx, w - 1 - xx, yy, h - 1 - yy]) / 2.0  # logical px from the edge
    alpha = np.clip((edge - FRAME_CLEAR) / 3.0, 0, 1) * args.opacity
    out_dir = VARIANTS / args.variant
    out_dir.mkdir(parents=True, exist_ok=True)
    to_image(np.dstack([rgb, alpha])).save(out_dir / 'obsidian_implants_body.png')
    print('body', args.variant, 'v', version, '->', out_dir / 'obsidian_implants_body.png')


def rim_geometry(alpha):
    """Centre and outer/inner radius of a circular rim from its alpha (inner = the hole's edge)."""
    solid = alpha > 0.5
    ys, xs = np.nonzero(solid)
    cy, cx = (ys.min() + ys.max()) / 2, (xs.min() + xs.max()) / 2
    yy, xx = np.mgrid[0:alpha.shape[0], 0:alpha.shape[1]]
    radius = np.hypot(yy - cy, xx - cx)
    bins = np.arange(0, int(radius[solid].max()) + 2)
    filled = ndimage.mean(solid, labels=np.digitize(radius, bins), index=np.arange(1, len(bins)))
    return cx, cy, radius, filled


def cmd_rims(args):
    version = args.version or latest(f'rims_{args.variant}')
    sheet = load_rgba(RAW / f'rims_{args.variant}_v{version}.png')
    h, w = sheet.shape[:2]
    out_dir = VARIANTS / args.variant
    out_dir.mkdir(parents=True, exist_ok=True)
    report = {}

    def cell_of(index):
        cell = sheet[:, index * w // 3:(index + 1) * w // 3].copy()
        alpha = cell[..., 3]
        labels, count = ndimage.label(alpha > 0.1)
        if count > 1:
            sizes = ndimage.sum(np.ones_like(labels), labels, range(1, count + 1))
            alpha *= np.isin(labels, 1 + np.nonzero(sizes >= 0.05 * sizes.max())[0])
        cell[..., 3] = alpha
        ys, xs = np.nonzero(alpha > 0.3)
        cy, cx = (ys.min() + ys.max()) / 2, (xs.min() + xs.max()) / 2
        yy, xx = np.mgrid[0:cell.shape[0], 0:cell.shape[1]]
        return cell, cx, cy, np.hypot(yy - cy, xx - cx)

    # The opening's radius from the OPEN rim (its recess is dark or empty and its inner edge glows), used for all
    # three: the outermost radius inside 92 % of the rim where brightness x opacity rises most steeply.
    cell, cx, cy, radius = cell_of(1)
    outer = np.percentile(radius[cell[..., 3] > 0.3], 99.0)
    lum = cell[..., :3].mean(axis=2) * cell[..., 3]
    ring_r = np.arange(int(outer))
    profile = np.array([lum[(radius >= r) & (radius < r + 1)].mean() for r in ring_r])
    smooth = ndimage.uniform_filter1d(profile, 5)
    search = slice(int(outer * 0.55), int(outer * 0.92))
    grad = np.gradient(smooth)[search]
    inner = search.start + int(np.argmax(grad))
    inner = float(np.clip(inner, outer * 0.62, outer * 0.86))
    for index, name in enumerate(('locked', 'open', 'filled')):
        cell, cx, cy, radius = cell_of(index)
        scale = (RIM_OUTER_PX / 2) / outer
        hole_r = inner * scale
        side = round(cell.shape[0] * scale)
        small = premultiplied_resize(cell, (round(cell.shape[1] * scale), side))
        ccx, ccy = cx * scale, cy * scale
        sprite = np.zeros((RIM_PX, RIM_PX, 4))
        ox, oy = round(RIM_PX / 2 - ccx), round(RIM_PX / 2 - ccy)
        sy0, sx0 = max(0, -oy), max(0, -ox)
        dy0, dx0 = max(0, oy), max(0, ox)
        hh = min(RIM_PX - dy0, small.shape[0] - sy0)
        ww = min(RIM_PX - dx0, small.shape[1] - sx0)
        sprite[dy0:dy0 + hh, dx0:dx0 + ww] = small[sy0:sy0 + hh, sx0:sx0 + ww]
        # Fade anything that runs past the sprite's circle (claws, teeth) so nothing is cut square.
        yy, xx = np.mgrid[0:RIM_PX, 0:RIM_PX]
        rr = np.hypot(yy - (RIM_PX - 1) / 2, xx - (RIM_PX - 1) / 2)
        sprite[..., 3] *= np.clip((RIM_PX / 2 - rr) / 4, 0, 1)
        # The recess: a dark bowl inside the opening, a touch see-through when filled so the implant's glow shows.
        hole = rr < hole_r + 1
        depth = np.clip(rr / hole_r, 0, 1)
        bowl_rgb = np.array([0.035, 0.03, 0.03])[None, None, :] * (0.6 + 0.6 * depth[..., None])
        bowl_alpha = {'locked': 0.96, 'open': 0.9, 'filled': 0.72}[name] * np.ones_like(depth)
        keep_art = name == 'locked' and args.keep_shutter
        if not keep_art:
            a = sprite[..., 3]
            if name != 'locked':
                a = np.where(rr < hole_r - 3, 0.0, a)
                sprite[..., 3] = a
            mix = hole & (a < 0.999)
            under = bowl_alpha * (1 - a)
            out_a = a + under
            sprite[..., :3] = np.where(mix[..., None],
                                       (sprite[..., :3] * a[..., None] + bowl_rgb * under[..., None])
                                       / np.maximum(out_a[..., None], 1e-3), sprite[..., :3])
            sprite[..., 3] = np.where(mix, out_a, a)
        to_image(sprite).save(out_dir / f'obsidian_implant_socket_{name}.png')
        report[name] = {'outer_px': round(outer, 1), 'inner_px': round(inner, 1), 'hole_logical': round(hole_r, 1)}
    print('rims', args.variant, 'v', version, json.dumps(report))


def cmd_glow(args):
    out_dir = VARIANTS / 'glow'
    out_dir.mkdir(parents=True, exist_ok=True)
    yy, xx = np.mgrid[0:GLOW_PX, 0:GLOW_PX]
    rr = np.hypot(yy - (GLOW_PX - 1) / 2, xx - (GLOW_PX - 1) / 2) / (GLOW_PX / 2)
    # A soft halo peaking just outside the rim (the rim covers 0.59..0.88 of this radius) plus a faint inner light.
    rim = RIM_SCALE / GLOW_SCALE
    halo = np.exp(-((rr - rim * 0.95) / 0.13) ** 2)
    inner = 0.55 * np.exp(-(rr / 0.42) ** 2)
    alpha = np.clip(np.maximum(halo, inner), 0, 1) * np.clip((1 - rr) / 0.08, 0, 1)
    to_image(np.dstack([np.ones((GLOW_PX, GLOW_PX, 3)), alpha])).save(out_dir / 'obsidian_implant_socket_glow.png')
    print('glow', out_dir / 'obsidian_implant_socket_glow.png')


# The user, 2026-11-26 (DECISIONS H-91): no colour circles. A fitted socket draws the same plain rim as an empty open
# one; the glow and the filled rim are gone.
INSTALL_FILES = ['obsidian_implants_body', 'obsidian_implant_socket_locked', 'obsidian_implant_socket_open']


def cmd_final(args):
    """DECIDE H-87: variant A, its locked socket sealed by C's iris; H-91 (the user, no colour circles): its open
    socket's ember edge dimmed to the brass and no ember line, the one rim for open and fitted sockets."""
    out_dir = VARIANTS / 'final'
    out_dir.mkdir(parents=True, exist_ok=True)
    for name in ('obsidian_implants_body',):
        shutil.copyfile(VARIANTS / 'a' / f'{name}.png', out_dir / f'{name}.png')
    yy, xx = np.mgrid[0:RIM_PX, 0:RIM_PX]
    rr = np.hypot(yy - (RIM_PX - 1) / 2, xx - (RIM_PX - 1) / 2)
    hole = 34.0  # A's opening radius at x2 (ku_art.py rims a: 33.9)
    # Locked: C's iris (its art inside A's opening) under A's locked rim with its own shutter cut out.
    iris = load_rgba(VARIANTS / 'c/obsidian_implant_socket_locked.png')
    iris[..., 3] *= np.clip((hole + 2 - rr) / 2, 0, 1)
    rim = load_rgba(VARIANTS / 'a/obsidian_implant_socket_locked.png')
    rim[..., 3] *= np.clip((rr - (hole - 1)) / 1.5, 0, 1)
    alpha = rim[..., 3:4] + iris[..., 3:4] * (1 - rim[..., 3:4])
    rgb = (rim[..., :3] * rim[..., 3:4] + iris[..., :3] * iris[..., 3:4] * (1 - rim[..., 3:4])) / np.maximum(alpha, 1e-3)
    to_image(np.dstack([rgb, alpha[..., 0]])).save(out_dir / 'obsidian_implant_socket_locked.png')
    # Open (and fitted): the ember glow at the inner edge dimmed to the brass's own dark tone, no coloured line.
    rim = load_rgba(VARIANTS / 'a/obsidian_implant_socket_open.png')
    r, gch, b = rim[..., 0], rim[..., 1], rim[..., 2]
    ember = np.clip((r - b - 0.25) / 0.35, 0, 1) * np.clip((hole + 7 - rr) / 3, 0, 1)
    grey = rim[..., :3].mean(axis=2, keepdims=True) * np.array([1.0, 0.85, 0.6])
    rim[..., :3] = rim[..., :3] * (1 - ember[..., None]) + (grey * 0.55) * ember[..., None]
    to_image(rim).save(out_dir / 'obsidian_implant_socket_open.png')
    print('final ->', out_dir)


def cmd_install(args):
    sources = [(VARIANTS / args.variant / f'{n}.png', n) for n in INSTALL_FILES]
    sources += [(VARIANTS / 'button/obsidian_action_implants.png', 'obsidian_action_implants')]
    for source, name in sources:
        target = ENGINE_SOURCES / f'{name}.png'
        shutil.copyfile(source, target)
        os.chmod(target, 0o644)
    subprocess.run(['python3', str(REPO / 'tools/cook_ui_textures.py')], check=True, cwd=REPO)
    for _, name in sources:
        cooked = ENGINE_COOKED / f'{name}.oytex'
        linked = HESPER_PACKAGE / f'{name}.oytex'
        if linked.exists() or linked.is_symlink():
            linked.unlink()
        os.link(cooked, linked)
    (HERE / 'installed.txt').write_text(args.variant + '\n')
    print('installed variant', args.variant)


def cmd_preview(args):
    """The panel as the game composes it (surface, body, sockets in each state) for a quick look before a game run."""
    surface = Image.open(ENGINE_SOURCES / 'obsidian_reading_surface.png').convert('RGBA')
    base = surface.crop((400, 100, 400 + PANEL[0] * 2, 100 + PANEL[1] * 2))
    base = Image.alpha_composite(Image.new('RGBA', base.size, (40, 40, 40, 255)), base)
    variant = VARIANTS / args.variant
    base.alpha_composite(Image.open(variant / 'obsidian_implants_body.png'))
    glow = Image.open(VARIANTS / 'glow/obsidian_implant_socket_glow.png')
    states = ['filled', 'filled', 'open', 'open', 'locked', 'locked']
    colours = [(255, 120, 40), (150, 110, 255)]
    for (name, (sx, sy)), st in zip(SOCKETS.items(), states):
        cx, cy = (sx + SLOT_SIZE / 2) * 2, (sy + SLOT_SIZE / 2) * 2
        if st != 'locked':
            colour = colours.pop(0) if st == 'filled' else (255, 110, 30)
            tinted = np.asarray(glow, float) / 255.0
            tinted[..., :3] *= np.array(colour) / 255.0
            tinted[..., 3] *= 0.85 if st == 'filled' else 0.45
            gimg = to_image(tinted)
            base.alpha_composite(gimg, (round(cx - GLOW_PX / 2), round(cy - GLOW_PX / 2)))
        rim = Image.open(variant / f'obsidian_implant_socket_{st}.png')
        base.alpha_composite(rim, (round(cx - RIM_PX / 2), round(cy - RIM_PX / 2)))
    out = HERE / 'previews'
    out.mkdir(exist_ok=True)
    base.save(out / f'{args.variant}.png')
    print(out / f'{args.variant}.png')


DOLL_CROP = (1068, 44, 1402, 690)    # the doll column of a 1600x900 capture
BUTTON_CROP = (1240, 575, 1400, 650)  # the button pair


def cmd_sheets(args):
    captures = HERE / 'captures'
    for variant in ('final', 'a', 'b', 'c'):
        for lang in ('en', 'qps'):
            folder = captures / variant / lang
            names = (['c2_jewelry', 'c3_implants_empty', 'c4_implants_mix', 'c6_implants_all_open_fitted']
                     if variant == 'final' else ['c2_jewelry', 'c3_implants_empty', 'c4_implants_fitted'])
            if not all((folder / f'{n}.png').exists() for n in names):
                continue
            crops = [Image.open(folder / f'{n}.png').convert('RGB').crop(DOLL_CROP) for n in names]
            w, h = crops[0].size
            sheet = Image.new('RGB', (w * len(crops) + 8 * (len(crops) - 1), h), (12, 14, 13))
            for i, crop in enumerate(crops):
                sheet.paste(crop, (i * (w + 8), 0))
            sheet.save(captures / variant / f'side_by_side_{lang}.png')
            print(captures / variant / f'side_by_side_{lang}.png')
    before = captures / 'before/inventory_buttons_before.png'
    after = captures / 'final/en/c1_inventory_buttons.png'
    if before.exists() and after.exists():
        crops = [Image.open(p).convert('RGB').crop(BUTTON_CROP).resize(((BUTTON_CROP[2] - BUTTON_CROP[0]) * 3,
                 (BUTTON_CROP[3] - BUTTON_CROP[1]) * 3), Image.LANCZOS) for p in (before, after)]
        w, h = crops[0].size
        sheet = Image.new('RGB', (w * 2 + 12, h), (12, 14, 13))
        sheet.paste(crops[0], (0, 0))
        sheet.paste(crops[1], (w + 12, 0))
        sheet.save(captures / 'button_before_after.png')
        print(captures / 'button_before_after.png')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('guide')
    gen = sub.add_parser('gen')
    gen.add_argument('jobs', nargs='+')
    gen.add_argument('--count', type=int, default=1)
    gen.add_argument('--note')
    button = sub.add_parser('button')
    button.add_argument('--version', type=int)
    button.add_argument('--share', type=float, default=0.8)
    body = sub.add_parser('body')
    body.add_argument('variant', choices='abc')
    body.add_argument('--version', type=int)
    body.add_argument('--opacity', type=float, default=0.94)
    rims = sub.add_parser('rims')
    rims.add_argument('variant', choices='abc')
    rims.add_argument('--version', type=int)
    rims.add_argument('--keep-shutter', action='store_true')
    sub.add_parser('glow')
    install = sub.add_parser('install')
    install.add_argument('variant', choices=['a', 'b', 'c', 'final'])
    preview = sub.add_parser('preview')
    preview.add_argument('variant', choices='abc')
    sub.add_parser('sheets')
    sub.add_parser('final')
    args = parser.parse_args()
    {'guide': cmd_guide, 'gen': cmd_gen, 'button': cmd_button, 'body': cmd_body, 'rims': cmd_rims, 'glow': cmd_glow,
     'install': cmd_install, 'preview': cmd_preview, 'sheets': cmd_sheets, 'final': cmd_final}[args.command](args)


if __name__ == '__main__':
    main()
