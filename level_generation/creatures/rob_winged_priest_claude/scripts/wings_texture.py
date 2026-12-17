"""Crescent fan texture set from the prop masters (0 credits): one 2048 square, the front master (01_front, seen from
the priest's front, i.e. the face toward his back) in the top half and the back master (02_back, mirrored and fitted
to the front's silhouette by a scale/offset search) in the bottom half, both in the front's pixel frame so one UV
mapping (u from master x, v from master y) serves both faces. Background texels take the nearest fan texel (no grey
fringe at the rim). Normal map from the masters' relief (high-passed luminance), 1024; ORM constant (AO 1, rough
0.55, metal 0: the creature shader darkens metal without specular). Writes <out>/wings_basecolor.png,
wings_normal.png, wings_orm.png and wings_uvmap.json.
Usage: python3 wings_texture.py <prop_wings dir> <out dir>"""
import sys, os, json
import numpy as np
from PIL import Image
from scipy import ndimage

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
fr = np.array(Image.open(os.path.join(src, '01_front.png')).convert('RGBA')).astype(np.float64) / 255
bk = np.array(Image.open(os.path.join(src, '02_back.png')).convert('RGBA')).astype(np.float64) / 255
bk = bk[:, ::-1]                                   # seen from behind: mirror into the front's left/right
H, W = fr.shape[:2]
fa, ba = fr[..., 3] > 0.5, bk[..., 3] > 0.5


def bbox(m):
    r = np.where(m.any(1))[0]; c = np.where(m.any(0))[0]
    return c.min(), r.min(), c.max(), r.max()


fx0, fy0, fx1, fy1 = bbox(fa)
bx0, by0, bx1, by1 = bbox(ba)
# initial bbox fit, then a local search (scale x/y, offset) maximising IoU at quarter resolution
sx0 = (fx1 - fx0) / (bx1 - bx0); sy0 = (fy1 - fy0) / (by1 - by0)
q = 4
fa_q = fa[::q, ::q]


def warp(img, sx, sy, ox, oy, order=1):
    # output pixel (x, y) samples back image at ((x - ox) / sx, (y - oy) / sy)
    return ndimage.affine_transform(img, (1 / sy, 1 / sx), offset=(-oy / sy, -ox / sx), output_shape=img.shape,
                                    order=order, mode='constant', cval=0.0)


best = None
for dsx in np.linspace(-0.03, 0.03, 7):
    for dsy in np.linspace(-0.03, 0.03, 7):
        sx, sy = sx0 * (1 + dsx), sy0 * (1 + dsy)
        ox0 = fx0 - bx0 * sx; oy0 = fy0 - by0 * sy
        for dox in range(-12, 13, 4):
            for doy in range(-12, 13, 4):
                w = warp(ba[::q, ::q].astype(float), sx, sy, (ox0 + dox) / q, (oy0 + doy) / q) > 0.5
                iou = (w & fa_q).sum() / max((w | fa_q).sum(), 1)
                if best is None or iou > best[0]:
                    best = (iou, sx, sy, ox0 + dox, oy0 + doy)
iou, sx, sy, ox, oy = best
print('back fit IoU', round(iou, 4), 'scale', round(sx, 4), round(sy, 4), 'offset', round(ox, 1), round(oy, 1))
bw = np.stack([warp(bk[..., c], sx, sy, ox, oy) for c in range(4)], -1)


def fill_background(img, mask):
    _, (iy, ix) = ndimage.distance_transform_edt(~mask, return_indices=True)
    o = img[iy, ix].copy()
    o[..., 3] = 1.0
    return o


frf = fill_background(fr, fa)
bwf = fill_background(bw, bw[..., 3] > 0.5)
# crop frame: the front's bbox plus a margin, scaled into 2048 x 1024 halves
M = 10
x0, y0, x1, y1 = fx0 - M, fy0 - M, fx1 + M, fy1 + M
s = min(2048 / (x1 - x0), 1024 / (y1 - y0))
cw, ch = int(round((x1 - x0) * s)), int(round((y1 - y0) * s))


def crop(img):
    c = Image.fromarray((np.clip(img[y0:y1, x0:x1, :3], 0, 1) * 255 + 0.5).astype(np.uint8))
    return np.array(c.resize((cw, ch), Image.LANCZOS)).astype(np.float64) / 255


tex = np.zeros((2048, 2048, 3))
ftop, fbot = crop(frf), crop(bwf)
tex[:ch, :cw] = ftop
tex[1024:1024 + ch, :cw] = fbot
# pad the unused right/bottom strips with the edge (gutter)
tex[:1024, cw:] = tex[:1024, cw - 1:cw]
tex[1024:, cw:] = tex[1024:, cw - 1:cw]
tex[ch:1024] = tex[ch - 1:ch]
tex[1024 + ch:] = tex[1024 + ch - 1:1024 + ch]
# rim strip (the plate's side and its two chamfers, wings_build.py): plain brushed silver in the unused right strip,
# u across the plate's depth, v along the outline. Colour = median of the fan's outer edge band; the chamfers a little
# lighter (they catch the light), faint lengthwise brushing; flat normals.
RIM = {'x0': 1640, 'x1': 1720, 'y0': 8, 'y1': 2040}
fmask = np.array(Image.fromarray((fa[y0:y1, x0:x1] * 255).astype(np.uint8)).resize((cw, ch), Image.NEAREST)) > 127
band = fmask & ~ndimage.binary_erosion(fmask, iterations=10)
edge = np.median(ftop[band], axis=0)
across = np.linspace(0, 1, RIM['x1'] - RIM['x0'])
profile = 1.0 + 0.10 * np.clip(1 - np.minimum(across, 1 - across) / 0.25, 0, 1)   # chamfers (outer quarters) lighter
rng = np.random.default_rng(7)
brush = ndimage.gaussian_filter1d(rng.normal(0, 1, RIM['y1'] - RIM['y0']), 6)
brush = 1.0 + 0.025 * brush / max(np.abs(brush).max(), 1e-9)
strip = edge[None, None, :] * profile[None, :, None] * brush[:, None, None]
tex[RIM['y0']:RIM['y1'], RIM['x0']:RIM['x1']] = np.clip(strip, 0, 1)
tex[:RIM['y0'], RIM['x0']:RIM['x1']] = tex[RIM['y0']:RIM['y0'] + 1, RIM['x0']:RIM['x1']]
tex[RIM['y1']:, RIM['x0']:RIM['x1']] = tex[RIM['y1'] - 1:RIM['y1'], RIM['x0']:RIM['x1']]
Image.fromarray((tex * 255 + 0.5).astype(np.uint8)).save(os.path.join(out, 'wings_basecolor.png'))
# normal map from relief
lum = tex @ np.array([0.2126, 0.7152, 0.0722])
height = ndimage.gaussian_filter(lum, 1.2) - ndimage.gaussian_filter(lum, 10)
k = 6.0
gx = ndimage.sobel(height, 1) / 8; gy = ndimage.sobel(height, 0) / 8
n = np.stack([-k * gx, k * gy, np.ones_like(gx)], -1)       # +y up the image
n /= np.linalg.norm(n, axis=-1, keepdims=True)
n[:, RIM['x0'] - 16:RIM['x1'] + 16] = (0, 0, 1)             # the rim strip is plain
nimg = Image.fromarray(((n * 0.5 + 0.5) * 255 + 0.5).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS)
nimg.save(os.path.join(out, 'wings_normal.png'))
orm = np.zeros((256, 256, 3), np.uint8); orm[..., 0] = 255; orm[..., 1] = 140; orm[..., 2] = 0
Image.fromarray(orm).save(os.path.join(out, 'wings_orm.png'))
uvmap = {'frame': [int(x0), int(y0), int(x1), int(y1)], 'scale': s, 'crop_size': [cw, ch],
         'u': 'u = (X - frame_x0) * scale / 2048', 'v_front': 'v = 1 - (Y - frame_y0) * scale / 2048',
         'v_back': 'v = 0.5 - (Y - frame_y0) * scale / 2048', 'rim_strip': RIM, 'back_fit': {'iou': iou, 'sx': sx, 'sy': sy,
                                                                               'ox': ox, 'oy': oy}}
json.dump(uvmap, open(os.path.join(out, 'wings_uvmap.json'), 'w'), indent=1)
print('texture', cw, ch, 'scale', round(s, 4))
