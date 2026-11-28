"""Far LODs (2, 3) of atlas primitives that still share their material with LOD0 (rigid weapons, the Forge's resin
and brass: one material on every LOD, old UVs meaningless) take UVs projected from the new LOD0 charts, as tp_apply.py
does for LOD1 (each far triangle maps inside the one LOD0 chart under it), and keep sampling the shared near maps.
Usage: far_project.py <in.glb> <out.glb> <node> <prims comma>"""
import sys
import types

import numpy as np

sys.path.insert(0, __file__.rsplit('/', 1)[0])
import tp_common as C  # noqa: E402
import texture_quality as TQ  # noqa: E402
from glb import Glb  # noqa: E402

sys.modules.setdefault('pymeshlab', types.ModuleType('pymeshlab'))
from tp_apply import lod1_uvs, split_vertices  # noqa: E402

src, dst, node, prims = sys.argv[1:5]
prims = [int(p) for p in prims.split(',')]
g = Glb(src)
doc = g.doc
mi = C.lod0_mesh_index(doc, node)
lods = doc['meshes'][mi]['extras']['openyamm_lods']
near = set(C.primitive_materials(doc['meshes'][mi]['primitives'][0]))
for p in doc['meshes'][mi]['primitives']:
    near.update(C.primitive_materials(p))


def geometry(pr):
    return (g.accessor(pr['attributes']['POSITION']).astype(np.float64),
            g.accessor(pr['indices']).reshape(-1, 3).astype(np.int64))


for pi in prims:
    p0pr = doc['meshes'][mi]['primitives'][pi]
    p0, f0 = geometry(p0pr)
    uv0 = g.accessor(p0pr['attributes']['TEXCOORD_0']).astype(np.float64)[f0]
    chart = TQ.islands(uv0, p0[f0])
    for level in (2, 3):
        if len(lods) < level:
            continue
        pr = doc['meshes'][lods[level - 1]]['primitives'][pi]
        if not set(C.primitive_materials(pr)) & near:
            continue
        p, f = geometry(pr)
        uv, worst = lod1_uvs(p0, f0, uv0, chart, p, f)
        srcv, newuv, idx = split_vertices(f, uv)
        for name, acc in pr['attributes'].items():
            data = g.accessor(acc)
            g.set_accessor(acc, newuv if name == 'TEXCOORD_0' else data[srcv])
        g.set_accessor(pr['indices'], idx.reshape(-1))
        print(f'LOD{level} prim {pi}: {len(f)} triangles projected, worst {worst * 1000:.1f} mm')
g.save(dst)
print('FAR_PROJECT', dst)
