#!/usr/bin/env python3
"""Copy the game's art into assets/ and paint the sample mod continents for the mod continent mockups.

Run from anywhere: python3 level_generation/ui/mod_continents_20261220/prepare_assets.py

Game art comes unchanged (or re-encoded as JPEG) from assets_dev: the Town Portal page of Enroth, the five-door
Dimension Door screen of the World of Xeen, the Obsidian tab and Close buttons (PNG sources of the installed .oytex
files, level_generation/ui/obsidian_engine_handoff_20260928/engine/icons_x2/), the Carved Obsidian menu art and the
continent globes of the new-game cards. The fonts are the menu study's.

The sample mod continents are painted here, since no mod continent exists yet: each gets a globe emblem (the Enroth
card's gilt frame with a new globe in it, painted at 444 x 444 like the shipped card pictures, saved at 222 x 222 for the mockups) and Saltwatch Reach, the proposed
example, a whole Town Portal page (1280 x 960) painted into Enroth's parchment, with its towns' places written to
assets/saltwatch_towns.json in the page's 640 x 480 units. Everything painted is a stand-in for a mod's own art.
"""
import json
import math
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ASSETS = ROOT / 'assets_dev'
MENUS = ASSETS / 'engine/hud_x2/menus'
BUTTONS = ROOT / 'level_generation/ui/obsidian_engine_handoff_20260928/engine/icons_x2'
FONTS = ROOT / 'level_generation/ui/menu_study_20260928/assets/fonts'
OUT = HERE / 'assets'

MENU_FILES = ['omenu_frame.png', 'omenu_seal.png', 'omenu_world_card.png', 'omenu_world_card_selected.png',
              'omenu_modal.png', 'omenu_button_quiet_default.png', 'omenu_button_quiet_hover.png',
              'omenu_button_small_default.png', 'omenu_button_small_hover.png', 'omenu_button_primary_default.png',
              'omenu_button_default.png', 'omenu_save_row.png', 'omenu_save_row_selected.png',
              'omenu_chevron_down.png', 'omenu_glyph_up.png', 'omenu_glyph_down.png']
GLOBES = {
    'enroth': MENUS / 'omenu_continent_enroth.png',
    'antagarich': MENUS / 'omenu_continent_antagarich.png',
    'jadame': MENUS / 'omenu_continent_jadame.png',
    'chedian': MENUS / 'omenu_continent_chedian.png',
    'xeen': ASSETS / 'worlds/xeen/ui/hud_x2/menus/omenu_continent_xeen.png',
}
BUTTON_FILES = ['obsidian_button_tab_normal.png', 'obsidian_button_tab_hover.png', 'obsidian_button_tab_selected.png',
                'obsidian_button_tab_pressed.png', 'obsidian_button_close_normal.png',
                'obsidian_button_close_hover.png']
FONT_FILES = ['Fondamento-Regular.ttf', 'fondamento-OFL.txt', 'openyamm_arrus_faithful.ttf',
              'openyamm_lucida_faithful.ttf']

# The sample continents: key, name, seed, land share, palette (sea, low land, high land, accent).
SAMPLES = [
    ('saltwatch_reach', 'Saltwatch Reach', 11, 0.46, ((52, 104, 140), (112, 142, 78), (176, 160, 112), (190, 70, 50))),
    ('frostmarch', 'Frostmarch', 23, 0.55, ((60, 96, 130), (214, 222, 228), (170, 176, 186), (120, 150, 190))),
    ('ember_isles', 'The Ember Isles', 37, 0.38, ((40, 70, 96), (92, 70, 58), (60, 44, 40), (232, 96, 36))),
    ('mirewood', 'Mirewood Vale', 41, 0.58, ((58, 92, 84), (70, 98, 58), (96, 112, 72), (150, 170, 80))),
    ('thornreach', 'Thornreach', 53, 0.5, ((48, 96, 132), (150, 128, 74), (120, 96, 60), (170, 60, 60))),
    ('duskholm', 'Duskholm', 67, 0.44, ((44, 60, 104), (86, 92, 120), (66, 62, 94), (170, 120, 200))),
    ('gullhaven', 'Gullhaven', 71, 0.36, ((60, 124, 160), (150, 170, 96), (200, 188, 140), (230, 200, 90))),
    ('stormspire', 'Stormspire Coast', 83, 0.48, ((54, 84, 110), (120, 128, 104), (150, 150, 150), (120, 180, 230))),
    ('verdant_deep', 'The Verdant Deep', 97, 0.62, ((40, 110, 120), (60, 130, 70), (90, 150, 80), (240, 220, 120))),
    ('cinderfall', 'Cinderfall', 101, 0.5, ((50, 60, 72), (120, 80, 60), (80, 60, 56), (240, 120, 60))),
    ('ravensmoor', 'Ravensmoor', 113, 0.54, ((52, 78, 96), (98, 104, 86), (70, 74, 70), (200, 200, 210))),
    ('glasswater', 'Glasswater Isles', 127, 0.34, ((70, 140, 170), (170, 180, 130), (210, 200, 170), (120, 220, 230))),
]


def jpeg(image, path, width=None, quality=86):
    image = image.convert('RGB')
    if width and image.width > width:
        image = image.resize((width, round(image.height * width / image.width)), Image.LANCZOS)
    image.save(path, 'JPEG', quality=quality, optimize=True, progressive=True)


def fbm(width, height, seed, octaves=6, base=4):
    """Fractal value noise in [0, 1], width x height."""
    rng = np.random.default_rng(seed)
    total = np.zeros((height, width), np.float32)
    amplitude, weight = 1.0, 0.0
    for octave in range(octaves):
        cells = base * (2 ** octave)
        grid = rng.random((cells + 1, cells + 1)).astype(np.float32)
        layer = Image.fromarray((grid * 255).astype(np.uint8)).resize((width, height), Image.BICUBIC)
        total += amplitude * np.asarray(layer, np.float32) / 255.0
        weight += amplitude
        amplitude *= 0.5
    total /= weight
    return (total - total.min()) / (total.max() - total.min() + 1e-6)


def land_field(width, height, seed, share):
    """Elevation in [0, 1] with sea below the share's quantile, falling off towards the edges."""
    noise = fbm(width, height, seed)
    ys, xs = np.mgrid[0:height, 0:width].astype(np.float32)
    dx = (xs / width - 0.5) / 0.5
    dy = (ys / height - 0.5) / 0.5
    falloff = np.clip(1.0 - (dx * dx + dy * dy) ** 0.9, 0, 1)
    field = noise * 0.75 + falloff * 0.55
    level = np.quantile(field, 1.0 - share)
    return field, level


def colour_map(field, level, palette, seed, parchment=False):
    """An RGB picture of the land field: sea, shallows, coast line, low and high land."""
    sea, low, high, _ = (np.array(c, np.float32) for c in palette)
    height, width = field.shape
    land = field >= level
    elevation = np.clip((field - level) / (field.max() - level + 1e-6), 0, 1)[..., None]
    depth = np.clip((level - field) / (level - field.min() + 1e-6), 0, 1)[..., None]
    grain = fbm(width, height, seed + 1000, octaves=5, base=16)[..., None]
    sea_rgb = sea * (1.15 - 0.45 * depth) + (grain - 0.5) * 18
    land_rgb = low * (1 - elevation) + high * elevation + (grain - 0.5) * 40
    if parchment:
        tint = np.array([206, 186, 140], np.float32)
        land_rgb = land_rgb * 0.6 + tint * 0.4 + (grain - 0.5) * 30
        sea_rgb = sea_rgb * 0.8 + tint * 0.2
    rgb = np.where(land[..., None], land_rgb, sea_rgb)
    shallow = (~land) & (field >= level - 0.035)
    rgb[shallow] = rgb[shallow] * 0.6 + np.array([150, 196, 206], np.float32) * 0.4
    image = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    mask = Image.fromarray((land * 255).astype(np.uint8))
    edge = mask.filter(ImageFilter.MaxFilter(3))
    outline = Image.fromarray(((np.asarray(edge) > 0) & ~land).astype(np.uint8) * 255)
    image.paste((58, 46, 32), mask=outline)
    return image, land, elevation[..., 0]


def emblem(key, name, seed, share, palette, frame, font_path):
    """A card picture: the Enroth card's gilt frame with a new globe in it."""
    size = frame.width
    radius = round(size * 190.0 / 444.0)
    field, level = land_field(2 * radius, 2 * radius, seed, share)
    globe, _, _ = colour_map(field, level, palette, seed)
    ys, xs = np.mgrid[0:2 * radius, 0:2 * radius].astype(np.float32)
    nx, ny = (xs - radius) / radius, (ys - radius) / radius
    inside = nx * nx + ny * ny <= 1.0
    light = np.clip(0.55 + 0.6 * (np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1)) - 0.35 * (nx + ny)), 0.25, 1.25)
    rgb = np.asarray(globe, np.float32) * light[..., None]
    sheen = np.exp(-(((nx + 0.38) ** 2 + (ny + 0.42) ** 2) / 0.05))[..., None] * 90
    rgb = np.clip(rgb + sheen, 0, 255).astype(np.uint8)
    alpha = Image.fromarray((inside * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    ball = Image.fromarray(rgb)
    draw = ImageDraw.Draw(ball)
    font = ImageFont.truetype(str(font_path), max(14, radius // 9))
    label = name.replace('The ', '')
    draw.text((radius * 1.05, radius * 0.62), label, font=font, fill=(250, 244, 226), anchor='mm',
              stroke_width=1, stroke_fill=(40, 34, 26))
    out = frame.convert('RGBA').copy()
    centre = size // 2
    out.paste(ball, (centre - radius, centre - radius), alpha)
    return out


def town_portal_page(seed, share, palette, base, font_path):
    """Saltwatch Reach's Town Portal page: a new map painted into Enroth's parchment, and its towns."""
    page = base.convert('RGB').copy()
    banner = page.crop((238, 94, 1038, 152))
    left, top, right, bottom = 112, 100, 1180, 892
    width, height = right - left, bottom - top
    field, level = land_field(width, height, seed, share)
    picture, land, elevation = colour_map(field, level, palette, seed, parchment=True)
    draw = ImageDraw.Draw(picture)
    rng = np.random.default_rng(seed + 7)
    # Mountains on the high land, woods on the middle land.
    for _ in range(2600):
        x, y = int(rng.integers(8, width - 8)), int(rng.integers(12, height - 4))
        e = elevation[y, x]
        if not land[y, x]:
            continue
        if e > 0.62 and rng.random() < 0.5:
            s = int(7 + 6 * e)
            draw.polygon([(x - s, y), (x, y - int(s * 1.5)), (x + s, y)], fill=(168, 160, 146), outline=(70, 60, 50))
            draw.polygon([(x, y - int(s * 1.5)), (x + s, y), (x + 1, y)], fill=(120, 110, 98))
        elif 0.22 < e < 0.55 and rng.random() < 0.35:
            r = int(rng.integers(3, 6))
            draw.ellipse([x - r, y - r, x + r, y + r], fill=(58, 84, 48), outline=(36, 52, 30))
    font = ImageFont.truetype(str(font_path), 30)
    small = ImageFont.truetype(str(font_path), 22)
    # Towns: near the asked places, on land by the sea where there is one.
    wanted = [('Saltwatch', 0.28, 0.62), ('Gullrest', 0.66, 0.30), ('Brinehold', 0.52, 0.52),
              ('Lanternhead', 0.80, 0.70), ("Wrecker's Cove", 0.20, 0.30)]
    towns = []
    land_points = np.argwhere(land & (elevation < 0.45))
    for name, fx, fy in wanted:
        target = np.array([fy * height, fx * width])
        y, x = land_points[np.argmin(((land_points - target) ** 2).sum(axis=1))]
        for ox, oy in ((-11, -4), (0, -8), (11, -3), (-6, 5), (6, 6), (-15, 7), (15, 7)):
            cx, cy = x + ox, y + oy
            draw.rectangle([cx - 5, cy, cx + 5, cy + 6], fill=(214, 196, 160), outline=(70, 50, 36))
            draw.polygon([(cx - 7, cy + 1), (cx, cy - 7), (cx + 7, cy + 1)], fill=(178, 46, 34), outline=(70, 26, 18))
        draw.text((x, y + 28), name, font=font, fill=(36, 26, 18), anchor='mm')
        rect = [(left + x - 62) / 2, (top + y - 34) / 2, 124 / 2, 92 / 2]
        towns.append({'name': name, 'rect': [round(v, 1) for v in rect]})
    draw.text((width * 0.5, height * 0.93), 'The Saltwater Sound', font=small, fill=(40, 70, 96), anchor='mm')
    # A soft, ragged edge into the old parchment.
    mask = Image.new('L', (width, height), 0)
    ImageDraw.Draw(mask).rounded_rectangle([14, 8, width - 22, height - 22], radius=60, fill=255)
    ragged = fbm(width, height, seed + 3, octaves=4, base=8)
    mask_arr = np.asarray(mask.filter(ImageFilter.GaussianBlur(18)), np.float32) / 255.0
    mask_arr = np.clip((mask_arr - 0.3 * (1 - ragged)) * 1.7, 0, 1)
    # Only over the old parchment: not over the dark cloth and wood round it.
    old = page.crop((left, top, right, bottom)).convert('L').filter(ImageFilter.GaussianBlur(24))
    on_parchment = Image.fromarray(((np.asarray(old) > 92) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(15))
    on_parchment = np.asarray(on_parchment.filter(ImageFilter.GaussianBlur(8)), np.float32) / 255.0
    interior = Image.new('L', (width, height), 0)
    ImageDraw.Draw(interior).rounded_rectangle([50, 60, width - 34, height - 56], radius=40, fill=255)
    interior = np.asarray(interior.filter(ImageFilter.GaussianBlur(20)), np.float32) / 255.0
    mask_arr = mask_arr * np.maximum(on_parchment, interior)
    # A burnt brown rim where the new map meets the old parchment.
    rim = np.clip(1.0 - np.abs(mask_arr - 0.5) * 2.0, 0, 1)[..., None]
    rgb = np.asarray(picture, np.float32)
    rgb = rgb * (1 - 0.45 * rim) + np.array([120, 84, 46], np.float32) * 0.45 * rim
    picture = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    page.paste(picture, (left, top), Image.fromarray((mask_arr * 255).astype(np.uint8)))
    page.paste(banner, (238, 94))
    return page, towns


def main():
    (OUT / 'fonts').mkdir(parents=True, exist_ok=True)
    (OUT / 'emblems').mkdir(parents=True, exist_ok=True)
    for name in MENU_FILES:
        shutil.copyfile(MENUS / name, OUT / name)
    jpeg(Image.open(MENUS / 'omenu_title_backdrop.png'), OUT / 'backdrop.jpg', 1672)
    for name in BUTTON_FILES:
        shutil.copyfile(BUTTONS / name, OUT / name)
    for name in FONT_FILES:
        shutil.copyfile(FONTS / name, OUT / 'fonts' / name)
    for key, path in GLOBES.items():
        Image.open(path).convert('RGBA').resize((222, 222), Image.LANCZOS).save(OUT / f'globe_{key}.png', optimize=True)
    jpeg(Image.open(ASSETS / 'engine/icons_x2/tpenroth.png'), OUT / 'tp_enroth.jpg')
    jpeg(Image.open(ASSETS / 'worlds/xeen/ui/gameplay/dimensional_travel/tpglobal5.png'), OUT / 'doors5.jpg')
    jpeg(Image.open(ASSETS / 'worlds/xeen/ui/gameplay/dimensional_travel/tpchedian5.png'), OUT / 'door_chedian5.jpg')
    frame = Image.open(MENUS / 'omenu_continent_enroth.png').convert('RGBA')
    font = FONTS / 'Fondamento-Regular.ttf'
    for key, name, seed, share, palette in SAMPLES:
        emblem(key, name, seed, share, palette, frame, font).resize((222, 222), Image.LANCZOS).save(OUT / 'emblems' / f'{key}.png', optimize=True)
    key, name, seed, share, palette = SAMPLES[0]
    page, towns = town_portal_page(seed, share, palette, Image.open(ASSETS / 'engine/icons_x2/tpenroth.png'), font)
    jpeg(page, OUT / 'tp_saltwatch_reach.jpg')
    (OUT / 'saltwatch_towns.json').write_text(json.dumps(towns, indent=1) + '\n')
    print('assets ready in', OUT)


if __name__ == '__main__':
    main()
