"""Pose A of a man cut along Qwen's own painted outline instead of MMerge's stepped one.

usage: python men_mm6/own_outline.py <letter> <qwen painting (padded frame)>
Run after quality_pose.py <letter> A (its frame, portrait weight and leg alpha are used). Settings per man in
men_mm6/own_outline.json: jaw = the portrait's jaw line (frame px; the portrait ends there, below it Qwen's own neck
shows, which runs on into his chest), arms = [x where the shift starts, x where it is full, y start, y full, dx, dy]
(Qwen paints the arms nearer to the body than the layers lie: cut on MMerge's outline they lost thumb, fingertips and
the inner edge of the arm). Writes final/qwen_poseA.png and template/ (MMerge's layers, their alpha grown where the
painted figure reaches further, at most --grow canvas px and never past the layer's picture).

maleb was cut before align.py existed ("neck", "arms": his head is the portrait alone, his arms are moved by hand). The
other men's paintings lie on the portrait and on the layers to about a pixel (align.py), so Qwen's hair, ears, neck and
collar stay and only the face inside them is the portrait's ("head"): jaw = the jaw line down to which the portrait
goes, skin = the neck and chest opening, which takes the portrait's skin tone, fading out over the rows "fade".
Optional: off = shapes that are no figure, own = boxes where the portrait keeps its own outline (an earring), arc = a
line in the painted neck where the portrait had been cut off, dye = shapes whose hair takes another colour.
"""
import argparse
import json
import os
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import poses  # noqa: E402
from gaps import finger_gaps  # noqa: E402

ROW = dict(a=38, b=40, c=42, h=44, d=46, e=47, f=48, g=49)
ap = argparse.ArgumentParser()
ap.add_argument('m')
ap.add_argument('painting')
ap.add_argument('--grow', type=int, default=5)
a = ap.parse_args()
conf = json.load(open('men_mm6/own_outline.json'))[a.m]
W = f'work/men_mm6/male{a.m}'
F = f'{W}/final'


def smoothstep(v, start, full):
    t = np.clip((v - start) / (full - start), 0, 1)
    return t * t * (3 - 2 * t)


qwen = np.asarray(Image.open(a.painting).convert('RGB')).astype(float)
mask = np.asarray(Image.open(f'{W}/poses/maskP_A.png').convert('L')) > 127
H, L = mask.shape

rgb = qwen.copy()

# The figure: what differs from the backdrop as it lies around him; the legs (floor and shadow) from quality_pose.
outside = ~ndimage.binary_dilation(mask, iterations=22)
backdrop = None
for sigma in (90, 14):  # the wide one for narrow places without backdrop near (black leather passed for backdrop there)
    weight = ndimage.gaussian_filter(outside * 1.0, sigma)
    near = np.dstack([ndimage.gaussian_filter(rgb[..., k] * outside, sigma) for k in range(3)])
    near /= np.maximum(weight, 1e-6)[..., None]
    backdrop = near if backdrop is None else np.where((weight > 0.02)[..., None], near, backdrop)
figure = np.abs(rgb - backdrop).max(2) > 18
holes = ndimage.binary_fill_holes(figure) & ~figure
labels, n = ndimage.label(holes)
sizes = np.asarray(ndimage.sum(holes, labels, range(1, n + 1)))
inner = ndimage.binary_erosion(mask, iterations=16)
if 'head' in conf:  # pale collar trim is as light as the lit backdrop beside it
    inner[:480] = ndimage.binary_erosion(mask, iterations=7)[:480]
hands = np.zeros(mask.shape, bool)
yy, xx = np.mgrid[0:H, 0:L]
for x, y, rx, ry in json.load(open('work/men_mm6/parts_rigid.json'))[a.m][:2]:
    hands |= np.hypot((xx - x) / rx, (yy - y) / ry) < 1.2
figure |= np.isin(labels, 1 + np.flatnonzero(sizes < 60)) & ~hands  # small ones are art, in a hand finger gaps ...
figure &= ~(finger_gaps(rgb, hands) & (yy > 900))
figure |= inner & ~hands  # ... and grey metal inside the body is no backdrop
old = np.zeros(mask.shape, bool)
kept = np.asarray(Image.open(f'{F}/qwen_poseA.quality.png'))[..., 3] > 127
old[64:H - 64, 32:L - 32] = kept
legs = yy > conf['legs']
if 'head' in conf:
    hang = ((yy < 1110) & (xx > 650)) | ((yy < 1030) & (xx < 200))  # the hands hang down beside the thighs
    legs &= ~hang
figure = np.where(legs, old, figure)
figure = ndimage.binary_opening(figure, iterations=2)
labels, n = ndimage.label(figure)
figure = labels == 1 + np.argmax(ndimage.sum(figure, labels, range(1, n + 1)))

def shape(points):
    """A polygon in frame px as a mask."""
    drawn = Image.new('L', (L, H), 0)
    ImageDraw.Draw(drawn).polygon([tuple(p) for p in points], fill=255)
    return np.asarray(drawn) > 0


neck, head = conf.get('neck'), conf.get('head')
if neck:
    # Qwen's head goes away completely (its ears and jaw showed beside the portrait's as a second edge): above
    # neck['cut'] only the navy collar stays.
    cloth = ndimage.binary_opening(qwen[..., 2] >= qwen[..., 0] - 3, iterations=1) & figure
    labels, n = ndimage.label(cloth)
    cloth = np.isin(labels, 1 + np.flatnonzero(np.asarray(ndimage.sum(cloth, labels, range(1, n + 1))) > 1500))
    cloth = ndimage.gaussian_filter(cloth * 1.0, 3) > 0.5  # its edge against the black beard shadow is ragged
    for x0, y0, x1, y1 in neck.get('trim', []):  # a collar tip standing as a step before the neck
        cloth &= ~((xx >= x0) & (yy < y0 + (y1 - y0) * (xx - x0) / (x1 - x0)) & (yy > y1 - 40))
    collar = np.zeros(mask.shape, bool)
    for x0, x1, y0 in neck['collar']:
        collar |= (xx >= x0) & (xx <= x1) & (yy >= y0)
    figure &= (yy >= neck['cut']) | (cloth & collar)
else:
    for points in head.get('off', []):
        figure &= ~shape(points)
    for side, points in conf.get('line', []):  # an outline drawn through MMerge's steps: L the figure lies right of it
        at = np.interp(np.arange(H), [p[1] for p in points], [p[0] for p in points])[:, None]
        near = (yy >= points[0][1]) & (yy <= points[-1][1]) & (np.abs(xx - at) < 36)
        figure = np.where(near, (xx >= at) if side == 'L' else (xx <= at), figure)
    for x0, y0, x1, y1 in head.get('halo', []):  # lit backdrop between strands of hair
        pale = (rgb.max(2) - rgb.min(2) < 22) & (rgb.mean(2) > 62)
        pale[:, :x0], pale[:, x1:], pale[:y0], pale[y1:] = False, False, False, False
        figure &= ~ndimage.binary_propagation(pale & ~ndimage.binary_erosion(figure, iterations=2), mask=pale)

# Colours past the figure's edge come from inside it, so no backdrop mixes in.
core = ndimage.binary_erosion(figure, iterations=4)
if head:  # rim light on bracers and trousers
    core &= (yy < 380) | ndimage.binary_erosion(figure, iterations=6)
    core &= (xx < 700) | (yy < 800) | (yy > 960) | ndimage.binary_erosion(figure, iterations=11)
_, (iy, ix) = ndimage.distance_transform_edt(~core, return_indices=True)
rgb = np.where(core[..., None], rgb, rgb[iy, ix])
smooth = ndimage.gaussian_filter(figure * 1.0, 1.5)
coarse = ndimage.gaussian_filter(figure * 1.0, 7)  # Qwen copied MMerge's pixel stairs along the trousers
t = smoothstep(yy, conf['legs'] - 40, conf['legs'] + 40)
feet = smoothstep(yy, conf['feet'] - 30, conf['feet'] + 30)
t = t * (1 - feet)
if 'head' in conf:
    t[hang] = 0
if 'hip' in conf:  # belt end and vest tail stick out of the hip as single steps
    x0, x1, y0, y1 = conf['hip']
    t = np.maximum(t, ((xx > x0) & (xx < x1)) * smoothstep(yy, y0, y0 + 30) * (1 - smoothstep(yy, y1 - 30, y1)))
alpha = np.clip((smooth - 0.5) * 3 + 0.5, 0, 1) * (1 - t) + np.clip((coarse - 0.5) * 9 + 0.5, 0, 1) * t

# The portrait where head_place.py puts it.
eyes = json.load(open('men_mm6/eyes.json'))[a.m]
factor, sx, sy = json.load(open('work/men_mm6/head_place.json'))[a.m]
(px0, py0, px1, py1), (ex0, ey0, ex1, ey1) = eyes['portrait'], eyes['doll']
s = np.hypot(ex1 - ex0, ey1 - ey0) / np.hypot(px1 - px0, py1 - py0) * factor
source = np.asarray(Image.open(f'../../../assets_dev/engine/icons_x2/male{a.m}01.png').convert('RGBA')).astype(float)
at = [(yy - round((ey0 + ey1) / 2 - (py0 + py1) / 2 * s) - sy + 0.5) / s - 0.5,
      (xx - round((ex0 + ex1) / 2 - (px0 + px1) / 2 * s) - sx + 0.5) / s - 0.5]
face_alpha = ndimage.map_coordinates(source[..., 3] / 255, at, order=1)
face = np.dstack([ndimage.map_coordinates(source[..., k] * source[..., 3] / 255, at, order=1) for k in range(3)])
face /= np.maximum(face_alpha, 1e-3)[..., None]
# Opaque inside: poses.py cut repaints what is covered less than 99 % with the nearest covered colour.
solid = ndimage.binary_erosion(ndimage.binary_fill_holes(face_alpha > 0.5), iterations=2) & (face_alpha > 0.5)
face_alpha = np.where(solid, 1.0, np.clip((face_alpha - 0.05) / 0.85, 0, 1))
if neck:
    # The head is the portrait alone, with its own ears, jaw and upper neck, where head_place.py puts it.
    line = neck['jaw']  # the lower rim of the portrait's jaw shadow
    jaw_y = np.interp(np.arange(L), [p[0] for p in line], [p[1] for p in line])[None, :]
    below = yy - jaw_y
    # The portrait's neck colour column by column, carried down and turning into the chest's: one skin without a step.
    left, right = neck['sides']
    top = np.zeros((L, 3))
    for x in range(left, right + 1):
        y = int(jaw_y[0, x])
        top[x] = face[y + 4:y + 18, x].mean(0)
    top[:left], top[right + 1:] = top[left], top[right]
    top = ndimage.gaussian_filter1d(top, 5, axis=0, mode='nearest')
    down = smoothstep(yy, line[len(line) // 2][1], neck['chest_y'])[..., None]
    across = np.interp(np.arange(L), *neck['light'])[None, :, None]
    tone = top[None] * (1 - down) + np.array(neck['chest'], float) * across * down
    tone *= 1 + 0.03 * ndimage.gaussian_filter(np.random.default_rng(3).normal(size=(H, L)), 0.8)[..., None]
    region = shape(neck['region'])
    skin = ndimage.gaussian_filter((region & ~(cloth & figure)) * 1.0, 1.0)
    skin[(yy < neck['cut']) & (xx > right + 1)] = 0  # no skin tint on the collar tip beside the neck
    own = smoothstep(yy, neck['chest_y'] - 25, neck['chest_y'] + 10)  # Qwen's own chest, but not his beard's shadow
    own = own * smoothstep(ndimage.gaussian_filter(qwen.mean(2), 3) / np.maximum(tone.mean(2), 1), 0.6, 1.0)
    paint = (skin * (1 - own))[..., None]
    rgb = rgb * (1 - paint) + tone * paint
    alpha = np.maximum(alpha, skin * (yy < neck['chest_y']))
    keep = face_alpha * np.where((xx >= left - 3) & (xx <= right + 3), 1 - smoothstep(below, 4, 24),
                                 yy < neck['ears'])
    keep *= 1 - ndimage.gaussian_filter((cloth & figure & (yy > neck['ears'])) * 1.0, 0.8)
    keep[(yy > neck['ears'] + 10) & ((xx < left - 1) | (xx > right + 1))] = 0  # the portrait's neck flares at its cut
    rgb = rgb * (1 - keep[..., None]) + face * keep[..., None]
    alpha = np.maximum(alpha, keep)
    seam = ndimage.binary_closing(alpha > 0.5, iterations=4) & region
    alpha = np.where(ndimage.binary_erosion(alpha + seam > 0.5, iterations=3) & (yy < neck['chest_y'] + 20), 1.0, alpha)
else:
    # Only the face is the portrait's, faded into Qwen's hair, ears and jaw's edge inside the portrait's rim.
    jaw_y = np.interp(np.arange(L), [p[0] for p in head['jaw']], [p[1] for p in head['jaw']])[None, :]
    rim = ndimage.distance_transform_edt(face_alpha > 0.9)
    keep = smoothstep(rim, 3, head.get('feather', 14)) * (1 - smoothstep(yy - jaw_y, -6, 3))

    def skin_like(v):
        return (v[..., 0] > v[..., 1] * 1.12) & (v[..., 1] > v[..., 2]) & (v.mean(2) > 90) & (v.mean(2) < 215)

    cheeks = (keep > 0.98) & skin_like(face) & skin_like(rgb)
    gain = np.median(face[cheeks], 0) / np.median(rgb[cheeks], 0)
    gain = 1 + (gain - 1) * head.get('strength', 1.0)
    # Around it Qwen's hair and ears take the portrait's light (his lamp from the left greyed dark hair).
    skin = ndimage.gaussian_filter(shape(head['skin']) * 1.0, 1.5)
    inside = (rim > 8) & (yy < jaw_y - 8)
    n = ndimage.gaussian_filter(inside * 1.0, 9)
    pair = [np.dstack([ndimage.gaussian_filter(v[..., k] * inside, 9) for k in range(3)]) + 2 * n[..., None]
            for v in (face, rgb)]
    light = np.clip(pair[0] / np.maximum(pair[1], 1e-6), 0.35, 1.5)
    light = 1 + (light - 1) * (smoothstep(n, 0.01, 0.15) * (1 - skin))[..., None]
    rgb = np.clip(rgb * light, 0, 255)
    for x0, y0, x1, y1 in head.get('own', []):
        box = np.zeros(mask.shape)
        box[y0:y1, x0:x1] = 1
        box = ndimage.gaussian_filter(box, 2)
        keep = np.maximum(keep, box * face_alpha)
        alpha = alpha * (1 - box) + np.maximum(face_alpha, alpha * (keep > 0.99)) * box
    for points, colour, *every in head.get('dye', []):
        tone = np.array(colour, float) / np.mean(colour)
        navy = smoothstep(rgb[..., 2] - rgb[..., 0], 1, 8) * (rgb.mean(2) < 110)  # MMerge's blue hair, not the shirt
        soft = ndimage.gaussian_filter(shape(points) * (1.0 if every else navy), 1.5)[..., None]
        rgb = rgb * (1 - soft) + rgb.mean(2, keepdims=True) * tone * soft

    # One skin: neck and chest opening take the tone the portrait's cheeks have against Qwen's.
    lum = rgb.mean(2)
    around = ndimage.gaussian_filter(lum * skin, 16) / np.maximum(ndimage.gaussian_filter(skin, 16), 1e-3)
    calm = np.minimum(1, head.get('shine', 1.1) * around / np.maximum(lum, 1))  # white rim light along the neck
    calm = 1 - (1 - calm) * skin
    for x0, x1, y0, y1, dark in head.get('rim', []):  # white light along the neck's side: as dark as the skin at x1
        ref = ndimage.gaussian_filter1d(rgb[:, min(x1, x1 + 6):max(x1, x1 + 6)].mean(1), 6, axis=0)[:, None]
        k = np.clip((xx - x0) / (x1 - x0), 0, 1)
        dim = ref * (dark + (1 - dark) * k)[..., None]
        on = smoothstep(yy, y0 - 6, y0 + 6) * (1 - smoothstep(yy, y1 - 6, y1 + 6))
        on = on * (k < 1)
        on = ndimage.gaussian_filter(on * ((xx - x0) * np.sign(x1 - x0) > -4), 1)[..., None]
        rgb = rgb * (1 - on) + dim * on
    fade = 1 - smoothstep(yy, *head['fade'])
    rgb = rgb * calm[..., None] * (1 + (gain - 1) * (skin * fade)[..., None])
    if 'arc' in head:
        arc = np.interp(np.arange(L), [p[0] for p in head['arc']], [p[1] for p in head['arc']])[None, :]
        off = yy - arc
        above, under = (skin > 0.9) & (off < -4) & (off > -14), (skin > 0.9) & (off > 4) & (off < 14)
        step = np.median(rgb[under], 0) / np.median(rgb[above], 0)
        ease = smoothstep(off, -head.get('ease', 45), -1) * (off < 0) * skin
        rgb *= 1 + (step - 1) * ease[..., None]
        blur = np.dstack([ndimage.gaussian_filter(rgb[..., k], 6) for k in range(3)])
        near = (np.exp(-(off / 9) ** 4) * (skin > 0.95))[..., None]
        rgb = rgb * (1 - near) + blur * near
        print('arc step', np.round(step, 2))
    print('portrait skin against painted', np.round(gain, 3))
    rgb = rgb * (1 - keep[..., None]) + face * keep[..., None]
    alpha = np.where(ndimage.binary_erosion(alpha > 0.5, iterations=4) & (yy < head['fade'][1]), 1.0, alpha)

if head:
    # The viewer's right arm: MMerge's gap between two pieces became a white line along elbow and forearm.
    lum = np.maximum(rgb.mean(2), 1)
    vivid = (rgb.max(2) - rgb.min(2)) / lum
    flesh = (rgb[..., 0] > 1.2 * rgb[..., 1]) & (rgb[..., 1] > rgb[..., 2]) & (vivid > 0.42) & (lum > 60) & figure
    n = ndimage.gaussian_filter(flesh * 1.0, 9)
    ref = np.dstack([ndimage.gaussian_filter(rgb[..., k] * flesh, 9) for k in range(3)])
    ref /= np.maximum(n, 1e-3)[..., None]
    zone = sum((shape(points) * 1.0 for points in conf['arm_skin']), np.zeros(mask.shape))
    inside = ndimage.gaussian_filter(figure * 1.0, 6)
    pale = smoothstep(0.5 - vivid, 0, 0.12) * smoothstep(n / np.maximum(inside, 0.2), 0.05, 0.25)
    pale = pale * zone * (lum > 60)
    pale = ndimage.gaussian_filter(ndimage.grey_dilation(pale, size=5), 1.5)[..., None]
    flat = ref * np.clip(lum / np.maximum(ref.mean(2), 1), 0.8, 1.04)[..., None]
    rgb = rgb * (1 - pale) + flat * pale
    if 'armpit' in conf:  # the hanging arm's top, lit like the forearm, stood as a pale block at the cuirass
        x0, x1, y0, y1 = conf['armpit']
        shade = (1 - 0.45 * (1 - smoothstep(yy, y0, y1))) * 1.0
        there = ndimage.gaussian_filter(flesh * ((xx > x0) & (xx < x1) & (yy > y0 - 20) & (yy < y1)) * 1.0, 1)
        rgb = rgb * (1 - there * (1 - shade))[..., None]
    y0 = json.load(open(f'{W}/poses/poses.json'))['A'][1]

    def on_canvas(points):
        return shape([((x - 58) * 3 + 32, (y - y0) * 3 + 64) for x, y in points])

    for sigma, points in conf.get('arm_fold', []):  # Qwen's upper arm lay on the forearm like a second piece of skin
        region = on_canvas(points)
        rows = np.flatnonzero(region.any(1))
        edge = np.where(region, xx, 0).max(1)[rows]
        body = xx > np.interp(np.arange(H), rows, edge)[:, None] - 2
        bare = (rgb[..., 0] > 1.2 * rgb[..., 1]) & (rgb[..., 1] > rgb[..., 2]) & (vivid > 0.42) & (lum > 30) & figure
        bare = ndimage.binary_erosion(bare & ~body, iterations=3)
        n = ndimage.gaussian_filter(bare * 1.0, sigma)
        even = np.dstack([ndimage.gaussian_filter(rgb[..., k] * bare, sigma) for k in range(3)])
        even /= np.maximum(n, 1e-3)[..., None]
        even += 2 * ndimage.gaussian_filter(np.random.default_rng(7).normal(size=(H, L)), 1)[..., None]
        # Fading only down into the forearm, not towards the backdrop, the body or the sleeve.
        reach = ndimage.distance_transform_edt(region | ~figure | body | (yy < rows[0]))
        soft = (region * smoothstep(reach, 0, 44))[..., None]
        rgb = rgb * (1 - soft) + even * soft
    for colour, points in conf.get('cuff', []):  # lacing Qwen invented at the sleeve: too small, grey crumbs remained
        soft = ndimage.gaussian_filter(on_canvas(points) * 1.0, 1)[..., None]
        rgb = rgb * (1 - soft) + np.array(colour, float) * soft
    # The bright line of skin along the bracer's upper rim came out as single light pixels.
    band = (yy > (296 - y0) * 3 + 64) & (yy < (312 - y0) * 3 + 64) & (xx > 700) & (xx < 832)
    above = np.roll(np.dstack([ndimage.gaussian_filter(rgb[..., k], 3) for k in range(3)]), 16, axis=0)
    lum = rgb.mean(2)
    lit = band & (lum > 1.04 * above.mean(2)) & (rgb[..., 0] > 1.2 * rgb[..., 1]) & (rgb[..., 1] > rgb[..., 2])
    lit = ndimage.gaussian_filter(ndimage.binary_dilation(lit) * 1.0, 1)[..., None] * (lum > 75)[..., None]
    rgb = rgb * (1 - lit) + above * lit
    for points in conf.get('scratches', []):  # drawn lines on bare skin
        soft = ndimage.gaussian_filter(shape(points) * 1.0, 4)[..., None]
        plain = np.dstack([ndimage.gaussian_filter(ndimage.median_filter(rgb[..., k], 25), 3) for k in range(3)])
        plain += 2.5 * ndimage.gaussian_filter(np.random.default_rng(5).normal(size=(H, L)), 1)[..., None]
        rgb = rgb * (1 - soft) + plain * soft

# Then the arms go to their place.
dx, dy = np.zeros(mask.shape), np.zeros(mask.shape)
for x0, x1, y0, y1, mx, my in conf.get('arms', []):
    k = smoothstep(xx, x0, x1) * smoothstep(yy, y0, y1) * (1 - smoothstep(yy, conf['legs'], conf['legs'] + 30))
    dx += k * mx
    dy += k * my
at = [yy - dy, xx - dx]
rgb = np.dstack([ndimage.map_coordinates(rgb[..., k], at, order=1, mode='nearest') for k in range(3)])
alpha = ndimage.map_coordinates(alpha, at, order=1)
out = np.dstack([rgb, alpha * 255]).clip(0, 255).astype(np.uint8)[64:H - 64, 32:L - 32]
Image.fromarray(out, 'RGBA').save(f'{F}/qwen_poseA.png')

# MMerge's layers with room for the painted figure.
box = json.load(open(f'{W}/poses/poses.json'))['A']
width, height = box[2] - box[0], box[3] - box[1]
cover = np.zeros((756, 350))
cover[box[1]:box[3], box[0]:box[2]] = (out[:height * 3, :width * 3, 3] / 255).reshape(height, 3, width, 3).mean((1, 3))
_, (iy, ix) = ndimage.distance_transform_edt(out[..., 3] < 128, return_indices=True)
painted = np.zeros((756, 350, 3))
painted[box[1]:box[3], box[0]:box[2]] = out[iy, ix, :3][:height * 3, :width * 3].reshape(
    height, 3, width, 3, 3).mean((1, 3))
names, points = poses.assets(ROW[a.m]), poses.geometry(ROW[a.m])
os.makedirs(f'{W}/template', exist_ok=True)
for file in Path(f'{W}/mmerge').glob('*.png'):
    shutil.copy(file, f'{W}/template')
keys = ('bod', 'rhd', 'lho')
layers = {k: np.asarray(poses.layer(names, k, f'{W}/mmerge')).copy() for k in keys}
placed = {k: np.asarray(poses.placed(Image.fromarray(layers[k]), points[k], (350, 756)))[..., 3] > 0 for k in keys}
away = {k: ndimage.distance_transform_edt(~placed[k]) for k in keys}
new = (cover > 0) & ~np.logical_or.reduce(list(placed.values()))
nearest = np.argmin([away[k] for k in keys], 0)
lost = 0
for i, k in enumerate(keys):
    mine = new & (nearest == i)
    lost += int((mine & (away[k] > a.grow)).sum())
    mine &= away[k] <= a.grow
    if k == 'rhd':  # gaps of MMerge's arm layer beside the vest, where the painting has the arm
        gy, gx = np.mgrid[0:756, 0:350]
        beside = (gx < conf.get('vest', [0, 139])[1] + 3) & (gy > 235) & (gy < 325)
        mine |= (cover > 0) & ~placed[k] & (away[k] <= 6) & beside
    x, y = points[k][0] * 2, points[k][1] * 2
    h, l = layers[k].shape[:2]
    part = mine[y:y + h, x:x + l]
    lost += int(mine.sum() - part.sum())
    layers[k][:part.shape[0], :part.shape[1], :3][part] = painted[y:y + h, x:x + l][part]  # soft_edge.py mixes it in
    layers[k][:part.shape[0], :part.shape[1], 3][part] = 255
    # MMerge's half-transparent rim pixels, now inside the figure, would stay as a dotted line.
    soft = layers[k][..., 3]
    seen = cover[y:y + h, x:x + l]
    soft[:seen.shape[0], :seen.shape[1]][(soft[:seen.shape[0], :seen.shape[1]] > 0) & (seen > 0)] = 255
    Image.fromarray(layers[k]).save(f'{W}/template/{names[k]}.png')
    print(k, 'grown by', int(part.sum()), 'px')
print('figure pixels no layer can hold:', lost)
