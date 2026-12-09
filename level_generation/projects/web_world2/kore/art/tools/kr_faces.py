#!/usr/bin/env python3
"""Kore's face names (lane T): checks, the INDEX, placeholders and the glow list, all from art/textures/faces.yml.

  kr_faces.py check                 keys at most ten bytes, lowercase, unique, prefixed by their set; known roles
  kr_faces.py index                 writes art/textures/INDEX.md
  kr_faces.py placeholders [KEY..]  flat PALETTE colour with the key written on, x2 PNG, for every face without
                                    finished art, into art/textures/work/runtime/worlds/kore/textures_x2/

Kore's masters carry their native key as their name (Hesper needed hh_faces.py to rename descriptive names), so
the runtime tree is written by kr_tex.py install directly (the surface cook writes glow_kore.txt from the class
maps) and this tool never overwrites a finished face.
"""
import argparse
import os
import sys
from pathlib import Path

import numpy as np
import yaml
from PIL import Image, ImageDraw, ImageFont


# Temporary files are written here and renamed into place, never inside a delivery folder (lane W's build copies whole
# folders; lane O's build stopped on one of these temporaries vanishing mid-copy, 2026-12-05).
STAGING = Path(__file__).resolve().parents[1] / '.staging'


def staging_file(name):
    STAGING.mkdir(exist_ok=True)
    return STAGING / f'{name}.{os.getpid()}.tmp'


ART = Path(__file__).resolve().parents[1]
KORE = ART.parent
FACES = ART / 'textures/faces.yml'
FINISHED = ART / 'textures/finished'
RUNTIME = ART / 'textures/work/runtime/worlds/kore'
MASTERS = ART.parents[4] / 'assets_source/worlds/kore/textures_x4'
ROLES = ('wall', 'calm', 'floor', 'ceiling', 'trim', 'door', 'gate', 'special')
KINDS = ('tile', 'trim', 'picture')
LAYS = ('opaque', 'translucent', 'cutout')
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'


def palette():
    sys.path.insert(0, str(KORE))
    import kore_data
    return {name: colour for name, colour, _ in kore_data.PALETTE}


def load():
    return yaml.safe_load(FACES.read_text())


def faces(data=None):
    data = data or load()
    for set_id, entry in data['sets'].items():
        for face in entry['faces']:
            yield set_id, entry, face


def hex_rgb(value):
    value = value.lstrip('#')
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def colour_of(face, names):
    value = face['colour']
    return hex_rgb(names[value] if value in names else value)


def cut_text(cut):
    if isinstance(cut, dict):
        u, v = cut['module']
        return f'module {u} x {v}'
    return cut


def cmd_check(_args):
    data = load()
    names = palette()
    seen = {}
    problems = []
    for set_id, entry, face in faces(data):
        key = face['key']
        if key in seen:
            problems.append(f'{key}: listed twice ({seen[key]}, {set_id})')
        seen[key] = set_id
        if len(key.encode('ascii')) > 10 or key != key.lower() or not key.startswith(entry['prefix']):
            problems.append(f'{key}: must be lowercase, at most ten bytes and start with {entry["prefix"]}')
        if face['role'] not in ROLES or face['kind'] not in KINDS or face['lay'] not in LAYS:
            problems.append(f'{key}: role, kind or lay not known')
        w, h = face['size']
        if w & (w - 1) or h & (h - 1):
            problems.append(f'{key}: size must be powers of two (the surface cooker refuses others)')
        if isinstance(face['cut'], dict):
            u, v = face['cut']['module']
            if (u and w % u) or (v and h % v):
                problems.append(f'{key}: module {u} x {v} does not divide {w} x {h}')
        elif face['cut'] not in ('organic', 'structural', 'special'):
            problems.append(f'{key}: cut {face["cut"]} not known')
        try:
            colour_of(face, names)
        except (KeyError, ValueError):
            problems.append(f'{key}: colour {face["colour"]} is neither a PALETTE name nor a hex value')
    for liquid in data.get('liquids', []):
        if 'colour' not in liquid:
            problems.append(f'{liquid["key"]}: a liquid needs a colour (its bake bitmap)')
        if liquid['key'] in seen or len(liquid['key']) > 10:
            problems.append(f'{liquid["key"]}: liquid key clashes or is too long')
        seen[liquid['key']] = 'liquids'
    sets = data['sets']
    for set_id, entry in sets.items():
        roles = {face['role'] for face in entry['faces']}
        # A ceiling may take a wall face; every other role the kit asks for must exist in every set.
        missing = {'wall', 'calm', 'floor', 'trim', 'door', 'gate'} - roles
        if missing and entry.get('kit', True):
            problems.append(f'{set_id}: no face for role(s) {sorted(missing)}')
    print(f'{len(seen)} names checked ({sum(len(s["faces"]) for s in sets.values())} faces, '
          f'{len(data.get("liquids", []))} liquids)')
    for line in problems:
        print('PROBLEM', line)
    return 1 if problems else 0


INDEX_HEAD = """# Kore face textures (lane T)

Every BLV and BModel face texture of Kore, frozen on 2026-12-05 (T0-2, plan 10.10). **Written by
`art/tools/kr_faces.py index` from [`faces.yml`](faces.yml): edit that file, never this one.** Lane D's kit reads
`faces.yml` by role; this page is for people. A face is added under a new key, never renamed.

**Names.** `kr_`, two letters of the set, up to five more: ten bytes at most, as BLV and ODM faces store them. The
name is also the master's name (`finished/<key>.png`), so no renaming step stands between art and package.

**Size** is world units of one repeat at one texel a unit; the x4 master is four times that (a 256 tile is a 1,024
pixel master, 2.5 m of wall). **Cut** is how the kit and the seam pass may cut a face (Hesper's classes,
`hesper_hive/maps/common.py`): `module u x v` has tile lines every u and v texels (0: none that way); `organic` has
none; `structural` is a strip shown whole across its short side; `special` is a picture laid whole (`fit`).
Pictures are painted at their opening's proportions: doors 256 x 256 for 384 x 384 openings (main doors 512 x 448
take them too), gates painted 6:5 for 768 x 640 and stored square (256 x 256; the cooker takes powers of two only),
the face's `fit` restoring the proportions.

**Glow and glass** (inventory A): `glowing` glows always; `glass` gives relief and reflection and glows at night
outdoors, always indoors. A class is not transparency. **Lay**: `translucent` faces are the map's choice
(`translucent_faces`, opacity times the texture's alpha): their alpha is 255 and the map gives the opacity in the
table, except the two panes, whose glazing bars are opaque and glass graded in the texture (64 and 192), laid at
opacity 1 so that lane P's outdoor glasshouses (where alpha is the opacity) take the same texture. `cutout` faces
have a clean alpha of 0 and 255 and are laid as ordinary faces.

**Placeholders** (until a face's art is finished): flat colours of `kore_data.py` `PALETTE` with the key, role and
size written on and the tile module drawn as thin lines, in the runtime tree
`work/runtime/worlds/kore/textures_x2/<key>.png` (x2: two pixels a unit). Finished faces replace them under the same
name (x4 `.oytex`, x2 `.png`, surface maps). Lane D's kit writes its own placeholders elsewhere, never over these.

**Install (lane W).** `world/source/deliveries.yml` copies `art/textures/work/runtime/worlds/kore/` (`textures_x4/`,
`textures_x2/`, `surface_materials_x4/` with `glow_kore.txt`) into the package's `worlds/kore/`. Masters go to
`assets_source/worlds/kore/textures_x4/` as each face is finished.

**Wave 0 status (T0-4, 2026-12-05).** Rime Alloy and Glasshouse are finished (34 faces, with relief, classes and
glow; `kr_ghalga` is wave 3): Codex masters through `kr_tex.py` (seam pass, alignment to the module, depth pass,
classes), the trims drawn from the wall master (`trims`), the irons cut from painted stacks (`unstack`), the panes
and the clear glass drawn (`panes`). Sheets: `output/kore/review/T/rime_alloy.png`, `glasshouse.png` (2 x 2
repeats), `repeat_<key>.jpg` (colour, relief, classes 3 x 3). In the game on MM6's sci-fi.blv as a stand-in:
`output/kore/review/T/testview_rime.jpg`, `testview_glass.jpg` (MM6's own lighting, brighter than Kore's will be).
Seen in `kr_p0.blv`: pending lane D's first build.
"""


def cmd_index(_args):
    data = load()
    lines = [INDEX_HEAD]
    for set_id, entry in data['sets'].items():
        lines.append(f'## {entry["name"]} (`{entry["board"]}`, wave {entry["wave"]})\n')
        lines.append(f'Used by {entry["used"]}.\n')
        lines.append('| Key | Role | Size | Cut | Class | Glow | Lay | What | Where | State |')
        lines.append('| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |')
        for face in entry['faces']:
            w, h = face['size']
            lay = face['lay']
            if lay == 'translucent':
                lay += f' {face["opacity"]}'
                if face.get('alpha'):
                    lay += f' (alpha {face["alpha"]["bars"]} / {face["alpha"]["glass"]})'
            state = 'finished' if (FINISHED / f'{face["key"]}.png').exists() else 'placeholder'
            wave = face.get('wave', entry['wave'])
            if wave != entry['wave']:
                state += f' (wave {wave})'
            size = f'{w} x {h} {face["kind"]}' + (f' (painted {face["art"][0]}:{face["art"][1]})' if face.get('art') else '')
            lines.append(f'| `{face["key"]}` | {face["role"]} | {size} | {cut_text(face["cut"])} | '
                         f'{face["mat"]} | {face["glow"]} | {lay} | {face["what"]} | {face["where"]} | {state} |')
        lines.append('')
    lines.append('## Liquids (no art: the liquid renderer draws them, rows in `../liquids_kore.yml`)\n')
    lines.append('| Key | Kind | Where |')
    lines.append('| --- | --- | --- |')
    for liquid in data.get('liquids', []):
        lines.append(f'| `{liquid["key"]}` | {liquid["kind"]} | {liquid["where"]} |')
    lines.append('')
    (ART / 'textures/INDEX.md').write_text('\n'.join(lines))
    print('wrote', ART / 'textures/INDEX.md')


def placeholder(face, rgb, scale=2):
    """A placeholder: flat colour, module lines a shade darker, the key large, role and size small."""
    w, h = face['size']
    width, height = w * scale, h * scale
    base = np.array(rgb, float)
    image = Image.new('RGBA', (width, height), (*rgb, 255))
    draw = ImageDraw.Draw(image)
    dark = tuple(int(v) for v in base * 0.72)
    light = tuple(int(min(255, v * 1.12 + 12)) for v in base)
    cut = face['cut']
    if isinstance(cut, dict):
        u, v = cut['module']
        for x in range(0, width, u * scale) if u else []:
            draw.line([(x, 0), (x, height)], fill=(*dark, 255), width=3)
        for y in range(0, height, v * scale) if v else []:
            draw.line([(0, y), (width, y)], fill=(*dark, 255), width=3)
    elif cut == 'structural':
        draw.rectangle([0, 0, width - 1, 3], fill=(*light, 255))
        draw.rectangle([0, height - 4, width - 1, height - 1], fill=(*dark, 255))
    elif cut == 'special':
        draw.rectangle([4, 4, width - 5, height - 5], outline=(*dark, 255), width=6)
    if face['glow'] != 'none':
        # A cyan or warm band marks the part that will glow.
        warm = face['colour'] in ('Honey',) or face['key'].startswith(('kr_gr', 'kr_sw', 'kr_hw', 'kr_cbcap'))
        band = (242, 179, 61) if warm else (95, 224, 230)
        middle = height * 4 // 5 if height >= 128 else height // 2
        draw.rectangle([0, middle - max(2, height // 24), width, middle + max(2, height // 24)], fill=(*band, 255))
    if face['key'] == 'kr_railblk':
        return Image.new('RGBA', (width, height), (0, 0, 0, 0))
    if face['lay'] == 'cutout':
        # Clean alpha: a lattice, open between.
        alpha = np.zeros((height, width), np.uint8)
        step = max(16, (face['cut']['module'][0] if isinstance(face['cut'], dict) else 64) * scale)
        bar = max(6, step // 6)
        for x in range(0, width, step):
            alpha[:, x:x + bar] = 255
        for y in range(0, height, step):
            alpha[y:y + bar, :] = 255
        rgba = np.asarray(image).copy()
        rgba[..., 3] = alpha
        image = Image.fromarray(rgba, 'RGBA')
        draw = ImageDraw.Draw(image)
    if face.get('alpha'):
        # Graded panes: opaque bars on the module lines, the glass at its alpha.
        u, v = face['cut']['module']
        rgba = np.asarray(image).copy()
        rgba[..., 3] = face['alpha']['glass']
        bar = 5 * scale
        for x in range(0, width, u * scale):
            rgba[:, max(0, x - bar):x + bar, :3] = (230, 228, 214)
            rgba[:, max(0, x - bar):x + bar, 3] = face['alpha']['bars']
        rgba[:, width - bar:, :3] = (230, 228, 214)
        rgba[:, width - bar:, 3] = face['alpha']['bars']
        for y in range(0, height, v * scale):
            rgba[max(0, y - bar):y + bar, :, :3] = (230, 228, 214)
            rgba[max(0, y - bar):y + bar, :, 3] = face['alpha']['bars']
        rgba[height - bar:, :, :3] = (230, 228, 214)
        rgba[height - bar:, :, 3] = face['alpha']['bars']
        image = Image.fromarray(rgba, 'RGBA')
        draw = ImageDraw.Draw(image)
    size = max(12, min(width // 7, height // 3))
    font = ImageFont.truetype(FONT, size)
    small = ImageFont.truetype(FONT, max(10, size // 2))
    ink = (24, 24, 24, 255) if base.mean() > 110 else (240, 240, 240, 255)
    text = face['key']
    box = draw.textbbox((0, 0), text, font=font)
    x0 = (width - (box[2] - box[0])) // 2
    y0 = (height - (box[3] - box[1])) // 2 - (size // 3 if height >= 128 else 0)
    draw.text((x0, y0), text, font=font, fill=ink)
    if height >= 128:
        note = f'{face["role"]} {w}x{h}'
        box = draw.textbbox((0, 0), note, font=small)
        draw.text(((width - (box[2] - box[0])) // 2, y0 + size + 4), note, font=small, fill=ink)
    return image


def cmd_placeholders(args):
    """Both tiers: once a world has a textures_x4 folder its x2 PNGs are not looked at (lane P, 2026-12-05), so a
    placeholder is a PNG in textures_x4 (four pixels a unit) and in textures_x2 (two). A finished face's cooked
    textures_x4/<key>.oytex replaces it (kr_tex.py install removes the x4 placeholder PNG)."""
    names = palette()
    folder = RUNTIME / 'textures_x2'
    made = kept = 0
    for _set_id, _entry, face in faces():
        key = face['key']
        if args.keys and key not in args.keys:
            continue
        if (FINISHED / f'{key}.png').exists() and (RUNTIME / 'textures_x4' / f'{key}.oytex').exists():
            kept += 1
            continue
        if not (FINISHED / f'{key}.png').exists():
            # The x4 master's place (plan 10.10: lane O's bake reads faces there) holds the placeholder until the
            # face is finished (kr_tex.py install writes the master over it).
            MASTERS.mkdir(parents=True, exist_ok=True)
            placeholder(face, colour_of(face, names), 4).save(MASTERS / f'{key}.png')
        for tier, scale in (('textures_x2', 2), ('textures_x4', 4)):
            directory = RUNTIME / tier
            directory.mkdir(parents=True, exist_ok=True)
            image = placeholder(face, colour_of(face, names), scale)
            target = directory / f'{key}.png'
            temporary = staging_file(f'{key}.png')
            image.save(temporary, format='PNG', optimize=True)
            temporary.replace(target)
            target.chmod(0o644)
        made += 1
    # The liquids load no art in the game, but the bake export reads a picture under every face: an opaque flat
    # bitmap of each liquid's colour (2026-12-05: lane D's bake stopped without one), both tiers and the master.
    for liquid in load().get('liquids', []):
        rgb = hex_rgb(liquid['colour'])
        for directory, size in ((RUNTIME / 'textures_x2', 512), (RUNTIME / 'textures_x4', 1024), (MASTERS, 1024)):
            directory.mkdir(parents=True, exist_ok=True)
            target = directory / f'{liquid["key"]}.png'
            temporary = staging_file(f'{liquid["key"]}.png')
            Image.new('RGB', (size, size), rgb).save(temporary, format='PNG')
            temporary.replace(target)
            target.chmod(0o644)
        made += 1
    print(f'placeholders: {made} written (liquids included), {kept} faces finished (left alone) -> {folder}')
    # A sheet of every placeholder, for a look.
    sheet_faces = [face for _s, _e, face in faces()]
    cell = 160
    columns = 10
    rows = (len(sheet_faces) + columns - 1) // columns
    sheet = Image.new('RGB', (columns * cell, rows * cell), (40, 40, 40))
    for index, face in enumerate(sheet_faces):
        path = folder / f'{face["key"]}.png'
        if not path.exists():
            continue
        image = Image.open(path).convert('RGBA')
        image.thumbnail((cell - 8, cell - 8))
        back = Image.new('RGBA', image.size, (90, 120, 150, 255))
        back.alpha_composite(image)
        sheet.paste(back.convert('RGB'), ((index % columns) * cell + 4, (index // columns) * cell + 4))
    out = KORE.parents[3] / 'output/kore/review/T/placeholders.jpg'
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=88)
    print('sheet', out)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('check')
    sub.add_parser('index')
    place = sub.add_parser('placeholders')
    place.add_argument('keys', nargs='*')
    args = parser.parse_args()
    return {'check': cmd_check, 'index': cmd_index, 'placeholders': cmd_placeholders}[
        args.command](args) or 0


if __name__ == '__main__':
    sys.exit(main())
