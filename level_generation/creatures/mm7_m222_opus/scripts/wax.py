"""Waxy-skin check: wax.py <glb> ... : skin of the head texture (UV triangles whose centre lies on the face, skin colours): brightness spread, fine detail, saturation, evenness."""
import io, json, struct, sys
import numpy as np
from PIL import Image
from scipy import ndimage
L = np.array([.2126, .7152, .0722])
for p in sys.argv[1:]:
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]
    for im in j['images']:
        nm = im.get('name', ''); v = j['bufferViews'][im['bufferView']]
        if not any(k in nm.lower() for k in ('base', 'color', 'albedo')) or 'lod' in nm.lower(): continue
        a = np.asarray(Image.open(io.BytesIO(B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']])).convert('RGB'), 'f4'); r, g, c = a[..., 0], a[..., 1], a[..., 2]; m = (r > 95) & (r > g + 25) & (g > c + 5) & (r - c < 118) & (r - c > 35) & (g > 60); m = ndimage.binary_opening(m, iterations=2); m = ndimage.binary_erosion(m, iterations=2)
        if m.sum() < 3000: print(p.split('/')[-1], nm, a.shape[0], 'too little skin'); continue
        l = a @ L; k = m.astype('f4'); blur = ndimage.gaussian_filter(l * k, 4) / np.maximum(ndimage.gaussian_filter(k, 4), .05); wide = ndimage.gaussian_filter(l * k, 40) / np.maximum(ndimage.gaussian_filter(k, 40), .05); print(f"{p.split('/')[-1]:22s} {nm[:26]:26s} {a.shape[0]:5d} skin {m.mean():.2f} mean {l[m].mean():5.1f} sd {l[m].std():5.1f} detail {(l - blur)[m].std():5.2f} broad {wide[m].std():5.1f} colour {np.median(a[m], 0).round().tolist()}")
