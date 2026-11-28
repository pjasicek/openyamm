#!/usr/bin/env python3
"""The Ancient gate's lightning vortex (lane PG; the Hesper loading screen hh_load_cinder: a crackling white-blue
vortex filling the bone ring, its inner rim a band of white light, the land seen through it).

A 4 x 4 flipbook of 512 px frames (work/hh_web_gate/vortex_atlas.png), drawn for an additive card: RGB is the hue at
full strength, alpha the intensity, so the engine adds hue x alpha and everything dark is clear. Each frame holds
  - the rim: a thin white-blue band at the oval's edge (radius 0.47 of the frame) and its halo, flickering;
  - lightning: jagged bolts running along the rim and forking inward, each living 2 to 4 frames, re-jagged each frame;
  - a faint turning swirl of blue haze inside (four arms of periodic noise; one quarter turn per loop, so it loops).
The card's texture coordinates cover one frame, the frame's circle stretched onto the ring's oval opening.
Usage: web_gate_vortex.py [--frames 16] [--size 512] [--seed 7]"""
import argparse
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[1]
OUT = PROJECT / 'work' / 'hh_web_gate'
RIM = 0.47           # the frame's circle that the ring's opening maps to (radius in frame units)
WHITE = np.array([1.0, 1.0, 1.0])
ICE = np.array([0.62, 0.84, 1.0])
BLUE = np.array([0.22, 0.48, 1.0])


def periodic_noise(rng, period, wavelength):
    spectrum = np.fft.fft2(rng.standard_normal((period, period)))
    f = np.fft.fftfreq(period)
    radius = np.hypot(*np.meshgrid(f, f))
    field = np.real(np.fft.ifft2(spectrum * np.exp(-(radius * wavelength) ** 2)))
    return (field - field.min()) / np.ptp(field)


def sample(field, u, v):
    period = field.shape[0]
    x, y = (u % 1.0) * period, (v % 1.0) * period
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - x0, y - y0
    x1, y1 = (x0 + 1) % period, (y0 + 1) % period
    x0, y0 = x0 % period, y0 % period
    return ((field[y0, x0] * (1 - fx) + field[y0, x1] * fx) * (1 - fy)
            + (field[y1, x0] * (1 - fx) + field[y1, x1] * fx) * fy)


def jagged(rng, a, b, depth, roughness):
    """Midpoint displacement between points a and b (frame units): a list of points."""
    points = [np.array(a, float), np.array(b, float)]
    scale = roughness
    for _ in range(depth):
        out = [points[0]]
        for p, q in zip(points, points[1:]):
            d = q - p
            normal = np.array([-d[1], d[0]])
            mid = (p + q) / 2 + normal * rng.normal(0, scale)
            out += [mid, q]
        points = out
        scale *= 0.55
    return points


def polar(r, a):
    return np.array([0.5 + r * math.cos(a), 0.5 - r * math.sin(a)])


def rim_arc(rng, angle, span):
    """A bolt along the rim, just inside it, from angle to angle + span."""
    n = max(4, int(abs(span) * 10))
    path = []
    for k in range(n + 1):
        a = angle + span * k / n
        r = RIM - 0.012 - abs(rng.normal(0, 0.018))
        path.append(polar(r, a))
    points = [path[0]]
    for p, q in zip(path, path[1:]):
        points += jagged(rng, p, q, 3, 0.18)[1:]
    return points


def fork(rng, angle, reach):
    """A bolt from the rim inward, swirling a little, with one or two side branches."""
    start = polar(RIM - 0.01, angle)
    end_r = RIM - reach
    end = polar(end_r, angle + rng.uniform(0.25, 0.6) * rng.choice([-1, 1]))
    main = jagged(rng, start, end, 5, 0.22)
    branches = []
    for _ in range(rng.integers(1, 3)):
        i = rng.integers(len(main) // 4, 3 * len(main) // 4)
        p = main[i]
        d = (p - 0.5)
        r = math.hypot(*d)
        a = math.atan2(-d[1], d[0]) + rng.uniform(-0.5, 0.5)
        q = polar(max(0.05, r - rng.uniform(0.05, 0.14)), a)
        branches.append(jagged(rng, p, q, 4, 0.25))
    return main, branches


def draw(paths, size, width):
    image = Image.new('L', (size, size), 0)
    pen = ImageDraw.Draw(image)
    for points, strength in paths:
        xy = [(float(p[0] * size), float(p[1] * size)) for p in points]
        pen.line(xy, fill=int(255 * strength), width=width, joint='curve')
    return np.asarray(image, np.float32) / 255.0


def main():
    arg = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    arg.add_argument('--frames', type=int, default=16)
    arg.add_argument('--size', type=int, default=512)
    arg.add_argument('--seed', type=int, default=7)
    args = arg.parse_args()
    rng = np.random.default_rng(args.seed)
    frames, size = args.frames, args.size
    big = size * 2
    yy, xx = (np.mgrid[0:big, 0:big].astype(np.float32) + 0.5) / big - 0.5
    radius = np.hypot(xx, yy)
    angle = np.arctan2(-yy, xx)
    logr = np.log(np.maximum(radius, 1e-3))
    swirl_a, swirl_b = periodic_noise(rng, 256, 14), periodic_noise(rng, 256, 5)
    rim_noise = periodic_noise(rng, 256, 9)
    inside = np.clip((RIM - radius) / 0.01, 0, 1)
    # Events: (first frame, life, kind, angle, extent); rim arcs and inward forks, spread round the ring.
    events = []
    for k in range(frames * 6):
        events.append((int(rng.integers(0, frames)), int(rng.integers(2, 5)), 'arc', rng.uniform(0, 2 * math.pi),
                       rng.uniform(0.3, 1.0) * rng.choice([-1, 1])))
    for k in range(int(frames * 2.5)):
        events.append((int(rng.integers(0, frames)), int(rng.integers(2, 4)), 'fork', rng.uniform(0, 2 * math.pi),
                       rng.uniform(0.06, 0.2)))
    atlas = np.zeros((size * 4, size * 4, 4), np.uint8)
    previews = []
    for f in range(frames):
        phase = f / frames
        # Haze: four arms turning a quarter turn per loop, pouring inward.
        u = 4 * (angle / (2 * math.pi)) - 1.2 * logr + phase
        v = 0.3 * logr + phase
        arms = 0.5 + 0.5 * np.cos(2 * math.pi * u)
        streak = sample(swirl_a, u, v) * 0.6 + sample(swirl_b, 2 * u, 3 * v) * 0.4
        haze = np.clip(0.25 * arms * streak + 0.35 * (streak - 0.45), 0, 1) * inside
        haze *= 0.35 + 0.65 * np.clip(radius / RIM, 0, 1) ** 2          # thin in the middle, the land shows
        # Rim band and halo, flickering round the ring.
        flick = 0.75 + 0.5 * sample(rim_noise, 3 * angle / (2 * math.pi) + 0.37 * f, 0.21 * f)
        band = np.exp(-((radius - (RIM - 0.006)) / 0.0045) ** 2) * flick
        halo = (np.exp(-((radius - RIM) / 0.025) ** 2) * 0.6 + np.exp(-((radius - RIM) / 0.07) ** 2) * 0.3) * inside * flick
        # Lightning alive this frame.
        bolts = []
        for start, life, kind, a, extent in events:
            age = (f - start) % frames
            if age >= life:
                continue
            strength = (1.0 if age == 0 else 0.8 if age == 1 else 0.55) * rng.uniform(0.8, 1.0)
            a = a + 0.04 * age * np.sign(extent)
            if kind == 'arc':
                bolts.append((rim_arc(rng, a, extent * (0.7 + 0.15 * age)), strength))
            else:
                main, branches = fork(rng, a, extent)
                bolts.append((main, strength))
                bolts += [(b, strength * 0.7) for b in branches]
        core = draw(bolts, big, 3)
        glow_near = ndimage.gaussian_filter(core, 4)
        glow_far = ndimage.gaussian_filter(core, 14)
        colour = (core[..., None] * WHITE + glow_near[..., None] * ICE * 2.2 + glow_far[..., None] * BLUE * 3.0
                  + band[..., None] * (WHITE * 0.8 + ICE * 0.4) + halo[..., None] * ICE
                  + haze[..., None] * BLUE * 0.9)
        colour *= np.clip((RIM + 0.012 - radius) / 0.008, 0, 1)[..., None]   # nothing outside the opening
        colour = np.clip(colour, 0, 1)
        img = Image.fromarray(np.rint(colour * 255).astype(np.uint8)).resize((size, size), Image.Resampling.LANCZOS)
        c = np.asarray(img, np.float32) / 255.0
        intensity = c.max(axis=2)
        hue = np.where(intensity[..., None] > 1e-3, c / np.maximum(intensity[..., None], 1e-3), 0)
        rgba = np.concatenate([hue, intensity[..., None]], axis=2)
        cell = np.rint(rgba * 255).astype(np.uint8)
        row, col = divmod(f, 4)
        atlas[row * size:(row + 1) * size, col * size:(col + 1) * size] = cell
        previews.append(img)
    OUT.mkdir(parents=True, exist_ok=True)
    Image.fromarray(atlas, 'RGBA').save(OUT / 'vortex_atlas.png')
    # Previews: the frames over a dark-red sky colour, as the additive card adds them.
    sky = np.array([70, 22, 18], np.float32)
    shown = [Image.fromarray(np.clip(sky + np.asarray(p, np.float32), 0, 255).astype(np.uint8)) for p in previews]
    shown[0].save(OUT / 'vortex_preview.gif', save_all=True, append_images=shown[1:], duration=83, loop=0)
    sheet = Image.new('RGB', (size * 4, size * 4))
    for i, p in enumerate(shown):
        sheet.paste(p, ((i % 4) * size, (i // 4) * size))
    sheet.save(OUT / 'vortex_sheet.jpg', quality=88)
    print('VORTEX', OUT / 'vortex_atlas.png', frames, size)


if __name__ == '__main__':
    main()
