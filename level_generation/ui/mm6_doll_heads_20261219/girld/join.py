"""girld, second round: head, plaits and neckline of L_1 on the outfit of tA, the blouse fuller (joined.png)."""
import numpy as np
from PIL import Image
from scipy import ndimage

W = 'work/girld_orig/'
CUPS = ((296, 470, 100, 0.20, 9), (402, 470, 92, 0.17, 0))  # x, y, radius, growth, shift to the left (3x pixels)


def load(name):
    return np.asarray(Image.open(W + name).convert('RGB')).astype(float)


upper, lower = load('fitL.png'), load('fitT.png')
yy, xx = np.mgrid[0:upper.shape[0], 0:upper.shape[1]].astype(float)
share = np.clip((500 - yy) / 40, 0, 1)
share = (share * share * (3 - 2 * share))[..., None]
picture = upper * share + lower * (1 - share)
at_y, at_x = yy.copy(), xx.copy()
for x, y, radius, growth, shift in CUPS:
    fall = np.clip(1 - ((xx - x) ** 2 + (yy - y) ** 2) / radius ** 2, 0, 1) ** 2
    at_x -= (xx - x) * growth * fall - shift * fall
    at_y -= (yy - y) * growth * fall
picture = np.stack([ndimage.map_coordinates(picture[..., c], [at_y, at_x], order=1, mode='nearest')
                    for c in range(3)], 2)
Image.fromarray(picture.round().clip(0, 255).astype(np.uint8)).save(W + 'joined.png')
Image.fromarray(picture.round().clip(0, 255).astype(np.uint8)).crop((180, 250, 580, 730)).resize(
    (1000, 1200), Image.LANCZOS).save(W + 'bust_in.png')
