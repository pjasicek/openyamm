"""Lane V-DL: a darker graded copy of another lane's accepted decoration GLB (its base colour only; geometry,
UVs, relief and roughness unchanged), for a map that wants the darker paint without touching the original.

    blender --background --factory-startup --python regrade.py -- <in.glb> <out.glb> <gamma> <r> <g> <b>

out = base^gamma * (r, g, b), per texel, in display (sRGB) values.
"""
import sys

import bpy
import numpy as np

src, dst, gamma, r, g, b = sys.argv[sys.argv.index('--') + 1:]
gamma, mul = float(gamma), np.array([float(r), float(g), float(b)], np.float32)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
done = set()
for mat in bpy.data.materials:
    if not mat.use_nodes:
        continue
    bsdf = next((n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf is None or not bsdf.inputs['Base Color'].links:
        continue
    node = bsdf.inputs['Base Color'].links[0].from_node
    img = getattr(node, 'image', None)
    if img is None or img.name in done:
        continue
    done.add(img.name)
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(-1, 4)
    px[:, :3] = np.clip(np.power(px[:, :3], gamma) * mul, 0, 1)
    img.pixels.foreach_set(px.ravel())
    img.update()
    img.pack()
    print('graded', img.name, w, h)
bpy.ops.export_scene.gltf(filepath=dst, export_format='GLB', use_selection=False, export_apply=True,
                          export_image_format='AUTO')
print('wrote', dst)
