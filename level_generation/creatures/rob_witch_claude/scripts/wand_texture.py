"""Paint the wand's own texture set (add_wand.py layout: u round the axis, v along it; PROFILE v stops). Colours read
from Maestro's xm1220 attack frames: polished gold with darker bronze in the grooves, the head a pale warm-white
sparkle (the emission mask, used by claude_shared/emission.py at build time).
Writes textures/wand_basecolor.png (256x512), wand_normal.png (flat), wand_metal_rough.png (AO 1, roughness 0.35,
metallic 0), wand_glow.png (crystal only). Run with the gltf venv python."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
T = Path(__file__).resolve().parents[1] / 'textures'
W, H = 256, 512
v = 1 - (np.arange(H) + 0.5) / H                    # row -> v
u = (np.arange(W) + 0.5) / W
V, U = np.meshgrid(v, u, indexing='ij')
gold = np.array([0.86, 0.66, 0.26]); bright = np.array([0.98, 0.84, 0.45]); bronze = np.array([0.45, 0.28, 0.10])
col = np.broadcast_to(gold, (H, W, 3)).copy()


def band(lo, hi):
    return ((V >= lo) & (V < hi))[..., None]


# polished highlights round the shaft (a soft stripe at two angles) and a slight wear noise
shine = 0.5 + 0.5 * np.cos(4 * np.pi * U) ** 8
rng = np.random.default_rng(7)
noise = ndimage.gaussian_filter(rng.standard_normal((H, W)), (6, 1.5)) * 0.06
col = col * (0.9 + 0.18 * shine[..., None] + noise[..., None])
# grooves at the band edges, brighter rings
for lo, hi in ((0.40, 0.46), (0.60, 0.66), (0.02, 0.08)):
    col = np.where(band(lo, hi), bright * (0.92 + 0.12 * shine[..., None]), col)
    for e in (lo, hi):
        col = np.where(band(e - 0.006, e + 0.006), bronze, col)
# grip: a spiral wrap of darker gold
wrap = ((U * 1.0 + V * 9.0) % 1.0) < 0.18
col = np.where(band(0.10, 0.40) & wrap[..., None], col * 0.72, col)
# the cup: bronze lines up the petals
petal = (np.abs(((U * 6) % 1.0) - 0.5) < 0.06)
col = np.where(band(0.76, 0.87) & petal[..., None], bronze, col)
# the crystal: pale warm white with a pink-gold glint
crystal = band(0.87, 1.01)[..., 0]
cc = np.array([1.0, 0.93, 0.80]) * (0.85 + 0.15 * shine[..., None])
col = np.where(crystal[..., None], cc, col)
Image.fromarray((np.clip(col, 0, 1) * 255).round().astype(np.uint8)).save(T / 'wand_basecolor.png')
Image.new('RGB', (W, H), (128, 128, 255)).save(T / 'wand_normal.png')
Image.merge('RGB', [Image.new('L', (W, H), 255), Image.new('L', (W, H), 90), Image.new('L', (W, H), 0)]).save(T / 'wand_metal_rough.png')
glow = ndimage.gaussian_filter(crystal.astype(float), 2)
Image.fromarray((glow * 255).round().astype(np.uint8)).convert('RGB').save(T / 'wand_glow.png')
print('WANDTEX', T / 'wand_basecolor.png')
