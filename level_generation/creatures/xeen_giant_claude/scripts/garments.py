"""Label every loose part of the Giant's body (piece attribute from step1_clean.py) by garment, for the weight rules:
0 body shell (P00: skin, arm bands, hand wraps, trousers in one shell): Meshy weights + rules
1 hair: beard, eyebrow and ear-tuft cards (every piece above 1.12 m that is not a head piece): rigid head above the
  neck joint, blending toward the chest for the beard that hangs over it
2 head hard surface: eyes (P03, P04), tongue (P02) and the teeth (closed pieces in the mouth box): rigid head
6 rope belt (P01) and the torn flaps over it (pieces 0.70-1.12 m): skin under them, no arm weight, legs capped
8 torn hem flaps below the knees (pieces under 0.70 m): per-vertex copy of the skin under them
Writes the 'garment' point attribute and work/garments.json; renders a coloured check. Args: -- <in blend> <out blend>"""
import bpy, sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
src, out = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src))
body = bpy.data.objects['Body']; me = body.data
co = np.array([tuple(body.matrix_world @ v.co) for v in me.vertices]); nv = len(co)
pv = np.zeros(nv, np.int32); me.attributes['piece'].data.foreach_get('value', pv)
FIXED = {0: 0, 1: 6, 2: 2, 3: 2, 4: 2}
bnd = {}
import bmesh
_bm = bmesh.new(); _bm.from_mesh(me)
for e in _bm.edges:
    if e.is_boundary:
        bnd[pv[e.verts[0].index]] = bnd.get(pv[e.verts[0].index], 0) + 1
_bm.free()
lab = {}
for p in sorted(set(pv.tolist())):
    m = pv == p; c = co[m].mean(0); lo, hi = co[m].min(0), co[m].max(0); ext = hi - lo
    if p in FIXED:
        g = FIXED[p]
    elif 1.54 < c[2] < 1.66 and abs(c[0] - 0.04) < 0.13 and c[1] < -0.24 and bnd.get(p, 0) == 0:
        g = 2                                              # teeth
    elif c[2] >= 1.12:
        g = 1                                              # beard, eyebrows, ear tufts
    elif c[2] >= 0.70:
        g = 6                                              # torn flaps at the waist
    else:
        g = 8                                              # torn hem flaps
    lab[p] = g
gv = np.array([lab[p] for p in pv], np.int32)
a = me.attributes.get('garment') or me.attributes.new('garment', 'INT', 'POINT')
a.data.foreach_set('value', gv)
by = {}
for p, g in lab.items():
    by.setdefault(g, []).append(p)
print('GARMENT pieces', {g: len(v) for g, v in sorted(by.items())}, 'verts', {g: int((gv == g).sum()) for g in range(9)})
print('GARMENT non-hair', {g: v for g, v in by.items() if g not in (0, 1)})
json.dump({str(p): int(g) for p, g in lab.items()}, open(os.path.join(common.WORK, 'garments.json'), 'w'))
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
cols = [(0.75, 0.6, 0.5), (0.3, 0.4, 0.95), (0.95, 0.75, 0.1), (0.2, 0.8, 0.3), (0.9, 0.2, 0.2), (0.9, 0.3, 0.8),
        (0.1, 0.9, 0.9), (0.2, 0.2, 0.2), (0.95, 0.5, 0.1)]
ca = me.color_attributes.new('gcol', 'FLOAT_COLOR', 'POINT')
for i in range(nv):
    ca.data[i].color = (*cols[gv[i]], 1)
scene = bpy.context.scene; common.workbench_clay(scene); scene.display.shading.color_type = 'VERTEX'
common.render_views(os.path.join(common.REVIEW, 'garments'), 1.0, 2.15, views=('front', 'left', 'back'), resolution=(500, 800), distance=20)
