"""The portrait's own face, hairline and bead band (work/girld_face/master.png, s85_2) set onto the doll's head: input
for prompts/hair_girld.txt, so the doll is the woman of the portrait. work/girld_orig/hair_in.png -> face_in.png"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

W = 'work/girld_orig/'
SCALE, TURN = 0.88, np.radians(-1.0)
EYES, ONTO = (369, 455), (445, 457)  # middle between the eyes: portrait 708x948, doll picture 960x1320
SLIM = float(sys.argv[1]) if len(sys.argv) > 1 else 0.1  # 0 was too broad for the user, 0.2 too slim
BAND, CROWN = 190, 1.3  # above this row of the doll picture the crown is higher than the portrait's

doll = np.asarray(Image.open(W + 'hair_in.png').convert('RGB')).astype(float)
face = Image.open('work/girld_face/master.png').convert('RGB').resize((708, 948), Image.LANCZOS)
face = np.asarray(face).astype(float)
yy, xx = np.mgrid[0:doll.shape[0], 0:doll.shape[1]].astype(float)
rows = np.where(yy < BAND, BAND + (yy - BAND) / CROWN, yy)
wide = xx - ONTO[0]
wide = np.where(wide > 205, 205 + (wide - 205) / 1.7, wide)  # her hair is fuller on that side
u, v = wide / SCALE, (rows - ONTO[1]) / SCALE
at_x = EYES[0] + u * np.cos(TURN) - v * np.sin(TURN)
at_y = EYES[1] + u * np.sin(TURN) + v * np.cos(TURN)
laid = np.dstack([ndimage.map_coordinates(face[..., c], [at_y, at_x], order=1, mode='nearest') for c in range(3)])
figure = np.abs(face - 128).max(2) > 14
figure = ndimage.binary_erosion(ndimage.binary_fill_holes(ndimage.binary_opening(figure, iterations=2)), iterations=5)
cover = ndimage.map_coordinates(figure.astype(float), [at_y, at_x], order=1, mode='constant')
# face down to the chin, hair down to the ears; below them the doll's neck and plaits
chin = np.hypot((xx - ONTO[0] - 3) / 205, (yy - 520) / 284)
hair = np.clip((660 - yy) / 90, 0, 1)
share = cover * np.maximum(np.clip((1.0 - chin) / 0.07, 0, 1) * (yy > 380), hair)
share = ndimage.gaussian_filter(share, 3)[..., None]
skin = (slice(520, 640), slice(340, 480))
laid *= 1 + (doll[skin].mean((0, 1)) / laid[skin].mean((0, 1)) - 1) * 0.35
# the doll's own, wider jaw beside the new one: shadow between jaw and hair, as in the portrait
old = (np.hypot((xx - 447) / 232, (yy - 560) / 262) < 1) & (yy > 470) & (doll[..., 0] - doll[..., 2] > 25)
old &= ndimage.gaussian_filter(doll[..., 0] - doll[..., 1], 3) > 26  # skin, not hair
dark = ndimage.gaussian_filter(ndimage.binary_opening(old, iterations=3).astype(float), 5)[..., None]
dark *= np.clip((790 - yy) / 50, 0, 1)[..., None]
doll = doll * (1 - dark) + np.array([84, 56, 38]) * dark
result = doll * (1 - share) + laid * share
# the jaw a little slimmer than the portrait's own: under the doll's narrow head it looks broad (the user)
off = xx - ONTO[0]
low = np.clip((yy - 500) / 170, 0, 1) * np.clip((900 - yy) / 90, 0, 1)
low = low * low * (3 - 2 * low)
fall = np.clip((330 - np.abs(off)) / 150, 0, 1)
at = ONTO[0] + off * (1 + SLIM * low * fall)
result = np.dstack([ndimage.map_coordinates(result[..., c], [yy, at], order=1, mode='nearest') for c in range(3)])
Image.fromarray(result.round().clip(0, 255).astype(np.uint8)).save(W + 'face_in.png')
