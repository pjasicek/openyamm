#!/usr/bin/env python3
"""Horn textures (256 x 512; u round the tube, v along it, root at the image bottom as Blender's UV v): glossy black
horn like the masters (01/04: near-black, cool highlights, a ring ridge every ~2 cm), dark brown-red deep in the
grooves, the tips a little greyer and smoother.
- base colour: near-black (0.035..0.06 linear) with fine lengthwise streaks; the grooves darker and warmer;
- normal: the ridges' slope along v (height h(v) = max(sin(2 pi RIDGES v), 0)^0.6 with a sharp groove), fading out over
  the last 12 % (the smooth tip);
- ORM: occlusion 1 (0.7 in the grooves), roughness 0.32 (0.5 in the grooves), metal 0.
Writes textures/horn_basecolor.png, horn_normal.png, horn_metal_rough.png. Args: none"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / 'scripts'))
from horn_mesh import RIDGES

W, H = 256, 512
rng = np.random.default_rng(7)
v = 1 - (np.arange(H) + 0.5) / H          # row 0 = tip (v 1)
u = (np.arange(W) + 0.5) / W
V, U = np.meshgrid(v, u, indexing='ij')
fade = np.clip((0.95 - V) / 0.12, 0, 1)    # ridges fade out towards the tip
ph = (V * RIDGES) % 1.0
h = np.sin(np.pi * ph) ** 0.6 * fade      # ridge crests, sharp grooves at the ring borders
groove = (1 - np.sin(np.pi * ph) ** 0.6) * fade
# streaks along the horn (low-frequency in u, long in v)
streak = np.zeros((H, W))
for f, a in ((6, 0.5), (13, 0.3), (29, 0.2)):
    phase = rng.uniform(0, 2 * np.pi, 3)
    streak += a * np.sin(2 * np.pi * f * U + phase[0] + 0.8 * np.sin(2 * np.pi * 3 * V + phase[1]))
streak = streak / np.abs(streak).max()
lin = 0.045 + 0.012 * streak - 0.025 * groove + 0.015 * (1 - fade)
base = np.stack([lin * 1.06 + 0.012 * groove, lin * 0.98, lin * 1.04], -1)
srgb = np.where(base <= 0.0031308, base * 12.92, 1.055 * np.clip(base, 0, None) ** (1 / 2.4) - 0.055)
out = HERE / 'textures'; out.mkdir(exist_ok=True)
Image.fromarray(np.clip(srgb * 255 + 0.5, 0, 255).astype(np.uint8)).save(out / 'horn_basecolor.png')
# normal: slope of h along v; one ring spans H / RIDGES px. Tangent space x along u, y along v (OpenGL, +v up)
dh_dv = np.gradient(h, axis=0) * -1       # rows run tip -> root, v decreases with the row
dh_du = np.gradient(0.15 * streak, axis=1)
k = 6.0
n = np.stack([-dh_du * k, -dh_dv * k, np.ones_like(h)], -1)
n /= np.linalg.norm(n, axis=-1, keepdims=True)
Image.fromarray(np.clip((n * 0.5 + 0.5) * 255 + 0.5, 0, 255).astype(np.uint8)).save(out / 'horn_normal.png')
orm = np.stack([1 - 0.3 * groove, 0.32 + 0.18 * groove, np.zeros_like(h)], -1)
Image.fromarray(np.clip(orm * 255 + 0.5, 0, 255).astype(np.uint8)).save(out / 'horn_metal_rough.png')
print('HORNTEX', out / 'horn_basecolor.png', 'base linear', round(float(lin.min()), 3), round(float(lin.max()), 3))
