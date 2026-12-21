"""girla's 56 portrait frames with the younger skin of variant 1 (the user, 2026-12-21).

usage: python face_frames.py <out dir> [frame ...]

Repainting every frame with Qwen lost expressions (a blink opened, tears went), so only frame 01 was retouched
(work/girla_face/master.png). From the pair frame 01 -> master a colour mapping is learned; every frame gets it on the
skin of face and neck, after an edge-preserving smoothing that takes blotches and fine lines but keeps eyes, mouth and
the folds of an expression. What the retouch changed beyond that (softer light on cheeks and under the eyes) goes to
the frames that show the same head as frame 01, where they equal it. Eyes, teeth, hair, headband, earrings and
alpha stay as they are; the frames are the originals of commit 678e238950, so the script can be run
again after installing.
"""
import io
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

COMMIT = '678e238950'
STONE = 12
TONE = {8: 0.0, 9: 0.35, 11: 0.8, 54: 0.5}  # poisoned, wounded, bruised and flushed keep (part of) their colour
LIPS = 0.6  # the original's share; its exact pixels look purple beside the lighter skin
SMOOTH = {8: 0.6, 9: 0.35, 11: 0.5}


def frame(i):
    blob = subprocess.run(['git', 'show', f'{COMMIT}:assets_dev/engine/icons_x2/girla{i:02}.png'],
                          capture_output=True, check=True).stdout
    return np.asarray(Image.open(io.BytesIO(blob)).convert('RGBA')).astype(float)


def largest(mask):
    labels, count = ndimage.label(mask)
    return labels == 1 + np.argmax(ndimage.sum(mask, labels, range(1, count + 1))) if count else mask


def face_mask(rgba):
    """Face and neck as one closed region, and the forehead over the headband (hair is yellower)."""
    r, g, b = (ndimage.gaussian_filter(rgba[..., c], 1.2) for c in range(3))
    yellow, light, chroma = (g - b) / (r - b + 8), (r + g + b) / 3, r - b
    solid = rgba[..., 3] > 200
    core = largest(ndimage.binary_opening(solid & (yellow < 0.42) & (chroma > 25) & (light > 70), iterations=5))
    limit = np.median(yellow[core]) + 0.10
    skin = solid & (yellow < limit) & (chroma > 18) & (light > 50)
    skin = largest(ndimage.binary_opening(skin, iterations=3))
    closed = ndimage.binary_closing(np.pad(skin, 14, mode='edge'), iterations=9)[14:-14, 14:-14]
    hair = ndimage.binary_opening(closed & ~skin & (yellow > limit + 0.08) & (light > 95), iterations=2)
    face = ndimage.binary_fill_holes(ndimage.binary_opening(closed & ~hair, iterations=3))
    # The strip of forehead between headband and hair.
    above = np.zeros((33, 5), bool)
    above[16:] = True
    strip = solid & ~face & (yellow < limit - 0.03) & (chroma > 40) & (light > 100)
    strip &= ndimage.binary_dilation(face, above[::-1])
    return face | ndimage.binary_opening(strip, iterations=1)


def features(rgba, mask):
    """What keeps the original's pixels: eyes and teeth (paler than skin) fully, lips (bluer than skin) by LIPS."""
    r, g, b = (ndimage.gaussian_filter(rgba[..., c], 0.5) for c in range(3))
    light, pink, chroma = (r + g + b) / 3, (b - g) / (r + g + b + 1), (r - b) / np.maximum(r, 1)
    inner = ndimage.binary_erosion(mask, iterations=3)
    red = (r - g) / (r + g + b + 1)
    lips = inner & (pink > np.median(pink[inner]) + 0.036) & (red > np.median(red[inner]) + 0.02)  # no bruises
    lips = largest(ndimage.binary_opening(lips, iterations=1))
    if lips.sum() < 60:
        lips[:] = False
    mouth = ndimage.binary_fill_holes(ndimage.binary_closing(lips, iterations=4))
    # The eyeball only: the whites, and the iris between them; lids and brows belong to the skin.
    white = inner & ~mouth & (chroma < np.median(chroma[inner]) - 0.14) & (light > 55)
    labels, count = ndimage.label(ndimage.binary_dilation(white, iterations=1))
    near = ndimage.binary_dilation(inner & (light < 70), iterations=2)
    eyes = np.zeros_like(white)
    for n in range(1, count + 1):
        blob = white & (labels == n)
        if blob.sum() > 2 and (near & blob).sum() > 0.5 * blob.sum():
            eyes |= blob
    eyes = ndimage.binary_fill_holes(ndimage.binary_closing(eyes, np.ones((3, 11), bool)))
    teeth = mouth & (chroma < np.median(chroma[inner]) - 0.14)
    mouth = ndimage.binary_dilation(mouth) * np.where(teeth, 1.0, LIPS)
    eyes, mouth = (ndimage.gaussian_filter(v.astype(float), 0.7) for v in (eyes, mouth))
    return np.maximum(eyes, mouth)


def soft(mask, rgba):
    """Soft border inside the mask; at the picture's rim the mask goes on to the edge."""
    grown = mask | (ndimage.binary_dilation(mask, iterations=4) & (rgba[..., 3] <= 200))
    return ndimage.gaussian_filter(ndimage.binary_erosion(grown, iterations=1, border_value=1).astype(float), 1.0)


def smoothed(rgb, mask, radius=4, eps=11.0):
    """Guided filter with the picture's own lightness as guide, over the masked pixels only."""
    size = 2 * radius + 1
    weight = np.maximum(ndimage.uniform_filter(mask.astype(float), size), 1e-3)

    def mean(v):
        return ndimage.uniform_filter(v * mask, size) / weight
    guide = rgb @ np.array([0.3, 0.59, 0.11])
    centre = mean(guide)
    variance = mean(guide * guide) - centre ** 2
    out = np.empty_like(rgb)
    for c in range(3):
        slope = (mean(guide * rgb[..., c]) - centre * mean(rgb[..., c])) / (variance + eps ** 2)
        offset = mean(rgb[..., c]) - slope * centre
        out[..., c] = mean(slope) * guide + mean(offset)
    return out


def terms(rgb):
    r, g, b = (rgb[..., c].reshape(-1) / 255 for c in range(3))
    return np.stack([r, g, b, r * r, g * g, b * b, r * g, g * b, r * b, np.ones_like(r)], 1)


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    wanted = [int(v) for v in sys.argv[2:]] or range(1, 57)
    base = frame(1)
    master = np.asarray(Image.open('work/girla_face/master.png').convert('RGB').resize((118, 158), Image.LANCZOS))
    master = master.astype(float)
    base_mask = face_mask(base)
    base_smooth = smoothed(base[..., :3], base_mask)
    inner = ndimage.binary_erosion(base_mask, iterations=2)
    # Fit on blurred pictures: the retouch is not aligned to the pixel at eyes and mouth.
    blur = [np.stack([ndimage.gaussian_filter(v[..., c], 1.5) for c in range(3)], 2) for v in (base_smooth, master)]
    a, b = terms(blur[0])[inner.reshape(-1)], blur[1][inner]
    fit = np.linalg.solve(a.T @ a + 0.02 * np.eye(a.shape[1]), a.T @ b)
    tone = np.median(base_smooth[inner], 0)

    def skin_share(rgb):
        # Teeth, eyes, lashes and bruises are no skin: the mapping has not seen them, they stay as they are.
        light = rgb.mean(2)
        chroma = (rgb[..., 0] - rgb[..., 2]) / np.maximum(rgb[..., 0], 1)
        skin = np.clip((chroma - 0.14) / 0.14, 0, 1) * np.clip((light - 50) / 45, 0, 1)
        return ndimage.gaussian_filter(skin, 0.6)[..., None]

    def mapped(rgb):
        skin = skin_share(rgb)
        return (terms(np.clip(rgb, 0, 255)) @ fit).reshape(rgb.shape) * skin + rgb * (1 - skin)
    rest = master - mapped(base_smooth)
    for i in wanted:
        own = frame(i)
        result = own.copy()
        if i != STONE:
            mask = face_mask(frame(10) if i == 8 else own)
            weight = (soft(mask, own) * (1 - features(own, mask)))[..., None]
            even = smoothed(own[..., :3], mask)
            strength, amount = TONE.get(i, 1.0), SMOOTH.get(i, 0.85)
            even = own[..., :3] * (1 - amount) + even * amount
            new = even
            if strength:
                gain = (tone / np.median(even[ndimage.binary_erosion(mask, iterations=2)], 0)) ** 0.7
                new = mapped(even * gain)
                moved = np.abs(own[..., :3] - base[..., :3]).max(2)
                same = np.clip((30 - ndimage.gaussian_filter(ndimage.maximum_filter(moved, 3), 2)) / 14, 0, 1)
                new = new + rest * ndimage.gaussian_filter(same, 1.5)[..., None] * skin_share(even * gain)
                new = even * (1 - strength) + new * strength
            result[..., :3] = own[..., :3] * (1 - weight) + new * weight
        Image.fromarray(np.clip(np.round(result), 0, 255).astype(np.uint8), 'RGBA').save(out / f'girla{i:02}.png')


if __name__ == '__main__':
    main()
