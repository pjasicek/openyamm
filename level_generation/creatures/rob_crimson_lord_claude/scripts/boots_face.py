#!/usr/bin/env python3
"""Crimson Lord paint fixes after compose_tier.py (orchestrator: shoes one colour, black; head a gaunt grey, not white):
Meshy painted the boots light grey (the masters' boots are black) and the face near white. On the graded paint:
- boots: texels below BOOT_Y (bind pose, metres) lighter than the coat (value > 0.13): plate value = masked Gaussian
  low-pass (sigma 8 px) scaled so its median is BOOT_V, the fine detail kept at half strength, colour desaturated
  to 0.15 of its saturation;
- linen (collar shirt front; belt, cuffs and buttons are toned separately below; value_vs_maestro.py: the white belt made the front 0.55 of Maestro's value): texels
  between BOOT_Y and FACE_Y with saturation < 0.12 and value > 0.55 scaled by LINEN_K (pale grey);
- skin (audit F5, 2026-12-12): every pale texel (saturation < 0.25, value > 0.40) of a triangle weighted > 0.5 to
  B_Head, B_Neck and the hand/finger bones together, selected by bone weight, never by height: face, ears, neck and both hands are one
  grey skin. Their broad value (masked low-pass, sigma SKIN_SIGMA px) is set to SKIN_V with the finer detail kept,
  their saturation x SKIN_SAT. The earlier height rule (face above 1.5 m x 0.8) split the face at the upper lip, left
  the lower face to the linen rule (x 0.6) and the neck warm white, and the cuff rule (|x| > CUFF_X) turned the
  pale hands charcoal in blocks (the audit's black/white hands). Skin texels are kept out of every other rule.
Usage (project folder, after compose_tier.py a): boots_face.py a"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
T = sys.argv[1]
BOOT_Y, BOOT_V, FACE_Y, LINEN_K = 0.5, 0.11, 1.5, 0.6
SKIN_V, SKIN_SIGMA, SKIN_SAT = 0.54, 20, 0.5
CFG = json.load(open(HERE / 'rob.json'))
r = np.load(HERE / 'work' / 'raster2048.npz')
tri, bary = r['tri_id'], r['bary']
cov = tri >= 0
lay = np.load(HERE / CFG['layout'])
y = np.full(cov.shape, -1.0)
y[cov] = (lay['xyz'][tri[cov]] * bary[cov][:, :, None]).sum(1)[:, 1]
p = HERE / 'textures' / f'rob_{T}_raw_graded.png'
col = np.asarray(Image.open(p).convert('RGB'), np.float64) / 255
hsv = np.asarray(Image.fromarray((col * 255).round().astype(np.uint8)).convert('HSV'), np.float64) / 255
S, V = hsv[..., 1], hsv[..., 2]
boots = cov & (y >= 0) & (y < BOOT_Y) & (V > 0.13)
m = boots.astype(np.float64)
lp = ndimage.gaussian_filter(V * m, 8) / np.maximum(ndimage.gaussian_filter(m, 8), 1e-6)
k = BOOT_V / max(float(np.median(lp[boots])), 1e-6)
v_new = np.clip(lp * k + 0.5 * (V - lp), 0, 1)
dump = np.load(HERE / 'work' / 'lod0_before.npz')
jn = list(dump['joint_names'])
skin_j = np.array([n in ('B_Head', 'B_Neck') or 'Hand' in n or 'Finger' in n for n in jn])
tri_skin = (dump['weights'] * skin_j[dump['joints']]).sum(1)[dump['tri']].mean(1) > 0.5
skin_bone = np.zeros(cov.shape, bool)
skin_bone[cov] = tri_skin[tri[cov]]
H = hsv[..., 0] * 360
# warm skin paint just outside the skin bones' triangles (the throat's lower rim is weighted to the clavicles), grown
# from the bone selection inside its own chart
warm = cov & (y > 1.3) & (H >= 5) & (H <= 45) & (S >= 0.07) & (S < 0.25) & (V > 0.5)
skin_bone = skin_bone | (ndimage.binary_dilation(skin_bone, iterations=16) & warm)
face = skin_bone & (S < 0.25) & (V > 0.40)
sf = face.astype(np.float64)
den = ndimage.gaussian_filter(sf, SKIN_SIGMA)
low = ndimage.gaussian_filter(V * sf, SKIN_SIGMA) / np.maximum(den, 1e-6)
gain = np.ones_like(V)
gain[boots] = v_new[boots] / np.maximum(V[boots], 1e-6)
# soft edge: skin-bone texels between value 0.25 and 0.40 (creases, nails, shadowed lips) take part of the change,
# so the rule draws no hard border inside the skin
near = face | (ndimage.binary_dilation(face, iterations=3) & skin_bone & (den > 0.05))
sw = near * np.clip((V - 0.25) / 0.15, 0, 1) * np.clip((0.35 - S) / 0.10, 0, 1)
g_skin = np.clip(SKIN_V + (V - low), 0, 1) / np.maximum(V, 1e-6)
gain = np.where(sw > 0, 1 + sw * (g_skin - 1), gain)
linen = cov & ~skin_bone & (y >= BOOT_Y) & (y <= FACE_Y) & (S < 0.12) & (V > 0.55)
# Coordinator 2026-12-11 (vs_maestro_a): the white belt and buttons read as a bright band Maestro's lord lacks. Belt
# (BELT_Y, |x| < 0.2) and cuffs (|x| > CUFF_X) go charcoal, the front buttons (|x| < BUTTON_X below the belt) a dull
# silver; the collar's shirt front keeps LINEN_K. Pale texels (saturation < 0.15, value > 0.35), grown 2 px into
# their soft edge (value above the coat's 0.15), low-pass value scaled to the target median, half the detail kept.
xw = np.zeros_like(V)
xw[cov] = (lay['xyz'][tri[cov]] * bary[cov][:, :, None]).sum(1)[:, 0]
pale = cov & ~skin_bone & (y >= BOOT_Y) & (y <= FACE_Y) & (S < 0.15) & (V > 0.35)
pale = pale | (ndimage.binary_dilation(pale, iterations=2) & cov & ~skin_bone & (S < 0.2) & (V > 0.15)
               & (y >= BOOT_Y) & (y <= FACE_Y))
BELT_Y, CUFF_X, BUTTON_X, CHARCOAL_V, SILVER_V = (0.9, 1.07), 0.33, 0.06, 0.16, 0.40
belt = pale & (((y >= BELT_Y[0]) & (y <= BELT_Y[1]) & (np.abs(xw) < 0.2)) | (np.abs(xw) > CUFF_X))
buttons = pale & ~belt & (y < BELT_Y[0]) & (np.abs(xw) < BUTTON_X)


def retone(mask, target):
    mf = mask.astype(np.float64)
    low = ndimage.gaussian_filter(V * mf, 3) / np.maximum(ndimage.gaussian_filter(mf, 3), 1e-6)
    kk = target / max(float(np.median(low[mask])), 1e-6)
    return np.clip(low * kk + 0.5 * (V - low), 0, 1)


linen &= ~belt & ~buttons
gain[linen] = LINEN_K
for mask, target in ((belt, CHARCOAL_V), (buttons, SILVER_V)):
    gain[mask] = retone(mask, target)[mask] / np.maximum(V[mask], 1e-6)
out = col * gain[..., None]
grey = out.mean(-1, keepdims=True)
out[boots] = grey[boots] + 0.15 * (out[boots] - grey[boots])
out[belt] = grey[belt]
out[buttons] = grey[buttons] * np.array([0.97, 1.0, 1.04])
k_sat = 1 + sw[..., None] * (SKIN_SAT - 1)
out = np.where(sw[..., None] > 0, grey + k_sat * (out - grey), out)
# wrist (audit F5): the hand-weighted triangles within WRIST_D of the sleeve carry Meshy's white shirt cuff and a
# ragged dark sleeve edge through it (the audit's black/white blocks at the wrist), and further up the hand mesh runs
# inside the open sleeve. Those texels continue the sleeve (value SLEEVE_V, grey, a third of the detail), except
# where Meshy painted warm skin (raw paint hue 5-45 deg, saturation >= 0.07, value > 0.45: the wrist that shows),
# which keeps the skin rule above; the edge is feathered by one texel.
from scipy.spatial import cKDTree  # noqa: E402
WRIST_D, SLEEVE_V = 0.03, 0.07
hand_j = np.array(['Hand' in n or 'Finger' in n for n in jn])
tri_hw = (dump['weights'] * hand_j[dump['joints']]).sum(1)[dump['tri']].mean(1)
cen = lay['xyz'].mean(1)
sleeve = (tri_hw < 0.5) & (np.abs(cen[:, 0]) > 0.3) & (cen[:, 1] > 0.6) & (cen[:, 1] < 1.2)
hand_tex = np.zeros(cov.shape, bool)
hand_tex[cov] = tri_hw[tri[cov]] > 0.5
xyz = np.zeros(cov.shape + (3,))
xyz[cov] = (lay['xyz'][tri[cov]] * bary[cov][:, :, None]).sum(1)
dist = np.full(cov.shape, 1.0)
dist[hand_tex] = cKDTree(np.concatenate([lay['xyz'][sleeve].reshape(-1, 3), cen[sleeve]])).query(xyz[hand_tex])[0]
rawc = np.asarray(Image.open(HERE / 'textures' / f'rob_{T}_raw.png').convert('HSV'), np.float64) / 255
warm_skin = (rawc[..., 0] * 360 >= 5) & (rawc[..., 0] * 360 <= 45) & (rawc[..., 1] >= 0.07) & (rawc[..., 2] > 0.45)
warm_skin = ndimage.binary_closing(ndimage.binary_opening(warm_skin, iterations=1), iterations=2)
band = hand_tex & (dist < WRIST_D) & ~warm_skin
ww = ndimage.gaussian_filter(band.astype(np.float64), 0.8) * hand_tex * (dist < WRIST_D + 0.005)
ww[band] = 1.0
ov = out.mean(-1)
bf = band.astype(np.float64)
blow = ndimage.gaussian_filter(ov * bf, 3) / np.maximum(ndimage.gaussian_filter(bf, 3), 1e-6)
bv = np.clip(SLEEVE_V + (ov - blow) / 3, 0, 1)
out = out * (1 - ww[..., None]) + bv[..., None] * ww[..., None]
print(f'wrist texels {int(band.sum())} -> sleeve value {SLEEVE_V}')
print(f'belt+cuffs texels {int(belt.sum())} -> value {CHARCOAL_V}; buttons texels {int(buttons.sum())} -> {SILVER_V}')
# audit F5: the texels outside the centre-covered islands still held compose_tier's pad of the RAW paint (pale skin),
# and the bilinear lookup at every chart border read them as white cracks across the face and hands: pad again from
# the edited islands (gutter_fill.py in finalize_maps.py keeps any texel a triangle touches, so it cannot fix this)
sys.path.insert(0, str(HERE / 'scripts'))
import texlib  # noqa: E402
out = texlib.pad(out, cov)
Image.fromarray(np.clip(out * 255, 0, 255).round().astype(np.uint8)).save(p)
print(f'boots texels {int(boots.sum())} median value {np.median(V[boots]):.2f} -> {np.median(v_new[boots]):.2f}; '
      f'skin texels {int(face.sum())} -> value {SKIN_V}; linen texels {int(linen.sum())} x {LINEN_K}')
