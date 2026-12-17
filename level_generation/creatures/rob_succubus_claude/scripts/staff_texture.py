"""Paint the staff's own texture set (add_staff.py layout: u round the axis, v along it; PROFILE v stops). Colours read
from Maestro's xm1222 standing and attack frames: polished silver with dark grooves, a spring coil from just above the
grip to a third of the way up, a silver cup and cage prongs over a glowing violet orb (the emission mask, used by
claude_shared/emission.py at build time).
Writes textures/staff_basecolor.png (256x512), staff_normal.png (flat), staff_metal_rough.png (AO 1, roughness 0.3,
metallic 0), staff_glow.png (the orb between the prongs). Run with the gltf venv python."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
T = Path(__file__).resolve().parents[1] / 'textures'
T.mkdir(exist_ok=True)
W, H = 256, 512
v = 1 - (np.arange(H) + 0.5) / H
u = (np.arange(W) + 0.5) / W
V, U = np.meshgrid(v, u, indexing='ij')
silver = np.array([0.74, 0.74, 0.77]); bright = np.array([0.92, 0.92, 0.95]); dark = np.array([0.22, 0.22, 0.25])
orb = np.array([0.72, 0.30, 1.0]); orb_core = np.array([0.97, 0.85, 1.0])


def band(lo, hi):
    return ((V >= lo) & (V < hi))[..., None]


shine = 0.5 + 0.5 * np.cos(4 * np.pi * U) ** 8
rng = np.random.default_rng(11)
noise = ndimage.gaussian_filter(rng.standard_normal((H, W)), (6, 1.5)) * 0.05
col = np.broadcast_to(silver, (H, W, 3)).copy() * (0.88 + 0.2 * shine[..., None] + noise[..., None])
# knob: brighter, a dark ring at its neck
col = np.where(band(0.0, 0.07), bright * (0.9 + 0.1 * shine[..., None]), col)
col = np.where(band(0.068, 0.078), dark, col)
# the coil: a steep spiral groove (about 11 turns over the coiled section)
coil = band(0.26, 0.50)[..., 0]
turn = ((U + (V - 0.26) / 0.24 * 11.0) % 1.0)
groove = np.abs(turn - 0.5) > 0.36
col = np.where((coil & groove)[..., None], dark, col)
col = np.where((coil & ~groove)[..., None], bright * (0.85 + 0.15 * shine[..., None]), col)
# collars at the coil's ends and the cup
for lo, hi in ((0.25, 0.262), (0.498, 0.512), (0.68, 0.70)):
    col = np.where(band(lo, hi), dark, col)
col = np.where(band(0.70, 0.77), bright * (0.85 + 0.15 * shine[..., None]), col)
# the orb with six silver prongs over it, the finial silver
orb_band = band(0.77, 0.97)[..., 0]
mid = np.clip(1 - np.abs(V - 0.86) / 0.09, 0, 1)
oc = orb * (0.75 + 0.25 * mid[..., None]) + (orb_core - orb) * (mid[..., None] ** 3) * 0.6
prong = np.abs(((U * 6) % 1.0) - 0.5) > 0.44
col = np.where((orb_band & ~prong)[..., None], oc, col)
col = np.where((orb_band & prong)[..., None], silver * 0.8, col)
col = np.where(band(0.97, 1.01), bright, col)
Image.fromarray((np.clip(col, 0, 1) * 255).round().astype(np.uint8)).save(T / 'staff_basecolor.png')
Image.new('RGB', (W, H), (128, 128, 255)).save(T / 'staff_normal.png')
rough = np.where(orb_band & ~prong, 40, 80).astype(np.uint8)
Image.merge('RGB', [Image.new('L', (W, H), 255), Image.fromarray(rough), Image.new('L', (W, H), 0)]).save(
    T / 'staff_metal_rough.png')
glow = ndimage.gaussian_filter((orb_band & ~prong).astype(float), 1.5)
Image.fromarray((glow * 255).round().astype(np.uint8)).convert('RGB').save(T / 'staff_glow.png')
print('STAFFTEX', T / 'staff_basecolor.png')
