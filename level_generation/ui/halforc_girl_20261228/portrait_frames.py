"""The half-orc's 56 frames from portrait_paint.py's paintings: qNN.png -> <out dir>/girlgNN.png (118x158).

usage: python portrait_frames.py <master painting> <paintings dir> <out dir> [frame ...]

The master already has the framing of the game (six times its size). STILL frames take the master's place and outline
(only a small drift of the painting is taken back), so the head stands still in the game. HOME frames keep
the size and place given for them, PLACED ones the place of the picture they were painted from. No outline leaves the
originals' oval.
Frame 12 (stone) is frame 01 in grey with a mottled grain, as in girla's.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage, optimize

import brow
import expressions as W
import eyes
import portrait_paint
import skin_tone
import tilt

SIZE = (708, 948)
BRUISE = 1.0  # strength of the original's bruises in frame 11
# the originals' outlines together; one alone has notches in the hair that cut into the new heads
ROWS, COLUMNS = np.mgrid[:158, :118]
OVAL = (1 - np.hypot((ROWS - 78.4) / 79.8, (COLUMNS - 58.6) / 58.3)) * 58.3 + 0.5
OVAL = (OVAL.clip(0, 1) * 255).round().astype(np.uint8)


def edges(picture):
    grey = np.asarray(picture.convert('L').resize((236, 316), Image.LANCZOS)).astype(float)
    return ndimage.gaussian_filter(ndimage.gaussian_gradient_magnitude(grey, 1.3), 2)


def warp(image, p, mode='nearest'):
    return ndimage.affine_transform(image, p[:2], p[2:], order=1, mode=mode)


def fit(found, goal, window, scale, reach, shifts):
    """Scales (rows, columns) and shift that lay the edges found on the goal; the scales stay near the given one."""
    def cost(p):
        loose = max(0, abs(p[0] - p[1]) - 0.03) + max(0, abs(p[0] - scale) - reach) + max(0, abs(p[1] - scale) - reach)
        return 4 * loose - np.corrcoef(warp(found, p)[window].ravel(), goal[window].ravel())[0, 1]

    best = None
    for dy, dx in shifts:
        start = np.array([scale, scale, dy, dx], float)
        simplex = [start] + [start + step for step in np.diag([0.04, 0.04, 5, 5])]
        now = optimize.minimize(cost, start, method='Nelder-Mead', options=dict(initial_simplex=simplex, maxiter=300))
        best = now if best is None or now.fun < best.fun else best
    return np.concatenate([best.x[:2], best.x[2:] * 3]), -best.fun


def backdrop_of(pixels):
    """The grey behind her, which gets a little lighter and darker over the picture (a plane with a bend)."""
    corners = np.concatenate([pixels[:40, :60].reshape(-1, 3), pixels[:40, -60:].reshape(-1, 3)])
    sure = (np.abs(pixels - np.median(corners, 0)).max(2) < 20)
    sure = ndimage.binary_erosion(sure, iterations=8)
    rows, columns = (axis / 1000 for axis in np.mgrid[:pixels.shape[0], :pixels.shape[1]])
    terms = np.dstack([np.ones_like(rows), rows, columns, rows ** 2, columns ** 2, rows * columns])
    return terms @ np.linalg.lstsq(terms[sure][::7], pixels[sure][::7], rcond=None)[0]


def cut(picture):
    """The painting without backdrop (hair continued outwards, so no grey rim shows) and the shape of the head."""
    pixels = np.asarray(picture).astype(float)
    backdrop = backdrop_of(pixels)
    away = np.abs(pixels - backdrop).max(2)
    plain = ndimage.binary_opening(np.pad(away < 17, 4, mode='edge'), iterations=2)[4:-4, 4:-4]
    border = np.zeros(plain.shape, bool)
    border[0], border[:, 0], border[:, -1] = True, True, True
    outside = ndimage.binary_propagation(border & plain, mask=plain)
    # backdrop between a braid and the neck, which hair cuts off from the rest
    pockets, count = ndimage.label(plain & ~outside)
    if count:
        size = ndimage.sum_labels(plain, pockets, np.arange(count + 1))
        outside |= (size > 500)[pockets] & (pockets > 0)
    # the rim where fine hair mixes with the backdrop belongs to it as well: greyer than hair, never green as an ear
    green = pixels[..., 1] - pixels[..., 2] > 7
    mixed = (np.ptp(pixels, 2) < 30) & (np.abs(pixels.mean(2) - backdrop.mean(2)) < 55) & ~green
    mixed &= ndimage.distance_transform_edt(~outside) < 9
    outside = ndimage.binary_propagation(outside, mask=outside | mixed)
    rows, columns = np.mgrid[-12:13, -12:13]
    outside = ndimage.binary_opening(np.pad(outside, 20, mode='edge'), np.hypot(rows, columns) < 7)[20:-20, 20:-20]
    near = ndimage.distance_transform_edt(ndimage.binary_dilation(outside, iterations=6), return_distances=False,
                                          return_indices=True)
    shape = ndimage.binary_opening(~ndimage.binary_dilation(outside, iterations=2), iterations=5)
    pixels = pixels[near[0], near[1]]
    # narrow slits between the braids show the backdrop: hair in the shadow instead
    slits = (away < 26) & ~outside & ~green & (np.abs(np.mgrid[:SIZE[1], :SIZE[0]][1] - SIZE[0] / 2) > 125)
    slits = ndimage.binary_dilation(slits, iterations=2)
    near = ndimage.distance_transform_edt(slits, return_distances=False, return_indices=True)
    share = ndimage.gaussian_filter(slits.astype(float), 1)[..., None]
    pixels = pixels * (1 - share) + 0.6 * pixels[near[0], near[1]] * share
    return pixels, ndimage.gaussian_filter(shape.astype(float), 1.5)


def small(values):
    return np.asarray(Image.fromarray(values.clip(0, 255).astype(np.uint8)).resize((118, 158), Image.LANCZOS))


def lay(picture, p, behind=None):
    """behind: a finished frame that shows where the painting's hair is narrower than the frame."""
    pixels, shape = cut(picture)
    rgb = small(np.dstack([warp(pixels[..., c], p) for c in range(3)]))
    alpha = small(warp(shape, p).clip(0, 1) * 255)
    if behind is not None:
        alpha = behind[..., 3]
    alpha = np.minimum(alpha, OVAL)
    # rows and columns of the painting under each pixel; past its sides and bottom a few pixels of rim do no harm
    rows, columns = (ROWS * 6 + 3) * p[0] + p[2], (COLUMNS * 6 + 3) * p[1] + p[3]
    alpha = np.where((np.abs(columns - SIZE[0] / 2) > SIZE[0] / 2 + 6) | (rows > SIZE[1] + 26), 0, alpha)
    crown = np.flatnonzero(shape[4] > 0.5)  # hair that the painting's upper edge cuts off is closed with a flat arch
    if len(crown):
        half = np.ptp(crown) / 2 + 1
        arch = (half > 60) * 0.35 * half * (1 - ((columns - crown[0] - half) / half) ** 2)
        alpha = np.where(rows < 0, alpha * ((rows + arch) / 6 + 0.5).clip(0, 1), alpha).astype(np.uint8)
    return np.dstack([rgb, alpha])


def painting(path):
    return Image.open(path).convert('RGB').resize(SIZE, Image.LANCZOS)


def eyes_only(picture, master):
    """The master with the eyes of the painting, laid on it by the eyebrows and the bridge of the nose."""
    window = np.zeros((316, 236), bool)
    window[112:180, 44:190] = True
    shifts = [(down, 0) for down in (0, 4, -4, 20, -20, 33, -33)]  # looking up she may have raised her head
    p, quality = fit(edges(picture), edges(master), window, 1.0, 0.04, shifts)
    own, new = (np.asarray(image).astype(float) for image in (master, picture))
    new = np.dstack([warp(new[..., c], p) for c in range(3)])
    rows, columns = np.mgrid[:SIZE[1], :SIZE[0]]
    share = np.zeros(SIZE[::-1])
    for x, y in W.MARKS[1][:2]:
        share = np.maximum(share, np.clip((1 - np.hypot((columns - x) / 98, (rows - y - 6) / 58)) * 4, 0, 1))
    share = ndimage.gaussian_filter(share, 5)
    rim = (share > 0.02) & (share < 0.5)  # the skin around the eyes keeps the master's tone
    new = new * (own[rim].mean(0) / new[rim].mean(0))
    mixed = own + (new - own) * share[..., None]
    return quality, Image.fromarray(mixed.round().clip(0, 255).astype(np.uint8))


def mouth_only(picture, master, p):
    """The master with the mouth, the lower cheeks and the chin of the painting, whose drift p is taken back."""
    own, new = (np.asarray(image).astype(float) for image in (master, picture))
    new = np.dstack([warp(new[..., c], p) for c in range(3)])
    rows, columns = np.mgrid[:SIZE[1], :SIZE[0]]
    share = np.clip((1 - np.hypot((columns - 352) / 190, (rows - 700) / 205)) * 3.2, 0, 1)
    share = ndimage.gaussian_filter(share, 6)
    rim = (share > 0.02) & (share < 0.5) & (rows < 640)
    new = new * (own[rim].mean(0) / new[rim].mean(0))
    return Image.fromarray((own + (new - own) * share[..., None]).round().clip(0, 255).astype(np.uint8))


def face_on(picture, other, marks):
    """The other painting with the face of this one, which shows the same head up to a tenth larger."""
    window, best = np.zeros((316, 236), bool), None  # read from hair, ears and jaw: the eyes are shut now
    (x0, y0), (x1, y1), (x2, y2) = marks
    x, y = (x0 + x1 + x2) / 3, (y0 + y1 + y2) / 3
    rows, columns = np.mgrid[:SIZE[1], :SIZE[0]]
    window[20:296, 20:216] = True
    window[(np.hypot(columns - x, rows - y + 40) < 170)[1::3, 1::3]] = False
    for size in (1, 1.04, 1.08):
        middle = np.array([y, x]) / 3 * (1 - size)
        shifts = [tuple(middle + step) for step in (0, 6, -6)]
        now = fit(edges(picture), edges(other), window, size, 0.04, shifts)
        best = now if best is None or now[1] > best[1] else best
    p, quality = best
    own, new = (np.asarray(image).astype(float) for image in (other, picture))
    new = np.dstack([warp(new[..., c], p) for c in range(3)])
    tilt_ = np.arctan2(y1 - y0, x1 - x0)
    u, v = columns - x, rows - y
    u, v = u * np.cos(tilt_) + v * np.sin(tilt_), v * np.cos(tilt_) - u * np.sin(tilt_)
    share = ndimage.gaussian_filter(np.clip((1 - np.hypot(u / 212, (v - 10) / 235)) * 5, 0, 1), 6)
    return quality, Image.fromarray((own + (new - own) * share[..., None]).round().clip(0, 255).astype(np.uint8))


def straight(i, raw, folder):
    """A STILL frame in the master's place before it is made small."""
    master, picture = eyes.clear_white(raw), painting(Path(folder) / f'q{i:02}.png')
    tone = W.TINT.get(i, (1, 1)), W.IRIS.get(i, 1), i not in W.SICK
    picture = eyes.clear_white(skin_tone.like(picture, raw, *tone))
    p, quality = drift(picture, master)
    if i in W.MOUTH or i in W.WIDE:
        return quality, mouth_only(picture, brow.surprised(raw, *W.WIDE[i]) if i in W.WIDE else master, p)
    pixels = np.asarray(picture).astype(float)
    pixels = np.dstack([warp(pixels[..., c], p) for c in range(3)])
    picture = Image.fromarray(pixels.round().clip(0, 255).astype(np.uint8))
    return quality, mouth_only(master, picture, np.array([1, 1, 0, 0])) if i in W.CALM else picture


def drift(picture, master):
    # hair, headband and ears did not move: the drift is read from them, not from the face
    window = np.ones((316, 236), bool)
    window[95:260, 50:190] = False
    return fit(edges(picture), edges(master), window, 1.0, 0.04, [(0, 0), (4, 0), (-4, 0)])


def frame(job):
    i, master_path, folder = job
    master, home, quality = painting(master_path), np.array([1, 1, 0, 0]), 1.0
    if i in W.GAZE:
        return i, quality, lay(eyes.gaze(master, *W.GAZE[i]), home)
    if i in W.TILTED:
        source, degrees, jaw, look = W.TILTED[i]
        head = eyes.gaze(master, *look) if source == 1 else straight(source, master, folder)[1]
        return i, quality, lay(tilt.tilted(head, degrees, jaw), home)
    raw, master = master, eyes.clear_white(master)
    if i == 4:  # asleep: her own head with the lids of frame 13, laid on its side
        lids = skin_tone.like(painting(Path(folder) / 'q13.png'), raw)
        quality, lids = eyes_only(lids, raw)
        return i, quality, lay(portrait_paint.laid(lids, W.MARKS[1], W.MARKS[4]), home)
    if i in W.STILL and i not in W.EYES:
        quality, picture = straight(i, raw, folder)
        return i, quality, lay(picture, home, behind=lay(master, home))
    if i == 1:
        return i, quality, lay(master, home)
    if i == 12:  # stone: her own light and shade without colour, light patches and pits in the grain
        face = lay(master, home)
        light = face[..., :3].astype(float).mean(2)
        inside = face[..., 3] > 128
        light = (light - light[inside].mean()) / light[inside].std()
        noise = np.random.default_rng(12).normal(size=(3, 158, 118))
        patches, middle, fine = (ndimage.gaussian_filter(layer, sigma) for layer, sigma in
                                 zip(noise, ((1.7, 2.4), (0.9, 1.3), 0.5)))
        patches, middle, fine = (layer / layer.std() for layer in (patches, middle, fine))
        grain = 30 * np.tanh(1.6 * (patches - 0.35)) + 9 * middle + 5 * fine
        light = 98 + 52 * light + grain * (0.35 + 0.65 * np.clip((light + 1.6) / 1.6, 0, 1))
        return i, 1.0, np.dstack([light, light, light * 1.02, face[..., 3]])
    if i == 36:  # another frame sinking out of the picture
        old = [np.asarray(portrait_paint.original(n)).astype(float) for n in (1, 36)]
        solid = ndimage.binary_erosion(old[1][..., 3] > 250, iterations=3)
        solid[:50] = False
        shifts = range(20, 70)
        down = min(shifts, key=lambda d: np.abs(np.roll(old[0], d, 0) - old[1])[solid][:, :3].mean())
        down += 3  # no rim of the lips at the lower edge
        moved = np.roll(frame((W.PEEK, master_path, folder))[2], down, 0)
        moved[:down, :, 3] = 0
        moved[..., 3] = np.minimum(moved[..., 3], OVAL)
        return i, down, moved
    if i == 11:  # frame 4 with the original's own bruises (what its frame 11 changes)
        _, quality, sleeping = frame((4, master_path, folder))
        hurt, healthy = (np.asarray(portrait_paint.original(n)).astype(float)[..., :3] for n in (11, 4))
        hurt, healthy = (ndimage.gaussian_filter(picture, (1, 1, 0)) for picture in (hurt, healthy))
        change = np.clip((hurt + 8) / (healthy + 8), 0.3, 1.15)
        rows, columns = np.mgrid[0:158, 0:118]
        inside = np.clip((1 - np.hypot((columns - 60) / 48, (rows - 70) / 36)) * 5, 0, 1)[..., None]
        sleeping[..., :3] = (sleeping[..., :3] * (1 + (change - 1) * inside * BRUISE)).clip(0, 255)
        return i, quality, sleeping
    picture = painting(Path(folder) / f'q{i:02}.png')
    own = raw
    if i in W.PLACED:  # the skin is compared with her own head in the same place
        own = portrait_paint.laid(raw, W.MARKS[1], W.MARKS[W.FACE.get(i, i)])
    picture = skin_tone.like(picture, own, W.TINT.get(i, (1, 1)), W.IRIS.get(i, 1), i in W.PLACED)
    picture = eyes.clear_white(picture)
    if i in W.EYES:
        quality, blink = eyes_only(picture, master)
        return i, quality, lay(blink, home, behind=lay(master, home))
    if i in W.HOME:
        size, down = W.HOME[i]
        middle = np.array(SIZE[::-1]) / 2
        return i, quality, lay(picture, np.array([1 / size, 1 / size, *(middle - (middle + (down * 6, 0)) / size)]))
    if i in W.PLACED:  # already painted in place: only a small drift from its start picture
        n = W.FACE.get(i, i)
        if n != i:
            other = eyes.clear_white(skin_tone.like(painting(Path(folder) / f'q{n:02}.png'), own, straight=True))
            picture = face_on(picture, other, W.MARKS[n])[1]
        window = (slice(20, 296), slice(20, 216))
        p, quality = fit(edges(picture), edges(painting(Path(folder) / f's{n:02}.png')), window, 1.0, 0.04, [(0, 0)])
        return i, quality, lay(picture, p)
    raise ValueError(f'frame {i} is neither STILL, HOME nor PLACED')


def main():
    master, folder, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    wanted = [int(v) for v in sys.argv[4:]] or range(1, 57)
    with ProcessPoolExecutor(8) as pool:
        for i, quality, picture in pool.map(frame, [(i, master, folder) for i in wanted]):
            name = f'{portrait_paint.GIRL}{i:02}.png'
            Image.fromarray(picture.clip(0, 255).astype(np.uint8), 'RGBA').save(out / name)
            print(f'{i:02} fit {quality:.3f}')


if __name__ == '__main__':
    main()
