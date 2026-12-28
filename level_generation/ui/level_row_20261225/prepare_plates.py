"""Plates for the Level row mockups, from the native captures in native/: the sheet without the Level and Experience
values, and the Level popup with the "eligible to train" lines the Experience popup already has."""
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent


def load(name):
    return np.asarray(Image.open(HERE / 'native' / name).convert('RGB')).copy()


def save(pixels, name):
    Image.fromarray(pixels).save(HERE / 'assets' / name, quality=93, subsampling=0)


for source, target in (('mid_sheet.png', 'plate_mid.jpg'), ('op_sheet.png', 'plate_op.jpg')):
    sheet = load(source)
    # The empty part of the Age row lies on the same stone: it covers both values.
    patch = sheet[128:158, 770:970].copy()
    for top, left in ((160, 840), (194, 880)):
        width = 1042 - left
        sheet[top:top + 30, left:1042] = np.concatenate((patch, patch[:, ::-1]), axis=1)[:, :width]
    save(sheet, target)

popup = load('mid_level_popup.png')
experience = load('mid_exp_popup.png')
save(popup, 'popup_now.jpg')
SHIFT = 78  # an empty line and the two lines of text, 26 pixels each
result = popup.copy()
row = popup[166:188, 200:997]
for y in range(290, 290 + SHIFT):
    offset = (y - 290) % 42
    result[y, 200:997] = row[offset if offset < 22 else 42 - offset]
bottom = popup[290:345, 200:997].copy()
bottom[2:29, 52:760] = np.concatenate((row, row[::-1]))[2:29, 52:760]
bottom[2:29, 34:52] = np.concatenate((row, row[::-1]))[2:29, 34:52]
result[290 + SHIFT:345 + SHIFT, 200:997] = bottom
result[292:319, 234:960] = popup[292:319, 234:960]
result[345:371, 234:960] = experience[287:313, 234:960]
result[371:396, 236:960] = experience[313:338, 236:960]
save(result, 'popup_new.jpg')
