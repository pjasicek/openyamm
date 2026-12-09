#!/usr/bin/env python3
"""Kore's skies (lane T, T0-5): the built sky's textures, the presets and themes, their cook.

  kr_sky.py draw                 art/sky/source/: kr_sky_seams.png (the panel-seam grid, a colour cloud layer that
                                 tiles and stands still), kr_ring_ribs.png (hull ribs round the horizon, the lamp's
                                 rail at 40 degrees round the east: Firstleaf), kr_ring_ribs_w.png (the rail at 30 degrees
                                 round the west: Lastleaf)
  kr_sky.py write                art/sky/sky.yml (installs as worlds/kore/rendering/sky/sky.yml; lane W adds `maps`)
  kr_sky.py cook                 sources -> art/sky/work/cooked/engine/rendering/sky/<name>.oytex (BC7; the rings one
                                 level, the seam layer with mips) with output/kore/bin/openyamm_model_texture_cook;
                                 lane W's deliveries row copies them to worlds/kore/rendering/sky/

The seam layer is drawn, not painted: it must tile exactly and hold only the grid (the broken panel over the Fall is
lane P's structure, plan 10.11). A colour layer's texel is multiplied by the preset's cloud_lit, so the texel holds
the seam's colour divided by it (`seam_texel`). A ring's grey is its lighting (mix of cloud_shadow and cloud_lit),
its alpha its coverage; row 0 is the ring's top (`height`), the last row the horizon; u 0.5 is east.
"""
import argparse
import hashlib
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

REPO = Path(__file__).resolve().parents[6]
ART = Path(__file__).resolve().parents[1]
SKY = ART / 'sky'
SOURCE = SKY / 'source'
COOKED = SKY / 'work/cooked/engine/rendering/sky'
COOKER = REPO / 'output/kore/bin/openyamm_model_texture_cook'
TEX = 'worlds/kore/rendering/sky/'


def sun_direction(azimuth, elevation):
    """Toward the lamp in native XYZ (+X east, +Y north), azimuth from east toward north, as the bakes take it."""
    a, e = math.radians(azimuth), math.radians(elevation)
    return [round(math.cos(e) * math.cos(a), 6), round(math.cos(e) * math.sin(a), 6), round(math.sin(e), 6)]


# --------------------------------------------------------------------------------------------------- drawing

def periodic_noise(shape, scale, seed):
    rng = np.random.default_rng(seed)
    h, w = shape
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.fftfreq(w)[None, :]
    field = np.fft.ifft2(np.fft.fft2(rng.standard_normal(shape))
                         * np.exp(-((fx * w / scale) ** 2 + (fy * h / scale) ** 2))).real
    return (field - field.mean()) / max(field.std(), 1e-6)


def seam_texel(colour, cloud_lit):
    """The texel (sRGB 0-255) a colour layer needs so that texel^2.2 * cloud_lit is `colour` (linear)."""
    return np.clip((np.array(colour) / np.array(cloud_lit)) ** (1 / 2.2), 0, 1) * 255


def draw_seams():
    """A 4 x 4 grid of panels a repeat: thin seam lines (a darker recess with a faint lit edge), each panel a hair
    different in tone so the vault reads as built; alpha is the seams' and the panels' faint presence."""
    size = 1024
    panels = 4
    step = size // panels
    y, x = np.mgrid[:size, :size]
    dx = np.minimum(x % step, step - x % step)
    dy = np.minimum(y % step, step - y % step)
    line = np.exp(-(np.minimum(dx, dy) / 2.2) ** 2)
    edge = np.exp(-((np.minimum(dx, dy) - 4) / 1.6) ** 2) * (np.minimum(dx, dy) > 2)
    rng = np.random.default_rng(7)
    tone = rng.uniform(-1, 1, (panels, panels))[y // step, x // step]
    mottling = periodic_noise((size, size), 18, 8)
    # Colours relative to the vault (texel x cloud_lit = linear): seams a little darker and cooler, the lit edge a
    # little paler, panel faces almost the vault itself.
    dark = np.array([0.62, 0.72, 0.88])
    pale = np.array([0.95, 0.97, 1.0])
    face = np.array([0.8, 0.84, 0.9])
    colour = face[None, None, :] * (1 + 0.02 * tone[..., None] + 0.01 * mottling[..., None])
    colour = colour * (1 - line[..., None]) + dark * line[..., None]
    colour = colour * (1 - 0.6 * edge[..., None]) + pale * 0.6 * edge[..., None]
    alpha = np.clip(0.04 + 0.02 * tone + 0.28 * line + 0.12 * edge, 0, 1)
    rgba = np.dstack([np.clip(colour, 0, 1) * 255, alpha * 255])
    return Image.fromarray(np.clip(np.rint(rgba), 0, 255).astype(np.uint8), 'RGBA')


# The deck's vault, as the ring paints it (round 2, 2026-12-05: round 1's ribs were meridians, broad pale columns
# standing upright in the sky). A barrel vault over the square deck, its axis north to south: hoops spring from the
# east and west walls' tops and arch over in east-west planes, seen from the deck's centre at a lawn's eye height.
# Their legs leave the wall nearly upright and lean and curve toward the north or south as they climb (the intended
# views' ribs, first_v1 and first_v2, lean so); looking along the axis shows nested arches (f01_terrace, s02). The
# hoops are circular segments, so a leg leaves the wall already leaning inward and leans in the view from its foot.
VAULT_HALF = 32000.0                  # the walls' faces, cells 27.5 and 152.5 (outdoor.yml)
# The wall's top (5,120) over the eye: a lawn's eye (about 1,220) sees it 3,900 up, the terrace's (2,992, the
# highest on a deck) 2,128 up. The ring takes 2,600: from the terrace its painted wall meets the real walls' tops,
# from the lawns the real walls stand over it (it shows only past the far clip).
VAULT_SPRING = 2600.0
VAULT_RISE = 16000.0                  # the vault's crown over the wall tops
HOOPS = (6400.0, 19200.0, 32000.0)    # each hoop's distance north and south of the centre (the last: the end walls)
RIB_FOOT_DEG = 3.0                    # a rib's full width at the wall top, narrowing to RIB_TOP_DEG at 70 degrees up
RIB_TOP_DEG = 1.8


def hoop_curves(samples=24000):
    """Unit directions along every hoop (both sides of the centre), their unit normals on the sphere turned toward the
    deck's middle plane (the side the lamp lights: it hangs over the middle of an end wall), and their elevations."""
    radius = (VAULT_HALF ** 2 + VAULT_RISE ** 2) / (2 * VAULT_RISE)
    centre = VAULT_SPRING + VAULT_RISE - radius
    reach = math.asin(VAULT_HALF / radius)
    t = np.linspace(-reach, reach, samples)
    points, normals = [], []
    for d in HOOPS:
        for sign in (1.0, -1.0):
            p = np.stack([radius * np.sin(t), np.full_like(t, sign * d), centre + radius * np.cos(t)], 1)
            u = p / np.linalg.norm(p, axis=1, keepdims=True)
            tangent = np.gradient(u, axis=0)
            n = np.cross(u, tangent)
            n /= np.linalg.norm(n, axis=1, keepdims=True)
            n *= np.where(n[:, 1] * -sign >= 0, 1.0, -1.0)[:, None]
            points.append(u)
            normals.append(n)
    return np.concatenate(points), np.concatenate(normals)


def ring_directions(width, height, ring_height):
    """Unit view directions of the ring's texel centres (fs_sky.sc: u = atan2(y, x) / 2 pi + 0.5, v = 1 - z / h)."""
    v = (np.arange(height) + 0.5) / height
    u = (np.arange(width) + 0.5) / width
    z = (1 - v) * ring_height
    azimuth = (u - 0.5) * 2 * math.pi
    across = np.sqrt(1 - z ** 2)
    direction = np.stack(np.broadcast_arrays(np.cos(azimuth)[None, :] * across[:, None],
                                             np.sin(azimuth)[None, :] * across[:, None], z[:, None]), -1)
    # A texel's angular footprint: the larger of its width along the horizon and its height.
    footprint = np.maximum(2 * math.pi / width * across, ring_height / height / np.maximum(across, 0.05))
    return direction, z, footprint


PILASTER_STEP = 6400.0                # the far wall's pilasters, along each wall (the hoops spring from every other one)


def far_wall(direction, footprint, lamp_azimuth):
    """The ring's foot painted as the far hull wall seen from the deck's centre (outdoor.md: at a distance the real
    wall fades into haze and the painted one takes over in the same colour): its top at the wall's true elevation
    for each bearing (6.9 degrees at a wall's middle, 4.9 at the corners), pilasters every PILASTER_STEP, panel joints,
    a coping line, the faces lit by how they turn to the lamp (Firstleaf's east wall is backlit). Returns grey and
    coverage."""
    x, y, z = direction[..., 0], direction[..., 1], direction[..., 2]
    across = np.sqrt(np.maximum(1 - z ** 2, 1e-9))
    ew = np.abs(x) >= np.abs(y)                                   # an east or west wall is the one this ray meets
    reach = VAULT_HALF / np.maximum(np.abs(x), np.abs(y)) * across  # horizontal distance to the wall
    top = np.arctan2(VAULT_SPRING, reach)
    elevation = np.arcsin(z)
    cover = np.clip((top - elevation) / footprint + 0.5, 0, 1)
    along = np.where(ew, y, x) / np.maximum(np.abs(x), np.abs(y)) * VAULT_HALF   # place along the wall
    height = np.tan(elevation) * reach                            # over the eye; the top is VAULT_SPRING
    # Which way the wall faces (into the deck) against the lamp's bearing: the west wall faces east, and so on.
    facing = np.where(ew, np.where(x > 0, 180.0, 0.0), np.where(y > 0, 270.0, 90.0))
    lit = np.cos(np.radians(facing - lamp_azimuth))
    grey = 0.6 + 0.22 * lit
    unit = footprint * reach                                      # a texel's size on the wall, in map units
    pilaster = np.abs((along + PILASTER_STEP / 2) % PILASTER_STEP - PILASTER_STEP / 2)
    grey = grey + 0.08 * np.clip((180 - pilaster) / np.maximum(unit, 1), 0, 1)
    joint = np.abs((along + 1536) % 3072 - 1536)
    grey = grey - 0.1 * np.clip((40 - joint) / np.maximum(unit, 1) + 0.5, 0, 1)
    seam = np.abs(height - VAULT_SPRING * 0.45)
    grey = grey - 0.06 * np.clip((30 - seam) / np.maximum(unit, 1) + 0.5, 0, 1)
    coping = np.abs(height - (VAULT_SPRING - 90))
    grey = grey + 0.14 * np.clip((70 - coping) / np.maximum(unit, 1) + 0.5, 0, 1)
    return np.clip(grey, 0, 1), cover, top


def draw_ribs(lamp_azimuth, lamp_elevation, ring_height, rail=True):
    """The hull ribs (hoops of the vault, `hoop_curves`), each a narrow band close to the vault's own blue (grey 0.3 at
    half cover over the preset's `cloud_shadow`, which the vault presets set to a darker vault blue) with one lit edge
    toward the deck's middle, where the lamp hangs (grey 0.85, `cloud_lit`), and a faint shaded edge opposite; they
    spring from the far wall painted as the ring's foot (`far_wall`). The lamp's rail: a straight beam across the
    deck through the lamp, north to south (a great circle through the lamp, so it is straight in every view), as the
    views hang the disc on it. Azimuth from east toward north; ring u 0.5 is east and u grows toward the north."""
    from scipy.spatial import cKDTree
    width, height = 4096, 1024
    direction, z, footprint = ring_directions(width, height, ring_height)
    elevation = np.degrees(np.arcsin(z))
    points, normals = hoop_curves()
    half = np.radians(0.5 * (RIB_FOOT_DEG - (RIB_FOOT_DEG - RIB_TOP_DEG) * np.clip(elevation / 70.0, 0, 1)))
    flat = direction.reshape(-1, 3)
    distance, index = cKDTree(points).query(flat, distance_upper_bound=math.radians(RIB_FOOT_DEG))
    near = np.isfinite(distance)
    signed = np.zeros(len(flat))
    signed[near] = np.einsum('ij,ij->i', flat[near] - points[index[near]], normals[index[near]])
    signed = signed.reshape(height, width)
    near = near.reshape(height, width)
    half_rows = half[:, None]
    texel = footprint[:, None]
    cover = np.where(near, np.clip((half_rows - np.abs(signed)) / texel + 0.5, 0, 1), 0.0)
    across = signed / half_rows
    lit = np.clip((across - 0.42) / 0.14, 0, 1)
    shade = np.clip((-across - 0.62) / 0.14, 0, 1)
    body = 1 - lit - shade
    grey = body * 0.3 + lit * 0.85
    alpha = cover * (body * 0.5 + lit * 0.75 + shade * 0.62)
    # The far wall under them; a rib starts at its top.
    wall_grey, wall_cover, _top = far_wall(direction, np.broadcast_to(texel, direction.shape[:2]), lamp_azimuth)
    alpha = alpha * (1 - wall_cover)
    grey = grey * (1 - wall_cover) + wall_grey * wall_cover
    alpha = np.maximum(alpha, wall_cover)
    # The lamp's rail: the great circle through the lamp and the north and south points, +-75 degrees of it.
    lamp = np.array(sun_direction(lamp_azimuth, lamp_elevation))
    side = np.array([-math.sin(math.radians(lamp_azimuth)), math.cos(math.radians(lamp_azimuth)), 0.0])
    normal = np.cross(lamp, side)
    off = np.abs(direction @ normal)
    turn = np.degrees(np.arctan2(direction @ side, direction @ lamp))
    span = np.clip(1 - (np.abs(turn) / 75) ** 4, 0, 1)
    rail = np.clip((math.radians(0.11) - off) / texel + 0.5, 0, 1) * span * (wall_cover < 0.5) * float(rail)
    grey = np.where(rail > 0.3, 1.0, grey)
    alpha = np.maximum(alpha, rail * 0.85)
    # The ring's top edge fades over its last degrees into the seam layer.
    alpha = alpha * np.clip((math.degrees(math.asin(ring_height)) - elevation[:, None]) / 2.5, 0, 1)
    rgba = np.dstack([grey * 255] * 3 + [alpha * 255])
    return Image.fromarray(np.clip(np.rint(rgba), 0, 255).astype(np.uint8), 'RGBA')


# Ring heights (z = sin of the elevation the ring reaches) per deck: high enough for the rail at the lamp.
RING_FIRST = 0.97
RING_LAST = 0.97


# --------------------------------------------------------------------------------------------------- the Rind's night
# G1 sheet of the Rind r4 (2026-12-05): base's night_sky drew its Milky Way as a broad milky haze over every view
# (the sky's median 59 to 71 against the paintings' 7 to 44), because at the Rind's held 00:00 the stars' rotation is
# zero and the texture's own pole is the zenith whatever pole_elevation_deg says: the band, painted round the
# texture's equator, circles the horizon, where every view looks. None of the seven intended views shows a band (s01,
# the concept sky, does), so Kore's own star texture keeps the band's knots and dust lanes without its broad glow,
# narrows it, and tilts it to arch high overhead, meeting the horizon between the views' frames and faded below about
# 35 degrees. The aurora is a horizon ring of drawn curtains (its grey is the share of cloud_lit, green, against
# cloud_shadow, violet: the Rind has no clouds, so those two colours are the ring's), strongest in the north, where
# the views paint it.

BASE_STARS = REPO / 'assets_source/engine/rendering/sky/night_sky.png'
STARS_CROSS_DEG = 137.0     # the band meets the horizon at 137 and 317 degrees (from east toward north): no view's frame
STARS_TILT_DEG = 75.0       # its highest point 75 degrees up
# Raised 2026-12-05 (stint 7, lane D's rind r6 to r10 sheets): the curtains stood 9 to 35 degrees up, over the middle
# of every view that faces north (rind_v2: a third of the frame green, the painting's middle black with the aurora in
# its top-right corner; rind_v6: ours at one side, the painting's spanning the top). The views paint them high, about
# 20 to 50 degrees up, strongest toward the north-east: the ring now reaches 55 degrees.
AURORA_HEIGHT = 0.82        # the ring's top: sin of 55 degrees
AURORA_CENTRE_DEG = 65.0    # the envelope's peak bearing (0 east, 90 north): between north and north-east


def periodic_noise1d(n, cycles, seed):
    rng = np.random.default_rng(seed)
    f = np.fft.fftfreq(n) * n
    x = np.fft.ifft(np.fft.fft(rng.standard_normal(n)) * np.exp(-(f / cycles) ** 2)).real
    return (x - x.mean()) / max(x.std(), 1e-9)


def sphere_directions(h, w):
    """Unit directions of an equirect texture's texel centres (fs_sky.sc: u = atan2(y, x) / 2 pi + 0.5, v = acos(z)
    / pi; at rotation zero the texture's pole is the zenith)."""
    theta = (np.arange(h) + 0.5) / h * math.pi
    phi = ((np.arange(w) + 0.5) / w - 0.5) * 2 * math.pi
    return np.stack(np.broadcast_arrays(np.sin(theta)[:, None] * np.cos(phi)[None, :],
                                        np.sin(theta)[:, None] * np.sin(phi)[None, :], np.cos(theta)[:, None]), -1)


def draw_rind_stars():
    from scipy import ndimage
    rgb = np.asarray(Image.open(BASE_STARS).convert('RGB')).astype(float) / 255.0
    h, w = rgb.shape[:2]
    # The broad glow out, the knots, dust lanes and stars kept.
    glow = ndimage.gaussian_filter(rgb, sigma=(36, 36, 0), mode=('nearest', 'wrap', 'nearest'))
    detail = np.clip(rgb - 0.92 * glow, 0, None)
    # The band's middle row per column (the glow's weight), and a narrower band round it.
    lum = ndimage.gaussian_filter(glow.mean(2), sigma=(60, 60), mode=('nearest', 'wrap'))
    rows = np.arange(h)[:, None].astype(float)
    weight = lum ** 3
    centre = ndimage.gaussian_filter1d((weight * rows).sum(0) / np.maximum(weight.sum(0), 1e-12), 80, mode='wrap')
    near = np.exp(-((rows - centre[None, :]) / (11.0 / 180 * h)) ** 2)
    band = (detail * (0.35 + 0.65 * near[..., None]) + 0.12 * glow * near[..., None]) * 0.8
    # Tilted: each texel's direction turned back about the horizon line where the band will meet it.
    d = sphere_directions(h, w)
    axis = np.array([math.cos(math.radians(STARS_CROSS_DEG)), math.sin(math.radians(STARS_CROSS_DEG)), 0.0])
    a = -math.radians(STARS_TILT_DEG)
    s = d * math.cos(a) + np.cross(axis, d) * math.sin(a) + axis * (d @ axis)[..., None] * (1 - math.cos(a))
    su = (np.arctan2(s[..., 1], s[..., 0]) / (2 * math.pi) + 0.5) * w - 0.5
    sv = np.arccos(np.clip(s[..., 2], -1, 1)) / math.pi * h - 0.5
    out = np.stack([ndimage.map_coordinates(band[..., k], [sv, su], order=1, mode='grid-wrap') for k in range(3)], -1)
    lo, hi = math.sin(math.radians(15)), math.sin(math.radians(38))
    t = np.clip((d[..., 2] - lo) / (hi - lo), 0, 1)
    out *= (t * t * (3 - 2 * t))[..., None]
    return Image.fromarray(np.clip(np.rint(out * 255), 0, 255).astype(np.uint8), 'RGB')


def draw_aurora(width=4096, height=1024, seed=5):
    """Curtains of the aurora round the horizon: three folded ribbons of vertical rays, a sharp wavy lower edge,
    fading upward; gaps of dark sky between; strongest in the north (the views paint it there)."""
    u = (np.arange(width) + 0.5) / width
    phi = (u - 0.5) * 2 * math.pi
    v = (np.arange(height) + 0.5) / height
    elevation = np.degrees(np.arcsin((1 - v) * AURORA_HEIGHT))[:, None]
    envelope = 0.12 + 0.88 * np.clip(np.cos(phi - math.radians(AURORA_CENTRE_DEG)) + 0.15, 0, 1) ** 0.7
    total = np.zeros((height, width))
    lit_sum = np.zeros((height, width))
    # (base elevation, curtain length, strength, wobble of the lower edge in degrees, how much of it is not gap)
    for k, (base0, length0, strength, wobble, open_level) in enumerate(
            [(24.0, 17.0, 1.0, 5.0, 0.55), (31.0, 14.0, 0.7, 6.0, 0.35), (19.0, 12.0, 0.5, 3.5, 0.2)]):
        s = seed + 10 * k
        base = base0 + wobble * (0.8 * periodic_noise1d(width, 7, s) + 0.2 * periodic_noise1d(width, 22, s + 5))
        length = length0 * (1 + 0.3 * periodic_noise1d(width, 5, s + 1))
        bright = np.clip(0.5 + 0.5 * periodic_noise1d(width, 26, s + 2), 0, 1.5) ** 2
        gaps = np.clip(periodic_noise1d(width, 9, s + 3) + open_level, 0, 1)
        gaps = gaps * gaps * (3 - 2 * gaps)
        rays = 0.45 + 0.55 * np.clip(periodic_noise1d(width, 520, s + 4) * 0.45 + 0.5, 0, 1) ** 1.5
        t = (elevation - base[None, :]) / length[None, :]
        lower = np.clip((t + 0.08) / 0.16, 0, 1)
        lower = lower * lower * (3 - 2 * lower)
        profile = lower * np.exp(-np.clip(t, 0, None) * 2.2) * (1 - np.clip((t - 0.55) / 0.45, 0, 1))
        intensity = profile * (bright * gaps * rays * envelope * strength)[None, :]
        lit = np.clip(1.0 - np.clip(t - 0.25, 0, None) / 0.75 * 0.9, 0.1, 1.0)
        total += intensity
        lit_sum += intensity * lit
    grey = lit_sum / np.maximum(total, 1e-6)
    alpha = np.clip(total * 0.96, 0, 0.9)
    rgba = np.dstack([grey, grey, grey, alpha])
    return Image.fromarray(np.clip(np.rint(rgba * 255), 0, 255).astype(np.uint8), 'RGBA')


# --------------------------------------------------------------------------------------------------- the turned year's night
# Wave 4 (2026-12-05): after the ending (QBit 121060) the panels go clear at night (s04_night_garden): stars through the
# cracked underside of the ice, the Skylight as a pale moon, a deep blue night. The night proof (w2_night_r2) drew
# base's night: its milky band, a grey night (saturation 0.20 against s04's 0.52) and base's moon. The stars turn
# about the pole once a game day, so the ice is drawn even and faint everywhere (its drift does not read); it is built
# on the sphere (no pinching at the texture's poles).

NIGHT_POLE_DEG = 55.0
SKYLIGHT_DEGREES = 9.0      # s04 paints the Skylight about 9 to 12 degrees across


def sphere_noise(d, cells, seed):
    """Smooth value noise on unit directions d (..., 3): a random grid of `cells` per unit, trilinear, blurred."""
    from scipy import ndimage
    rng = np.random.default_rng(seed)
    n = cells * 2 + 4
    grid = ndimage.gaussian_filter(rng.standard_normal((n, n, n)), 1.0, mode='wrap')
    p = (d + 1.0) * cells + 1.5
    out = ndimage.map_coordinates(grid, [p[..., 0].ravel(), p[..., 1].ravel(), p[..., 2].ravel()], order=1,
                                  mode='wrap').reshape(d.shape[:-1])
    return (out - out.mean()) / max(out.std(), 1e-9)


def crack_lines(d, count, width, seed, warp=0.0):
    """Thin lines along the edges of a spherical Voronoi pattern (F2 - F1 small): ice cracks."""
    from scipy.spatial import cKDTree
    rng = np.random.default_rng(seed)
    points = rng.standard_normal((count, 3))
    points /= np.linalg.norm(points, axis=1, keepdims=True)
    q = d.reshape(-1, 3)
    if warp:
        q = q + warp * np.stack([sphere_noise(d, 6, seed + k).ravel() for k in range(3)], -1)
        q /= np.linalg.norm(q, axis=1, keepdims=True)
    distance, _ = cKDTree(points).query(q, k=2)
    return np.exp(-((distance[:, 1] - distance[:, 0]) / width) ** 2).reshape(d.shape[:-1])


def draw_night_ice():
    from scipy import ndimage
    h, w = 2048, 4096
    d = sphere_directions(h, w)
    # Base's stars without their band: the point-like detail only (each texel above its 3-texel neighbourhood).
    rgb = np.asarray(Image.open(BASE_STARS).convert('RGB')).astype(float) / 255.0
    stars = np.clip(rgb - ndimage.gaussian_filter(rgb, sigma=(3, 3, 0), mode=('nearest', 'wrap', 'nearest')), 0, None)
    stars = stars * 4.0
    # The ice: faint deep blue veils, thicker in patches, with cracks of two sizes in pale blue-white.
    veil = np.clip(0.45 + 0.45 * sphere_noise(d, 4, 91) + 0.25 * sphere_noise(d, 12, 92)
                   + 0.1 * sphere_noise(d, 40, 96), 0, 1.3)
    big = crack_lines(d, 90, 0.005, 93, warp=0.07) * np.clip(sphere_noise(d, 3, 97) * 0.7 + 0.5, 0, 1)
    small = crack_lines(d, 900, 0.002, 94, warp=0.03) * np.clip(sphere_noise(d, 9, 95) * 0.6 + 0.2, 0, 1)
    ice = np.array([0.014, 0.034, 0.08])[None, None, :] * veil[..., None]
    crack = np.array([0.05, 0.08, 0.12])[None, None, :] * np.clip(0.6 * big + 0.25 * small, 0, 1)[..., None]
    # Stars dim where the ice is thick.
    out = ice + crack + stars * (1.0 - 0.45 * veil)[..., None]
    return Image.fromarray(np.clip(np.rint(out * 255), 0, 255).astype(np.uint8), 'RGB')


def draw_skylight_moon(size=512):
    """The Great Skylight seen from the deck at night: a round window of eight wedge panes in a thin alloy rim, its
    ice lit pale blue-white with cracks (s04). A moon texture: neutral colour, alpha the disc."""
    y, x = (np.mgrid[:size, :size] + 0.5) / size * 2 - 1
    r = np.hypot(x, y)
    angle = np.arctan2(y, x)
    d = np.stack([x, y, np.sqrt(np.clip(1 - r * r, 0, 1))], -1)
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    ice = 0.78 + 0.1 * sphere_noise(d, 4, 97) + 0.05 * sphere_noise(d, 14, 98)
    cracks = np.clip(crack_lines(d, 70, 0.012, 99, warp=0.04), 0, 1)
    fill = np.array([0.70, 0.80, 0.96])[None, None, :] * ice[..., None] + np.array([0.1, 0.1, 0.06]) * cracks[..., None]
    rim = np.clip(1 - np.abs(r - 0.93) / 0.035, 0, 1)
    wedge = np.abs(((angle + math.pi / 8) / (math.pi / 4)) % 1 - 0.5) * 2 * (math.pi / 4) * r
    bars = np.clip(1 - wedge / 0.02, 0, 1) * (r > 0.12) * (r < 0.93)
    hub = np.clip(1 - np.abs(r - 0.1) / 0.03, 0, 1)
    frame = np.clip(rim + bars + hub, 0, 1)[..., None]
    colour = fill * (1 - frame) + np.array([0.32, 0.34, 0.38]) * frame
    alpha = np.clip((0.985 - r) / 0.02, 0, 1)
    rgba = np.dstack([np.clip(colour, 0, 1), alpha])
    return Image.fromarray(np.clip(np.rint(rgba * 255), 0, 255).astype(np.uint8), 'RGBA')


def night_tracks():
    """Base's zenith, horizon and fog tracks with its night keys turned to s04's deep blue (a child's keyed value
    replaces its parent's whole track, so the day keys are copied from base as they are)."""
    base = yaml.safe_load((REPO / 'assets_dev/engine/rendering/sky/sky.yml').read_text())['presets']['base']['keys']
    night = {'zenith': [0.003, 0.012, 0.034], 'horizon': [0.008, 0.03, 0.078], 'fog': [0.008, 0.022, 0.05]}
    edge = {'21:10': {'zenith': [0.008, 0.02, 0.06]}, '04:40': {'zenith': [0.008, 0.018, 0.052],
                                                                  'horizon': [0.07, 0.07, 0.12]}}
    keys = []
    for k in base:
        entry = {'time': k['time']}
        for value in ('zenith', 'horizon', 'fog'):
            entry[value] = night[value] if k['time'] in ('02:00', '22:00') else edge.get(k['time'], {}).get(value,
                                                                                                         k[value])
        keys.append(entry)
    return keys


def cmd_draw(_args):
    SOURCE.mkdir(parents=True, exist_ok=True)
    draw_night_ice().save(SOURCE / 'kr_night_ice.png')
    draw_skylight_moon().save(SOURCE / 'kr_moon_skylight.png')
    draw_rind_stars().save(SOURCE / 'kr_rind_stars.png')
    draw_aurora().save(SOURCE / 'kr_ring_aurora.png')
    draw_seams().save(SOURCE / 'kr_sky_seams.png')
    draw_ribs(0, 40, RING_FIRST).save(SOURCE / 'kr_ring_ribs.png')
    draw_ribs(180, 30, RING_LAST).save(SOURCE / 'kr_ring_ribs_w.png')
    # After the ending (QBit 121060) the lamp follows the clock (the presets have no sun_direction), so its fixed rail
    # would hang where the lamp no longer is: the turned year's ring has the ribs and the far wall only.
    draw_ribs(0, 40, RING_FIRST, rail=False).save(SOURCE / 'kr_ring_ribs_free.png')
    print('drew', sorted(p.name for p in SOURCE.glob('*.png')))


# --------------------------------------------------------------------------------------------------- presets

def key(time, zenith, horizon, fog, sun_glow, glow_strength, sun_disc, disc, cloud_lit, cloud_shadow, ambient,
        water_sun, water_sky, stars, haze, horizon_exponent=3.0, glow_exponent=8.0):
    return {'time': time, 'zenith': zenith, 'horizon': horizon, 'horizon_exponent': horizon_exponent, 'fog': fog,
            'sun_glow': sun_glow, 'sun_glow_exponent': glow_exponent, 'sun_glow_strength': glow_strength,
            'sun_disc': sun_disc, 'sun_disc_visibility': disc, 'cloud_lit': cloud_lit, 'cloud_shadow': cloud_shadow,
            'ambient_tint': ambient, 'water_sun': water_sun, 'water_sky': water_sky, 'stars': stars,
            'moon_visibility': 0.0, 'aerial_haze': haze}


# The black of space: the views' sky is about 7 in sRGB; [0.004 .. 0.02] drew as 25 to 32 (rind r4). fog stays the
# weather haze's colour (the distant ice keeps its tone).
BLACK = dict(zenith=[0.0006, 0.0008, 0.0013], horizon=[0.002, 0.0026, 0.0036], fog=[0.01, 0.013, 0.016])
# The ring's cloud_lit (the curtains' lower parts) and cloud_shadow (their tops). The engine multiplies both by 0.3 on
# a moonless night (SkyState.cpp MoonlessCloudLight; the Rind holds 00:00 with no moon), so they carry 1 / 0.3: the
# first game run drew the curtains at a third of the views' green (median 57 against 78 to 109, rind sky r1).
AURORA_GREEN = [0.32, 2.9, 1.15]
AURORA_VIOLET = [0.5, 0.17, 0.87]
# The deck's built sky: the seam layer stands still (speed 0) right over the vault; the rib ring rises from the wall
# tops. scale: a repeat of four panels spans about 17 degrees at the zenith.
SEAMS = {'texture': TEX + 'kr_sky_seams', 'mode': 'color', 'scale': 0.8, 'speed': 0.0, 'direction_deg': 0,
         'coverage': 1.0, 'softness': 0.5, 'opacity': 1.0, 'curvature': 0.3}


# The deck presets' cloud_shadow shades only clouds and the ring (no cloud layer of theirs uses it: the seam layer is a
# colour layer over cloud_lit), so it is the ribs' body colour: a darker vault blue (amber on Lastleaf) that the ring's
# grey 0.3 at half cover turns into a band close to the vault (round 2 of the ribs, 2026-12-05).
FIRST_SHADOW = [0.13, 0.22, 0.4]
# Lastleaf's ribs are paler and creamier than its vault in every view (last_v1, v2, v6: the low western lamp lights
# them from the side), so its rib body sits a little above the vault (wave 2, 2026-12-05; was [0.32, 0.17, 0.08]).
LAST_SHADOW = [0.62, 0.36, 0.2]


def presets():
    first_lit = [0.7, 0.67, 0.58]      # the ribs and seams' light: bone-white alloy in the held morning (views' ribs)
    last_lit = [0.95, 0.76, 0.54]     # cream: the ribs' lit faces in last_v1 and last_v6 (was [0.8, 0.58, 0.4])
    return {
        'kr_rind': {
            'inherits': 'base',
            'keys': [key('00:00', BLACK['zenith'], BLACK['horizon'], BLACK['fog'], [0, 0, 0], 0.0, [0, 0, 0], 0.0,
                         AURORA_GREEN, AURORA_VIOLET, [0.78, 0.88, 1.0], [0.2, 0.3, 0.35],
                         [0.02, 0.03, 0.04], 1.0, 0.2, horizon_exponent=5.0, glow_exponent=6.0)],
            'below_horizon': 'sky',
            'horizon_ring': {'texture': TEX + 'kr_ring_aurora', 'opacity': 1.0, 'height': AURORA_HEIGHT},
            'stars': {'texture': TEX + 'kr_rind_stars', 'density': 0.85, 'brightness': 1.4,
                      'pole_elevation_deg': 70}, 'clouds': []},
        'kr_first_morning': {
            'inherits': 'base',
            # Colours sampled from s02_sky_firstleaf and first_v1_arrival (linear); a light haze (P11 on kr_p1,
            # 2026-12-05: 0.75 washed the vault grey and hid the deck from the terrace).
            'keys': [key('08:30', [0.2, 0.33, 0.55], [0.42, 0.53, 0.66], [0.45, 0.54, 0.64], [1.0, 0.88, 0.66], 0.22,
                         [1.0, 0.95, 0.82], 1.0, first_lit, FIRST_SHADOW, [1.0, 0.99, 0.95], [1.0, 0.92, 0.78],
                         [0.3, 0.42, 0.56], 0.0, 0.2)],
            'sun_disc_degrees': 2.4, 'sun_direction': sun_direction(0, 40),
            'horizon_ring': {'texture': TEX + 'kr_ring_ribs', 'opacity': 0.95, 'height': RING_FIRST},
            'clouds': [dict(SEAMS)]},
        'kr_last_afternoon': {
            'inherits': 'base',
            # Colours from the intended views (linear medians of last_v1, v2 and v6: the vault's top 0.66, 0.34, 0.17;
            # near the horizon a paler peach), which win over s03_sky_lastleaf's darker tan (0.46, 0.24, 0.12; wave 2,
            # 2026-12-05). A light haze as Firstleaf's.
            'keys': [key('17:00', [0.66, 0.34, 0.17], [0.78, 0.46, 0.25], [0.72, 0.46, 0.28], [1.0, 0.7, 0.36], 0.4,
                         [1.0, 0.86, 0.6], 1.0, last_lit, LAST_SHADOW, [1.0, 0.92, 0.82], [1.0, 0.78, 0.5],
                         [0.4, 0.28, 0.2], 0.0, 0.25, glow_exponent=6.0)],
            'sun_disc_degrees': 2.4, 'sun_direction': sun_direction(180, 30),
            'horizon_ring': {'texture': TEX + 'kr_ring_ribs_w', 'opacity': 0.95, 'height': RING_LAST},
            'clouds': [dict(SEAMS)]},
        'kr_first_crown': {'inherits': 'kr_first_morning', 'sun_direction': sun_direction(0, 4)},
        'kr_last_cab': {'inherits': 'kr_last_afternoon', 'sun_direction': sun_direction(0, 30)},
        'kr_sun_rail': {
            'inherits': 'kr_rind',
            'keys': [key('12:00', BLACK['zenith'], BLACK['horizon'], BLACK['fog'], [1.0, 0.86, 0.6], 0.3,
                         [1.0, 0.95, 0.82], 1.0, [0.02, 0.025, 0.03], [0.005, 0.006, 0.008], [1.0, 0.97, 0.9],
                         [1.0, 0.92, 0.78], [0.02, 0.03, 0.04], 1.0, 0.2, horizon_exponent=5.0, glow_exponent=10.0)],
            'sun_disc_degrees': 2.4, 'sun_direction': sun_direction(0, 15), 'horizon_ring': {'opacity': 0.0}},
        # D13 and D14: the Rind's black and stars, no aurora (inventory D).
        'kr_midsummer': {'inherits': 'kr_rind', 'horizon_ring': {'opacity': 0.0}},
        # After the ending (121060): the held hour is released and the year turns, so the lamp follows the clock:
        # no sun_direction (the engine then takes skySunDirection(game minutes), SkyState.cpp) and base's keys give
        # day, dusk and night (lane O's P10, 2026-12-05: a pinned lamp kept 02:30 in full day). Their ring has no
        # rail. Their own nights (kr_night_ice, the Skylight moon) come in wave 4. The built sky stays.
        # Wave 4: their own night (s04): base's zenith, horizon and fog tracks with a deep blue night, stars through
        # the cracked ice (kr_night_ice), the Skylight as the moon (kr_moon_skylight).
        'kr_first_summer': {'inherits': 'base', 'sun_disc_degrees': 2.4, 'keys': night_tracks(),
                            'moon_texture': TEX + 'kr_moon_skylight', 'moon_disc_degrees': SKYLIGHT_DEGREES,
                            'stars': {'texture': TEX + 'kr_night_ice', 'density': 0.85, 'brightness': 1.0,
                                      'pole_elevation_deg': NIGHT_POLE_DEG},
                            'horizon_ring': {'texture': TEX + 'kr_ring_ribs_free', 'opacity': 0.95,
                                             'height': RING_FIRST},
                            'clouds': [dict(SEAMS)]},
        'kr_last_winter': {'inherits': 'base', 'sun_disc_degrees': 2.4, 'keys': night_tracks(),
                           'moon_texture': TEX + 'kr_moon_skylight', 'moon_disc_degrees': SKYLIGHT_DEGREES,
                           'stars': {'texture': TEX + 'kr_night_ice', 'density': 0.85, 'brightness': 1.0,
                                     'pole_elevation_deg': NIGHT_POLE_DEG},
                           'horizon_ring': {'texture': TEX + 'kr_ring_ribs_free', 'opacity': 0.95,
                                            'height': RING_LAST},
                           'clouds': [dict(SEAMS)]},
    }


THEMES = {
    # The rim glow was the aurora's stand-in before the ring (T0-5); since stint 7 it is only a faint green haze on
    # the northern horizon under the curtains (at 22 degrees and [0.04, 0.3, 0.14] it lit rind_v2's right half green
    # where the painting's sky is black).
    'kr_rind': {'preset': 'kr_rind', 'stars': 1.3,
                'rim_glow': {'direction_deg': 0, 'width_deg': 110, 'height_deg': 9, 'below_deg': 3,
                             'color': [0.015, 0.11, 0.05], 'day': 1.0, 'night': 1.0}},
    'kr_first_morning': {'preset': 'kr_first_morning'},
    'kr_last_afternoon': {'preset': 'kr_last_afternoon'},
    'kr_first_crown': {'preset': 'kr_first_crown'},
    'kr_last_cab': {'preset': 'kr_last_cab'},
    'kr_sun_rail': {'preset': 'kr_sun_rail'},
    'kr_midsummer': {'preset': 'kr_midsummer', 'stars': 1.3},
    'kr_first_summer': {'preset': 'kr_first_summer', 'sky_tint': [0.85, 0.95, 1.08], 'saturation': 1.05},
    'kr_last_winter': {'preset': 'kr_last_winter', 'sky_tint': [1.0, 1.0, 1.05], 'sun_tint': [0.95, 0.97, 1.05],
                       'saturation': 0.6, 'haze': 0.15},
}


def cmd_write(_args):
    data = presets()
    library = {'version': 1, 'aliases': {name: name for name in data}, 'presets': data, 'themes': THEMES}
    header = ('# Kore\'s sky presets and themes, written by level_generation/projects/web_world2/kore/art/tools/'
              'kr_sky.py write:\n# do not edit by hand. Installs as worlds/kore/rendering/sky/sky.yml (lane W\'s build '
              'adds the `maps` section\n# from outdoor.yml). Schema: level_generation/lighting/SKY_RENDERING.md; '
              'colours linear RGB. The held presets\n# have one key (every value constant: the sky keeps its hour '
              'before W-1 holds the clock); the lamp never\n# moves. Each theme pins its own preset, so a map entry '
              'needs only {theme: <name>}.\n')
    out = SKY / 'sky.yml'
    temporary = out.with_suffix('.tmp')
    temporary.write_text(header + yaml.safe_dump(library, sort_keys=False, default_flow_style=None, width=118))
    temporary.replace(out)
    result = subprocess.run([sys.executable, str(Path(__file__).parent / 'kr_sky_check.py'), str(out)])
    if result.returncode:
        sys.exit('the sky file fails its check')
    print('wrote', out)


def cmd_cook(_args):
    if not COOKER.is_file():
        sys.exit(f'no published cooker {COOKER}')
    COOKED.mkdir(parents=True, exist_ok=True)
    # Cooked into a staging folder and renamed into place: lane W's build copies the cooked folder whole and once caught
    # a cook halfway (2026-12-05 18:02). Run `cook` before `write`, so sky.yml never names a texture not yet there.
    staging = SKY / 'work/.cook_staging'
    staging.mkdir(parents=True, exist_ok=True)
    lines = []
    for source in sorted(SOURCE.glob('*.png')):
        target = staging / f'{source.stem}.oytex'
        # Horizon rings, star maps and moons are drawn without mips (as tools/cook_sky_textures.py does).
        mips = '0' if source.stem.startswith(('kr_ring_', 'kr_moon_')) or 'stars' in source.stem else '1'
        lines.append('\t'.join((str(source), str(target), 'bc7', 'linear', '0', mips, '8192', '0',
                                hashlib.sha256(source.read_bytes()).hexdigest()[:16], 'model')) + '\n')
    jobs = SKY / 'work/jobs_desktop.tsv'
    jobs.write_text(''.join(lines))
    result = subprocess.run([str(COOKER), str(jobs)], text=True, capture_output=True, check=True)
    for cooked in sorted(staging.glob('*.oytex')):
        cooked.replace(COOKED / cooked.name)
    print(result.stdout.strip().replace(str(staging), str(COOKED)))


def preview_sky(preset, ring, yaw, pitch, size=(1350, 900)):
    """The sky alone as fs_sky.sc draws it (gradient, the lamp's glow, the ring; no seams, haze or land) for a game
    camera (60 degree vertical lens, yaw and pitch in degrees, yaw from east toward north): display RGB."""
    keyframe = preset['keys'][0]
    w, h = size
    f = (h / 2) / math.tan(math.radians(30))
    y, p = math.radians(yaw), math.radians(pitch)
    forward = np.array([math.cos(p) * math.cos(y), math.cos(p) * math.sin(y), math.sin(p)])
    right = np.array([math.sin(y), -math.cos(y), 0.0])
    up = np.cross(right, forward)
    i, j = np.meshgrid((np.arange(w) + 0.5 - w / 2) / f, (h / 2 - np.arange(h) - 0.5) / f)
    d = forward + i[..., None] * right + j[..., None] * up
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    zen, hor = np.array(keyframe['zenith']), np.array(keyframe['horizon'])
    toward = (1 - np.clip(d[..., 2], 0, 1)) ** keyframe['horizon_exponent']
    colour = zen + (hor - zen) * toward[..., None]
    sun = np.array(preset.get('sun_direction', [0, 0, 1]))
    glow = np.array(keyframe['sun_glow']) * keyframe['sun_glow_strength']
    colour += glow * (np.maximum(d @ sun, 0) ** keyframe['sun_glow_exponent'] * (0.35 + 0.65 * toward))[..., None]
    ring_cfg = preset.get('horizon_ring', {})
    if ring is not None and ring_cfg.get('opacity', 0) > 0:
        texture = np.asarray(ring, float) / 255.0
        rh, rw = texture.shape[:2]
        height = ring_cfg['height']
        u = (np.arctan2(d[..., 1], d[..., 0]) / (2 * math.pi) + 0.5) * rw - 0.5
        v = (1 - np.clip(d[..., 2] / height, 0, 1)) * rh - 0.5
        u0, v0 = np.floor(u).astype(int), np.clip(np.floor(v).astype(int), 0, rh - 1)
        fu, fv = (u - u0)[..., None], (v - v0)[..., None]
        v1 = np.clip(v0 + 1, 0, rh - 1)
        sample = ((texture[v0, u0 % rw] * (1 - fu) + texture[v0, (u0 + 1) % rw] * fu) * (1 - fv)
                  + (texture[v1, u0 % rw] * (1 - fu) + texture[v1, (u0 + 1) % rw] * fu) * fv)
        ring_v = (1 - np.clip(d[..., 2] / height, 0, 1))[..., None]
        lit, shadow = np.array(keyframe['cloud_lit']), np.array(keyframe['cloud_shadow'])
        ring_colour = shadow + (lit - shadow) * sample[..., :1]
        ring_colour = ring_colour + (hor - ring_colour) * (0.2 + 0.6 * ring_v ** 3)
        a = sample[..., 3:4] * ring_cfg['opacity'] * (d[..., 2:3] < height)
        colour = colour * (1 - a) + ring_colour * a
    colour = np.where(d[..., 2:3] < 0, hor * 0.8, colour)
    return Image.fromarray(np.clip(np.clip(colour, 0, 1) ** (1 / 2.2) * 255, 0, 255).astype(np.uint8), 'RGB')


def cmd_preview(args):
    """Each view's painting beside the sky alone from its camera, to judge the ribs' width, tone and lean."""
    from PIL import ImageDraw
    data = presets()
    preset = dict(data[args.preset])
    if preset.get('inherits') not in (None, 'base'):
        merged = dict(data[preset['inherits']])
        merged.update(preset)
        preset = merged
    ring_name = preset['horizon_ring']['texture'].rsplit('/', 1)[-1]
    ring = Image.open(SOURCE / f'{ring_name}.png').convert('RGBA')
    views = yaml.safe_load((ART.parent / 'views/decks.yml').read_text())
    cameras = {view['id']: view['camera'] for deck in views['decks'].values() for view in deck if 'camera' in view}
    rows = []
    for view_id in args.views:
        camera = cameras[view_id]
        painting = Image.open(ART.parent / f'views/raw/{view_id}.png').convert('RGB').resize((675, 450))
        sky = preview_sky(preset, ring, camera.get('yaw', 0), camera.get('pitch', 0)).resize((675, 450))
        row = Image.new('RGB', (1350, 470), (18, 18, 24))
        row.paste(painting, (0, 20))
        row.paste(sky, (675, 20))
        ImageDraw.Draw(row).text((6, 4), f'{view_id} (view) | sky alone from its camera, {args.preset}',
                                 fill=(230, 220, 190))
        rows.append(row)
    sheet = Image.new('RGB', (1350, 470 * len(rows)))
    for k, row in enumerate(rows):
        sheet.paste(row, (0, 470 * k))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(args.out, quality=90)
    print('wrote', args.out)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    for name in ('draw', 'write', 'cook'):
        sub.add_parser(name)
    preview = sub.add_parser('preview')
    preview.add_argument('--preset', default='kr_first_morning')
    preview.add_argument('--out', type=Path, required=True)
    preview.add_argument('views', nargs='+')
    args = parser.parse_args()
    {'draw': cmd_draw, 'write': cmd_write, 'cook': cmd_cook, 'preview': cmd_preview}[args.command](args)


if __name__ == '__main__':
    main()
