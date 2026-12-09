#!/usr/bin/env python3
"""Kore intended views: plans with cameras, Codex briefs, tour cameras, contact sheets, the index.

    python3 make_views.py                 check the lists, draw the plans, write briefs and tours
    python3 make_views.py --cmd <batch>   print the Codex command for one batch
    python3 make_views.py --batches       list the batch names
    python3 make_views.py --sheets        contact sheets of every batch that has images
    python3 make_views.py --readme        write README.md, the index the lanes read

The lists are decks.yml, dungeons_a.yml and dungeons_b.yml (format: SPEC.md). Everything drawn here comes from them
and from the baseline (`baseline/world/dungeons.yml`, `outdoor.yml`).
"""
import math
import sys
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
KORE = HERE.parent
REPO = Path('/home/pjasicek/github/OpenYAMM')
REL = HERE.relative_to(REPO)
BASE = KORE / 'baseline' / 'world'
LISTS = ['decks.yml', 'dungeons_a.yml', 'dungeons_b.yml']
RAW = HERE / 'raw'
PLANS = HERE / 'plans'
TOURS = HERE / 'tours'
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
HFOV = 82.0                       # 60 degrees vertical on a 3:2 frame
BATCH_MAX = 4

TILE_BOARD = {'Rime Alloy': 't01_rime_alloy', 'Glasshouse': 't02_glasshouse', 'Heartwood': 't03_heartwood',
              'Comb': 't04_comb', 'Granary': 't05_granary', 'Rot': 't06_rot', 'Sunworks': 't07_sunworks'}

KIND_FILL = {'entry': (205, 226, 196), 'fight': (232, 224, 204), 'big': (222, 206, 170), 'arena': (236, 190, 180),
             'side': (214, 214, 214), 'corridor': (226, 226, 226), 'shaft': (212, 200, 230), 'ramp': (212, 200, 230),
             'platform': (240, 236, 220), 'vista': (196, 216, 238), 'court': (210, 228, 236),
             'street': (222, 232, 238)}


def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else FONT, size)


# ---------------------------------------------------------------- data

def load_views():
    views = []

    def collect(node):
        if isinstance(node, list):
            for item in node:
                if isinstance(item, dict) and 'id' in item and 'map' in item:
                    views.append(item)
                else:
                    collect(item)
        elif isinstance(node, dict):
            for value in node.values():
                collect(value)

    for name in LISTS:
        path = HERE / name
        if path.exists():
            collect(yaml.safe_load(path.read_text()))
    return views


DUNGEONS = {d['stem']: d for d in yaml.safe_load((BASE / 'dungeons.yml').read_text())['dungeons']}
OUTDOOR = yaml.safe_load((BASE / 'outdoor.yml').read_text())
DECKS = {m['stem']: (key, m) for key, m in OUTDOOR['maps'].items()}
SIDE = int(OUTDOOR['format']['side'])


def map_key(view):
    stem = view['map']
    if stem in DECKS:
        return DECKS[stem][0]
    return DUNGEONS[stem]['id'].lower().replace('r00', 'rind')


def map_title(stem):
    if stem in DECKS:
        return DECKS[stem][1]['name']
    d = DUNGEONS[stem]
    return f"{d['id']} {d['name']}"


def compass(yaw):
    names = ['east', 'east-north-east', 'north-east', 'north-north-east', 'north', 'north-north-west', 'north-west',
             'west-north-west', 'west', 'west-south-west', 'south-west', 'south-south-west', 'south',
             'south-south-east', 'south-east', 'east-south-east']
    return names[round((yaw % 360) / 22.5) % 16]


def is_deck(view):
    return view['map'] in DECKS


def camera(view):
    cam = view.get('camera') or {}
    at = cam.get('at')
    return at, float(cam.get('yaw', 0) or 0), float(cam.get('pitch', 0) or 0)


# ---------------------------------------------------------------- plans

def room_polygon(room):
    x0, y0, x1, y1 = room['rect']
    shape = room.get('shape', 'rect')
    if shape == 'rect':
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    if shape == 'oct':
        cut = 0.29
        return [(x0 + rx * 2 * cut, y0), (x1 - rx * 2 * cut, y0), (x1, y0 + ry * 2 * cut), (x1, y1 - ry * 2 * cut),
                (x1 - rx * 2 * cut, y1), (x0 + rx * 2 * cut, y1), (x0, y1 - ry * 2 * cut), (x0, y0 + ry * 2 * cut)]
    sides = 6 if shape == 'hex' else 24
    return [(cx + rx * math.cos(2 * math.pi * k / sides), cy + ry * math.sin(2 * math.pi * k / sides))
            for k in range(sides)]


def cone(draw, px, py, yaw_deg, length, colour, image_y_down=True):
    """A field-of-view wedge from (px, py); yaw 0 east, 90 north."""
    sign = -1 if image_y_down else 1
    points = [(px, py)]
    for k in range(17):
        a = math.radians(yaw_deg - HFOV / 2 + HFOV * k / 16)
        points.append((px + length * math.cos(a), py + sign * length * math.sin(a)))
    draw.polygon(points, fill=colour)


def marker(draw, px, py, yaw_deg, label, scale=1.0):
    r = 15 * scale
    a = math.radians(yaw_deg)
    draw.line([(px, py), (px + 2.4 * r * math.cos(a), py - 2.4 * r * math.sin(a))], fill=(160, 20, 20),
              width=max(2, int(4 * scale)))
    draw.ellipse([px - r, py - r, px + r, py + r], fill=(200, 30, 30), outline=(255, 255, 255), width=2)
    f = font(int(17 * scale), True)
    draw.text((px, py), str(label), fill=(255, 255, 255), font=f, anchor='mm')


def dungeon_plan(stem, cams, size=1100, numbers=True):
    """cams: [(label, x, y, yaw)] in map units. Returns an RGB image, north up."""
    d = DUNGEONS[stem]
    rooms = d['rooms']
    xs = [v for r in rooms for v in (r['rect'][0], r['rect'][2])] + [c[1] for c in cams]
    ys = [v for r in rooms for v in (r['rect'][1], r['rect'][3])] + [c[2] for c in cams]
    minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
    span = max(maxx - minx, maxy - miny)
    margin = 60
    k = (size - 2 * margin) / span
    w = int((maxx - minx) * k + 2 * margin)
    h = int((maxy - miny) * k + 2 * margin)

    def P(x, y):
        return margin + (x - minx) * k, margin + (maxy - y) * k

    img = Image.new('RGB', (w, h), (250, 250, 247))
    over = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    order = sorted(rooms, key=lambda r: (r.get('kind') == 'platform', r.get('z', 0)))
    for r in order:
        pts = [P(x, y) for x, y in room_polygon(r)]
        kind = r.get('kind', 'fight')
        draw.polygon(pts, fill=KIND_FILL.get(kind, (230, 230, 230)), outline=(90, 90, 90))
        if kind == 'vista':
            draw.line(pts + [pts[0]], fill=(80, 120, 190), width=3)
    if numbers:
        f = font(max(12, min(22, int(18 * size / 1100))))
        for r in rooms:
            x0, y0, x1, y1 = r['rect']
            cx, cy = P((x0 + x1) / 2, (y0 + y1) / 2)
            draw.text((cx, cy), str(r['n']), fill=(70, 70, 70), font=f, anchor='mm')
    odraw = ImageDraw.Draw(over)
    length = 0.24 * (size - 2 * margin)
    for _, x, y, yaw in cams:
        px, py = P(x, y)
        cone(odraw, px, py, yaw, length, (220, 40, 40, 60))
    img = Image.alpha_composite(img.convert('RGBA'), over).convert('RGB')
    draw = ImageDraw.Draw(img)
    for label, x, y, yaw in cams:
        px, py = P(x, y)
        marker(draw, px, py, yaw, label, size / 1100)
    return img


ZONE_FILL = [('water', (170, 205, 230)), ('shallows', (170, 205, 230)), ('lake', (170, 205, 230)),
             ('paddy', (170, 210, 205)), ('orchard', (240, 214, 224)), ('blossom', (240, 214, 224)),
             ('petal', (240, 214, 224)), ('grain', (236, 214, 140)), ('stubble', (226, 206, 150)),
             ('plough', (170, 140, 110)), ('leaf litter', (204, 140, 100)), ('compost', (150, 120, 95)),
             ('hedge', (120, 160, 110)), ('frost', (240, 246, 250)), ('snow', (240, 246, 250)),
             ('alloy', (205, 205, 205)), ('flagstone', (215, 210, 200)), ('tiled', (215, 210, 200)),
             ('moss', (190, 214, 170)), ('clover', (196, 222, 170)), ('meadow', (200, 226, 176)),
             ('lawn', (196, 222, 170))]

SITE_STYLE = {'dungeon': ((60, 60, 60), 9, 'sq'), 'gate': ((60, 60, 60), 10, 'sq'), 'boss': ((190, 40, 40), 8, 'o'),
              'halt': ((255, 255, 255), 7, 'o'), 'cradle': ((60, 150, 60), 5, 'o'), 'typebed': ((60, 150, 60), 5, 'o'),
              'bank': ((120, 120, 170), 5, 'o'), 'post': ((150, 110, 60), 5, 'o'), 'beacon': ((240, 200, 60), 6, 'o'),
              'mark': ((120, 120, 120), 5, 'o')}


def zone_fill(zone):
    text = (zone.get('ground', '') + ' ' + zone.get('name', '')).lower()
    for word, colour in ZONE_FILL:
        if word in text:
            return colour
    return (204, 226, 180)


def poly_cells(value):
    return [(float(a), float(b)) for a, b in value]


def deck_plan(stem, cams, size=1100, sites=True):
    """cams: [(label, cell_x, cell_y, yaw)]. North up: cell y runs south, which is image down."""
    _, m = DECKS[stem]
    k = size / SIDE

    def P(x, y):
        return x * k, y * k

    img = Image.new('RGB', (size, size), (70, 72, 78))
    draw = ImageDraw.Draw(img)
    lo, hi = OUTDOOR['format']['wall_line']
    draw.rectangle([*P(lo, lo), *P(hi, hi)], fill=(204, 226, 180))
    for z in m.get('zones', []):
        if 'polygon' in z:
            draw.polygon([P(x, y) for x, y in poly_cells(z['polygon'])], fill=zone_fill(z), outline=(150, 160, 140))
    for wtr in m.get('water', []):
        kind = wtr.get('kind', 'water')
        colour = (60, 50, 45) if kind == 'tar' else (110, 160, 210)
        if 'polygon' in wtr:
            draw.polygon([P(x, y) for x, y in poly_cells(wtr['polygon'])], fill=colour)
        if 'line' in wtr:
            width = float(wtr.get('width_cells', 2))
            draw.line([P(x, y) for x, y in poly_cells(wtr['line'])], fill=colour, width=max(2, int(width * k)))
        at = wtr.get('at')
        if at and 'radius' in wtr and kind != 'waterfall':
            centres = at if isinstance(at[0], (list, tuple)) else [at]
            rad = float(wtr['radius']) / 512 * k
            for cx, cy in centres:
                px, py = P(cx, cy)
                draw.ellipse([px - rad, py - rad, px + rad, py + rad], fill=colour)
    road = m.get('herd_road')
    if road:
        draw.line([P(x, y) for x, y in poly_cells(road)], fill=(214, 200, 160), width=max(2, int(1.5 * k)))
    halts = [s for s in m.get('sites', []) if s.get('kind') == 'halt']
    if len(halts) > 2:
        cx = sum(s['cell'][0] for s in halts) / len(halts)
        cy = sum(s['cell'][1] for s in halts) / len(halts)
        loop = sorted(halts, key=lambda s: math.atan2(s['cell'][1] - cy, s['cell'][0] - cx))
        pts = [P(*s['cell']) for s in loop]
        draw.line(pts + [pts[0]], fill=(250, 250, 250), width=max(2, int(0.6 * k)))
    draw.rectangle([*P(lo, lo), *P(hi, hi)], outline=(240, 240, 240), width=max(3, int(1.2 * k)))
    if sites:
        for s in m.get('sites', []):
            colour, r, shape = SITE_STYLE.get(s.get('kind'), ((90, 90, 90), 5, 'o'))
            px, py = P(*s['cell'])
            r = r * size / 1100
            if shape == 'sq':
                draw.rectangle([px - r, py - r, px + r, py + r], fill=colour, outline=(255, 255, 255))
            else:
                draw.ellipse([px - r, py - r, px + r, py + r], fill=colour, outline=(40, 40, 40))
    over = Image.new('RGBA', img.size, (0, 0, 0, 0))
    odraw = ImageDraw.Draw(over)
    view_cells = 26                 # direction only: the view itself reaches 76 cells
    for _, x, y, yaw in cams:
        px, py = P(x, y)
        cone(odraw, px, py, yaw, view_cells * k, (220, 40, 40, 70))
    img = Image.alpha_composite(img.convert('RGBA'), over).convert('RGB')
    draw = ImageDraw.Draw(img)
    for label, x, y, yaw in cams:
        px, py = P(x, y)
        marker(draw, px, py, yaw, label, size / 1100)
    return img


def plan_for(stem, cams, size=1100):
    if stem in DECKS:
        return deck_plan(stem, cams, size)
    return dungeon_plan(stem, cams, size)


def cam_tuple(label, view):
    at, yaw, _ = camera(view)
    return (label, float(at[0]), float(at[1]), yaw)


AZIMUTH = {'due east': 0.0, 'due north': 90.0, 'due west': 180.0, 'due south': 270.0}


def lamp_line(view):
    """Where the deck's held lamp is in this frame, and which way shadows fall, from the camera and the bake."""
    _, m = DECKS[view['map']]
    bake = m['lighting']['bake']
    lamp_yaw, lamp_el = AZIMUTH[bake['sun_azimuth']], float(bake['sun_elevation'])
    _, yaw, pitch = camera(view)
    off = (lamp_yaw - yaw + 180) % 360 - 180          # positive: to the left
    half_w, half_h = HFOV / 2, 30.0

    def side(a):
        if abs(a) <= 30:
            return 'ahead'
        if abs(a) >= 150:
            return 'behind you'
        return 'on your left' if a > 0 else 'on your right'

    length = 1 / math.tan(math.radians(lamp_el))
    shadow = side((off + 180 + 180) % 360 - 180)
    shadow_text = {'ahead': 'away from you, ahead', 'behind you': 'toward you',
                   'on your left': 'to your left', 'on your right': 'to your right'}[shadow]
    seen = {'ahead': 'you look into the light: the faces you see are mostly in shade with bright rims, and the ground '
                     'shines toward the lamp',
            'behind you': 'the light is at your back: the faces you see are sunlit',
            'on your left': 'faces turned to the left are sunlit, faces turned to the right in shade',
            'on your right': 'faces turned to the right are sunlit, faces turned to the left in shade'}[side(off)]
    light = (f"Light: the deck's lamp stands {side(off)}, {lamp_el:g} degrees up; {seen}; shadows fall "
             f"{shadow_text}, {length:.1f} times as long as what casts them.")
    if abs(off) <= half_w - 2 and pitch - half_h + 2 <= lamp_el <= pitch + half_h - 2:
        x = 0.5 - math.tan(math.radians(off)) / (2 * math.tan(math.radians(half_w)))
        y = 0.5 - math.tan(math.radians(lamp_el - pitch)) / (2 * math.tan(math.radians(half_h)))
        return (f"The lamp IS in this frame, about {x * 100:.0f} % from the left edge and {y * 100:.0f} % from the "
                f"top: a small hard white-gold disc on a thin bright rail running level across the sky. " + light)
    return ("The lamp is NOT in this frame: paint no sun disc and no rail in the sky (the panel seams and the hull "
            "ribs still show). " + light)


# ---------------------------------------------------------------- batches and briefs

def batches(views):
    by_map = {}
    for v in views:
        by_map.setdefault(v['map'], []).append(v)
    out = {}
    atlases = [v for v in views if v.get('kind') == 'atlas']
    if atlases:
        out['atlas'] = atlases
    for stem, vs in by_map.items():
        vs = [v for v in vs if v.get('kind') != 'atlas']
        if not vs:
            continue
        key = map_key(vs[0])
        chunks = [vs[i:i + BATCH_MAX] for i in range(0, len(vs), BATCH_MAX)]
        if len(chunks) > 1 and len(chunks[-1]) == 1:
            chunks[-2].append(chunks[-1].pop())
            chunks.pop()
        for n, chunk in enumerate(chunks, 1):
            out[key if len(chunks) == 1 else f'{key}_{n}'] = chunk
    return out


BUILDABLE = """These images are TARGETS. A level builder reproduces each one in a low-poly first-person RPG engine in the
manner of Might and Magic VI-VIII, from the same camera, and puts the game's frame beside your painting to judge it.
Outdoors the ground is a heightmap terrain with tiled ground textures, cliffs are steep terrain or flat-faced models,
buildings and machines are hand-modelled meshes with flat faces, trees and plants are repeated models and grass cards,
water is a flat surface. Indoors every room is built from flat textured walls, floors and ceilings with props and
decorations; open-air rooms have a sky above their walls. So every image must be BUILDABLE:

- The camera is the game's: a person's eye height (about 1.8 m) unless the item says otherwise, a 60-degree vertical
  field of view on a 3:2 frame (82 degrees across), horizon level unless the item gives a tilt, no fisheye, no wide
  angle distortion. The lower part of the frame is floor or ground the party could step onto.
- Sizes as the item gives them. Big, clear, readable shapes; large flat walkable floors; walls as planes; ceilings at
  their height; repeated parts; materials as large readable areas. Nothing tangled, lacy or finer than a game models.
- Light exactly as the item says: its direction, its colour, its sources. Indoors every light has a source you can
  see (a lamp, a glowing panel, glass with daylight behind it, a channel).
- Clear air: haze only in the far distance, thin low mist only where the item asks for it. No god rays, light shafts,
  lens flares or sparkles.
"""

NEVER = """## Never

People, figures or characters; creatures or machines unless the item asks for them; text, letters, numbers, labels,
signs, UI, a frame, a border, a watermark or a signature; anything from the attached plan (its colours, numbers, dots,
wedges or lines); houses, villages, castles, furniture or ruins of people; anime, candy, pastel-poster or glossy 3D
render looks; oversaturated neon; fisheye or a tilted horizon; clutter covering the floor; volumetric fog hiding the
floor; floating or unsupported structures.
"""


def batch_refs(name, vs):
    refs = []
    if name == 'atlas':
        for v in vs:
            refs.append((PLANS / f'layout_{map_key(v)}.png',
                         f"the layout of {map_title(v['map'])}, north up: a diagram whose shapes, colours and dots give "
                         f"positions only and must not appear"))
    else:
        stem = vs[0]['map']
        refs.append((PLANS / f'batch_{name}.png',
                     f"the plan of {map_title(stem)}, north up: a diagram, not a picture. "
                     + ("Pale shapes are zones, blue is water, the white outline is the deck's wall, white dots are "
                        "monorail halts, dark squares are doors. " if stem in DECKS else
                        "Pale shapes are rooms with their numbers; blue outlines are views nobody enters. ")
                     + "Each red numbered dot with its pale red wedge is the camera of the item with that number and "
                     "what it sees. Nothing of the diagram may appear in the paintings"))
        if stem not in DECKS:
            board = TILE_BOARD.get(DUNGEONS[stem].get('tiles'))
            if board:
                refs.append((KORE / 'art' / 'raw' / f'{board}.png',
                             f"the {DUNGEONS[stem]['tiles']} tile set board: the materials of these rooms"))
    seen = {p.stem for p, _ in refs}
    for v in vs:
        for r in v.get('refs') or []:
            path = KORE / 'art' / 'raw' / f'{r}.png'
            if r not in seen and path.exists() and len(refs) < 5:
                refs.append((path, f"the earlier concept painting {r}: keep its palette, light and finish"))
                seen.add(r)
    return refs


def write_brief(name, vs, only=None):
    """only: the ids to paint (a re-run of the missing ones); camera numbers stay those of the whole batch."""
    out = HERE / f'batch_{name}'
    out.mkdir(exist_ok=True)
    refs = batch_refs(name, vs)
    atlas = name == 'atlas'
    size = 'square 1024x1024' if atlas else 'landscape 1536x1024'
    title = 'deck atlases' if atlas else map_title(vs[0]['map'])
    text = f"# Kore intended views: {title} (batch {name})\n\n"
    text += f"Read `{REL.parent}/art/STYLE.md` and apply it to every image.\n\n"
    if not atlas:
        text += BUILDABLE + '\n'
    text += 'The attached images, in order:\n'
    for n, (_, note) in enumerate(refs, 1):
        text += f'({n}) {note}\n'
    todo = [v for v in vs if only is None or v['id'] in only]
    text += (f"\nGenerate {len(todo)} image{'s' if len(todo) > 1 else ''} with your built-in image generation tool, "
             f"{size}, one per item below, in order. Save each as PNG to `{REL}/raw/<id>.png`. Do not read or "
             f"change any other file in the repository. Regenerate an image once (no more) only if it breaks a rule "
             f"in \"Never\" or misses the item's main subject. When done, write `{REL}/batch_{name}/DONE.md` listing "
             f"each id, its file, one line on what it shows, and whether it was regenerated and why.\n\n")
    text += NEVER
    for n, v in enumerate(vs, 1):
        if only is not None and v['id'] not in only:
            continue
        text += f"\n## {v['id']}\n\n"
        if atlas:
            text += f"Top-down painted map of {map_title(v['map'])}, following attached layout {n}.\n\n"
        else:
            at, yaw, pitch = camera(v)
            tilt = '' if abs(pitch) < 1 else f", tilted {abs(pitch):.0f} degrees {'down' if pitch < 0 else 'up'}"
            text += f"Camera {n} on the plan{tilt}.\n\n"
        text += ' '.join(str(v.get('paint', '')).split()) + '\n'
        if is_deck(v) and v.get('kind') != 'atlas':
            text += '\n' + lamp_line(v) + '\n'
        checks = v.get('checks') or []
        if checks:
            text += '\nIt must show: ' + '; '.join(str(c).rstrip('.') for c in checks) + '.\n'
    (out / 'BRIEF.md').write_text(text)
    return refs


def command(name, refs):
    out = REL / f'batch_{name}'
    args = ' '.join(f'-i {p.relative_to(REPO)}' for p, _ in refs)
    return (f'level_generation/creatures/claude_shared/codex_slot.sh codex exec "Follow the brief in {out}/BRIEF.md '
            f'exactly. Produce the images with your built-in image generation tool and save them as specified." '
            f'-c model_reasoning_effort=medium -C {REPO} -s workspace-write '
            f'--add-dir /home/pjasicek/.codex/generated_images -o {out}/codex_last_message.md '
            f'{args} < /dev/null > {out}/codex_run.log 2>&1')


# ---------------------------------------------------------------- tours

EYE = 176          # the party's eye over its feet; a tour shot's position is the party's FEET (GameApplication
                   # applyScreenshotTourShotPose: "Tour positions are exact party-foot coordinates")


def tour_position(view):
    """The tour shot's position: the party's feet, so the eye stands at the view's camera height (found 2026-12-05:
    the first tours gave the eye height as the feet, so every capture stood 176 too high)."""
    at, yaw, pitch = camera(view)
    z = round(float(at[2]) - EYE)
    if is_deck(view):
        x = (float(at[0]) - SIDE / 2) * 512
        y = (SIDE / 2 - float(at[1])) * 512
        return [round(x), round(y), z]
    return [round(float(at[0])), round(float(at[1])), z]


def write_tours(views):
    TOURS.mkdir(exist_ok=True)
    by_map = {}
    for v in views:
        if v.get('kind') != 'atlas':
            by_map.setdefault(map_key(v), []).append(v)
    for key, vs in by_map.items():
        lines = [f'# Kore intended views for {map_title(vs[0]["map"])}: written by views/make_views.py, do not edit.',
                 '# Copy these shots into the map\'s tour unchanged; they are the gate sheet\'s cameras (K-34).',
                 '# position is the party\'s feet: the eye is 176 higher, at the view\'s camera height.',
                 f'output_dir: /home/pjasicek/github/OpenYAMM/output/kore/views/{key}',
                 'settle_seconds: 2.0', 'exit: true', 'shots:']
        for v in vs:
            _, yaw, pitch = camera(v)
            x, y, z = tour_position(v)
            lines += [f'- name: {v["id"]}', '  position:', f'  - {x}', f'  - {y}', f'  - {z}',
                      f'  yaw: {math.radians(yaw):.4f}', f'  pitch: {math.radians(pitch):.4f}']
        (TOURS / f'{key}.tour.yml').write_text('\n'.join(lines) + '\n')


# ---------------------------------------------------------------- checks

def check(views):
    problems = []
    ids = set()
    for v in views:
        vid = v['id']
        if vid in ids:
            problems.append(f'{vid}: duplicate id')
        ids.add(vid)
        if v['map'] not in DUNGEONS and v['map'] not in DECKS:
            problems.append(f'{vid}: unknown map {v["map"]}')
            continue
        if v.get('kind') == 'atlas':
            continue
        at, yaw, pitch = camera(v)
        if not at or len(at) < 3:
            problems.append(f'{vid}: camera.at needs three numbers')
            continue
        if is_deck(v):
            lo, hi = OUTDOOR['format']['walk']
            if not (lo <= float(at[0]) <= hi and lo <= float(at[1]) <= hi):
                problems.append(f'{vid}: camera cell {at[:2]} is outside the walkable square {lo}..{hi}')
        else:
            d = DUNGEONS[v['map']]
            room = next((r for r in d['rooms'] if str(r['n']) == str(v.get('room'))), None)
            if room is None:
                problems.append(f'{vid}: room {v.get("room")} is not in {d["id"]}')
            else:
                x0, y0, x1, y1 = room['rect']
                if not (x0 <= float(at[0]) <= x1 and y0 <= float(at[1]) <= y1):
                    problems.append(f'{vid}: camera {at[:2]} is outside room {room["n"]} {room["rect"]}')
                eye = float(room.get('z', 0)) + 176
                if abs(float(at[2]) - eye) > 64 and room.get('kind') not in ('shaft', 'ramp'):
                    problems.append(f'{vid}: camera z {at[2]} is not the room floor + 176 ({eye:.0f})')
        words = len(str(v.get('paint', '')).split())
        if words < 60 or words > 230:
            problems.append(f'{vid}: paint text is {words} words (SPEC: 90 to 180)')
    return problems


# ---------------------------------------------------------------- sheets and index

def contact_sheet(name, vs):
    files = [RAW / f"{v['id']}.png" for v in vs]
    files = [f for f in files if f.exists()]
    if not files:
        return None
    W = 640
    plan = PLANS / f'batch_{name}.png'
    tiles = []
    if plan.exists():
        p = Image.open(plan).convert('RGB')
        p.thumbnail((W, 427))
        tile = Image.new('RGB', (W, 427), (24, 24, 24))
        tile.paste(p, ((W - p.width) // 2, (427 - p.height) // 2))
        tiles.append(('plan', tile))
    for f in files:
        im = Image.open(f).convert('RGB')
        im = im.resize((W, round(im.height * W / im.width)))
        tiles.append((f.stem, im))
    cols = 3
    rows = (len(tiles) + cols - 1) // cols
    H = max(t.height for _, t in tiles) + 26
    sheet = Image.new('RGB', (cols * W, rows * H), (18, 18, 18))
    draw = ImageDraw.Draw(sheet)
    for n, (label, im) in enumerate(tiles):
        x, y = (n % cols) * W, (n // cols) * H
        sheet.paste(im, (x, y + 26))
        draw.text((x + 8, y + 4), label, fill=(230, 230, 230), font=font(16))
    out = HERE / f'batch_{name}' / 'contact_sheet.jpg'
    sheet.save(out, quality=84)
    return out


def md_cell(text):
    return ' '.join(str(text).split()).replace('|', '/')


def write_readme(views):
    lines = ['# Kore intended views: the index the lanes read', '',
             'Written by `make_views.py --readme` from `decks.yml`, `dungeons_a.yml` and `dungeons_b.yml` (format: '
             '`SPEC.md`; decision K-34). Each view is a painting of one part of one map from a camera the game can '
             'stand at. The map lanes copy the cameras in `tours/<map>.tour.yml` into the map\'s tour unchanged on '
             'the first build, and every round of map work ends with the sheet: painting left, capture right '
             '(`PLAN.md` rule 13, `lanes/T.md`). Where a view and an older concept painting in `art/raw/` disagree, '
             'the view wins. Plans with every camera of a map: `plans/<map>.png`.', '',
             '**Changing a view** (the orchestrator, `PLAN.md` section 7): edit its entry in the list, run '
             '`python3 make_views.py` (checks, plans, briefs, tours), move the old painting from `raw/` to '
             '`raw/rejected/`, run `./run_batches.sh` (it paints only what is missing), read the batch\'s '
             '`contact_sheet.jpg` (`--sheets`), then `--measure` and `--readme`. Deck briefs get a computed light line: '
             'where the held lamp is in the frame (or that it is not) and which way shadows fall. Look numbers: '
             '`metrics.md`. What placing the cameras found in the baseline: `BASELINE_GAPS.md`.', '']
    by_map = {}
    for v in views:
        by_map.setdefault(v['map'], []).append(v)
    order = sorted(by_map, key=lambda s: (s not in DECKS, map_title(s)))
    for stem in order:
        vs = by_map[stem]
        key = map_key(vs[0])
        lines += [f'## {map_title(stem)} (`{stem}`)', '',
                  f'Plan: `plans/{key}.png`. Tour cameras: `tours/{key}.tour.yml`.', '',
                  '| # | View | Camera | It must show | How it is built | Painting |',
                  '| --- | --- | --- | --- | --- | --- |']
        n = 0
        for v in vs:
            if v.get('kind') == 'atlas':
                cam = 'overhead, north up'
                num = '-'
            else:
                n += 1
                num = str(n)
                at, yaw, pitch = camera(v)
                where = f"cell ({at[0]}, {at[1]})" if is_deck(v) else f"room {v.get('room')} ({at[0]}, {at[1]})"
                cam = f"{where}, z {at[2]}, yaw {yaw:g}" + (f", pitch {pitch:g}" if pitch else '')
            painted = 'yes' if (RAW / f"{v['id']}.png").exists() else 'not yet'
            checks = '; '.join(md_cell(c) for c in v.get('checks') or [])
            lines.append(f"| {num} | **{md_cell(v.get('title', v['id']))}** `{v['id']}` ({v.get('kind', '')}) | "
                         f"{cam} | {checks} | {md_cell(v.get('built', ''))} | `raw/{v['id']}.png` ({painted}) |")
        lines.append('')
    (HERE / 'README.md').write_text('\n'.join(lines))


# ---------------------------------------------------------------- look numbers

def measure(path):
    """Whole-frame look numbers, the way lane T's look_metrics.py reads a painting (no HUD crop)."""
    import numpy as np
    a = np.asarray(Image.open(path).convert('RGB')).astype(float)
    luma = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    hi, lo = a.max(-1), a.min(-1)
    sat = np.where(hi > 0, (hi - lo) / np.maximum(hi, 1), 0)
    small = np.asarray(Image.open(path).convert('L').resize((16, 9), Image.BILINEAR)).astype(float)
    return {'mean': luma.mean(), 'dark': (luma < 40).mean() * 100, 'bright': (luma > 215).mean() * 100,
            'sat': sat.mean(), 'pool_min': small.min()}


def place_of(view):
    if is_deck(view):
        return DECKS[view['map']][1]['name']
    d = DUNGEONS[view['map']]
    return 'The Rind' if d['id'] == 'R00' else f"{d.get('tiles')} rooms"


def write_metrics(views):
    rows = {}
    for v in views:
        f = RAW / f"{v['id']}.png"
        if f.exists() and v.get('kind') != 'atlas':
            rows.setdefault(place_of(v), []).append(measure(f))
    lines = ['| Place | Views | Mean brightness (0 to 255) | Share darker than 40 | Share brighter than 215 | '
             'Saturation | Darkest 16 x 9 cell |', '| --- | --- | --- | --- | --- | --- | --- |']

    def span(ms, key, fmt):
        vals = sorted(m[key] for m in ms)
        return f'{fmt.format(vals[0])} to {fmt.format(vals[-1])}' if len(vals) > 1 else fmt.format(vals[0])
    order = sorted(rows, key=lambda k: (not k.startswith(('Firstleaf', 'Lastleaf')), k != 'The Rind', k))
    for place in order:
        ms = rows[place]
        lines.append(f"| {place} | {len(ms)} | {span(ms, 'mean', '{:.0f}')} | {span(ms, 'dark', '{:.0f} %')} | "
                     f"{span(ms, 'bright', '{:.1f} %')} | {span(ms, 'sat', '{:.2f}')} | {span(ms, 'pool_min', '{:.0f}')} |")
    text = '\n'.join(lines) + '\n'
    (HERE / 'metrics.md').write_text('# Look numbers of the intended views, measured whole (make_views.py --measure)\n\n'
                                     + text)
    return text


# ---------------------------------------------------------------- main

def build():
    views = load_views()
    problems = check(views)
    for p in problems:
        print('CHECK', p)
    PLANS.mkdir(exist_ok=True)
    RAW.mkdir(exist_ok=True)
    by_map = {}
    for v in views:
        if v.get('kind') != 'atlas':
            by_map.setdefault(v['map'], []).append(v)
    for stem, vs in by_map.items():
        cams = [cam_tuple(n, v) for n, v in enumerate(vs, 1)]
        plan_for(stem, cams, 1400).save(PLANS / f'{map_key(vs[0])}.png')
        for n, v in enumerate(vs, 1):
            plan_for(stem, [cam_tuple(n, v)], 700).save(PLANS / f"{v['id']}.png")
    for stem in DECKS:
        deck_plan(stem, [], 1024, sites=False).save(PLANS / f'layout_{DECKS[stem][0]}.png')
    all_batches = batches(views)
    for name, vs in all_batches.items():
        if name != 'atlas':
            cams = [cam_tuple(n, v) for n, v in enumerate(vs, 1)]
            plan_for(vs[0]['map'], cams, 1100).save(PLANS / f'batch_{name}.png')
        write_brief(name, vs)
    write_tours(views)
    print(f'{len(views)} views, {len(all_batches)} batches, {len(problems)} problems')
    return problems


def main():
    args = sys.argv[1:]
    if args[:1] == ['--cmd']:
        vs = batches(load_views())[args[1]]
        missing = {v['id'] for v in vs if not (RAW / f"{v['id']}.png").exists()}
        refs = write_brief(args[1], vs, missing if missing and len(missing) < len(vs) else None)
        print(command(args[1], refs))
    elif args[:1] == ['--batches']:
        print(' '.join(batches(load_views())))
    elif args[:1] == ['--pending']:
        print(' '.join(name for name, vs in batches(load_views()).items()
                       if any(not (RAW / f"{v['id']}.png").exists() for v in vs)))
    elif args[:1] == ['--sheets']:
        for name, vs in batches(load_views()).items():
            out = contact_sheet(name, vs)
            if out:
                print(out)
    elif args[:1] == ['--measure']:
        print(write_metrics(load_views()))
    elif args[:1] == ['--readme']:
        write_readme(load_views())
    else:
        build()


if __name__ == '__main__':
    main()
