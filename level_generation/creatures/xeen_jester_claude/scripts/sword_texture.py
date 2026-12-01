"""Ninja-to texture (own material NinjaSword): 256 x 1024 colour + ORM, regions as vertical strips (u ranges) so the
export can map each sword part by class: blade flat (u 0.00-0.25), blade edge (0.25-0.375), grip wrap (0.375-0.625:
black ito wrap with grey diamond gaps, as the native's grey ribbed hilt), guard/pommel iron (0.625-0.75), scabbard
lacquer is the body's own. Writes textures/props/sword_basecolor.png, sword_mr.png (R spec mask, G roughness, B 0),
sword_regions.json. Args: none"""
import json, os
import numpy as np
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 256, 1024
rng = np.random.default_rng(24)
u = (np.arange(W) + 0.5) / W; v = (np.arange(H) + 0.5) / H
U, V = np.meshgrid(u, v)
col = np.zeros((H, W, 3)); rough = np.zeros((H, W)); spec = np.zeros((H, W))
noise = np.array(Image.fromarray((rng.random((H // 4, W // 4)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)) / 255.0
R = {'blade': (0.0, 0.25), 'edge': (0.25, 0.375), 'grip': (0.375, 0.625), 'iron': (0.625, 0.75), 'cord': (0.75, 1.0)}
def m(k): a, b = R[k]; return (U >= a) & (U < b)
# blade: cool steel, faint lengthwise brushing, slightly darker toward the spine (v runs along the blade)
br = np.array(Image.fromarray((rng.random((H, 8)) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)) / 255.0
s = 0.62 + 0.06 * (br - 0.5) + 0.04 * (noise - 0.5)
col[m('blade')] = (np.stack([s * 0.93, s * 0.96, s * 1.0], -1))[m('blade')]
rough[m('blade')] = 0.32; spec[m('blade')] = 0.9
# edge: the hamon side, brighter and whiter
s = 0.80 + 0.04 * (br - 0.5)
col[m('edge')] = np.stack([s, s, s * 1.02], -1)[m('edge')]
rough[m('edge')] = 0.25; spec[m('edge')] = 1.0
# grip: black wrap crossing over grey ray-skin diamonds (period 1/12 of the strip along v)
gu = (U - 0.375) / 0.25; per = 12
a = (V * per + gu) % 1.0; b = (V * per - gu) % 1.0
band = (np.minimum(np.abs(a - 0.5), np.abs(b - 0.5)) < 0.18)
g = np.where(band, 0.07, 0.45) + 0.03 * (noise - 0.5)
col[m('grip')] = np.stack([g, g, g * 1.04], -1)[m('grip')]
rough[m('grip')] = np.where(band, 0.8, 0.6)[m('grip')]; spec[m('grip')] = 0.1
# iron fittings: dark blued iron with mottling
s = 0.16 + 0.05 * (noise - 0.5)
col[m('iron')] = np.stack([s, s * 1.02, s * 1.08], -1)[m('iron')]
rough[m('iron')] = 0.45; spec[m('iron')] = 0.6
# cord (sageo, unused by the sword mesh; kept for a later scabbard cord): deep blue
col[m('cord')] = np.array([0.05, 0.09, 0.32]); rough[m('cord')] = 0.8
img = Image.fromarray((np.clip(col, 0, 1) ** (1 / 1.0) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
os.makedirs(os.path.join(HERE, 'textures', 'props'), exist_ok=True)
img.save(os.path.join(HERE, 'textures', 'props', 'sword_basecolor.png'))
orm = np.stack([spec, rough, np.zeros_like(spec)], -1)
Image.fromarray((orm * 255).astype(np.uint8)).save(os.path.join(HERE, 'textures', 'props', 'sword_mr.png'))
json.dump(R, open(os.path.join(HERE, 'textures', 'props', 'sword_regions.json'), 'w'))
print('SWORDTEX', W, H, list(R))
