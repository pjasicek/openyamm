#!/usr/bin/env python3
"""Build MM6's x2 loading page and its four animation overlays, and preview the animation.

Inputs (see README.md): native/ (MM6's own loading.pcx = MMerge 6load1.pcx, womover, womover2, demover, demover2,
fireball), selected/6loading.png (the chosen x2 page: raw/page_b.png, Lanczos to 1280 x 960) and raw/<job>.png (the
Codex restorations of each state, a crop of the page with context).

Each overlay is the x2 page's own pixels over the overlay rectangle, replaced only where the native state differs
from the native page (dilated two native pixels, feathered) by the registered, colour-matched restoration. So the
patch cannot show a seam where the original state left the page unchanged.

    python3 -B level_generation/ui/mm6_loading_20261218/compose.py
writes selected/6womover.png ... 6demover2.png, review/steps.png (all 21 progress steps) and review/check.json.
"""

import json
import os

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))

# job: (overlay top-left in the native page, context crop box the restoration covers)
JOBS = {
    'womover': ((122, 151), (96, 126, 240, 234)),
    'womover2': ((122, 151), (96, 126, 240, 234)),
    'demover': ((449, 56), (425, 28, 596, 256)),
    'demover2': ((449, 56), (425, 28, 596, 256)),
}
DIFF_THRESHOLD = 12
DILATE_NATIVE = 2
FEATHER_SIGMA_X2 = 1.5

# The world.yml layers (MM6.exe 0x438e20): page units, steps.
LAYERS = [
    ('6womover', (122, 151), None, (0, 0)),
    ('6womover2', (122, 151), None, (1, 1)),
    ('fireball', (205 + 245 / 17, 173 + 10 / 17), (450, 183), (2, 18)),
    ('6demover', (449, 56), None, (19, 19)),
    ('6demover2', (449, 56), None, (20, 20)),
]


def rgb(path):
    return np.asarray(Image.open(path).convert('RGB')).astype(np.float32)


def edges(gray):
    smooth = ndimage.gaussian_filter(gray, 1.0)
    return np.hypot(ndimage.sobel(smooth, 0), ndimage.sobel(smooth, 1))


def register(raw_path, size, native_state):
    """Resize the return to the x2 crop size; pick the small shift/scale whose downsample best matches the native."""
    raw = Image.open(raw_path).convert('RGB')
    target_edges = edges(native_state.mean(2))
    width, height = size
    best = None
    for scale in (0.98, 0.99, 1.0, 1.01, 1.02):
        big = raw.resize((int(round(width * scale)), int(round(height * scale))), Image.LANCZOS)
        for dx in range(-4, 5, 2):
            for dy in range(-4, 5, 2):
                x0 = (big.width - width) // 2 + dx
                y0 = (big.height - height) // 2 + dy
                canvas = Image.new('RGB', (width, height))
                canvas.paste(big, (-x0, -y0))
                small = np.asarray(canvas.resize((width // 2, height // 2), Image.LANCZOS)).astype(np.float32)
                inner = (slice(6, -6), slice(6, -6))
                score = np.corrcoef(edges(small.mean(2))[inner].ravel(), target_edges[inner].ravel())[0, 1]
                if best is None or score > best[0]:
                    best = (score, scale, dx, dy, np.asarray(canvas).astype(np.float32))
    return best


def main():
    native_page = rgb(os.path.join(HERE, 'native', '6load1.png'))
    page = rgb(os.path.join(HERE, 'selected', '6loading.png'))
    os.makedirs(os.path.join(HERE, 'review'), exist_ok=True)
    report = {}
    for job, ((ox, oy), box) in JOBS.items():
        overlay = rgb(os.path.join(HERE, 'native', job + '.png'))
        oh, ow, _ = overlay.shape
        state = native_page.copy()
        state[oy:oy + oh, ox:ox + ow] = overlay
        bx0, by0, bx1, by1 = box
        native_state = state[by0:by1, bx0:bx1]
        score, scale, dx, dy, generated = register(
            os.path.join(HERE, 'raw', job + '.png'), (2 * (bx1 - bx0), 2 * (by1 - by0)), native_state)

        # The changed pixels, in the overlay rectangle, from the native pair.
        changed = np.abs(overlay - native_page[oy:oy + oh, ox:ox + ow]).sum(2) > DIFF_THRESHOLD
        changed = ndimage.binary_closing(changed, iterations=1)
        changed = ndimage.binary_dilation(changed, iterations=DILATE_NATIVE)
        mask = np.kron(changed.astype(np.float32), np.ones((2, 2), np.float32))
        mask = np.clip(ndimage.gaussian_filter(mask, FEATHER_SIGMA_X2) * 1.5, 0.0, 1.0)

        # The restoration over the overlay rectangle, colour-matched to the page on the unchanged pixels.
        rx, ry = 2 * (ox - bx0), 2 * (oy - by0)
        patch = generated[ry:ry + 2 * oh, rx:rx + 2 * ow]
        base = page[2 * oy:2 * (oy + oh), 2 * ox:2 * (ox + ow)]
        steady = mask < 0.01
        for channel in range(3):
            a, b = np.polyfit(patch[..., channel][steady], base[..., channel][steady], 1)
            patch[..., channel] = patch[..., channel] * a + b
        result = base * (1.0 - mask[..., None]) + patch * mask[..., None]
        result = np.clip(result + 0.5, 0, 255).astype(np.uint8)
        name = '6' + job
        Image.fromarray(result).save(os.path.join(HERE, 'selected', name + '.png'))

        down = np.asarray(Image.fromarray(result).resize((ow, oh), Image.LANCZOS)).astype(np.float32)
        report[name] = {
            'size': [2 * ow, 2 * oh],
            'registration': {'edge_corr': round(float(score), 4), 'scale': scale, 'dx': dx, 'dy': dy},
            'changed_fraction': round(float(changed.mean()), 3),
            'mean_abs_error_vs_native_in_changed': round(float(np.abs(down - overlay)[changed].mean()), 2),
            'unchanged_pixels_equal_page': bool(np.array_equal(result[mask == 0], np.clip(base + 0.5, 0, 255)
                                                              .astype(np.uint8)[mask == 0])),
        }
        print(name, report[name])

    with open(os.path.join(HERE, 'review', 'check.json'), 'w') as handle:
        json.dump(report, handle, indent=2)
    preview_steps(page)


def preview_steps(page):
    """All 21 progress steps as LoadingOverlayScreen draws them, at x2."""
    images = {name: Image.open(os.path.join(HERE, 'selected', name + '.png')).convert('RGBA')
              for name, _, _, _ in LAYERS if name != 'fireball'}
    images['fireball'] = Image.open(os.path.join(ROOT, 'assets_dev/engine/icons_x2/fireball.png')).convert('RGBA')
    base = Image.fromarray(page.astype(np.uint8)).convert('RGBA')
    frames = []
    for step in range(21):
        frame = base.copy()
        for name, (x, y), to, (first, last) in LAYERS:
            if not first <= step <= last:
                continue
            travel = (step - first) / (last - first) if to else 0.0
            tx, ty = to if to else (x, y)
            px, py = x + (tx - x) * travel, y + (ty - y) * travel
            frame.alpha_composite(images[name], (int(round(px * 2)), int(round(py * 2))))
        frames.append(frame)
    thumbs = [frame.resize((320, 240), Image.LANCZOS) for frame in frames]
    sheet = Image.new('RGB', (320 * 7, 240 * 3))
    for index, thumb in enumerate(thumbs):
        sheet.paste(thumb, ((index % 7) * 320, (index // 7) * 240))
    sheet.save(os.path.join(HERE, 'review', 'steps.png'))
    for step in (0, 1, 10, 19, 20):
        frames[step].convert('RGB').save(os.path.join(HERE, 'review', f'step{step:02d}.png'))
    frames[0].convert('RGB').save(os.path.join(HERE, 'review', 'steps.gif'), save_all=True,
                                  append_images=[frame.convert('RGB') for frame in frames[1:]], duration=150, loop=0)


if __name__ == '__main__':
    main()
