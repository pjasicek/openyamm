"""Tier C 1K head set from the base's merged atlas (no head job, brief point 8): the head half of the 2080x1024 atlas
(x 1056..2080) cropped for colour, normal, metal/roughness and the region mask; then
- the painted headband (base region mask in the head half, channel R > 0.5, dilated 2 texels) filled from the
  surrounding skin (diffusion fill of the colour, plus the skin's own fine detail copied from a band above);
- the skin (everything but the eyes and teeth pieces) graded in Lab: mean and spread matched, per channel, to the new
  body paint's skin on the neck faces next to the head (so the neck seam meets the lavender-grey body skin), detail
  kept; eyes and teeth untouched.
Writes textures/head_c_basecolor.png, head_c_normal.png, head_c_metal_rough.png and textures/head_c.json.
Usage: python3 head_set.py"""
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

C = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(C.parents[1] / 'claude_shared' / 'floor'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb_pose import Glb  # noqa: E402
import texlib  # noqa: E402

g = Glb(C / 'base' / 'mm7_m438.glb')


def image(i):
    im = g.json['images'][i]
    v = g.json['bufferViews'][im['bufferView']]
    o = v.get('byteOffset', 0)
    return Image.open(io.BytesIO(bytes(g.bin[o:o + v['byteLength']])))


X0 = 1056
crop = lambda im: im.crop((X0, 0, X0 + 1024, 1024))
col = np.asarray(crop(image(0).convert('RGB')), np.float32)
mr = crop(image(1).convert('RGB'))
nrm = crop(image(2).convert('RGB'))
mask = np.asarray(crop(image(3).convert('RGB')), np.float32)[..., 0] / 255
d = np.load(C / 'work' / 'base_lod0.npz')
tri, part, comp = d['tri'], d['part'], d['comp']
hf = np.nonzero(part == 1)[0]
huv = d['uv'][tri[hf]].copy()
huv[..., 0] = (huv[..., 0] * 2080 - X0) / 1024
tid, _ = texlib.raster(huv, 1024)
cov = tid >= 0
special = np.isin(comp[hf], [10, 11, 13])
eyes_teeth = cov & special[np.maximum(tid, 0)]
band = ndimage.binary_dilation((mask > 0.5) & cov, iterations=2) & ~eyes_teeth
rep = {'headband_texels': int(band.sum()), 'covered': int(cov.sum())}
# fill the band: diffusion from the surrounding skin, then the skin's fine detail from 24 texels above
fill = col.copy()
known = cov & ~band & ~eyes_teeth
f = np.where(known[..., None], fill, 0)
w = known.astype(np.float32)
for sigma in (2, 4, 8, 16, 32):
    num = ndimage.gaussian_filter(f, (sigma, sigma, 0))
    den = ndimage.gaussian_filter(w, sigma)[..., None]
    est = num / np.maximum(den, 1e-6)
    take = band & (den[..., 0] > 0.02) & ~(w > 0.5)
    fill[take] = est[take]
    w = np.maximum(w, take.astype(np.float32) * 0.6)
    f = np.where((w > 0)[..., None], fill, 0) * w[..., None]
lum = col @ np.array([0.2126, 0.7152, 0.0722], np.float32)
detail = lum - ndimage.gaussian_filter(lum, 3)
shifted = np.roll(detail, 24, axis=0)
fill[band] += shifted[band][:, None] * 0.8
col = np.where(band[..., None], fill, col)
# Lab grade of the skin to the body's neck skin
body = np.asarray(Image.open(C / 'textures' / 'body_c_raw.png').convert('RGB'), np.float32)
L = np.load(C / 'work' / 'uv_body_v1.npz')
weld = d['weld']
hv = set(weld[tri[hf]].ravel().tolist())
neck = np.array([f_ for f_ in L['faces'] if comp[f_] == 1 and len(hv & set(weld[tri[f_]].tolist())) > 0])
row = np.full(len(tri), -1)
row[L['faces']] = np.arange(len(L['faces']))
btid = np.load(C / 'work' / 'raster_body_2048.npz')['tri_id']
bsel = np.isin(btid, row[neck])
cls = np.load(C / 'work' / 'body_classes_2k.npz')['cls']
bsel &= cls == 1
# head skin samples along the same seam: head faces touching the body
bv = set(weld[tri[L['faces']]].ravel().tolist())
seam_h = np.array([k for k, f_ in enumerate(hf) if len(bv & set(weld[tri[f_]].tolist())) > 0])
hsel = np.isin(tid, seam_h) & ~band & ~eyes_teeth


def lab(rgb):
    x = np.asarray(Image.fromarray(rgb.clip(0, 255).astype(np.uint8)).convert('LAB'), np.float32)
    x[..., 1:] = (x[..., 1:] + 128) % 256 - 128          # PIL keeps a/b as wrapped signed bytes
    return x


def unlab(x):
    y = x.copy()
    y[..., 0] = y[..., 0].clip(0, 255)
    y[..., 1:] = y[..., 1:].clip(-128, 127) % 256
    return np.asarray(Image.fromarray(y.round().astype(np.uint8), 'LAB').convert('RGB'), np.float32)


src, dst = lab(col)[hsel], lab(body)[bsel]
skin_all = cov & ~eyes_teeth
H = lab(col)
mu_s, sd_s = src.mean(0), src.std(0) + 1e-3
mu_d, sd_d = dst.mean(0), dst.std(0) + 1e-3
k = np.clip(sd_d / sd_s, 0.6, 1.4)
k[0] = 1.0                                     # keep the face own lightness detail (spread)
mu_d[0] += 8.0                                  # the masters face reads lighter (L 124.6 at 01_front) than the neck seam paint
Hn = H.copy()
Hn[skin_all] = (H[skin_all] - mu_s) * k + mu_d
rep['lab_src_mean'] = mu_s.round(1).tolist()
rep['lab_dst_mean'] = mu_d.round(1).tolist()
rep['lab_scale'] = k.round(3).tolist()
rep['samples'] = [int(hsel.sum()), int(bsel.sum())]
out = unlab(Hn)
out[~skin_all] = col[~skin_all]
out = texlib.pad(out, cov)
Image.fromarray(out.round().astype(np.uint8)).save(C / 'textures' / 'head_c_basecolor.png')
nrm.save(C / 'textures' / 'head_c_normal.png')
mr.save(C / 'textures' / 'head_c_metal_rough.png')
np.savez_compressed(C / 'work' / 'head_raster_1k.npz', tid=tid, band=band, eyes_teeth=eyes_teeth)
json.dump(rep, open(C / 'textures' / 'head_c.json', 'w'), indent=1)
print('HEAD', json.dumps(rep))
