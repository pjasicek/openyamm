"""The photographic repaint of head, neck and plaits (prompts/hair_girld.txt) laid over the assembled painting.

usage: python girld/real_head.py <repaint.png>      # a trial: final3x_plain.png + repaint -> head3x.png

assemble.py calls lay() with the chosen head.

The repaint shows rows 0-440 and columns 250-570 of final3x.png at three times the size. It is moved and scaled back
onto it by edges, its grey backdrop takes the nearest hair or skin, and it ends softly at the blouse's neckline.
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage, optimize

W = 'work/girld_orig/'
BOX = (250, 0, 570, 440)


def load(path):
    return np.asarray(Image.open(path).convert('RGB')).astype(float)


def edges(pixels):
    return ndimage.gaussian_filter(ndimage.gaussian_gradient_magnitude(pixels.mean(2), 1.5), 1.5)


def warp(image, p):
    return ndimage.affine_transform(image, p[:2], p[2:], order=1, mode='nearest')


def lay(base, path):
    part = base[BOX[1]:BOX[3], BOX[0]:BOX[2]]
    size = (BOX[2] - BOX[0], BOX[3] - BOX[1])
    real = np.asarray(Image.open(path).convert('RGB').resize(size, Image.LANCZOS)).astype(float)
    mask = np.asarray(Image.open(W + 'poses/mask_A.png').convert('L'))[BOX[1]:BOX[3], BOX[0]:BOX[2]] > 127
    inside = ndimage.binary_erosion(mask, iterations=6)
    goal, found = edges(part), edges(real)
    fits = []
    for dy in (-6, 0, 6):
        for dx in (-6, 0, 6):
            start = np.array([1, 1, dy, dx], float)
            fits.append(optimize.minimize(lambda p: -np.corrcoef(warp(found, p)[inside], goal[inside])[0, 1], start,
                                          method='Nelder-Mead', options=dict(initial_simplex=[start] + [
                                              start + step for step in np.diag([0.03, 0.03, 5, 5])], maxiter=250)))
    best = min(fits, key=lambda f: f.fun)
    print('fit %.3f' % -best.fun, best.x.round(3))
    grey = np.median(real[:12], (0, 1))
    plain = (np.abs(real - grey).max(2) < 26) & (np.ptp(real, 2) < 15)
    backdrop = ndimage.binary_opening(plain, iterations=1)
    labels, _ = ndimage.label(backdrop)
    sizes = np.bincount(labels.ravel())
    backdrop = ndimage.binary_dilation((sizes[labels] > 60) & backdrop, iterations=4)
    near = ndimage.distance_transform_edt(backdrop, return_distances=False, return_indices=True)
    real = np.dstack([warp(real[near[0], near[1]][..., c], best.x) for c in range(3)])
    yy, xx = np.mgrid[0:size[1], 0:size[0]]
    share = np.clip((400 - yy) / 40, 0, 1)
    share *= np.clip(xx / 25, 0, 1) * np.clip((size[0] - 1 - xx) / 25, 0, 1)
    # the painted hair's own outline, for touch.py: only the backdrop around the head counts, not the gap at the neck
    opened = ndimage.binary_opening(~plain, iterations=2)
    labels, _ = ndimage.label(~opened)
    around = np.isin(labels, np.setdiff1d(labels[0], [0]))
    shape = np.full(base.shape[:2], 255.0)
    shape[BOX[1]:BOX[3], BOX[0]:BOX[2]] = 255 * warp(ndimage.gaussian_filter((~around).astype(float), 0.7), best.x)
    Image.fromarray(shape.round().clip(0, 255).astype(np.uint8)).save(W + 'hair_shape.png')
    base[BOX[1]:BOX[3], BOX[0]:BOX[2]] = part + (real - part) * share[..., None]
    return base


if __name__ == '__main__':
    result = lay(load(W + 'final3x_plain.png'), sys.argv[1])
    Image.fromarray(result.round().clip(0, 255).astype(np.uint8)).save(W + 'head3x.png')
