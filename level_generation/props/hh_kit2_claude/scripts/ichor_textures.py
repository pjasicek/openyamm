#!/usr/bin/env python3
"""Neutral (grey) tileable textures for the parts that take their colour from material factors.

  source/ichor_{base,emissive,normal}.png    marbled, slowly swirling ichor (wells, fount, pool, cask dregs)
  source/stream_{base,emissive,normal}.png   long streaks for the fount's falling streams (v runs along the fall)
  source/membrane_{base,emissive,normal}.png triangular cells with dark veins (the cask's membrane dome)

Base colour is a light grey the material's baseColorFactor tints; emission is a grey mask the emissiveFactor tints, so
one texture set serves every ichor colour (KHR_materials_variants or one overlay per colour).
Usage: ichor_textures.py"""
from pathlib import Path

import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parents[1] / 'source'
RNG = np.random.default_rng(20261125)


def noise(size, power, aspect=(1.0, 1.0)):
    """Tileable fractal noise from filtered white noise, scaled to 0..1."""
    white = RNG.standard_normal((size, size))
    fy = np.fft.fftfreq(size)[:, None] * aspect[0]
    fx = np.fft.fftfreq(size)[None, :] * aspect[1]
    radius = np.sqrt(fx * fx + fy * fy)
    radius[0, 0] = 1
    field = np.real(np.fft.ifft2(np.fft.fft2(white) / radius ** power))
    field -= field.min()
    return field / field.max()


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def normal_from_height(height, strength):
    gy, gx = np.gradient(height)
    # Tileable gradient: wrap the edges.
    gx[:, 0] = (height[:, 1] - height[:, -1]) / 2
    gx[:, -1] = (height[:, 0] - height[:, -2]) / 2
    gy[0] = (height[1] - height[-1]) / 2
    gy[-1] = (height[0] - height[-2]) / 2
    n = np.dstack([-gx * strength, gy * strength, np.ones_like(height)])
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n


def save(name, base, emissive, normal):
    OUT.mkdir(exist_ok=True)
    Image.fromarray((np.clip(base, 0, 1) * 255 + .5).astype(np.uint8), 'L').convert('RGB').save(OUT / f'{name}_base.png')
    Image.fromarray((np.clip(emissive, 0, 1) * 255 + .5).astype(np.uint8), 'L').convert('RGB').save(
        OUT / f'{name}_emissive.png')
    Image.fromarray(((normal + 1) * 127.5 + .5).astype(np.uint8), 'RGB').save(OUT / f'{name}_normal.png')
    print('TEXTURE', name, 'base mean', round(float(base.mean()), 3), 'emissive mean', round(float(emissive.mean()), 3))


def ichor(size=512):
    y, x = np.mgrid[0:size, 0:size] / size
    warp_a, warp_b, fine = noise(size, 1.7), noise(size, 1.9), noise(size, 1.2)
    phase = 2 * np.pi * (2 * x + y) + 9.0 * warp_a + 5.0 * warp_b
    second = 2 * np.pi * (x - 3 * y) + 6.0 * warp_b + 3.0 * fine
    bands = 0.5 + 0.5 * np.sin(phase)
    threads = (0.5 + 0.5 * np.sin(second)) ** 6
    swirl = np.clip(0.65 * bands ** 3 + 0.35 * threads, 0, 1)
    base = 0.34 + 0.38 * bands + 0.28 * swirl
    emissive = 0.12 + 0.88 * np.clip(swirl * (0.85 + 0.3 * fine), 0, 1)
    save('ichor', base, emissive, normal_from_height(0.7 * bands + 0.3 * threads, 5.0))


def stream(size=512):
    # Streaks along v (the fall); a little sideways wobble.
    streak = noise(size, 0.95, aspect=(1.0, 0.06))
    fine = noise(size, 1.0, aspect=(1.0, 0.25))
    base = 0.4 + 0.55 * smooth(streak, 0.2, 0.9)
    emissive = 0.3 + 0.7 * smooth(streak * (0.8 + 0.2 * fine), 0.15, 0.85)
    save('stream', base, emissive, normal_from_height(streak, 4.0))


def membrane(size=512, cells=6):
    # Jittered triangular lattice: every cell a facet of the dome's skin, veins along the borders.
    points = []
    for j in range(cells):
        for i in range(cells):
            jitter = RNG.uniform(-0.22, 0.22, 2)
            points.append(((i + 0.5 * (j % 2) + 0.5 + jitter[0]) / cells, (j + 0.5 + jitter[1]) / cells))
    points = np.array(points)
    y, x = np.mgrid[0:size, 0:size] / size
    first = np.full((size, size), 9.0)
    second = np.full((size, size), 9.0)
    for px, py in points:
        dx = np.abs(x - px)
        dy = np.abs(y - py)
        d = np.sqrt(np.minimum(dx, 1 - dx) ** 2 + np.minimum(dy, 1 - dy) ** 2)
        second = np.where(d < first, first, np.minimum(second, d))
        first = np.minimum(first, d)
    edge = (second - first) * cells
    vein = 1 - smooth(edge, 0.0, 0.07)
    fine = noise(size, 1.2)
    capillary = smooth(noise(size, 1.6), 0.7, 0.85) * 0.5
    glow = smooth(first * cells, 0.55, 0.0)
    base = (0.58 + 0.36 * glow + 0.06 * fine) * (1 - 0.75 * vein) * (1 - capillary * 0.4)
    emissive = (0.25 + 0.75 * glow * (0.8 + 0.2 * fine)) * (1 - 0.85 * vein) * (1 - capillary * 0.5)
    height = 1 - vein * 0.8 + 0.2 * glow
    save('membrane', base, emissive, normal_from_height(height, 5.0))


if __name__ == '__main__':
    ichor()
    stream()
    membrane()
