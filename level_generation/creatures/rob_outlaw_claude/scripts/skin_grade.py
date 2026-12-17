#!/usr/bin/env python3
"""Arm skin to the face's tone (coordinator 2026-12-11: A and B hands and forearms rendered nearly white against the
dark cloak, Maestro's arms are tanned). After compose_tier.py and hands_tone.py, on textures/rob_<t>_raw_graded.png
(body set, layout raster work/raster2048.npz):
- target: the median, in linear RGB, of the tier's head paint skin (textures/rob_head_<t>_raw_graded.png texels on the
  head layout with hue 5-40 deg, saturation 0.2-0.65, value > 0.45: the face, not the hair, mask or hood);
- texels: triangles of the body whose three corners are dominated by a forearm, hand, finger or thumb joint (the
  hands and the forearm pieces), colour skin-like (hue <= 50 deg and saturation >= 0.1) or, on the hands only, pale
  (saturation < 0.1), value > 0.45, saturation < 0.65: the leather bracers are darker and stay, B's mail sleeves are
  grey; connected pieces under 12 texels dropped unless their triangle is mostly skin; darker texels
  enclosed by skin within 4 px join);
- each texel becomes the target colour times its luminance detail (linear luminance over its local mean: Gaussian,
  FLAT_SIGMA px, skin texels only), the broad level (local mean over the skin's median) kept only by
  1 - FLAT_STRENGTH, and its chroma detail (chroma over the local mean chroma) by CHROMA_DETAIL; feathered 2 px into
  the neighbouring texels. Broad lightness and hue are thus one level and one hue over hands and arms: Meshy paints
  A's forearms in pale patches (sRGB luminance up to 226 against the hands' flat 178; one global gain left a pale
  band at the wrist on the grip close-ups), and the no-cloak A's upper arms are orange where the toned hands are pink
  (one global gain turned the hands pink, hue 353 deg) (2026-12-11).
- <tier>=<luminance>: the target keeps the face texture's hue and saturation but is scaled (linear RGB, all channels)
  to that sRGB luminance (Rec. 709 of 0-255). The face paint is pale (A 235,170,144) and renders at ~102 only because
  the hood shades it; the arms are lit (texture ~ render), so the face's RENDERED luminance in the vs_maestro front shot
  (skin_measure.py) is the target: A 100, B 100 (Maestro's arms 90 / 80).
- <tier>=<luminance>+upper: also the upper arms and shoulders (no-cloak tier A, step 4: bare arms from the shoulder):
  triangles with a corner on an upper arm, clavicle or forearm joint, true skin colours only (hue 5-50 deg,
  saturation 0.15-0.65, value > 0.35; no pale greys, which B's mail sleeves would be).
Usage (project folder): skin_grade.py <tier>[=<luminance>[+upper]] [...]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
KEYS = ('Forearm', 'Hand', 'Finger', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky')
FLAT_SIGMA = 6.0
FLAT_STRENGTH = 0.85
CHROMA_DETAIL = 0.5
REC709 = np.array([0.2126, 0.7152, 0.0722])


def lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def hsv(c):
    return np.asarray(Image.fromarray((np.clip(c, 0, 1) * 255).round().astype(np.uint8)).convert('HSV'), np.float64) / 255


d = np.load(HERE / 'work' / 'lod0_before.npz')
jn = d['joint_names']
dom = jn[d['joints'][np.arange(len(d['joints'])), np.argmax(d['weights'], 1)]]
is_arm = np.array([any(k in str(n) for k in KEYS) and 'Ybase' not in str(n) for n in dom])
arm_tri = is_arm[d['tri']].all(1)
tri = np.load(HERE / 'work' / 'raster2048.npz')['tri_id']
cov = tri >= 0
region = np.zeros(tri.shape, bool)
region[cov] = arm_tri[tri[cov]]
# pale greys (Meshy's near-white hands) count only on the hands; on the forearms only true skin hues (B's no-cloak
# paint has light mail sleeves down to the bracers)
is_hand = np.array([any(k in str(n) for k in KEYS[1:]) and 'Ybase' not in str(n) for n in dom])
hand = np.zeros(tri.shape, bool)
hand[cov] = is_hand[d['tri']].all(1)[tri[cov]]
# "+upper": the upper arms and shoulders too (triangles with a corner on an upper arm, clavicle or forearm joint that
# are not all forearm/hand), true skin colours only (no pale greys: B's silver mail sleeves)
is_upper = np.array([any(k in str(n) for k in ('UpperArm', 'Clavicle')) for n in dom])
upper_tri = (is_upper[d['tri']].any(1) | is_arm[d['tri']].any(1)) & ~arm_tri
upper = np.zeros(tri.shape, bool)
upper[cov] = upper_tri[tri[cov]]
hcov = np.load(HERE / 'work' / 'head1_raster1024.npz')['tri_id'] >= 0

for arg in sys.argv[1:]:
    t, _, lum_target = arg.partition('=')
    lum_target, _, opt = lum_target.partition('+')
    reg = region | upper if opt == 'upper' else region
    head = np.asarray(Image.open(HERE / 'textures' / f'rob_head_{t}_raw_graded.png').convert('RGB'), np.float64) / 255
    hh = hsv(head)
    hue = hh[..., 0] * 360
    face = hcov & (hue >= 5) & (hue <= 40) & (hh[..., 1] >= 0.2) & (hh[..., 1] <= 0.65) & (hh[..., 2] > 0.45)
    target = np.median(lin(head[face]), 0)
    if lum_target:
        Y = lambda c: float(srgb(c) @ np.array([0.2126, 0.7152, 0.0722]) * 255)  # noqa: E731
        lo, hi = 0.0, 1.0
        for _ in range(40):
            k = (lo + hi) / 2
            lo, hi = (k, hi) if Y(target * k) < float(lum_target) else (lo, k)
        target = target * (lo + hi) / 2
    p = HERE / 'textures' / f'rob_{t}_raw_graded.png'
    col = np.asarray(Image.open(p).convert('RGB'), np.float64) / 255
    ch = hsv(col)
    chue = ch[..., 0] * 360
    skinlike = ((chue <= 50) & (ch[..., 1] >= 0.1)) | ((ch[..., 1] < 0.1) & hand)
    skin = region & (ch[..., 2] > 0.45) & (ch[..., 1] < 0.65) & skinlike
    true_skin = (chue >= 5) & (chue <= 50) & (ch[..., 1] >= 0.15) & (ch[..., 1] < 0.65)
    if opt == 'upper':
        skin |= upper & true_skin & (ch[..., 2] > 0.35)
    # isolated specks (leather highlights) out; thin triangle tips stay (an opening here left 1-2 px tips of the hand
    # triangles ungraded: pale specks on the close-ups, 2026-12-11)
    lab, n = ndimage.label(skin)
    size = np.bincount(lab.ravel())
    # ... unless the texel's triangle is mostly skin (a needle triangle's lone texel)
    frac = np.bincount(tri[cov], weights=skin[cov], minlength=len(arm_tri)) / \
        np.maximum(np.bincount(tri[cov], minlength=len(arm_tri)), 1)
    tri_skin = np.zeros(tri.shape, bool)
    tri_skin[cov] = frac[tri[cov]] >= 0.5
    skin &= (size[lab] >= 12) | tri_skin
    # darker creases and nails inside the skin (value <= 0.45) go with it, so the detail is not inverted
    closed = ndimage.binary_closing(skin, iterations=4)
    skin = closed & region & skinlike
    if opt == 'upper':
        skin |= closed & upper & (chue >= 5) & (chue <= 50) & (ch[..., 1] >= 0.1)
    L = lin(col)
    lum = np.maximum(L @ REC709, 1e-5)
    sk = skin.astype(np.float64)
    den = np.maximum(ndimage.gaussian_filter(sk, FLAT_SIGMA), 1e-6)

    def local(x):
        return ndimage.gaussian_filter(x * sk, FLAT_SIGMA) / den

    m = np.maximum(local(lum), 1e-5)
    M = float(np.median(lum[skin]))
    chroma = L / lum[..., None]
    cdev = chroma / np.maximum(np.stack([local(chroma[..., c]) for c in range(3)], -1), 1e-5)
    # the target colour times the texel's luminance detail (to its local mean), the broad level kept by 1 - FLAT_STRENGTH,
    # and the chroma detail (to the local mean chroma) by CHROMA_DETAIL
    level = (m / M) ** (1 - FLAT_STRENGTH) * (lum / m)
    new = srgb(target[None, None] * level[..., None] * np.clip(cdev, 0.5, 2.0) ** CHROMA_DETAIL)
    w = np.where(skin, 1.0, np.where(ndimage.binary_dilation(skin, iterations=2) & reg,
                                     ndimage.gaussian_filter(skin.astype(np.float64), 1.0), 0.0))
    out = col * (1 - w[..., None]) + new * w[..., None]
    Image.fromarray(np.clip(out * 255, 0, 255).round().astype(np.uint8)).save(p)
    print(f'{t}: face texels {int(face.sum())} target sRGB {np.round(srgb(target) * 255).astype(int).tolist()}; '
          f'arm skin texels {int(skin.sum())} median before {np.round(np.median(col[skin], 0) * 255).astype(int).tolist()} '
          f'after {np.round(np.median(out[skin], 0) * 255).astype(int).tolist()}')
