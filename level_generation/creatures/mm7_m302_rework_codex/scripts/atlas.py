"""Repack the reviewed atlas without rotating charts or changing their tangent frames."""
from pathlib import Path
import os, sys, subprocess
import numpy as np
from scipy import ndimage
from PIL import Image, ImageDraw

P = Path(__file__).resolve().parents[1]
C = P.parent
sys.path[:0] = [str(C / 'mm7_m302_texpass_claude/scripts'), str(C / 'claude_shared')]
from glb import Glb, png
from texture_quality import islands

g = Glb(P / 'work/before_rework/mm7_m302.glb')
prims = [m['primitives'][0] for m in g.doc['meshes']]
p = prims[0]
tri = g.accessor(p['indices']).reshape(-1, 3)
uv0 = g.accessor(p['attributes']['TEXCOORD_0']).astype(float)
uv = uv0[tri]
labels = np.unique(islands(uv, g.accessor(p['attributes']['POSITION'])[tri]), return_inverse=True)[1]
labels = labels.ravel()
S = 2048
fixed = P / 'work/packed_islands.npz'
if not fixed.exists():
    inp = P / 'work/chart_input.npz'
    np.savez(inp, uv=uv, island=labels)
    subprocess.run([C/'claude_shared/sparrow_venv/py/bin/python', '-I', C/'claude_shared/sparrow_pack.py', inp, fixed,
                    '--rotation','360','--runs','4','--seconds','14','--sep','8','--fill','0.60'], check=True)
new = np.load(fixed)['uv']
scale = (new - new.mean(axis=1,keepdims=True)).std() / (uv - uv.mean(axis=1,keepdims=True)).std()
offsets = np.array([(new[labels==i] - uv[labels==i]*scale).mean(axis=(0,1)) for i in range(labels.max()+1)])
assert np.abs(new-uv*scale-offsets[labels,None,:]).max()<1e-5
def raster(points):
    image = Image.new("I",(S,S))
    draw = ImageDraw.Draw(image)
    coords = np.rint(points*S-.5).astype(int)
    for t,i in zip(coords,labels):
        draw.polygon([tuple(pt) for pt in t],fill=int(i+1))
    out=np.asarray(image)
    near = ndimage.distance_transform_edt(out==0,return_distances=False, return_indices=True)
    return out[tuple(near)]-1, near
old_labels, _ = raster(uv)
new_labels, filled = raster(new)
# Use the same chart for all three corners, including projected LOD1 boundary vertices.
for mi in (0,1,4,5,6,7):
    prim = prims[mi]
    idx = g.accessor(prim['indices']).reshape(-1,3)
    coords = g.accessor(prim['attributes']['TEXCOORD_0'])
    if mi==0: tag=labels
    else:
        xy = np.clip((coords[idx].mean(axis=1)*S).astype(int),0,S-1)
        tag=old_labels[xy[:,1],xy[:,0]]
    pairs, order = np.unique(np.stack([idx,np.broadcast_to(tag[:,None],idx.shape)],axis=-1).reshape(-1,2),axis=0,return_inverse=True)
    for attr,access in prim['attributes'].items():
        values = g.accessor(access)[pairs[:,0]]
        if attr=='TEXCOORD_0':
            values=values*scale+offsets[pairs[:,1]]
        g.set_accessor(access,values)
    g.set_accessor(prim['indices'],order.reshape(-1))
# Inverse-map texel centres, padding from the nearest chart throughout the gutter.
maps=[((v+.5-offsets[new_labels,k]*S)/scale-.5).astype(np.float32) for k,v in enumerate((filled[1],filled[0]))]
for i in range(4):
    original=np.asarray(g.image(i))
    result=np.stack([ndimage.map_coordinates(channel,maps[::-1],order=1,mode="nearest") for channel in original.transpose(2,0,1)],axis=-1)
    g.set_image(i,png(result))
g.save(P/'work/repacked.glb')
print('atlas linear scale',scale)
