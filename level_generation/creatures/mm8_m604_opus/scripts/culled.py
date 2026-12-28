"""The exported clay GLB as it lies in the file (rest pose), back faces painted magenta: nothing magenta may show except the inside of an open edge. Also counts magenta pixels. culled.py -> review/stopB/shape/13_culled_glb.png"""
from glblib import Glb
from rast import *
from geo import *
g = Glb(P / 'work/clay.glb'); V, Fs, o = [], [], 0
for m in g.d['meshes']:
    for q in m['primitives']: v = g.acc(q['attributes']['POSITION']); f = g.acc(q['indices']).reshape(-1, 3).astype(int); V.append(v); Fs.append(f + o); o += len(v)
v = np.vstack(V); v = np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1); f = np.vstack(Fs); print(len(f), 'triangles', v.min(0).round(3), v.max(0).round(3)); ims = []
for az, el in ((0, 0), (45, 0), (90, 0), (135, 0), (180, 0), (-90, 0), (0, 55), (0, -50)):
    im = view(v, f, az=az, el=el, at=(0, 0, .85), size=1.9, res=900, wh=.9, cull=True); c = im.astype(float); ims.append(im); mg = (c[..., 0] > 1.6 * c[..., 1]) & (c[..., 2] > 1.6 * c[..., 1]); print(az, el, 'magenta pixels', int(mg.sum()), 'of', im.shape[0] * im.shape[1])
sheet(ims, 4, P / 'review/stopB/shape/13_culled_glb.png') if False else __import__('PIL.Image', fromlist=['x']).fromarray((np.concatenate([np.concatenate(ims[i:i + 4], 1) for i in (0, 4)], 0) * (1 if ims[0].dtype == np.uint8 else 255)).clip(0, 255).astype(np.uint8)).save(P / 'review/stopB/shape/13_culled_glb.png')
