"""Hip inputs for girla's MM6 dress: pose B with the painted hand covered (hipB_in.png) and pose A as it is
(hipA_in.png), both of the canvas box 160,290,300,470 at four times the size."""
import sys
sys.path.insert(0, '.')
import numpy as np
from PIL import Image
from scipy import ndimage
import doll

W = 'work/girla_mm6/'
BOX = (160, 290, 300, 470)
layers = sys.argv[1] if len(sys.argv) > 1 else W + 'v3'
for pose in 'AB':
    p = np.asarray(doll.pose_picture(39, layers, (60, 47), pose).crop(BOX)).astype(float)
    if pose == 'B':
        r, g, b = (p[..., i] for i in range(3))
        yy, xx = np.mgrid[0:p.shape[0], 0:p.shape[1]]
        box = (xx > 40) & (xx < 110) & (yy > 80) & (yy < 140)
        skin = box & (r > 120) & (g > 0.55 * r) & (b > 0.45 * r) & (r - b > 25)
        skin = ndimage.binary_dilation(ndimage.binary_closing(skin, iterations=3), iterations=2) & box
        skin &= np.abs(p - [52, 48, 44]).max(2) > 12
        near = ndimage.distance_transform_edt(skin, return_distances=False, return_indices=True)
        p = np.where(skin[..., None], ndimage.gaussian_filter(p[near[0], near[1]], (3, 3, 0)), p)
    Image.fromarray(p.clip(0, 255).astype(np.uint8)).resize((560, 720), Image.LANCZOS).save(f'{W}hip/hip{pose}_in.png')
