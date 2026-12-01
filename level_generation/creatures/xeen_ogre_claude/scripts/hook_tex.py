"""Procedural texture of the Giant's iron hook (see make_hooks.py): u along the bar from the stub to the point, v round
it. Dark forged iron with mottling and bright scratches; blood over the hook and in runs down the bar, none on the stub.
Writes textures/hook_basecolor.png (512 x 128). Args: none"""
import os, json
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda *p: os.path.join(HERE, *p)
D = json.load(open(R('work', 'hook_dims.json'))); total, STUB, BAR = D['total'], D['stub'], D['bar']
W, H = 512, 128
rng = np.random.default_rng(22)
u = (np.arange(W) + 0.5) / W
lu = u * total                                   # metres along the bar
def noise(shape, scale, seed):
    r = np.random.default_rng(seed)
    small = r.random((max(2, shape[0] // scale), max(2, shape[1] // scale)))
    return np.asarray(Image.fromarray((small * 255).astype(np.uint8)).resize((shape[1], shape[0]), Image.BICUBIC),
                      np.float32) / 255.0
base = np.array([0.30, 0.30, 0.31], np.float32)
img = np.ones((H, W, 3), np.float32) * base
img *= (0.80 + 0.35 * noise((H, W), 8, 1))[..., None]          # forged mottling
img *= (0.90 + 0.15 * noise((H, W), 2, 2))[..., None]
for _ in range(60):                                           # bright scratches along the bar
    x0 = rng.integers(0, W); y0 = rng.integers(0, H); ln = rng.integers(6, 30)
    img[y0, x0:x0 + ln] = np.minimum(1.0, img[y0, x0:x0 + ln] * 1.0 + 0.18)
# blood: dense over the hook (last 40 % of the length), runs down the bar, none on the stub
blood = np.zeros((H, W), np.float32)
hook_start = (STUB + BAR) / total
blood += np.clip((u - hook_start + 0.08) / 0.12, 0, 1)[None, :] * (0.55 + 0.6 * noise((H, W), 6, 3))
for _ in range(9):                                            # runs from the hook down toward the fist
    y0 = rng.integers(0, H); w = rng.integers(2, 6)
    end = hook_start - rng.uniform(0.05, 0.32)
    xs = np.where((u > end) & (u < hook_start + 0.05))[0]
    fade = np.clip((u[xs] - end) / 0.08, 0, 1)
    for dy in range(-w, w + 1):
        blood[(y0 + dy) % H, xs] = np.maximum(blood[(y0 + dy) % H, xs], fade * (1 - abs(dy) / (w + 1)))
blood = np.clip(blood, 0, 1) * (u > (STUB + 0.06) / total)[None, :]
wet = np.array([0.42, 0.03, 0.02], np.float32); dry = np.array([0.22, 0.02, 0.015], np.float32)
bc = wet * (1 - noise((H, W), 4, 5))[..., None] + dry * noise((H, W), 4, 5)[..., None]
a = np.clip(blood * 1.4 - 0.25, 0, 1)[..., None]
img = img * (1 - a) + bc * a
os.makedirs(R('textures'), exist_ok=True)
Image.fromarray((np.clip(img, 0, 1) ** (1 / 1.0) * 255).astype(np.uint8)[::-1]).save(R('textures', 'hook_basecolor.png'))

