import numpy as np
from PIL import Image, ImageDraw
def lab(im, *t):
    """text in the corner of a picture (float or uint8 array)"""
    im = Image.fromarray(im if im.dtype == np.uint8 else (np.clip(im, 0, 1) * 255).astype('u1')); g = ImageDraw.Draw(im); [g.text((8, 6 + 14 * i), x, fill=(255, 235, 140), stroke_width=1, stroke_fill=(0, 0, 0)) for i, x in enumerate(t)]; return np.asarray(im)
