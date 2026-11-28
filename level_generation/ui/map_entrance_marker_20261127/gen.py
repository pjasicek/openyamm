#!/usr/bin/env python3
"""The dungeon-entrance glyph of the minimap and the journal map (lane MK, Hesper, 2026-11-27).

    python3 gen.py gen [--note TEXT]     one Codex image generation into raw/door_v<N>.png
    python3 gen.py finish [--version N]  key the magenta, crop, make the 24x24 x2 icons and the hover variant

The engine draws `map-entrance` on the minimap at 10 logical px and on the journal map at its own 12 logical px
(24x24 in engine/icons_x2, the x2 tier), `map-entrance-hover` while the journal pin is hovered or selected, beside the
journal's 20x20 `map-pin` notes. finished/ holds the 1:1 master, the two installs and a review sheet.
"""
import argparse
import json
import subprocess
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SLOT = REPO / 'level_generation/creatures/claude_shared/codex_slot.sh'
STATE = HERE / 'state.json'

PROMPT = """A single game UI map icon, front view, centred on a perfectly flat pure magenta (#FF00FF) background
that fills the whole canvas edge to edge (no gradient, no shadow on the background, no frame, no text).

The icon: a dungeon entrance door glyph for a dark-fantasy RPG map, in the style of the attached carved-obsidian
journal (dark obsidian stone, warm brass and old gold trim, soft ivory highlights) and beside the attached round map
pins. A round-topped stone archway seen straight on, its keystone at the top, with a thick bright brass-gold outline
around the whole arch silhouette; inside, a near-black doorway with a heavy wooden door left ajar showing a darker
gap, two iron bands across the door. Bold, simple, high-contrast shapes that still read as a door when shrunk to
24 x 24 pixels: one clear silhouette, a strong light rim, a dark centre, no thin details, no tiny ornaments.
The archway fills about 80 % of the canvas height and is horizontally centred, upright and symmetric.
"""

WORKER = """You are an image-generation worker. Do exactly this and nothing else:
1. Call the built-in image_gen tool ONCE using the attached image(s) as reference images and the IMAGE PROMPT below.
   Output size: 1024x1024 (square).
2. Copy the generated PNG file unchanged to {target}.
3. Reply with only the absolute path of the copied file.
Do not read other files, do not inspect, edit, resize or retry the result.

IMAGE PROMPT:
{prompt}
"""


def state():
    return json.loads(STATE.read_text()) if STATE.exists() else {}


def cmd_gen(args):
    data = state()
    version = len(data.get('door', [])) + 1
    target = HERE / 'raw' / f'door_v{version}.png'
    prompt = PROMPT + (f'\nCorrection for this attempt: {args.note}' if args.note else '')
    data.setdefault('door', []).append({'version': version, 'prompt': prompt})
    STATE.write_text(json.dumps(data, indent=1) + '\n')
    command = [str(SLOT), 'codex', 'exec', '--json', '-s', 'workspace-write', '-C', str(HERE), '--skip-git-repo-check',
               '-i', str(HERE / 'refs/journal_map.png'), '-i', str(HERE / 'refs/map_pins_x8.png')]
    started = time.time()
    with open(target.with_suffix('.log'), 'w') as log:
        code = subprocess.run(command, input=WORKER.format(prompt=prompt, target=target), text=True, stdout=log,
                              stderr=subprocess.STDOUT, timeout=1800).returncode
    print(f'door v{version}: {"ok" if code == 0 and target.exists() else "FAILED"} {round(time.time() - started)}s')


def key_magenta(image):
    """RGBA with the magenta background transparent: a hard-ish matte, and the edge pixels take the colour of the
    nearest solid pixel so no magenta or dark fringe survives the downsample."""
    rgb = np.asarray(image.convert('RGB'), float)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    # How magenta a pixel is: red and blue both above green.
    magenta = np.clip((np.minimum(r, b) - g) / 255.0, 0, 1)
    alpha = np.clip(1.0 - (magenta - 0.2) / 0.25, 0, 1)
    solid = alpha >= 0.99
    _, (iy, ix) = ndimage.distance_transform_edt(~solid, return_indices=True)
    fixed = rgb[iy, ix]
    return np.dstack([np.clip(fixed, 0, 255), alpha * 255]).astype(np.uint8)


def fit_square(rgba, margin):
    """The opaque part centred on a transparent square with a margin (a share of its larger side) round it."""
    ys, xs = np.nonzero(rgba[..., 3] > 24)
    top, bottom, left, right = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    side = int(max(bottom - top, right - left) * (1 + 2 * margin))
    canvas = Image.new('RGBA', (side, side), (0, 0, 0, 0))
    part = Image.fromarray(np.ascontiguousarray(rgba[top:bottom, left:right]), 'RGBA')
    canvas.alpha_composite(part, ((side - part.width) // 2, (side - part.height) // 2))
    return canvas


def shrink(master, size):
    """Premultiplied downsample (no dark fringes), then a light unsharp so the rim stays crisp."""
    arr = np.asarray(master, float) / 255.0
    premultiplied = np.dstack([arr[..., :3] * arr[..., 3:4], arr[..., 3]])
    small = Image.fromarray((premultiplied * 255).astype(np.uint8), 'RGBA').resize((size, size), Image.LANCZOS)
    out = np.asarray(small, float) / 255.0
    alpha = out[..., 3:4]
    rgb = np.where(alpha > 0.001, out[..., :3] / np.maximum(alpha, 0.001), 0)
    result = Image.fromarray((np.dstack([np.clip(rgb, 0, 1), alpha]) * 255).astype(np.uint8), 'RGBA')
    sharpened = result.filter(ImageFilter.UnsharpMask(radius=1, percent=60, threshold=2))
    # Faint edge pixels (under about 1/6 cover) would draw as a coloured haze: the icon keeps a clean edge.
    alpha_channel = np.asarray(result)[..., 3].copy()
    alpha_channel[alpha_channel < 44] = 0
    return Image.fromarray(np.dstack([np.asarray(sharpened)[..., :3], alpha_channel]), 'RGBA')


def hover_variant(master):
    """The lit state: warmer and brighter, with a soft gold halo round the silhouette (as map-pin2 stands out)."""
    arr = np.asarray(master, float)
    rgb = arr[..., :3]
    lit = np.clip(rgb * 1.25 + np.array([30, 18, 0]), 0, 255)
    alpha = arr[..., 3] / 255.0
    halo = np.asarray(Image.fromarray((alpha * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(master.width / 40)), float) / 255.0
    halo = np.clip(halo * 2.0, 0, 1) * (1 - alpha)
    gold = np.array([255, 214, 120], float)
    out_rgb = lit * alpha[..., None] + gold * halo[..., None]
    out_alpha = np.clip(alpha + halo * 0.85, 0, 1)
    out_rgb = np.where(out_alpha[..., None] > 0.001, out_rgb / np.maximum(out_alpha[..., None], 0.001), 0)
    return Image.fromarray(np.dstack([np.clip(out_rgb, 0, 255), out_alpha * 255]).astype(np.uint8), 'RGBA')


def cmd_finish(args):
    version = args.version or len(state()['door'])
    raw = Image.open(HERE / 'raw' / f'door_v{version}.png')
    master = fit_square(key_magenta(raw), 0.04)
    master.save(HERE / 'finished' / 'map-entrance_master.png')
    hover_variant(master).save(HERE / 'finished' / 'map-entrance-hover_master.png')
    install = HERE / 'install' / 'icons_x2'
    install.mkdir(parents=True, exist_ok=True)
    shrink(master, 24).save(install / 'map-entrance.png')
    shrink(hover_variant(master), 24).save(install / 'map-entrance-hover.png')
    # Review sheet: the master, both icons at 1x and 8x on the journal's dark field and on a map-green field.
    sheet = Image.new('RGBA', (900, 300), (22, 30, 26, 255))
    sheet.alpha_composite(master.resize((256, 256), Image.LANCZOS), (10, 22))
    x = 290
    for name in ('map-entrance.png', 'map-entrance-hover.png'):
        icon = Image.open(install / name)
        sheet.alpha_composite(icon.resize((192, 192), Image.NEAREST), (x, 22))
        for i, field in enumerate([(22, 30, 26, 255), (70, 110, 50, 255), (40, 70, 110, 255)]):
            tile = Image.new('RGBA', (40, 40), field)
            tile.alpha_composite(icon, (8, 8))
            sheet.alpha_composite(tile, (x + i * 48, 230))
        x += 300
    sheet.save(HERE / 'finished' / 'review_sheet.png')
    print('finished door', f'v{version}')


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = parser.add_subparsers(dest='command', required=True)
    gen = sub.add_parser('gen')
    gen.add_argument('--note')
    finish = sub.add_parser('finish')
    finish.add_argument('--version', type=int)
    args = parser.parse_args()
    {'gen': cmd_gen, 'finish': cmd_finish}[args.command](args)


if __name__ == '__main__':
    main()
