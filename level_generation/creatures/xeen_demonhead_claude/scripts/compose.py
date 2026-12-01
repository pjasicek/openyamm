#!/usr/bin/env python3
"""Demon head texture set from the Meshy retexture (meshy/retexture_v1: 4K paint on our uv_atlas layout from the four
Codex HD masters). Run after scripts/dump_uv3d.py and scripts/bake_ao.py; grade and gutter fill follow in
scripts/build_runtime.sh.

Writes into textures/:
  demonhead_basecolor.png          2K base colour (4K Meshy paint downsampled once, Lanczos). Skin, ridges, crest,
                                   tendrils, horns and spikes keep the paint. Painted procedurally, because the hand-built
                                   parts do not match where the masters' features projected: the teeth (parts 8, 9:
                                   ivory from a darker root to a pale tip, Meshy's fine luminance detail kept at 30 %),
                                   the eyes (part 5: a hot pale core, amber rim) and the gullet (part 10 and the shell's
                                   texels behind the lip line: dark red going nearly black with depth, Meshy detail kept).
  demonhead_normal_1k.png          Meshy normal (+y down; tools/prepare_actor_glb.py converts it); flat on teeth and eyes
  demonhead_mr_1k.png              ORM: R baked AO, G roughness (skin Meshy 0.55-0.9, horns 0.5, spikes 0.35, teeth
                                   0.38, eyes 0.2, gullet 0.4), B 0
  demonhead_region_mask.png        1K RGBA: R skin (face shell, ridges, crest, cheek nubs, tendrils), G horns, B teeth,
                                   A cheek spikes; padded into the gutters. Gullet and eyes are in no channel.
  demonhead_emission_mask.png      1K grey: the eyes (core brightest); colour per skin in build_runtime.sh
  demonhead_material_classes.png   1K labels: 1 skin, 4 horn/spike, 5 tooth, 6 eye, 7 mouth interior"""
import sys, json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'mm6_gob_claude' / 'scripts'))
import compose_textures_v2 as C   # noqa: E402  (rasterise: 2048 part/xyz maps)

SRC = ROOT / 'meshy/retexture_v1/texture_urls_0'
OUT = ROOT / 'textures'
N = 2048
data = np.load(ROOT / 'work/uv3d.npz')
tri_map, xyz = C.rasterise(data, values=np.arange(len(data['part'])))
valid = tri_map >= 0
part = np.where(valid, data['part'][np.maximum(tri_map, 0)], -1)
info = json.load(open(ROOT / 'work/head_info.json'))
cv = info['curves']
x, y, z = xyz[..., 0], xyz[..., 1], xyz[..., 2]


def save(array, path, size=None, mode=None):
    image = Image.fromarray(np.clip(array * 255 + 0.5, 0, 255).astype(np.uint8), mode)
    if size:
        image = image.resize((size, size), Image.LANCZOS)
    image.save(path, optimize=True)


def smooth(e0, e1, v):
    t = np.clip((v - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)


base = np.asarray(Image.open(f'{SRC}_base_color.png').convert('RGB').resize((N, N), Image.LANCZOS), np.float32) / 255
lum = base @ np.array([0.299, 0.587, 0.114], np.float32)
detail = lum - ndimage.gaussian_filter(lum, 3.0)          # fine luminance detail of the paint

# --- gullet: part 10 and shell texels behind the lip line inside the opening
up_lip = cv['up_y'][0] + cv['up_y'][1] * x * x
inside = (x / 0.19) ** 2 + ((z - 0.30) / 0.115) ** 2 < 1.0
depth = y - up_lip
gullet = valid & (((part == 10)) | ((part == 0) & inside & (depth > 0.02)))
g = smooth(0.02, 0.16, depth)
gum = np.array([0.36, 0.06, 0.06]); deep = np.array([0.07, 0.012, 0.015])
gcol = gum + (deep - gum) * g[..., None]
gcol = np.clip(gcol * (1 + 1.6 * detail[..., None]), 0, 1)
base = np.where(gullet[..., None], gcol, base)

# --- teeth: root (gum line) dark ivory -> pale tip, per row along its own axis
teeth = (part == 8) | (part == 9)
s = np.zeros_like(x)
for rowname, p_, sign in (('upper_teeth', 8, -1), ('lower_teeth', 9, 1)):
    rows = info[rowname]
    tx = np.array([r['x'] for r in rows]); tz = np.array([r['root_z'] for r in rows]); tl = np.array([r['length'] for r in rows])
    m = part == p_
    k = np.abs(x[..., None] - tx).argmin(-1)
    s = np.where(m, np.clip(sign * (z - tz[k]) / tl[k], 0, 1), s)
root_c = np.array([0.40, 0.29, 0.18]); mid_c = np.array([0.78, 0.67, 0.50]); tip_c = np.array([0.90, 0.83, 0.68])
tcol = np.where((s < 0.35)[..., None], root_c + (mid_c - root_c) * smooth(0.0, 0.35, s)[..., None],
                mid_c + (tip_c - mid_c) * smooth(0.35, 1.0, s)[..., None])
tcol = np.clip(tcol * (1 + 0.3 * detail[..., None]), 0, 1)
base = np.where(teeth[..., None], tcol, base)

# --- eyes: hot pale core, amber rim (the emission adds each skin's glow colour on top)
eyes = part == 5
ec = np.where((x > 0)[..., None], np.array(info['eye_left']), np.array(info['eye_right']))
d = np.hypot((x - ec[..., 0]) / 0.06, (z - ec[..., 2]) / 0.025)
core = 1 - smooth(0.15, 1.0, d)
ecol = np.array([0.85, 0.55, 0.12]) + (np.array([1.0, 0.97, 0.85]) - np.array([0.85, 0.55, 0.12])) * core[..., None]
base = np.where(eyes[..., None], ecol, base)
save(base, OUT / 'demonhead_basecolor.png')

# --- normal: Meshy's, flat on teeth and eyes
normal = np.asarray(Image.open(f'{SRC}_normal.png').convert('RGB').resize((N, N), Image.LANCZOS), np.float32) / 255
normal = np.where((teeth | eyes)[..., None], np.array([0.5, 0.5, 1.0], np.float32), normal)
save(normal, OUT / 'demonhead_normal_1k.png', 1024)
# --- ORM
rough = np.asarray(Image.open(f'{SRC}_roughness.png').convert('L').resize((N, N), Image.LANCZOS), np.float32) / 255
ao = np.asarray(Image.open(OUT / 'demonhead_ao_2k.png').convert('L'), np.float32) / 255
skin = valid & np.isin(part, (0, 1, 4, 6, 7)) & ~gullet
print('ROUGHNESS skin p10/p50/p90', np.round(np.percentile(rough[skin], [10, 50, 90]), 3).tolist())
rough = np.clip(rough, 0.55, 0.9)
rough = np.where(part == 2, 0.5, rough); rough = np.where(part == 3, 0.35, rough)
rough = np.where(teeth, 0.38, np.where(eyes, 0.2, np.where(gullet, 0.4, rough)))
ao = np.where(eyes, 1.0, ao)
save(np.stack([ao, rough, np.zeros_like(ao)], -1), OUT / 'demonhead_mr_1k.png', 1024)

# --- region mask: R skin, G horns, B teeth, A spikes; padded into the gutters (nearest island texel)
chan = np.zeros((N, N, 4), np.float32)
chan[..., 0] = skin; chan[..., 1] = part == 2; chan[..., 2] = teeth; chan[..., 3] = part == 3
_, (iy, ix) = ndimage.distance_transform_edt(~valid, return_indices=True)
padded = chan[iy, ix]
padded[valid] = chan[valid]
for c in range(4):
    padded[..., c] = np.where(valid, ndimage.gaussian_filter(padded[..., c], 0.7), padded[..., c])
chans = [Image.fromarray((padded[..., c] * 255 + 0.5).astype(np.uint8), 'L').resize((1024, 1024), Image.LANCZOS)
         for c in range(4)]
Image.merge('RGBA', chans).save(OUT / 'demonhead_region_mask.png')

# --- emission mask (grey): the eyes, core brightest
emis = np.where(eyes, 0.45 + 0.55 * core, 0.0)
emis_p = emis[iy, ix]; emis_p[valid] = emis[valid]
save(np.repeat(emis_p[..., None], 3, -1), OUT / 'demonhead_emission_mask.png', 1024)

classes = np.zeros((N, N), np.uint8)
classes[skin] = 1; classes[(part == 2) | (part == 3)] = 4; classes[teeth] = 5; classes[eyes] = 6; classes[gullet] = 7
Image.fromarray(classes, 'L').resize((1024, 1024), Image.NEAREST).save(OUT / 'demonhead_material_classes.png')
np.save(ROOT / 'work/part_map_2k.npy', np.where(gullet, 10, part).astype(np.int8))
print('COMPOSED skin', int(skin.sum()), 'horns', int((part == 2).sum()), 'spikes', int((part == 3).sum()),
      'teeth', int(teeth.sum()), 'eyes', int(eyes.sum()), 'gullet', int(gullet.sum()))
