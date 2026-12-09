"""Lay out the new sculpt in its modelling pose. Save a corner UV for every original face."""
from pathlib import Path
import json
import sys
import bpy
import numpy as np

P = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(P.parent / 'claude_shared'), str(P.parent / 'mm6_pfem_rebuild_claude/scripts')]
from glbio import Glb
from uv_atlas import unwrap

assembled = '--assembled' in sys.argv
raw = Glb(P / 'meshy/body/model_urls_glb.glb')
mesh = raw.prim(0, 0)
v, t = mesh['POSITION'], mesh['idx']
center = v[t].mean(axis=1)
head = (center[:, 1] > .342) & (abs(center[:, 0]) < .08)
uv = np.zeros((len(t), 3, 2), dtype='f4')
if assembled:
    assembled_mesh = np.load(P/'work/assembled.npz')
    v,t,head = (assembled_mesh[key] for key in ('v','t','head'))
    uv=assembled_mesh['headuv'].copy()
reports = {}
for is_head, region in [(True, 'head'), (False, 'body')]:
    if assembled and is_head:
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    faces = np.flatnonzero(head == is_head)
    indices, local = np.unique(t[faces], return_inverse=True)
    points = v[indices]
    geo = bpy.data.meshes.new(region)
    geo.from_pydata(points.tolist(), [], local.reshape(-1, 3).tolist())
    geo.update()
    obj = bpy.data.objects.new(region, geo)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    markers = geo.attributes.new('raw_face', 'INT', 'FACE')
    markers.data.foreach_set('value', faces.astype('i4'))
    # Give the chart builder anatomical partitions and the face a higher sampling density.
    x, y, z = points.T
    groups = {'Face': (z > .006) & (y < .465)} if is_head else {
        'Skirt': y < .16, 'ShoeL': (y < -.37) & (x > 0),
        'ShoeR': (y < -.37) & (x < 0), 'ArmL': (x > .12) & (y > -.02),
        'ArmR': (x < -.12) & (y > -.02), 'Bodice': y >= .16}
    for name, mask in groups.items():
        obj.vertex_groups.new(name=name).add(np.flatnonzero(mask).tolist(), 1, 'REPLACE')
    reports[region] = unwrap(obj, head_groups=('Face',) if is_head else (), head_factor=1.35,
                             size=1024 if is_head else 2048, margin_px=3,
                             sparrow_seconds=12, sparrow_runs=2)
    for face, entry in zip(geo.polygons, geo.attributes['raw_face'].data):
        # UV corner ordering follows the input triangles.
        for j, k in enumerate(face.loop_indices):
            u, w = geo.uv_layers.active.data[k].uv
            uv[entry.value, j] = u, 1 - w
    assert np.all(np.isfinite(uv[faces])) and np.ptp(uv[faces]) > .8
    print(region, 'UV layout complete', flush=True)
np.savez(P/'work'/('assembled-layout.npz' if assembled else 'layout.npz'), uv=uv, head=head)
(P/'review'/('body-uv.json' if assembled else 'uv.json')).write_text(json.dumps(reports, indent=2, default=float)+'\n')
