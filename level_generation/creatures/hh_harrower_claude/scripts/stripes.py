"""Hunter's stripes for the Harrower hide (H-82): a fourth region-mask channel (A) on the carried HSD body mask,
computed in 3D from the bind-pose surface under every texel of the body layout, so the stripes run unbroken across
UV seams. Bands go across the dominant limb axis (around arms and legs, across the torso and back), warped by
low-frequency 3D noise into tapered wavy bars; strongest on the back and flanks, fading on the belly, absent on the
head, hands, feet and claws; bone, teeth and ember seams (outside R and B) stay unstriped. Hide weight moves into the stripe channel
(R' = R (1 - s), B' = B (1 - s), A = (R + B) s) so R+G+B+A keeps the HSD sum that kc_apply.py renormalises.
Usage: stripes.py <body layout npz> <lod0 npz> <hsd mask png> <out mask png> [preview png]"""
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, __file__.rsplit('/', 1)[0])
import texlib  # noqa: E402

lay, lod0, mask_in, mask_out = sys.argv[1:5]
L, D = np.load(lay), np.load(lod0)
S = 1024
tri_id, bary = texlib.raster(L['uv'], S)
cov = tri_id >= 0
t = np.maximum(tri_id, 0)
corners = D['tri'][t]                                   # (S, S, 3) vertex ids
pos = (D['pos'][corners] * bary[..., None]).sum(-2)     # bind-pose point per texel
nrm = (D['nrm'][corners] * bary[..., None]).sum(-2)
nrm /= np.maximum(np.linalg.norm(nrm, axis=-1, keepdims=True), 1e-9)
names = list(D['joint_names'])
J, Wt = D['joints'], D['weights']
dom = J[np.arange(len(J)), Wt.argmax(1)]                 # dominant joint per vertex
dom_t = dom[corners[..., 0]]


def group(patterns):
    ids = [i for i, n in enumerate(names) if any(p in n for p in patterns)]
    return np.isin(dom_t, ids)


arm = group(['Clavicle', 'UpperArm', 'Forearm'])
leg = group(['Thigh', 'Calf'])
excluded = group(['Head', 'Neck', 'Bone_025', 'headfront', 'Hand', 'Finger', 'Foot', 'Toe', 'Blade'])
x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]


def noise(p, f, seed):
    rng = np.random.default_rng(seed)
    out = np.zeros(p.shape[:-1])
    for _ in range(4):
        d = rng.normal(size=3)
        d /= np.linalg.norm(d)
        out += np.sin((p @ d) * f * rng.uniform(0.7, 1.4) + rng.uniform(0, 6.28))
    return out / 4


warp = 0.06 * noise(pos, 9.0, 1) + 0.025 * noise(pos, 23.0, 2)
coord = np.where(arm, np.abs(x), y) + warp               # across the limb (arms are horizontal in the rest pose)
period = np.where(arm | leg, 0.085, 0.10)
phase = coord / period
band = 0.5 + 0.5 * np.cos(2 * np.pi * phase)             # 1 at band centres
width = 0.36 + 0.10 * noise(pos, 14.0, 3)                # duty: narrow tapered bars
stripe = np.clip((band - (1 - width)) / 0.08, 0, 1)
# tapered bar ends: a second, slower noise breaks bars into segments
stripe *= np.clip(0.8 + 1.6 * noise(pos, 6.0, 4), 0, 1)
back = np.clip(0.55 - nrm[..., 2], 0, 1) / 0.55           # creature faces +z: back/flanks 1, belly 0
stripe *= np.where(arm | leg, 1.0, np.clip(back * 1.3, 0, 1))         # limbs striped all round
stripe[excluded | ~cov] = 0
stripe[D['prim'][t] != 0] = 0                            # claws primitive: no stripes
mask = np.asarray(Image.open(mask_in).convert('RGBA').resize((S, S), Image.Resampling.BILINEAR), np.float32) / 255
R = mask[..., 0] + mask[..., 2]                          # hide = flesh (R) and chitin (B)
mask[..., 3] = R * stripe
mask[..., 0] *= 1 - stripe
mask[..., 2] *= 1 - stripe
mask = texlib.pad(mask, cov)
Image.fromarray(np.clip(mask * 255 + 0.5, 0, 255).astype(np.uint8), 'RGBA').save(mask_out)
print('STRIPES', mask_out, f'stripe share of flesh {float((R * stripe)[cov].sum() / max(R[cov].sum(), 1)):.1%}')
if len(sys.argv) > 5:
    Image.fromarray((stripe * 255).astype(np.uint8)).save(sys.argv[5])
