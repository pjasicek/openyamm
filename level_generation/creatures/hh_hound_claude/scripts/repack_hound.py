"""Tighten the proven hound charts before paying for the paint, retaining the rig's original mesh and UV seams."""
from pathlib import Path
import json
import shutil
import sys

import bpy
import numpy as np

project = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project.parent / 'claude_shared'))
import uv_atlas

work = project / 'work'
upload = project / 'texturing/hound_upload.glb'
first = work / 'uv_first.blend'
if not first.is_file():
    shutil.copyfile(work / 'uv.blend', first)
bpy.ops.wm.open_mainfile(filepath=str(first))
body = bpy.data.objects['Hound']
for obj in bpy.context.scene.objects:
    obj.select_set(obj == body)
bpy.context.view_layer.objects.active = body
mesh = body.data
faces = np.array([p.vertices[:] for p in mesh.polygons])
loop_indices = np.array([p.loop_indices[:] for p in mesh.polygons])
uv_layer = mesh.uv_layers.active

def read_uv():
    uv = np.empty(len(mesh.loops) * 2, dtype=np.float32)
    uv_layer.data.foreach_get('uv', uv)
    return uv.reshape(-1, 2)[loop_indices]

def write_uv(uv):
    flat = np.empty((len(mesh.loops), 2), dtype=np.float32)
    flat[loop_indices] = uv
    uv_layer.data.foreach_set('uv', flat.ravel())

fit = np.load(work / 'hound_chart_fit.npz')
def uv_key(point):
    return tuple(np.rint(point * 1_000_000).astype(int))

# The static GLB and the skinned blend share the original loop UVs. GLB V points down.
packed = {}
for old, new in zip(fit['old'].reshape(-1, 2), fit['new'].reshape(-1, 2)):
    key = uv_key(old)
    if key in packed and not np.allclose(packed[key], new, atol=2e-6):
        raise ValueError('Two original chart corners occupy one UV')
    packed[key] = new
original = read_uv()
original[..., 1] = 1 - original[..., 1]
# Blender stores V before the glTF flip. The inverse round trip can move the last float
# one ULP across a quantisation boundary, so look up the immediately adjacent buckets too.
def map_corner(point):
    key = uv_key(point)
    if key in packed:
        return packed[key]
    neighbors = [(key[0]+dx, key[1]+dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
    present = [k for k in neighbors if k in packed]
    if not present:
        raise ValueError(f'Animated source corner {point} does not exist in the frozen upload')
    return packed[min(present, key=lambda k: np.linalg.norm(np.asarray(k)/1_000_000 - point))]
best = np.array([map_corner(p) for p in original.reshape(-1, 2)]).reshape(original.shape)
best[..., 1] = 1 - best[..., 1]
coverage = abs(uv_atlas._signed(best)).sum()
print(f'REPACK triangle coverage {coverage:.3%}', flush=True)
if coverage < 0.651:
    raise RuntimeError('Packing did not meet 65% coverage')
write_uv(best)
bpy.ops.wm.save_as_mainfile(filepath=str(work / 'uv.blend'))
print('SAVED reprojected skinned mesh')
