#!/usr/bin/env python3
"""Builds ../cradle_ui.html, the Cradle mock-up of the Kore baseline (lane S), as one self-contained file, and
../viewer.html, the page around it that is published as an Artifact (with cradle_ui.html and captures/ beside it).

The page shows the game's own screens at its 1600 x 900 canvas: the dialogue screen (the choice box), the gameplay HUD
and the journal map. Their chrome is cut from native captures and source art of the approved Obsidian UI, the fonts
are the game's own, and the world behind them is the concept painting f02 with the plant states of p01 pasted in.
Everything is embedded as data URIs. Run from anywhere:

    python3 level_generation/projects/web_world2/kore/baseline/systems/mockup_src/build_cradle_ui.py

Sources (read only; nothing outside this lane's folder is written):
  level_generation/ui/obsidian_curved_portraits_20260929/native/overlay_arcs/images/house-topic.png   dialogue screen
  level_generation/ui/obsidian_engine_handoff_20260928/engine/icons_x2/obsidian_house_sidebar.png     its side panel
  level_generation/ui/potion_scroll_popups_20261102/previews/socket_v2.jpg, native/buttons.jpg        gameplay HUD
  level_generation/ui/potion_scroll_popups_20261102/art/endcap_socket_v2.png                          basebar end cap
  level_generation/ui/map_entrance_marker_20261127/refs/journal_map.png                               journal map
  level_generation/projects/web_world2/kore/site/art/{f02_river_meads,p01_cradle,p02_seeds_fruit,
      m02_atlas_firstleaf}.webp                                                                       concept art
  assets_dev/worlds/hesper/icons_x2/npc6001.png                                                       the Lantern
  assets_dev/engine/fonts/truetype/*.ttf                                                              the fonts
"""
import base64
import io
import pathlib

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[6]
OUT = HERE.parent / 'cradle_ui.html'
UI = ROOT / 'level_generation/ui'
ART = ROOT / 'level_generation/projects/web_world2/kore/site/art'
FONTS = ROOT / 'assets_dev/engine/fonts/truetype'

# The part of painting f02 every view shows (x0, y0, x1, y1), and the plants' place on its bed.
WORLD_BOX = (330, 215, 1536, 978)
TREE_BASE = (1150, 627)
SAPLING_BASE = (1186, 612)
LAMP = (1432, 553)


def data_uri(image, kind='webp', quality=82):
    buffer = io.BytesIO()
    if kind == 'webp':
        image.save(buffer, 'WEBP', quality=quality, method=6)
        mime = 'image/webp'
    elif kind == 'jpeg':
        image.convert('RGB').save(buffer, 'JPEG', quality=quality, optimize=True)
        mime = 'image/jpeg'
    else:
        image.save(buffer, 'PNG', optimize=True)
        mime = 'image/png'
    return f'data:{mime};base64,' + base64.b64encode(buffer.getvalue()).decode()


def font_uri(name):
    return 'data:font/ttf;base64,' + base64.b64encode((FONTS / name).read_bytes()).decode()


# --- Plants cut from p01 by colour (foliage green, trunk brown), kept inside a hand-set outline ---------------------
def cut_plant(painting, box, keep, fruit=False):
    image = painting.crop(box)
    pixels = np.asarray(image).astype(float) / 255
    red, green, blue = pixels[..., 0], pixels[..., 1], pixels[..., 2]
    high, low = pixels.max(axis=2), pixels.min(axis=2)
    saturation = (high - low) / (high + 1e-6)
    leaf = (green > red * 1.02) & (green > blue * 1.25) & (saturation > 0.33) & (high < 0.80)
    wood = (red > green) & (green > blue * 1.15) & (saturation > 0.30) & (high < 0.62)
    mask = leaf | wood
    if fruit:
        mask |= (red > 0.75) & (green > 0.55) & (blue < 0.45)
    ys, xs = np.mgrid[0:mask.shape[0], 0:mask.shape[1]]
    mask &= keep(xs, ys)
    alpha = Image.fromarray((mask * 255).astype('uint8')).filter(ImageFilter.MedianFilter(5))
    alpha = alpha.filter(ImageFilter.GaussianBlur(1.1))
    image = image.convert('RGBA')
    image.putalpha(alpha)
    return image


def plants():
    painting = Image.open(ART / 'p01_cradle.webp').convert('RGB')
    # Young tree: crop origin (790, 370); trunk foot near (150, 292). Canopy above y 262, the trunk below it.
    young = cut_plant(painting, (790, 370, 1080, 700),
                      lambda x, y: ((y < 262) & (x > 8)) | ((y < 300) & (abs(x - 150) < 20)), fruit=True)
    # The painted fruit (near 198, 168) is covered with foliage copied from beside it: fruit is drawn per state.
    patch = young.crop((88, 60, 148, 130))
    feather = Image.new('L', patch.size, 0)
    ImageDraw.Draw(feather).ellipse((6, 6, patch.width - 6, patch.height - 6), fill=255)
    feather = feather.filter(ImageFilter.GaussianBlur(5))
    patch.putalpha(Image.fromarray(np.minimum(np.asarray(patch)[..., 3], np.asarray(feather))))
    bare = young.copy()
    fruit_box = (170, 134, 230, 204)
    hole = Image.new('L', young.size, 255)
    ImageDraw.Draw(hole).ellipse((176, 140, 224, 198), fill=0)
    bare.putalpha(Image.fromarray(np.minimum(np.asarray(bare)[..., 3], np.asarray(hole))))
    bare.alpha_composite(patch, fruit_box[:2])
    # Grown tree: crop origin (1070, 130); trunk foot near (225, 525).
    grown = cut_plant(painting, (1070, 130, 1510, 705),
                      lambda x, y: (y < 440) | ((y < 532) & (abs(x - 228) < 70)))
    # Sapling: crop origin (540, 585); its stem near (55, 75).
    sapling = cut_plant(painting, (540, 585, 650, 680), lambda x, y: (y < 80) & (abs(x - 55) < 46))
    return {'young': bare, 'grown': grown, 'sapling': sapling}


def paste_at_foot(scene, plant, foot, base, scale):
    size = (round(plant.width * scale), round(plant.height * scale))
    plant = plant.resize(size, Image.LANCZOS)
    scene.alpha_composite(plant, (round(base[0] - foot[0] * scale), round(base[1] - foot[1] * scale)))


def lamp(scene, colour):
    # The bed's lamp in f02 is cyan: repaint its glass with the state's colour.
    layer = Image.new('RGBA', scene.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    x, y = LAMP
    draw.ellipse((x - 26, y - 26, x + 26, y + 26), fill=colour + (70,))
    layer = layer.filter(ImageFilter.GaussianBlur(9))
    draw = ImageDraw.Draw(layer)
    draw.ellipse((x - 11, y - 12, x + 11, y + 12), fill=colour + (255,))
    draw.ellipse((x - 5, y - 7, x + 3, y + 1), fill=(255, 255, 255, 200))
    scene.alpha_composite(layer)


def fruit(scene, centre, colour, glow):
    layer = Image.new('RGBA', scene.size, (0, 0, 0, 0))
    x, y = centre
    ImageDraw.Draw(layer).ellipse((x - 30, y - 30, x + 30, y + 30), fill=glow + (120,))
    layer = layer.filter(ImageFilter.GaussianBlur(12))
    draw = ImageDraw.Draw(layer)
    draw.line((x + 1, y - 12, x + 4, y - 21), fill=(74, 52, 30, 255), width=3)
    draw.ellipse((x - 12, y - 13, x + 12, y + 13), fill=tuple(int(c * 0.72) for c in colour) + (255,))
    draw.ellipse((x - 11, y - 12, x + 9, y + 9), fill=colour + (255,))
    draw.ellipse((x - 9, y - 10, x + 3, y + 2), fill=tuple(min(255, c + 40) for c in colour) + (255,))
    draw.ellipse((x - 7, y - 8, x - 2, y - 3), fill=(255, 236, 200, 215))
    scene.alpha_composite(layer.filter(ImageFilter.GaussianBlur(0.9)))


def worlds():
    """The five states of one Cradle on painting f02, cut to WORLD_BOX."""
    base = Image.open(ART / 'f02_river_meads.webp').convert('RGBA')
    cut = plants()
    states = {}

    scene = base.copy()
    lamp(scene, (236, 240, 232))
    states['empty'] = scene

    scene = base.copy()
    paste_at_foot(scene, cut['sapling'], (55, 76), SAPLING_BASE, 1.25)
    spray = Image.new('RGBA', scene.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(spray)
    for offset in range(-34, 35, 6):
        draw.line((1218 + offset * 0.25, 548, SAPLING_BASE[0] + offset, SAPLING_BASE[1] - 18),
                  fill=(214, 236, 246, 120), width=2)
    scene.alpha_composite(spray.filter(ImageFilter.GaussianBlur(0.8)))
    lamp(scene, (95, 224, 230))
    states['planted'] = scene

    scene = base.copy()
    paste_at_foot(scene, cut['young'], (150, 296), TREE_BASE, 1.0)
    lamp(scene, (95, 224, 230))
    states['growing'] = scene

    scene = base.copy()
    paste_at_foot(scene, cut['young'], (150, 296), TREE_BASE, 1.0)
    for dx, dy in ((48, -128), (-58, -150), (-6, -205), (86, -182)):
        fruit(scene, (TREE_BASE[0] + dx, TREE_BASE[1] + dy), (196, 58, 40), (255, 190, 90))
    lamp(scene, (246, 196, 70))
    states['ripe'] = scene

    scene = base.copy()
    paste_at_foot(scene, cut['grown'], (228, 528), TREE_BASE, 1.12)
    lamp(scene, (96, 214, 96))
    states['bare'] = scene

    return {name: data_uri(scene.crop(WORLD_BOX).convert('RGB'), 'webp', 80) for name, scene in states.items()}


# --- Chrome cut from the native captures -----------------------------------------------------------------------------
def dialogue_chrome():
    capture = Image.open(UI / 'obsidian_curved_portraits_20260929/native/overlay_arcs/images/house-topic.png')
    capture = capture.convert('RGB')
    pixels = np.asarray(capture)
    surface = tuple(int(v) for v in np.median(pixels[368:376, 300:1000].reshape(-1, 3), axis=0))
    # The reading sheet's top band with its corner flourishes; the capture's first text line is painted out.
    top = capture.crop((210, 342, 1084, 396))
    draw = ImageDraw.Draw(top)
    draw.rectangle((236 - 210, 366 - 342, 1052 - 210, 396 - 342), fill=surface)
    draw.rectangle((262 - 210, 362 - 342, 1036 - 210, 368 - 342), fill=surface)
    # One row of the sheet below the band: frame edges left and right, the surface between.
    row = capture.crop((210, 404, 1084, 412))
    ImageDraw.Draw(row).rectangle((236 - 210, 0, 1056 - 210, 8), fill=surface)
    sidebar = Image.open(UI / 'obsidian_engine_handoff_20260928/engine/icons_x2/obsidian_house_sidebar.png')
    sidebar = sidebar.convert('RGBA').resize((322, 690), Image.LANCZOS)
    return {
        'dialogue': data_uri(capture, 'jpeg', 86),
        'sheet_top': data_uri(top, 'png'),
        'sheet_row': data_uri(row, 'png'),
        'sidebar': data_uri(sidebar, 'webp', 88),
        'surface': '#%02x%02x%02x' % surface,
    }


def hud_chrome():
    five = Image.open(UI / 'potion_scroll_popups_20261102/previews/socket_v2.jpg').convert('RGB')
    plain = Image.open(UI / 'potion_scroll_popups_20261102/native/buttons.jpg').convert('RGB')
    cap = Image.open(UI / 'potion_scroll_popups_20261102/art/endcap_socket_v2.png').convert('RGBA')
    solid = np.asarray(cap.getchannel('A')) > 10
    rows, columns = np.where(solid.any(axis=1))[0], np.where(solid.any(axis=0))[0]
    cap = cap.crop((int(columns[0]), int(rows[0]), int(columns[-1]) + 1, int(rows[-1]) + 1))
    cap = cap.resize((round(cap.width * 192 / cap.height), 192), Image.LANCZOS)
    # The party bar: its straight middle from the capture, the end caps from their art, the sockets' contents from
    # the capture again (a round cut each).
    bar = Image.new('RGBA', (1000, 204), (0, 0, 0, 0))
    origin = (300, 696)
    bar.paste(five.crop((390, 705, 1210, 895)), (390 - origin[0], 705 - origin[1]))
    bar.alpha_composite(cap, (309 - origin[0], 704 - origin[1]))
    bar.alpha_composite(cap.transpose(Image.FLIP_LEFT_RIGHT), (1291 - cap.width - origin[0], 704 - origin[1]))
    for centre in ((345, 800), (1255, 800)):
        disc = Image.new('L', bar.size, 0)
        x, y = centre[0] - origin[0], centre[1] - origin[1]
        ImageDraw.Draw(disc).ellipse((x - 25, y - 25, x + 25, y + 25), fill=255)
        disc = disc.filter(ImageFilter.GaussianBlur(0.8))
        socket = Image.new('RGBA', bar.size, (0, 0, 0, 0))
        socket.paste(five.crop((origin[0], origin[1], origin[0] + bar.width, origin[1] + bar.height)), (0, 0))
        socket.putalpha(disc)
        bar.alpha_composite(socket)
    # The minimap's ring and its two zoom buttons; the map inside is drawn by the page.
    ring = plain.crop((1335, 35, 1575, 265)).convert('RGBA')
    ys, xs = np.mgrid[0:ring.height, 0:ring.width]
    distance = np.hypot(xs - (1455 - 1335), ys - (150 - 35))
    keep = (distance > 99.5) & (distance < 109.5)
    for button in ((1367, 217), (1543, 217)):
        keep |= np.hypot(xs - (button[0] - 1335), ys - (button[1] - 35)) < 13.5
    alpha = Image.fromarray((keep * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.7))
    ring.putalpha(alpha)
    return {
        'hud_bar': data_uri(plain.crop((0, 0, 502, 48)), 'jpeg', 90),
        'hud_buffs': data_uri(plain.crop((6, 60, 216, 160)), 'jpeg', 90),
        'hud_party': data_uri(bar, 'webp', 90),
        'hud_ring': data_uri(ring, 'png'),
        'hud_side': data_uri(plain.crop((1500, 274, 1600, 324)), 'jpeg', 90),
    }


def journal_chrome():
    capture = Image.open(UI / 'map_entrance_marker_20261127/refs/journal_map.png').convert('RGB')
    pixels = np.asarray(capture)
    # Paint out the capture's title, compass, note text and coordinates with the panel's own colour, softly.
    panel = tuple(int(v) for v in np.median(pixels[130:170, 300:420].reshape(-1, 3), axis=0))
    patch = capture.crop((270, 560, 440, 688))
    for index, x in enumerate(range(270, 1100, 170)):
        tile = patch if index % 2 == 0 else patch.transpose(Image.FLIP_LEFT_RIGHT)
        capture.paste(tile.crop((0, 0, min(170, 1100 - x), 128)), (x, 50))
    small = capture.crop((270, 600, 440, 638))
    for index, x in enumerate(range(500, 960, 170)):
        tile = small if index % 2 == 0 else small.transpose(Image.FLIP_LEFT_RIGHT)
        capture.paste(tile.crop((0, 0, min(170, 960 - x), 38)), (x, 846))
    draw = ImageDraw.Draw(capture)
    note = tuple(int(v) for v in np.median(pixels[772:780, 900:1050].reshape(-1, 3), axis=0))
    draw.rectangle((390, 771, 1060, 804), fill=note)
    atlas = Image.open(ART / 'm02_atlas_firstleaf.webp').convert('RGB').resize((562, 562), Image.LANCZOS)
    return {
        'journal': data_uri(capture, 'jpeg', 86),
        'atlas': data_uri(atlas, 'webp', 80),
    }


def pictures():
    sheet = Image.open(ART / 'p02_seeds_fruit.webp').convert('RGB')
    lantern = Image.open(ROOT / 'assets_dev/worlds/hesper/icons_x2/npc6001.png').convert('RGB')
    cradle = Image.open(ART / 'p01_cradle.webp').convert('RGB').crop((70, 520, 440, 949)).resize((126, 146))
    seed = sheet.crop((40, 110, 265, 371)).resize((126, 146), Image.LANCZOS)
    apple = sheet.crop((20, 520, 300, 845)).resize((126, 146), Image.LANCZOS)
    return {
        'pic_lantern': data_uri(lantern, 'jpeg', 90),
        'pic_cradle': data_uri(cradle, 'jpeg', 88),
        'pic_seed': data_uri(seed, 'jpeg', 88),
        'pic_fruit': data_uri(apple, 'jpeg', 88),
    }


def main():
    assets = {}
    for name, uri in worlds().items():
        assets['world_' + name] = uri
    assets.update(dialogue_chrome())
    assets.update(hud_chrome())
    assets.update(journal_chrome())
    assets.update(pictures())
    assets['font_arrus'] = font_uri('openyamm_arrus_faithful.ttf')
    assets['font_lucida'] = font_uri('openyamm_lucida_faithful.ttf')
    assets['font_create'] = font_uri('openyamm_create_faithful.ttf')
    assets['font_fondamento'] = font_uri('fondamento_regular.ttf')
    template = (HERE / 'cradle_ui.template.html').read_text(encoding='utf-8')
    # viewer.html (the page published as an Artifact) shows the same canvas with the same script: the marked parts
    # of the template go into viewer.template.html, which has the page around them.
    def between(begin, end):
        return template.split(begin, 1)[1].split(end, 1)[0]
    shared = {
        'fonts_css': between('/*FONTS-BEGIN*/', '/*FONTS-END*/'),
        'stage_css': between('/*STAGE-CSS-BEGIN*/', '/*STAGE-CSS-END*/'),
        'stage_html': between('<!--STAGE-BEGIN-->', '<!--STAGE-END-->'),
        'script': between('/*SCRIPT-BEGIN*/', '/*SCRIPT-END*/'),
    }
    viewer = (HERE / 'viewer.template.html').read_text(encoding='utf-8')
    for name, value in shared.items():
        viewer = viewer.replace('{{' + name + '}}', value)
    for path, html in ((OUT, template), (OUT.with_name('viewer.html'), viewer)):
        for name, value in assets.items():
            html = html.replace('{{' + name + '}}', value)
        missing = [part.split('}}')[0] for part in html.split('{{')[1:]]
        if missing:
            raise SystemExit(f'{path.name}: template placeholders without an asset: {sorted(set(missing))}')
        path.write_text(html, encoding='utf-8')
        print(f'wrote {path} ({path.stat().st_size // 1024} KB)')


if __name__ == '__main__':
    main()
