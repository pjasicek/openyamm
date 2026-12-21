"""A portrait's 56 frames from portrait_paint.py's paintings: qNN.png -> <out dir>/<girl>NN.png (118x158).

usage: python portrait_frames.py <girl> <master painting> <paintings dir> <out dir> [frame ...]

The master is laid on the original frame 01 by eyes, nose and mouth. STILL frames take the master's place and outline
(only a small drift of the painting is taken back), so the head stands still in the game. TURNED frames are laid on
their own original. No outline leaves the originals' oval; where the painted hair is narrower it follows the hair.
Frame 12 (stone) is the new face in the original's stone.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage, optimize

import portrait_paint

W = portrait_paint.W
SIZE = (708, 948)
LOOSE = getattr(W, 'LOOSE', False)  # loose hair: gaps and missing strands at the rim are filled
BRUISE = 1.0  # strength of the original's bruises in frame 11
# the originals' outlines together; one alone has notches in the hair that cut into the new heads
ROWS, COLUMNS = np.mgrid[:158, :118]
OVAL = (1 - np.hypot((ROWS - 78.4) / 79.8, (COLUMNS - 58.6) / 58.3)) * 58.3 + 0.5
OVAL = (OVAL.clip(0, 1) * 255).round().astype(np.uint8)
FEATURES = (slice(125, 235), slice(45, 190))  # eyes to mouth, at a third of the size


def edges(picture):
    grey = np.asarray(picture.convert('L').resize((236, 316), Image.LANCZOS)).astype(float)
    return ndimage.gaussian_filter(ndimage.gaussian_gradient_magnitude(grey, 1.3), 2)


def warp(image, p, mode='nearest'):
    return ndimage.affine_transform(image, p[:2], p[2:], order=1, mode=mode)


def on_grey(frame):
    big = frame.resize(SIZE, Image.LANCZOS)
    grey = Image.new('RGBA', SIZE, (128, 128, 128, 255))
    grey.alpha_composite(big)
    return grey.convert('RGB')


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


def cut(picture):
    """The painting without backdrop (hair continued outwards, so no grey rim shows) and the shape of the head."""
    pixels = np.asarray(picture).astype(float)
    backdrop = np.median(np.concatenate([pixels[:40, :60].reshape(-1, 3), pixels[:40, -60:].reshape(-1, 3)]), 0)
    near = (np.ptp(pixels, 2) < 16) & (np.abs(pixels.mean(2) - backdrop.mean()) < 45)  # also a patchy grey
    plain = ndimage.binary_opening((np.abs(pixels - backdrop).max(2) < 22) | near, iterations=2)
    border = np.zeros(plain.shape, bool)
    border[0], border[:, 0], border[:, -1] = True, True, True
    outside = ndimage.binary_propagation(border & plain, mask=plain)
    gaps = np.zeros(plain.shape, bool)
    if LOOSE:
        gaps = ndimage.binary_opening(np.abs(pixels - backdrop).max(2) < 30, iterations=2) & ~outside
        gaps &= ndimage.distance_transform_edt(~outside) < 60
    near = ndimage.distance_transform_edt(ndimage.binary_dilation(outside | gaps, iterations=6), return_distances=False,
                                          return_indices=True)
    shape = ndimage.binary_opening(~ndimage.binary_dilation(outside, iterations=2), iterations=5)
    return pixels[near[0], near[1]], ndimage.gaussian_filter(shape.astype(float), 1.5)


def small(values):
    return np.asarray(Image.fromarray(values.clip(0, 255).astype(np.uint8)).resize((118, 158), Image.LANCZOS))


def lifted(p):
    """The placing p with room below the chin: the words' NECK is the head's size and how far it goes up."""
    size, up = getattr(W, 'NECK', (1.0, 0))
    p = np.array(p, float)
    p[2:] += p[:2] * (np.array(SIZE[::-1]) / 2 * (1 - 1 / size) + np.array([up / size, 0]))
    p[:2] /= size
    return p


def lay(picture, p, behind=None):
    """behind: a finished frame that shows where the painting's hair is narrower than the frame."""
    pixels, shape = cut(picture)
    rgb = small(np.dstack([warp(pixels[..., c], p) for c in range(3)]))
    alpha = small(warp(shape, p).clip(0, 1) * 255)
    if behind is not None and not LOOSE:
        alpha = behind[..., 3]
    elif behind is not None:
        share = alpha[..., None] / 255
        rgb = (rgb * share + behind[..., :3] * (1 - share)).round().astype(np.uint8)
        alpha = behind[..., 3]
    alpha = np.minimum(alpha, OVAL)
    # rows and columns of the painting under each pixel; past its sides and bottom a few pixels of rim do no harm
    rows, columns = (ROWS * 6 + 3) * p[0] + p[2], (COLUMNS * 6 + 3) * p[1] + p[3]
    alpha = np.where((np.abs(columns - SIZE[0] / 2) > SIZE[0] / 2 + 26) | (rows > SIZE[1] + 26), 0, alpha)
    crown = np.flatnonzero(shape[4] > 0.5)  # hair that the painting's upper edge cuts off is closed with a flat arch
    if len(crown):
        half = np.ptp(crown) / 2 + 1
        arch = (half > 60) * 0.35 * half * (1 - ((columns - crown[0] - half) / half) ** 2)
        alpha = np.where(rows < 0, alpha * ((rows + arch) / 6 + 0.5).clip(0, 1), alpha).astype(np.uint8)
    return np.dstack([rgb, alpha])


def painting(path):
    return Image.open(path).convert('RGB').resize(SIZE, Image.LANCZOS)


def place(master):
    first = on_grey(portrait_paint.original(1))
    shifts = [(dy + 7, dx + 6) for dy in (-25, -15, -5) for dx in (-6, 0, 6)]
    return fit(edges(master), edges(first), FEATURES, 0.95, 0.08, shifts)


def frame(job):
    i, master_path, folder = job
    master, original = painting(master_path), portrait_paint.original(i)
    home, quality = place(master)
    if i == 1:
        return i, quality, lay(master, lifted(home))
    if i == 12:  # the light and dark of the original's stone on the new face
        face = lay(master, lifted(home))
        stone = np.asarray(original).astype(float)
        move = lifted((1, 1, 0, 0)) / (1, 1, 6, 6)  # the grain goes with the face, else its mouth shows twice
        stone[..., :3] = np.dstack([warp(stone[..., c], move) for c in range(3)])
        grain = stone[..., :3].mean(2) - ndimage.gaussian_filter(stone[..., :3].mean(2), 4)
        beads = getattr(W, 'NECKLACE', len(grain))  # row of the original's necklace: the grain above it, mirrored
        grain[beads:] = grain[2 * beads - len(grain):beads][::-1]
        light = face[..., :3].mean(2)
        inside = face[..., 3] > 128
        light = (light - light[inside].mean()) / light[inside].std() * stone[..., :3].mean(2)[inside].std() * 0.9
        light = light + stone[..., :3].mean(2)[inside].mean() + 0.75 * grain
        return i, 1.0, np.dstack([light, light, light * 1.02, np.minimum(face[..., 3], stone[..., 3])])
    if i == 36:  # another frame sinking out of the picture
        old = [np.asarray(portrait_paint.original(n)).astype(float) for n in (1, 36)]
        solid = ndimage.binary_erosion(old[1][..., 3] > 250, iterations=3)
        solid[:50] = False
        shifts = range(20, 70)
        down = min(shifts, key=lambda d: np.abs(np.roll(old[0], d, 0) - old[1])[solid][:, :3].mean())
        moved = np.roll(frame((W.PEEK, master_path, folder))[2], down, 0)
        moved[:down, :, 3] = 0
        moved[..., 3] = np.minimum(moved[..., 3], np.asarray(original)[..., 3])
        return i, down, moved
    if i == 11 and i not in W.POSED:  # frame 4 with the original's own bruises (what its frame 11 changes)
        _, quality, sleeping = frame((4, master_path, folder))
        hurt, healthy = (np.asarray(portrait_paint.original(n)).astype(float)[..., :3] for n in (11, 4))
        hurt, healthy = (ndimage.gaussian_filter(picture, (1, 1, 0)) for picture in (hurt, healthy))
        change = np.clip((hurt + 8) / (healthy + 8), 0.3, 1.15)
        rows, columns = np.mgrid[0:158, 0:118]
        inside = np.clip((1 - np.hypot((columns - 60) / 48, (rows - 70) / 36)) * 5, 0, 1)[..., None]
        sleeping[..., :3] = (sleeping[..., :3] * (1 + (change - 1) * inside * BRUISE)).clip(0, 255)
        return i, quality, sleeping
    picture = painting(Path(folder) / f'q{i:02}.png')
    if i in W.STILL and i not in W.PLACED:
        # hair, headband and earrings did not move: the drift is read from them, not from the face
        window = np.ones((316, 236), bool)
        window[95:260, 50:190] = False
        drift, quality = fit(edges(picture), edges(master), window, 1.0, 0.04, [(0, 0), (4, 0), (-4, 0)])
        p = np.array([drift[0] * home[0], drift[1] * home[1], drift[0] * home[2] + drift[2],
                      drift[1] * home[3] + drift[3]])
        own = lay(master, lifted(home))
        result = lay(picture, lifted(p), behind=own)
        if i in W.SKIN:  # the painting's light with a tint between its colour and her own skin
            face = result[..., :3].astype(float)
            own = own[..., :3].astype(float)
            cheeks = (slice(75, 110), slice(38, 80))
            hue = [picture[cheeks].reshape(-1, 3).mean(0) for picture in (face, own)]
            hue = [colour / colour.mean() for colour in hue]
            tint = hue[0] * (1 - W.SKIN[i]) + hue[1] * W.SKIN[i]
            rows, columns = np.mgrid[0:158, 0:118]
            oval = np.clip((1 - np.hypot((columns - 59) / 41, (rows - 96) / 62)) * 7, 0, 1)
            oval = oval * np.clip((rows - 49) / 3, 0, 1)
            light = face.mean(2, keepdims=True)
            hair = np.clip((face[..., 0] - face[..., 2] - 75) / 20, 0, 1) * (np.abs(columns - 59) > 28)
            share = (oval * (1 - hair) * 0.85)[..., None]
            result[..., :3] = (face + (light * tint * 1.03 - face) * share).clip(0, 255)
        return i, quality, result
    if i in getattr(W, 'HOME', ()):  # painted from the master with the same shoulders: they stay in place
        return i, quality, lay(picture, lifted(home))
    if i in W.PLACED:  # already painted in place: only a small drift from its start picture
        window = (slice(20, 296), slice(20, 216))
        p, quality = fit(edges(picture), edges(painting(Path(folder) / f's{i:02}.png')), window, 1.0, 0.04, [(0, 0)])
        return i, quality, lay(picture, p)
    goal = edges(on_grey(original))
    inside = small(np.asarray(original.resize(SIZE, Image.LANCZOS))[..., 3])
    inside = np.asarray(Image.fromarray(inside).resize((236, 316))) > 200
    window = ndimage.binary_erosion(inside, iterations=22)
    shifts = [(dy, dx) for dy in (-14, 0, 14) for dx in (-12, 0, 12)]
    p, quality = fit(edges(picture), goal, window, 1.0, 0.15, shifts)
    return i, quality, lay(picture, lifted(p))


def main():
    master, folder, out = sys.argv[2], sys.argv[3], Path(sys.argv[4])
    out.mkdir(parents=True, exist_ok=True)
    wanted = [int(v) for v in sys.argv[5:]] or range(1, 57)
    with ProcessPoolExecutor(8) as pool:
        for i, quality, picture in pool.map(frame, [(i, master, folder) for i in wanted]):
            name = f'{portrait_paint.GIRL}{i:02}.png'
            Image.fromarray(picture.clip(0, 255).astype(np.uint8), 'RGBA').save(out / name)
            print(f'{i:02} fit {quality:.3f}')


if __name__ == '__main__':
    main()
