#!/usr/bin/env python3
"""Build MM6-MM9's loading pages at 1920 x 1440 and their animation layers, and preview the animations.

    python3 -B level_generation/ui/loading_hires_20261218/build.py [pages] [layers] [preview]

pages:   every page from its best restored source (README.md, "Sources"): Real-ESRGAN x4plus, Lanczos down to
         1920 x 1440, blended with a plain Lanczos resize of the same source (ESRGAN alone over-sharpens painted
         rock and foliage). Writes selected/<page>.png. ESRGAN returns are cached in raw/esr/.
layers:  MM6's four overlay states at 3x, rebuilt from the Codex returns of level_generation/ui/mm6_loading_20261218
         (raw/<job>.png) over the new page, as compose.py did at 2x; MM6's fireball at 3x from the restored x2
         fireball; MM9's boat from raw/codex/boat.png, keyed and scaled to the page's 2.4x. Writes selected/*.png
         and review/check.json.
preview: all 21 progress steps of MM6's and MM9's pages as LoadingOverlayScreen draws them: review/*_steps.png,
         *_steps.gif, *_stepNN.png.
"""

import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
MM6 = os.path.join(ROOT, 'level_generation/ui/mm6_loading_20261218')
ACCEPTED = os.path.join(ROOT, 'level_generation/ui/hud_inventory/spill_acceptance_20260927/accepted/engine/icons_x2')
ESRGAN = os.path.join(ROOT, 'tools/upscaling/realesrgan-ncnn-vulkan')
MODELS = os.path.join(ROOT, 'tools/upscaling/models')
SIZE = (1920, 1440)

# page: (source image, sha256 prefix of the source, ESRGAN weight in the blend)
PAGES = {
    'loading_mm6': (os.path.join(MM6, 'raw/page_b.png'), None, 0.75),
    'loading_mm9': (os.path.join(HERE, 'native/9loadingbg.png'), None, 0.8),
    'loading_mm7_1': (os.path.join(MM6, 'out/7load1.png'), None, 0.6),
}
for index in range(2, 6):
    PAGES[f'loading_mm7_{index}'] = (os.path.join(ACCEPTED, f'7load{index}.png'), None, 0.6)
for index in range(1, 6):
    PAGES[f'loading{index}'] = (os.path.join(HERE, f'sources/loading{index}.png'), None, 0.6)

# MM6 overlay jobs: (native overlay top-left, context crop box of the Codex return), as in mm6_loading compose.py.
MM6_JOBS = {
    'womover': ('loading_mm6_wom1', (122, 151), (96, 126, 240, 234)),
    'womover2': ('loading_mm6_wom2', (122, 151), (96, 126, 240, 234)),
    'demover': ('loading_mm6_dem1', (449, 56), (425, 28, 596, 256)),
    'demover2': ('loading_mm6_dem2', (449, 56), (425, 28, 596, 256)),
}
DIFF_THRESHOLD = 12
DILATE_NATIVE = 2
FEATHER_SIGMA = 2.25

# MM9's boat strip in its 800 x 600 page (ART/LOADSCREEN/LOADINGCOORDS.txt): "Boat Space 298x 346y 209x36".
MM9_STRIP = (298, 346, 209, 36)
MM9_BOAT = (44, 36)
MM9_SCALE = SIZE[0] / 800

# The world.yml layers (640 x 480 units): name, at, to, steps.
LAYERS = {
    'loading_mm6': [
        ('loading_mm6_wom1', (122, 151), None, (0, 0)),
        ('loading_mm6_wom2', (122, 151), None, (1, 1)),
        ('loading_mm6_fireball', (205 + 245 / 17, 173 + 10 / 17), (450, 183), (2, 18)),
        ('loading_mm6_dem1', (449, 56), None, (19, 19)),
        ('loading_mm6_dem2', (449, 56), None, (20, 20)),
    ],
    'loading_mm9': [
        ('loading_mm9_boat', (MM9_STRIP[0] * 0.8, MM9_STRIP[1] * 0.8),
         ((MM9_STRIP[0] + MM9_STRIP[2] - MM9_BOAT[0]) * 0.8, MM9_STRIP[1] * 0.8), (0, 20)),
    ],
}


def rgb(path):
    return np.asarray(Image.open(path).convert('RGB')).astype(np.float32)


def esrgan(source, name):
    out = os.path.join(HERE, 'raw/esr', name + '_x4plus.png')
    if not os.path.isfile(out):
        os.makedirs(os.path.dirname(out), exist_ok=True)
        subprocess.run([ESRGAN, '-i', source, '-o', out, '-n', 'realesrgan-x4plus', '-m', MODELS], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)
    return Image.open(out).convert('RGB')


def build_pages():
    os.makedirs(os.path.join(HERE, 'selected'), exist_ok=True)
    for name, (source, _, weight) in PAGES.items():
        plain = Image.open(source).convert('RGB').resize(SIZE, Image.LANCZOS)
        sharp = esrgan(source, name).resize(SIZE, Image.LANCZOS)
        Image.blend(plain, sharp, weight).save(os.path.join(HERE, 'selected', name + '.png'), optimize=True)
        print(name, 'from', os.path.relpath(source, ROOT), 'weight', weight, flush=True)


def edges(gray):
    smooth = ndimage.gaussian_filter(gray, 1.0)
    return np.hypot(ndimage.sobel(smooth, 0), ndimage.sobel(smooth, 1))


def register(raw_path, size, native_state, factor):
    """Resize the return to the crop at `factor`; pick the small shift/scale whose downsample best matches."""
    raw = Image.open(raw_path).convert('RGB')
    target_edges = edges(native_state.mean(2))
    width, height = size
    best = None
    for scale in (0.98, 0.99, 1.0, 1.01, 1.02):
        big = raw.resize((int(round(width * scale)), int(round(height * scale))), Image.LANCZOS)
        for dx in range(-6, 7, 3):
            for dy in range(-6, 7, 3):
                x0 = (big.width - width) // 2 + dx
                y0 = (big.height - height) // 2 + dy
                canvas = Image.new('RGB', (width, height))
                canvas.paste(big, (-x0, -y0))
                small = np.asarray(canvas.resize((width // factor, height // factor), Image.LANCZOS))
                inner = (slice(6, -6), slice(6, -6))
                score = np.corrcoef(edges(small.astype(np.float32).mean(2))[inner].ravel(),
                                    target_edges[inner].ravel())[0, 1]
                if best is None or score > best[0]:
                    best = (score, scale, dx, dy, np.asarray(canvas).astype(np.float32))
    return best


def even(value):
    return value + (value & 1)


def build_mm6_layers(report):
    factor = 3
    native_page = rgb(os.path.join(MM6, 'native/6load1.png'))
    page = rgb(os.path.join(HERE, 'selected/loading_mm6.png'))
    for job, (name, (ox, oy), box) in MM6_JOBS.items():
        overlay = rgb(os.path.join(MM6, 'native', job + '.png'))
        oh, ow, _ = overlay.shape
        state = native_page.copy()
        state[oy:oy + oh, ox:ox + ow] = overlay
        bx0, by0, bx1, by1 = box
        score, scale, dx, dy, generated = register(
            os.path.join(MM6, 'raw', job + '.png'), (factor * (bx1 - bx0), factor * (by1 - by0)),
            state[by0:by1, bx0:bx1], factor)

        # Even sides (the icon tier halves them); the padding is the page's own pixels.
        width, height = even(factor * ow), even(factor * oh)
        changed = np.abs(overlay - native_page[oy:oy + oh, ox:ox + ow]).sum(2) > DIFF_THRESHOLD
        changed = ndimage.binary_closing(changed, iterations=1)
        changed = ndimage.binary_dilation(changed, iterations=DILATE_NATIVE)
        mask = np.zeros((height, width), np.float32)
        mask[:factor * oh, :factor * ow] = np.kron(changed.astype(np.float32), np.ones((factor, factor), np.float32))
        mask = np.clip(ndimage.gaussian_filter(mask, FEATHER_SIGMA) * 1.5, 0.0, 1.0)

        rx, ry = factor * (ox - bx0), factor * (oy - by0)
        patch = generated[ry:ry + height, rx:rx + width]
        base = page[factor * oy:factor * oy + height, factor * ox:factor * ox + width]
        steady = mask < 0.01
        for channel in range(3):
            a, b = np.polyfit(patch[..., channel][steady], base[..., channel][steady], 1)
            patch[..., channel] = patch[..., channel] * a + b
        result = np.clip(base * (1.0 - mask[..., None]) + patch * mask[..., None] + 0.5, 0, 255).astype(np.uint8)
        Image.fromarray(result).save(os.path.join(HERE, 'selected', name + '.png'), optimize=True)

        down = np.asarray(Image.fromarray(result[:factor * oh, :factor * ow]).resize((ow, oh), Image.LANCZOS))
        report[name] = {
            'size': [width, height],
            'registration': {'edge_corr': round(float(score), 4), 'scale': scale, 'dx': dx, 'dy': dy},
            'mean_abs_error_vs_native_in_changed': round(float(np.abs(down - overlay)[changed].mean()), 2),
            'unchanged_pixels_equal_page': bool(np.array_equal(
                result[mask == 0], np.clip(base + 0.5, 0, 255).astype(np.uint8)[mask == 0])),
        }
        print(name, report[name], flush=True)

    # The fireball: the restored x2 icon at 1.5x, premultiplied so its glow keeps its colour; even sides.
    fire = np.asarray(Image.open(os.path.join(ROOT, 'assets_dev/engine/icons_x2/fireball.png')).convert('RGBA'))
    fire = fire.astype(np.float32) / 255.0
    premultiplied = np.concatenate([fire[..., :3] * fire[..., 3:], fire[..., 3:]], axis=2)
    width, height = 87, 48
    channels = [np.asarray(Image.fromarray((premultiplied[..., c] * 255).astype(np.uint8)).resize(
        (width, height), Image.LANCZOS)).astype(np.float32) / 255.0 for c in range(4)]
    alpha = np.clip(channels[3], 0, 1)
    colour = np.stack([np.where(alpha > 1e-3, channels[c] / np.maximum(alpha, 1e-3), 0) for c in range(3)], 2)
    out = np.zeros((height, even(width), 4), np.uint8)
    out[:, :width, :3] = np.clip(colour * 255 + 0.5, 0, 255)
    out[:, :width, 3] = np.clip(alpha * 255 + 0.5, 0, 255)
    Image.fromarray(out).save(os.path.join(HERE, 'selected', 'loading_mm6_fireball.png'), optimize=True)
    report['loading_mm6_fireball'] = {'size': [even(width), height], 'from': 'assets_dev/engine/icons_x2/fireball.png'}


def build_mm9_boat(report):
    """Key the Codex return's flat magenta out (soft edge, despill), cut the padded native framing back to 44 x 36
    and scale to the page's 2.4x."""
    raw = Image.open(os.path.join(HERE, 'raw/codex/boat.png')).convert('RGB')
    # The return frames the 48 x 36 padded native; drop the two padding columns on each side.
    unit = 24
    big = np.asarray(raw.resize((48 * unit, 36 * unit), Image.LANCZOS)).astype(np.float32)[:, 2 * unit:46 * unit]
    key = np.array([255.0, 0.0, 255.0])
    distance = np.sqrt(((big - key) ** 2).sum(2))
    alpha = np.clip((distance - 40.0) / 100.0, 0.0, 1.0)
    # Only the ship and its soft edge: specks in the background go.
    solid = ndimage.binary_dilation(ndimage.binary_opening(alpha > 0.5, iterations=2), iterations=4)
    alpha *= solid
    # Unmix the edge from the magenta it was painted over.
    soft = alpha > 0.02
    big[soft] = (big[soft] - (1.0 - alpha[soft])[:, None] * key) / alpha[soft][:, None]
    rgba = np.dstack([np.clip(big, 0, 255), alpha * 255.0]).astype(np.uint8)
    width, height = even(int(round(MM9_BOAT[0] * MM9_SCALE))), even(int(round(MM9_BOAT[1] * MM9_SCALE)))
    premultiplied = rgba.astype(np.float32) / 255.0
    premultiplied[..., :3] *= premultiplied[..., 3:]
    channels = [np.asarray(Image.fromarray((premultiplied[..., c] * 255).astype(np.uint8)).resize(
        (width, height), Image.LANCZOS)).astype(np.float32) / 255.0 for c in range(4)]
    a = np.clip(channels[3], 0, 1)
    colour = np.stack([np.where(a > 1e-3, channels[c] / np.maximum(a, 1e-3), 0) for c in range(3)], 2)
    out = np.dstack([np.clip(colour * 255 + 0.5, 0, 255), np.clip(a * 255 + 0.5, 0, 255)]).astype(np.uint8)
    Image.fromarray(out).save(os.path.join(HERE, 'selected', 'loading_mm9_boat.png'), optimize=True)

    native = np.asarray(Image.open(os.path.join(HERE, 'native/9loadboat_right.png')).convert('RGB')).astype(float)
    native_alpha = ~(native == [0, 255, 255]).all(2)
    down = np.asarray(Image.fromarray(out).resize(MM9_BOAT, Image.LANCZOS)).astype(float)
    report['loading_mm9_boat'] = {
        'size': [width, height],
        'alpha_iou_vs_native': round(float(((down[..., 3] > 127) & native_alpha).sum()
                                           / ((down[..., 3] > 127) | native_alpha).sum()), 3),
        'mean_abs_error_vs_native_on_ship': round(float(np.abs(down[..., :3] - native)[native_alpha].mean()), 2),
    }
    print('loading_mm9_boat', report['loading_mm9_boat'], flush=True)


def preview(page_name):
    page = Image.open(os.path.join(HERE, 'selected', page_name + '.png')).convert('RGBA')
    scale = page.width / 640.0
    images = {name: Image.open(os.path.join(HERE, 'selected', name + '.png')).convert('RGBA')
              for name, _, _, _ in LAYERS[page_name]}
    frames = []
    for step in range(21):
        frame = page.copy()
        for name, (x, y), to, (first, last) in LAYERS[page_name]:
            if not first <= step <= last:
                continue
            travel = (step - first) / (last - first) if to else 0.0
            tx, ty = to if to else (x, y)
            frame.alpha_composite(images[name], (int(round((x + (tx - x) * travel) * scale)),
                                                 int(round((y + (ty - y) * travel) * scale))))
        frames.append(frame.convert('RGB'))
    sheet = Image.new('RGB', (320 * 7, 240 * 3))
    for index, frame in enumerate(frames):
        sheet.paste(frame.resize((320, 240), Image.LANCZOS), ((index % 7) * 320, (index // 7) * 240))
    review = os.path.join(HERE, 'review')
    sheet.save(os.path.join(review, page_name + '_steps.png'))
    for step in (0, 1, 10, 19, 20):
        frames[step].save(os.path.join(review, f'{page_name}_step{step:02d}.png'))
    small = [frame.resize((960, 720), Image.LANCZOS) for frame in frames]
    small[0].save(os.path.join(review, page_name + '_steps.gif'), save_all=True, append_images=small[1:],
                  duration=150, loop=0)


def main():
    stages = sys.argv[1:] or ['pages', 'layers', 'preview']
    os.makedirs(os.path.join(HERE, 'review'), exist_ok=True)
    if 'pages' in stages:
        build_pages()
    if 'layers' in stages:
        report = {}
        build_mm6_layers(report)
        if os.path.isfile(os.path.join(HERE, 'raw/codex/boat.png')):
            build_mm9_boat(report)
        with open(os.path.join(HERE, 'review/check.json'), 'w') as handle:
            json.dump(report, handle, indent=2)
    if 'preview' in stages:
        preview('loading_mm6')
        if os.path.isfile(os.path.join(HERE, 'selected/loading_mm9_boat.png')):
            preview('loading_mm9')


if __name__ == '__main__':
    main()
