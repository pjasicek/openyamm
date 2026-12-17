#!/usr/bin/env python3
"""Strand highlights in the Succubus's black hair (coordinator, 2026-12-11: the hair read as a black cap; "strand
highlights following the hair direction in the base colour, value about the Witch's hair contrast").

The strands come from the Witch A hair paint on the same mesh and UVs (rob_witch_claude/textures/wi_a_basecolor.png;
Meshy painted her blonde strands along the hair's own flow): its CIE L* high-pass inside the hair (L* minus a masked
Gaussian of sigma SIG texels) is added to the Succubus hair's L* at the gain that makes the Succubus hair's L* high-pass
std equal to the Witch's (bisection). Lifts are added in linear light as a near-neutral grey tinted by the hair's own
mean chromaticity (TINT of it), so the highlights stay grey-black; darkening scales the colour. Only hair texels (part 2,
the witch's head_tris.npz body UVs) change; texels within EDGE px of the hair's chart edge fade in.
Run after hair_clean_su.py, before neck_blend_su.py and gutter_fill.py; writes textures/su_basecolor.png in place
(compose_su.py --stage final restores the input). Args: none. Prints the L* high-pass std before, after and the target."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
WI = HERE.parent / 'rob_witch_claude'
D = np.load(WI / 'work/uv_v1_faces.npz')
SIG, EDGE, TINT = 16.0, 2.0, 0.35
path = HERE / 'textures/su_basecolor.png'
su = np.asarray(Image.open(path).convert('RGB')).astype(np.float64) / 255
wi = np.asarray(Image.open(WI / 'textures/wi_a_basecolor.png').convert('RGB')).astype(np.float64) / 255
N = su.shape[0]
assert wi.shape == su.shape, (wi.shape, su.shape)
im = Image.new('L', (N, N)); d = ImageDraw.Draw(im)
for f in np.nonzero((D['part'] == 2) & (D['head'] == 0))[0]:
    d.polygon([(float(u * N), float((1 - w) * N)) for u, w in D['UV'][f]], fill=255)
hair = np.asarray(im) > 0
inner = ndimage.binary_erosion(hair, iterations=2)


def lin(x):
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055)


def Y(rgb):
    return lin(rgb) @ np.array([0.2126, 0.7152, 0.0722])


def Lstar(y):
    return np.where(y > 216 / 24389, 116 * np.cbrt(y) - 16, y * 24389 / 27)


def Yof(L):
    return np.where(L > 8, ((L + 16) / 116) ** 3, L * 27 / 24389)


def highpass(L):
    w = ndimage.gaussian_filter(hair.astype(float), SIG)
    low = ndimage.gaussian_filter(np.where(hair, L, 0), SIG) / np.maximum(w, 1e-6)
    return np.where(hair, L - low, 0)


Lw, Ls = Lstar(Y(wi)), Lstar(Y(su))
bw = highpass(Lw)
target = float(bw[inner].std())
before = float(highpass(Ls)[inner].std())
fade = np.clip(ndimage.distance_transform_edt(hair) / EDGE, 0, 1)


def apply(k):
    return np.clip(Ls + k * bw * fade, 0.5 * Ls, 100)


lo, hi = 0.0, 4.0
for _ in range(40):
    k = 0.5 * (lo + hi)
    if highpass(apply(k))[inner].std() < target:
        lo = k
    else:
        hi = k
Ln = apply(k)
Ys, Yn = Y(su), Yof(Ln)
L0 = lin(su)
mean_rgb = L0[inner].mean(0)
tint = (1 - TINT) * np.ones(3) + TINT * mean_rgb / max(float(mean_rgb @ np.array([0.2126, 0.7152, 0.0722])), 1e-6)
up = (Yn > Ys)[..., None]
out = np.where(up, L0 + (Yn - Ys)[..., None] * tint, L0 * (Yn / np.maximum(Ys, 1e-6))[..., None])
res = np.where(hair[..., None], srgb(out), su)
after = float(highpass(Lstar(Y(res)))[inner].std())
Image.fromarray((res * 255).round().astype(np.uint8)).save(path)
print('HAIRSHEEN gain %.3f  L* high-pass std before %.2f after %.2f target (witch) %.2f  mean L* %.1f -> %.1f  texels %d'
      % (k, before, after, target, float(Ls[inner].mean()), float(Lstar(Y(res))[inner].mean()), int(hair.sum())))
