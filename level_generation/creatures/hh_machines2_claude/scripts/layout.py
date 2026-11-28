"""New uv_atlas layout on a machine's visible faces; glow copies (inner dark / outer hot shells) take their twin's UVs.
-- <model> <layout name>. Writes work/<layout>/layout.npz, layout.json and rigged.blend (rig untouched)."""
import json
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from machines import MODELS, PROJECT
sys.path.insert(0, str(PROJECT.parent / 'claude_shared'))
import uv_atlas

model, layout = sys.argv[sys.argv.index('--') + 1:][:2]
spec = MODELS[model]
work = PROJECT / 'work' / layout
if work.exists():
    raise RuntimeError(f'{layout} already exists. A paid paint may use these UVs.')
work.mkdir(parents=True)
bpy.ops.wm.open_mainfile(filepath=str(PROJECT / 'source' / spec['blend']))
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name.startswith('Icosphere'):
        bpy.data.objects.remove(o, do_unlink=True)
body = bpy.data.objects[spec['mesh']]
mesh = body.data
if any(len(face.vertices) != 3 for face in mesh.polygons):
    raise ValueError(f'{body.name} is not triangulated')
for rig in (obj for obj in bpy.data.objects if obj.type == 'ARMATURE'):
    if rig.animation_data:
        rig.animation_data.action = None
    for bone in rig.pose.bones:
        bone.matrix_basis.identity()
bpy.context.view_layer.update()

coords = np.asarray([v.co[:] for v in mesh.vertices])
bone_ids = np.asarray([max(v.groups, key=lambda g: g.weight).group if len(v.groups) else -1 for v in mesh.vertices])
faces = np.asarray([face.vertices[:] for face in mesh.polygons])
kind = np.asarray([mesh.materials[p.material_index].name for p in mesh.polygons])
copy = np.array([any(k.endswith(s) for s in spec['copies']) for k in kind])
primary = ~copy
joint = np.column_stack((np.round(coords, 5), bone_ids))
_, original, welded = np.unique(joint, axis=0, return_index=True, return_inverse=True)
welded = welded.reshape(-1)
pf = faces[primary]
used, local = np.unique(welded[pf], return_inverse=True)
proxy_mesh = bpy.data.meshes.new('paint proxy')
proxy_mesh.from_pydata(coords[original[used]].tolist(), [], local.reshape(-1, 3).tolist())
proxy_mesh.update()
if len(proxy_mesh.polygons) != primary.sum():
    raise ValueError('proxy lost faces (degenerate or duplicate triangles)')
proxy = bpy.data.objects.new('paint proxy', proxy_mesh)
bpy.context.scene.collection.objects.link(proxy)
proxy.matrix_world = body.matrix_world.copy()
for obj in bpy.context.scene.objects:
    obj.select_set(obj == proxy)
bpy.context.view_layer.objects.active = proxy
for face in proxy_mesh.polygons:
    face.use_smooth = True
options = json.loads(sys.argv[sys.argv.index('--') + 3]) if len(sys.argv) > sys.argv.index('--') + 3 else {}
report = uv_atlas.unwrap(proxy, size=2048, weld=0, **options)
(work / 'layout.json').write_text(json.dumps(report, indent=2) + '\n')
loops = np.zeros((len(proxy_mesh.loops), 2), np.float32)
proxy_mesh.uv_layers['UVMap'].data.foreach_get('uv', loops.ravel())
puv = np.asarray([loops[list(f.loop_indices)] for f in proxy_mesh.polygons])
uv = np.zeros((len(faces), 3, 2), np.float32)
uv[primary] = puv
# Copies: the visible twin is the primary face with the nearest centroid; corners matched by nearest vertex.
if copy.any():
    cen = coords[faces].mean(1)
    pidx = np.flatnonzero(primary)
    pc = cen[pidx]
    dist, hit = [], []
    for chunk in np.array_split(cen[copy], max(1, int(copy.sum()) // 256 + 1)):
        d2 = ((chunk[:, None, :] - pc[None]) ** 2).sum(-1)
        hit.append(d2.argmin(1))
        dist.append(np.sqrt(d2.min(1)))
    dist, hit = np.concatenate(dist), np.concatenate(hit)
    print('copy twin distance max %.4f m p99 %.4f' % (dist.max(), np.quantile(dist, 0.99)))
    for ci, ti in zip(np.flatnonzero(copy), pidx[hit]):
        for c in range(3):
            d = np.linalg.norm(coords[faces[ti]] - coords[faces[ci, c]], axis=1)
            uv[ci, c] = uv[ti, int(np.argmin(d))]
for layer in list(mesh.uv_layers):
    mesh.uv_layers.remove(layer)
native = mesh.uv_layers.new(name='UVMap')
corners = np.asarray([f.loop_indices[:] for f in mesh.polygons])
owner = np.zeros((len(mesh.loops), 2), np.float32)
owner[corners] = uv
native.data.foreach_set('uv', owner.ravel())
pedges = {tuple(sorted(used[list(e.vertices)])) for e in proxy_mesh.edges if e.use_seam or e.use_edge_sharp}
for edge in mesh.edges:
    if tuple(sorted(welded[list(edge.vertices)])) in pedges:
        edge.use_seam = edge.use_edge_sharp = True
gltf_uv = uv.copy()
gltf_uv[..., 1] = 1 - gltf_uv[..., 1]
world = np.asarray(body.matrix_world)
xyz = coords @ world[:3, :3].T + world[:3, 3]
np.savez_compressed(work / 'layout.npz', uv=gltf_uv, xyz=xyz[faces], tri=welded[faces], material=kind,
                    primary=primary, bone=bone_ids[faces[:, 0]])
bpy.data.objects.remove(proxy, do_unlink=True)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(work / 'rigged.blend'))
lo, hi = xyz.min(0), xyz.max(0)
print('LAYOUT', model, len(faces), 'primary', int(primary.sum()), 'bbox', np.round(lo, 3), np.round(hi, 3), work)
