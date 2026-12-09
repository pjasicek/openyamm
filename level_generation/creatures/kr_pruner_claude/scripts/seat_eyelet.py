"""C-02 Pruner: seat the belly eyelet 1.5 cm deeper into the hull in a frozen layout's rigged.blend.

The detached-parts audit (2026-12-05 stint 2) found the eyelet ring touching the barrel at one point of its rim, its
base 8.5 mm off the hull in every pose. build_pruner.py now places it at H0 - 0.150; layout_v1 is paid and frozen, so
this moves the eyelet's vertices in place (UVs, weights and the paint stay) and marks the mesh so it runs once.
Run through `kr_shared/bl.sh kr_pruner_claude seat_eyelet.py layout_v1`; then export.py and scripts/runtime.sh.
"""
import shutil
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

PROJECT = Path(__file__).resolve().parents[1]
layout = sys.argv[sys.argv.index('--') + 1]
blend = PROJECT / 'work' / layout / 'rigged.blend'
bpy.ops.wm.open_mainfile(filepath=str(blend))
body = bpy.data.objects['Pruner_Mesh']
if body.get('eyelet_seated'):
    print('SEAT already done')
    sys.exit(0)
shutil.copy2(blend, blend.with_name('rigged_before_eyelet.blend'))
CENTRE = Vector((0.0, 0.06, 0.48 - 0.165))
bm = bmesh.new()
bm.from_mesh(body.data)
bm.verts.ensure_lookup_table()
# The eyelet: every island lying wholly inside its box (major 0.030 + minor 0.007 round the centre, its hole along
# X); the layout may have cut the closed ring into more than one island.
HALF = Vector((0.0075, 0.0375, 0.0375))
seen, island = set(), []
for start in bm.verts:
    if start.index in seen:
        continue
    part, stack = [], [start]
    seen.add(start.index)
    while stack:
        v = stack.pop()
        part.append(v)
        for e in v.link_edges:
            o = e.other_vert(v)
            if o.index not in seen:
                seen.add(o.index)
                stack.append(o)
    if all(abs(v.co[k] - CENTRE[k]) <= HALF[k] + 1e-4 for v in part for k in range(3)):
        island += part
distance = ((sum((v.co for v in island), Vector()) / max(len(island), 1)) - CENTRE).length
if not island or distance > 0.01:
    raise SystemExit(f'eyelet not found: {len(island)} verts, {distance:.4f} m from the eyelet centre')
for v in island:
    v.co.z += 0.015
bm.to_mesh(body.data)
bm.free()
body['eyelet_seated'] = True
bpy.ops.wm.save_as_mainfile(filepath=str(blend))
print(f'SEAT moved {len(island)} eyelet vertices up 0.015 m (found {distance * 1000:.1f} mm from the centre)')
