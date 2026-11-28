"""Prepare one hollow Spoils Cage rib bank from the two-sided Meshy return before UV unwrapping.

Run in Blender before run_prop.sh hh_spoils_cage_leaf. The opposite bank is fitted after painting.
"""

from pathlib import Path

import bmesh
import bpy
import numpy as np


PROJECT = Path(__file__).resolve().parents[1]
name = "hh_spoils_cage_leaf"
source = PROJECT / "meshy" / "meshy" / (name + "_st_v1") / "model_urls_glb.glb"
work = PROJECT / "work" / name
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source))
obj, = [o for o in bpy.context.scene.objects if o.type == "MESH"]
bm = bmesh.new()
bm.from_mesh(obj.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.00001)

def components():
    remaining = set(bm.faces)
    while remaining:
        stack = [remaining.pop()]
        faces = []
        while stack:
            face = stack.pop()
            faces.append(face)
            for edge in face.edges:
                for other in edge.link_faces:
                    if other in remaining:
                        remaining.remove(other)
                        stack.append(other)
        yield faces

# Meshy joined two genuine curved skins at the crown and laid one disconnected sheet across the hinge sockets.
floor = []
for faces in components():
    co = np.array([tuple(v.co) for f in faces for v in f.verts])
    if co[:, 2].max() < -0.24 and np.ptp(co[:, 2]) < 0.012 and np.ptp(co[:, 1]) > 0.22:
        floor.extend(faces)
assert floor, "Meshy socket floor was not found"
bmesh.ops.delete(bm, geom=floor, context="FACES")
cut = bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces),
                             plane_co=(0, 0, 0), plane_no=(0, -1, 0), clear_inner=True, dist=1e-7)
rim = [edge for edge in cut["geom_cut"] if isinstance(edge, bmesh.types.BMEdge) and edge.is_boundary]
bmesh.ops.holes_fill(bm, edges=rim)
bmesh.ops.triangulate(bm, faces=list(bm.faces))
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
coords = np.array([tuple(v.co) for v in bm.verts])
lo, hi = coords.min(axis=0), coords.max(axis=0)
assert abs(hi[1]) < 1e-6 and lo[1] < -0.17
for vertex in bm.verts:
    x, y, z = vertex.co
    # The scan's narrow half-vault seats on the 51-unit body's 1.26 m rim. Fit it before measuring texel density.
    vertex.co = (x * 1.91, y * 3.42, (z - lo[2]) * (61 / 80) / (hi[2] - lo[2]))
bm.normal_update()
bm.to_mesh(obj.data)
bm.free()
obj.data.materials.clear()
while obj.data.uv_layers:
    obj.data.uv_layers.remove(obj.data.uv_layers[0])
bpy.ops.export_scene.gltf(filepath=str(work / "fitted_bank.glb"), export_format="GLB", export_materials="NONE",
                          export_animations=False)
print("Fitted bank", len(obj.data.polygons), "triangles")
