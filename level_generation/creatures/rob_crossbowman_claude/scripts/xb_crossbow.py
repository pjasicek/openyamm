#!/usr/bin/env python3
"""Crossbowman (lane L6b): Maestro's crossbow (xm1004-1006: a dark wooden stock, a long dark recurved prod, a string)
as a rigid attachment on node Bow, authored in Bow's joint space, 0 credits.

Placement (work/l6b/bow_frame.py): Bow is the base's handle frame in the solved right fist (origin = handle centre,
+Y = the fist's handle axis, thumb end up; grip_audit_gate PASS on the bow). The humanoid set's "2Hand Crossbow" holds
the weapon rigidly in the right hand with the left palm on the line A (unit, the set's left-minus-right palm direction
in its right hand's frame at the level aim of Attack1) and world up U; in Bow's frame A = (-0.832, 0.481, 0.277),
U = (0.482, 0.873, -0.068): the fist's axis is the stock's wrist, 61 deg off the tiller, the thumb end toward the tiller.
So: the grip (wrist) is a round section of radius R_GRIP along +Y through the origin (the base's bow handle radius, so
the solved fist closes on it), the tiller runs along A above it, the prod crosses at the front, the string is spanned
to the nut, a stirrup in front of the prod. The left palm's target (xb_clips.py IK) is under the tiller at the
distance our left arm reaches (|left palm - right palm| = PALM_GAP, the retarget's own 0.37-0.39 m).

Texture: one 512 px atlas painted procedurally (dark stained wood with grain, near-black prod, linen string, steel),
metal-roughness map. Writes export/rob_crossbowman_crossbow.glb and work/l6b/crossbow.json (key points in Bow space:
grip, left palm target, release point at the bolt groove's front). Usage: xb_crossbow.py"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import xb_mesh as xm  # noqa: E402

A = np.array([-0.832, 0.481, 0.277])
U = np.array([0.482, 0.873, -0.068])
A /= np.linalg.norm(A)
U -= A * (U @ A)
U /= np.linalg.norm(U)
S = np.cross(A, U)                      # the prod's span direction
G = np.array([0.0, 1.0, 0.0])           # the fist's handle axis (thumb end +)
R_GRIP = 0.0165
PALM_GAP = 0.38
# the right palm point (hand joint + 0.65 to the middle finger root) in Bow space, from the export's rest pose
R_PALM_BOW = None

TILLER_H, TILLER_W = 0.040, 0.032
CG, BACK, FRONT = 0.088, 0.075, 0.47
C0 = G * CG + U * (TILLER_H / 2 + 0.004)   # tiller centre line point above the grip's top (clear of the index)

parts = []
# grip: the stock's wrist through the fist, blending into the tiller at the top
gp_path = [G * t for t in np.linspace(-0.065, CG + 0.012, 7)]
gp_sec = [xm.ellipse(10, R_GRIP, R_GRIP) for i in range(7)]   # round: the bow fist was solved on a round handle
parts += xm.sweep('grip', gp_path, gp_sec, A, 'wood')
# tiller (stock): deeper at the back (the butt), slimmer at the front
ts = np.linspace(-BACK, FRONT, 12)
t_path = [C0 + A * t for t in ts]
t_sec = []
for t in ts:
    f = (t + BACK) / (BACK + FRONT)
    h = TILLER_H if t < 0 else TILLER_H * (1.0 - 0.2 * f)
    w = TILLER_W * (1.15 - 0.25 * f)
    # rounded rectangle: an 8-gon with flat top for the bolt groove; points (along U, along S)
    sq = np.array([[1, -0.6], [1, 0.6], [0.6, 1], [-0.6, 1], [-1, 0.6], [-1, -0.6], [-0.6, -1], [0.6, -1]], float)
    t_sec.append(np.c_[sq[:, 0] * h / 2, sq[:, 1] * w / 2])
# the sweep's section plane uses (normal = U, binormal = A x U = S)
parts += xm.sweep('tiller', t_path, t_sec, U, 'wood')
# butt plate on the back end: a darker cap comes from the tiller cap
# prod: two limbs from the tiller front, swept back at the tips (a spanned bow), flat sections
PC = C0 + A * (FRONT - 0.035) + U * 0.002
span = np.array([0.0, 0.06, 0.12, 0.18, 0.235, 0.28, 0.315, 0.335])
back = np.array([0.0, -0.004, -0.014, -0.030, -0.050, -0.068, -0.080, -0.078])
wid = np.array([0.030, 0.028, 0.025, 0.022, 0.019, 0.016, 0.013, 0.011])
thk = np.array([0.016, 0.015, 0.014, 0.012, 0.011, 0.010, 0.009, 0.008])
prod_path = np.array([PC + S * sp * sgn + A * bk for sgn in (-1, 1) for sp, bk in zip(span[::-sgn], back[::-sgn])])
# one continuous prod from -span to +span (drop the duplicated centre)
left = [PC - S * sp + A * bk for sp, bk in zip(span[::-1], back[::-1])]
right = [PC + S * sp + A * bk for sp, bk in zip(span[1:], back[1:])]
prod_path = np.array(left + right)
pw = np.r_[wid[::-1], wid[1:]]
pt = np.r_[thk[::-1], thk[1:]]
p_sec = [xm.ellipse(8, h / 2, w / 2) for w, h in zip(pt, pw)]          # (along U: width, along A x U: thickness)
parts += xm.sweep('prod', prod_path, p_sec, U, 'prod')
tips = prod_path[[0, -1]]
# string spanned to the nut
NUT = C0 + A * 0.075 + U * (TILLER_H / 2 + 0.002)
for k, tip in enumerate(tips):
    sp = [tip + (NUT - tip) * f for f in np.linspace(0, 1, 6)]
    parts += xm.sweep(f'string{k}', sp, [xm.ellipse(4, 0.0022, 0.0022)] * 6, U, 'string')
# nut (a small steel drum on the tiller top) and the prod binding
parts += xm.sweep('nut', [NUT - S * 0.012, NUT + S * 0.012], [xm.ellipse(8, 0.009, 0.009)] * 2, U, 'steel')
parts += xm.sweep('binding', [PC - S * 0.028, PC + S * 0.028], [xm.ellipse(8, 0.027, 0.012)] * 2, U, 'steel')
# stirrup: a loop in front of the prod
loop = []
for th in np.linspace(-np.pi * 0.5, np.pi * 0.5, 9):
    loop.append(PC + A * (0.012 + 0.075 * np.cos(th)) + S * (0.040 * np.sin(th)))
parts += xm.sweep('stirrup', loop, [xm.ellipse(6, 0.0045, 0.0045)] * 9, U, 'steel')
# trigger lever under the tiller, behind the grip
TR = C0 - A * 0.09 - U * (TILLER_H * 0.6)
parts += xm.sweep('trigger', [TR, TR - U * 0.05 - A * 0.035], [xm.ellipse(6, 0.0045, 0.003)] * 2, U, 'steel')

# ---- texture atlas
SIZE = 512
scale = xm.pack(parts, SIZE, 0.0018)
rng = np.random.default_rng(7)
base = np.zeros((SIZE, SIZE, 3), np.float32)
rough = np.zeros((SIZE, SIZE), np.float32)
metal = np.zeros((SIZE, SIZE), np.float32)
noise = rng.random((SIZE, SIZE)).astype(np.float32)
grain = np.asarray(Image.fromarray((noise * 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(1)).resize(
    (SIZE, SIZE // 16)).resize((SIZE, SIZE), Image.Resampling.BILINEAR), np.float32) / 255
fine = np.asarray(Image.fromarray((noise * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)),
                  np.float32) / 255
COL = {'wood': (np.array([92, 56, 32]), 0.65, 0.0), 'prod': (np.array([44, 34, 28]), 0.45, 0.0),
       'string': (np.array([196, 186, 160]), 0.85, 0.0), 'steel': (np.array([150, 150, 156]), 0.35, 0.9)}
for p in parts:
    ox, oy, w, h = p.box
    x0, y0, x1, y1 = int(ox) - 3, int(oy) - 3, int(np.ceil(ox + w)) + 3, int(np.ceil(oy + h)) + 3
    c, r, m = COL[p.group]
    g = grain[y0:y1, x0:x1] if p.group in ('wood', 'prod') else fine[y0:y1, x0:x1]
    amp = {'wood': 0.35, 'prod': 0.25, 'string': 0.15, 'steel': 0.18}[p.group]
    shade = 1 + amp * (g - 0.5) * 2 + 0.08 * (fine[y0:y1, x0:x1] - 0.5)
    base[y0:y1, x0:x1] = c[None, None, :] * shade[..., None]
    rough[y0:y1, x0:x1] = r + 0.1 * (fine[y0:y1, x0:x1] - 0.5)
    metal[y0:y1, x0:x1] = m
img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), 'RGB')
mr = Image.fromarray(np.stack([np.zeros_like(rough), np.clip(rough, 0, 1) * 255, metal * 255], -1).astype(np.uint8))
out = HERE / 'export' / 'rob_crossbowman_crossbow.glb'
n = xm.write_glb(out, 'Crossbow', parts, {'base': img, 'mr': mr}, 'Crossbow')
(HERE / 'review' / 'crossbow').mkdir(parents=True, exist_ok=True)
img.save(HERE / 'review' / 'crossbow' / 'crossbow_basecolor.png')

# key points in Bow space
UNDER = C0 - U * (TILLER_H / 2)
pts = {'grip_centre': [0, 0, 0], 'tiller_axis': A.tolist(), 'up': U.tolist(), 'span': S.tolist(),
       'tiller_c0': C0.tolist(), 'tiller_h': TILLER_H, 'tiller_w': TILLER_W, 'tiller_under_c0': UNDER.tolist(), 'front': FRONT, 'back': BACK,
       'release': (C0 + A * (FRONT + 0.01) + U * (TILLER_H / 2 + 0.006)).tolist(), 'nut': NUT.tolist(),
       'prod_centre': PC.tolist(), 'triangles': int(n), 'texel_scale_px_per_m': float(scale)}
json.dump(pts, open(HERE / 'work' / 'l6b' / 'crossbow.json', 'w'), indent=1)
print('CROSSBOW', out, n, 'triangles; atlas', SIZE, 'px at', round(scale), 'px/m')

# the tiller alone (support_hand_rob.py's shaft for the left hand: the principal axis of this proxy is the tiller's)
proxy = xm.sweep('tiller', t_path, t_sec, U, 'wood')
xm.pack(proxy, 64, 0.02)
xm.write_glb(HERE / 'work' / 'l6b' / 'tiller_proxy.glb', 'Tiller', proxy,
             {'base': Image.new('RGB', (64, 64), (92, 56, 32))}, 'Tiller')
print('PROXY', HERE / 'work' / 'l6b' / 'tiller_proxy.glb')

# the grip alone (grip_audit_gate.py's handle for the right hand: in the gate's slab round the palm the tiller's
# underside and the trigger would join the grip and tilt its axis)
gproxy = xm.sweep('grip', gp_path, gp_sec, A, 'wood')
xm.pack(gproxy, 64, 0.02)
xm.write_glb(HERE / 'work' / 'l6b' / 'grip_proxy.glb', 'Grip', gproxy,
             {'base': Image.new('RGB', (64, 64), (92, 56, 32))}, 'Grip')
print('PROXY', HERE / 'work' / 'l6b' / 'grip_proxy.glb')
