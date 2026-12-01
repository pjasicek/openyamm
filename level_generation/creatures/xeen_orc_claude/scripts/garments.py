"""Label every loose part of the orc body (piece attribute from step1_clean.py) by garment, for the weight rules:
0 skin shell (P00: head, ears, arms, legs to mid-shin): Meshy weights + rules
1 leotard (P01): per-vertex copy of the skin under it (no arm weight above the arm holes' rim)
2 head hard surface (helmet P04, tusks P05/P06, eyes P07/P08, teeth P09-P15): rigid head
3 boots (P02 right, P03 left): their own leg's calf/foot/toe weights only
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
FIXED = {0: 0, 1: 1, 2: 3, 3: 3, 4: 2, 5: 2, 6: 2, 7: 2, 8: 2, 9: 2, 10: 2, 11: 2, 12: 2, 13: 2, 14: 2, 15: 2}
lab = {}
for p in sorted(set(pv.tolist())):
    if p not in FIXED:
        raise SystemExit(f'unlabelled piece {p}')
    lab[p] = FIXED[p]
gv = np.array([lab[p] for p in pv], np.int32)
a = me.attributes.get('garment') or me.attributes.new('garment', 'INT', 'POINT')
a.data.foreach_set('value', gv)
by = {}
for p, g in lab.items():
    by.setdefault(g, []).append(p)
print('GARMENT pieces', {g: len(v) for g, v in sorted(by.items())}, 'verts', {g: int((gv == g).sum()) for g in range(4)})
print('GARMENT non-hair', {g: v for g, v in by.items() if g not in (0, 1)})
json.dump({str(p): int(g) for p, g in lab.items()}, open(os.path.join(common.WORK, 'garments.json'), 'w'))
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
cols = [(0.75, 0.6, 0.5), (0.3, 0.4, 0.95), (0.95, 0.75, 0.1), (0.2, 0.8, 0.3), (0.9, 0.2, 0.2), (0.9, 0.3, 0.8),
        (0.1, 0.9, 0.9), (0.2, 0.2, 0.2)]
ca = me.color_attributes.new('gcol', 'FLOAT_COLOR', 'POINT')
for i in range(nv):
    ca.data[i].color = (*cols[gv[i]], 1)
scene = bpy.context.scene; common.workbench_clay(scene); scene.display.shading.color_type = 'VERTEX'
common.render_views(os.path.join(common.REVIEW, 'garments'), 0.92, 1.95, views=('front', 'left', 'back'), resolution=(500, 800), distance=20)
