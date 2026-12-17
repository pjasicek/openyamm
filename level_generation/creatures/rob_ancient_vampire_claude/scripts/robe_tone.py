"""F5. Repair smooth dark patches against the grain of the grey cloth on the body atlas."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from glb import Glb
from texlib import raster

p = Path(__file__).resolve().parents[1]
src = p / 'work/before_f5'
g = Glb(src / 'rob_ancient_vampire.glb')
pr = g.doc['meshes'][0]['primitives'][0]
assert g.doc['materials'][pr['material']]['name'] == 'Nosferatu_A'
a = pr['attributes']
v, uv = [g.accessor(a[key]) for key in ('POSITION', 'TEXCOORD_0')]
t = g.accessor(pr['indices']).reshape(-1, 3)
name = 'rob_a_final_basecolor.png'
rgb = np.array(Image.open(src / name).convert('RGB')).astype('f')
size = len(rgb)
ids, weights = raster(uv[t], size)
cov = ids >= 0
y, x = np.where(cov)
q = np.einsum('ij,ijk->ik', weights[y,x], v[t[ids[y,x]]])
# Exclude the belt, warm edging, hands and collar.
cloth = np.zeros_like(cov)
cloth[y,x] = (q[:,1] < .95) | ((abs(q[:,0]) > .16) & (q[:,1] < 1.42))
value = rgb.mean(2)
cool = (rgb[:,:,2] > rgb[:,:,0]) & (np.ptp(rgb, axis=2) < 45)
cloth &= ((np.ptp(rgb, axis=2) < 18) | cool) & (value < 145)
low = nd.gaussian_filter(value, 3)
grain = value - low
contrast = nd.uniform_filter(abs(grain), 13)
patch = cloth & (contrast < 4.5) & (low < 63)
patch = nd.binary_opening(patch, iterations=3)
patch = nd.binary_dilation(patch, iterations=10)
# Borrow the weave from the same material nearby, interpolating the fold shading.
sample = cloth & ~patch & (contrast > 5) & (low > 44) & (low < 90)
assert sample.sum() > 20000 and patch.sum() > 8000
_, (r,c) = nd.distance_transform_edt(~sample, return_indices=True)
shade = nd.gaussian_filter(low[r,c], 30)
mix = nd.gaussian_filter(patch.astype('f'), 5)
fixed = low + .55 * np.clip(57 - low, -34, 30) + grain
# Extend a full patch instead of stretching the closest row across the hole.
square = nd.uniform_filter(sample.astype('f'), 64)
cy, cx = np.unravel_index(square.argmax(), square.shape)
assert square[cy,cx] > .94
tile = grain[cy-32:cy+32,cx-32:cx+32]
assert tile.shape == (64,64)
index = abs(np.arange(size) % 126 - 63)
restored = 57 + .30 * (shade - 57) + tile[np.ix_(index,index)]
delta = fixed + mix * (restored - fixed) - value
rgb[cloth] += delta[cloth,None]
rgb[cloth] = .25 * rgb[cloth] + .75 * (value + delta)[cloth,None]
# Carry the result into the gutter without changing other charts.
dist, (r,c) = nd.distance_transform_edt(~cov, return_indices=True)
pad = (dist > 0) & (dist < 9) & cloth[r,c]
rgb[pad] = rgb[r[pad],c[pad]]
print('Cloth, flat patches', cloth.sum(), (patch & cloth).sum())
Image.fromarray(np.clip(rgb+.5,0,255).astype('uint8')).save(p / 'textures' / name)
