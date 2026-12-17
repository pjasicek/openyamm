#!/usr/bin/env python3
"""Exports runtime_x2/talent_<id>.png (128 x 128 RGBA) from masters/<id>.png, builds the previews/ contact sheets at
40 and 128 px on the Talents page colours, the 40 px check beside the installed talent icons, and writes the
self-contained viewer.html. Adapted from level_generation/ui/solo_talent_icons_20261114/scripts/build_previews.py.

The engine draws an icon_item fitted into its box on IconBack (#151b1c, GameplaySoloTalentsPage.cpp) and loads it
with the item-icon decode, which keys out near-magenta and near-cyan texels (ImageAssetLoader.cpp: >= 248 / <= 8);
the export nudges any such texel and reports how many it nudged.
"""

import base64
import html
import json
import os

import yaml
from PIL import Image, ImageDraw, ImageFont

STUDY = os.path.normpath(os.path.join(os.path.dirname(__file__), '..'))
REPO = os.path.normpath(os.path.join(STUDY, '../../..'))
ICONS_X2 = os.path.join(REPO, 'assets_dev/engine/icons_x2')
FONT = os.path.join(REPO, 'assets_dev/engine/fonts/truetype/fondamento_regular.ttf')
PAGE = (12, 15, 16, 255)
ICON_BACK = (0x15, 0x1b, 0x1c, 255)
INK = (0xe8, 0xd1, 0xa4, 255)
OTHER_TREES = [('arms', 'Arms'), ('archery', 'Archery'), ('arcana', 'Arcana'), ('any', 'Any tree')]
FIT = 124


def load_icons():
    with open(os.path.join(STUDY, 'icons.json')) as f:
        return json.load(f)


def runtime_path(entry):
    return os.path.join(STUDY, 'runtime_x2', 'talent_' + entry['id'] + '.png')


def installed_rows():
    """The other trees' installed talent icons (talents.yml icon_item), by tree, for the side-by-side check."""
    with open(os.path.join(REPO, 'assets_dev/engine/data_tables/talents.yml')) as f:
        table = yaml.safe_load(f)
    rows = []
    for tree, title in OTHER_TREES:
        paths = []
        for talent in table['talents']:
            if talent['tree'] == tree and talent.get('icon_item', '').startswith('talent_'):
                path = os.path.join(ICONS_X2, talent['icon_item'] + '.png')
                if os.path.exists(path):
                    paths.append((talent['name'], path))
        rows.append((title, paths))
    keystones = [(k['name'], os.path.join(ICONS_X2, k['icon_item'] + '.png')) for k in table['keystones']]
    rows.append(('Keystones', keystones))
    return rows


def export_runtime(icons):
    for entry in icons:
        master = os.path.join(STUDY, 'masters', entry['id'] + '.png')
        if not os.path.exists(master):
            continue
        try:
            image = Image.open(master).convert('RGBA')
        except OSError:
            print('skipped (unreadable, still being written?):', master)
            continue
        image = image.crop(image.getchannel('A').point(lambda a: 255 if a > 16 else 0).getbbox())
        fit = FIT / max(image.size)
        image = image.resize((max(1, round(image.width * fit)), max(1, round(image.height * fit))), Image.LANCZOS)
        runtime = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
        runtime.alpha_composite(image, ((128 - image.width) // 2, (128 - image.height) // 2))
        pixels = runtime.load()
        nudged = 0
        for y in range(128):
            for x in range(128):
                r, g, b, a = pixels[x, y]
                if a == 0:
                    pixels[x, y] = (0, 0, 0, 0)
                elif r >= 248 and g <= 8 and b >= 248:
                    pixels[x, y] = (r, 12, b, a)
                    nudged += 1
                elif r <= 8 and g >= 248 and b >= 248:
                    pixels[x, y] = (12, g, b, a)
                    nudged += 1
        path = runtime_path(entry)
        runtime.save(path)
        os.chmod(path, 0o644)
        print(entry['id'], 'nudged key texels:', nudged)


def contact_sheet(icons, size, name):
    """The Command row: each icon on an IconBack tile, as the Talents page draws it, with its name below."""
    font = ImageFont.truetype(FONT, 15 if size < 64 else 20)
    label_w = 110
    cell_w = max(size + 16, 132 if size < 64 else size + 24)
    row = [e for e in icons if os.path.exists(runtime_path(e))]
    row_h = size + 16 + 26
    sheet = Image.new('RGBA', (label_w + len(row) * cell_w + 12, row_h + 16), PAGE)
    draw = ImageDraw.Draw(sheet)
    y = 12
    draw.text((12, y + size // 2 + 4), 'Command', font=font, fill=INK, anchor='lm')
    for c, entry in enumerate(row):
        x = label_w + c * cell_w + (cell_w - size - 8) // 2
        draw.rectangle([x, y, x + size + 7, y + size + 7], fill=ICON_BACK, outline=(0x5a, 0x4a, 0x2c, 255))
        icon = Image.open(runtime_path(entry)).convert('RGBA').resize((size, size), Image.LANCZOS)
        sheet.alpha_composite(icon, (x + 4, y + 4))
        draw.text((label_w + c * cell_w + cell_w // 2, y + size + 20), entry['name'], font=font, fill=INK,
                  anchor='mm')
    sheet.save(os.path.join(STUDY, 'previews', name))


def tile40(path):
    icon = Image.open(path).convert('RGBA')
    icon.thumbnail((40, 40), Image.LANCZOS)
    tile = Image.new('RGBA', (40, 40), ICON_BACK)
    tile.alpha_composite(icon, ((40 - icon.width) // 2, (40 - icon.height) // 2))
    return tile


def beside_talents(icons):
    """Every installed talent icon by tree, then the Command row, at 40 px on the page colour, magnified 2x (box
    filter at an integer scale) so the 40 px reading can be judged beside the set it joins."""
    rows = [(title, [p for _, p in paths]) for title, paths in installed_rows()]
    rows.append(('Command', [runtime_path(e) for e in icons if os.path.exists(runtime_path(e))]))
    font = ImageFont.truetype(FONT, 14)
    cell = 46
    label_w = 78
    columns = max(len(paths) for _, paths in rows)
    sheet = Image.new('RGBA', (label_w + columns * cell + 8, len(rows) * cell + 8), PAGE)
    draw = ImageDraw.Draw(sheet)
    for r, (title, paths) in enumerate(rows):
        y = 8 + r * cell
        draw.text((6, y + 20), title, font=font, fill=INK, anchor='lm')
        for c, path in enumerate(paths):
            sheet.paste(tile40(path), (label_w + c * cell, y))
    sheet = sheet.convert('RGB').resize((sheet.width * 2, sheet.height * 2), Image.BOX)
    sheet.save(os.path.join(STUDY, 'previews', 'beside_talents_40px_x2.png'))


def data_uri(path):
    with open(path, 'rb') as f:
        return 'data:image/png;base64,' + base64.b64encode(f.read()).decode()


def viewer(icons):
    done = [e for e in icons if os.path.exists(runtime_path(e))]
    uris = {e['id']: data_uri(runtime_path(e)) for e in done}
    cards = []
    for entry in done:
        uri = uris[entry['id']]
        cards.append(f'''<article class="card">
  <div class="icons"><span class="slot s40"><img src="{uri}" width="40" height="40" alt=""></span>
  <span class="slot s128"><img src="{uri}" width="128" height="128" alt="{html.escape(entry['name'])}"></span></div>
  <h3>{html.escape(entry['name'])} <small>{html.escape(entry['kind'])}</small></h3>
  <p>{html.escape(entry['effect'])}</p>
  <p class="subject">{html.escape(entry['subject'])}</p>
</article>''')
    strip = ''.join(f'<span class="slot s40" title="{html.escape(e["name"])}"><img src="{uris[e["id"]]}"'
                    f' width="40" height="40" alt="{html.escape(e["name"])}"></span>' for e in done)
    beside = []
    for title, paths in installed_rows():
        tiles = ''.join(f'<span class="slot s40" title="{html.escape(n)}"><img src="{data_uri(p)}" width="40" '
                        f'height="40" alt="{html.escape(n)}"></span>' for n, p in paths)
        beside.append(f'<div class="row"><span class="tree">{title}</span><div class="strip">{tiles}</div></div>')
    beside.append(f'<div class="row new"><span class="tree">Command</span><div class="strip">{strip}</div></div>')
    page = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Command talent icons</title>
<meta name="claude:search" content="A sheet of nine painted fantasy ability icons for the Command talent tree of a
role-playing game's Summoner class, each shown at 40 and 128 pixels with its effect text. A row compares them at
40 pixels with the game's existing talent icons on a dark stone page. Like an icon contact sheet or sprite review.">
<style>
:root {{ color-scheme:dark; --page:#0c0f10; --back:#151b1c; --ink:#e8d1a4; --muted:#9a8f7a; --brass:#5a4a2c; }}
* {{ box-sizing:border-box; min-width:0; }}
body {{ margin:0; padding:24px 16px; background:var(--page); color:var(--ink);
  font:16px/1.5 Georgia, "Times New Roman", serif; overflow-x:clip; }}
main {{ max-width:1180px; margin:0 auto; }}
h1 {{ font-weight:normal; margin:0 0 4px; font-size:34px; line-height:1.1; }}
h2 {{ font-weight:normal; border-bottom:1px solid var(--brass); padding-bottom:4px; margin:32px 0 12px; }}
.lede {{ color:var(--muted); margin:0; max-width:70ch; }}
.strip {{ display:flex; flex-wrap:wrap; gap:6px; }}
.row {{ display:flex; align-items:center; gap:12px; margin-bottom:6px; }}
.row .tree {{ width:84px; flex:none; color:var(--muted); font-size:14px; }}
.row.new .tree {{ color:var(--ink); }}
.row.new .slot {{ border-color:#2f8f8a; }}
.slot {{ display:inline-flex; align-items:center; justify-content:center; background:var(--back);
  border:1px solid var(--brass); flex:none; }}
.s40 {{ width:48px; height:48px; }} .s128 {{ width:140px; height:140px; }}
.cards {{ display:grid; grid-template-columns:repeat(auto-fill, minmax(min(330px, 100%), 1fr)); gap:12px; }}
.card {{ background:#111617; border:1px solid #232b2c; padding:12px; }}
.icons {{ display:flex; align-items:center; gap:12px; }}
h3 {{ margin:10px 0 4px; font-weight:normal; font-size:19px; }} h3 small {{ color:var(--muted); font-size:13px; }}
p {{ margin:0 0 6px; }} .subject {{ color:var(--muted); font-size:13px; }}
img {{ display:block; }}
</style></head><body><main>
<h1>Command talent icons</h1>
<p class="lede">The Summoner's solo path: nine talents of the Command tree, painted in burnt amber and burnished
bronze with a teal spirit-bond light. Each at 40 px (the action bar and Talents page) and 128 px (the x2 file), on
the Talents page's icon colour.</p>
<h2>Beside the installed talent icons, 40 px</h2>
{''.join(beside)}
<h2>Command</h2>
<div class="cards">{''.join(cards)}</div>
</main></body></html>
'''
    with open(os.path.join(STUDY, 'viewer.html'), 'w') as f:
        f.write(page)


def main():
    icons = load_icons()
    os.makedirs(os.path.join(STUDY, 'previews'), exist_ok=True)
    export_runtime(icons)
    contact_sheet(icons, 40, 'contact_40px.png')
    contact_sheet(icons, 128, 'contact_128px.png')
    beside_talents(icons)
    viewer(icons)


if __name__ == '__main__':
    main()
