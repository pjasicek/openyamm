"""Label every vertex of the ninja body (piece attribute from step1_clean.py) by garment, for the weight rules:
0 body shells (P00 hood, mask, jacket, arms, left hand; P01 trousers, sash, shins, tabi; P02 right hand): Meshy weights
  + rules
2 head hard surface (hood peaks P05, eyes P07/P08): rigid head
3 front flap: the black apron slab of P01 in front of the thighs (z 0.60-1.00 m, |x| < 0.085, y < -0.155: front face at
  y -0.175, back face -0.16; the thigh fronts start at |x| 0.096): pelvis at the sash -> B_PanelFront
4 strap (P03 and the inner strap P06): copy of the skin under it, upper-arm share capped
5 chest stars (P09 right, P10 left): rigid per piece on the skin weights under its centre, no arm weight
6 scabbard (P04): rigid on the chest (B_Spine2)
7 jacket tails: P00 below the sash (z < 1.02 m, |x| < 0.30 so the hands stay out): pelvis at the top -> B_PanelBack
Writes the 'garment' point attribute and work/garments.json (piece -> garment for whole pieces); renders a coloured
check. Args: -- <in blend> <out blend>"""
import bpy, sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
src, out = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src))
body = bpy.data.objects['Body']; me = body.data
co = np.array([tuple(body.matrix_world @ v.co) for v in me.vertices]); nv = len(co)
pv = np.zeros(nv, np.int32); me.attributes['piece'].data.foreach_get('value', pv)
FIXED = {0: 0, 1: 0, 2: 0, 5: 2, 7: 2, 8: 2, 3: 4, 6: 4, 9: 5, 10: 5, 4: 6}
missing = sorted(set(pv.tolist()) - set(FIXED))
if missing:
    raise SystemExit(f'unlabelled pieces {missing}')
gv = np.array([FIXED[p] for p in pv], np.int32)
apron = (pv == 1) & (co[:, 2] > 0.60) & (co[:, 2] < 1.00) & (np.abs(co[:, 0]) < 0.085) & (co[:, 1] < -0.155)
tails = (pv == 0) & (co[:, 2] < 1.02) & (np.abs(co[:, 0]) < 0.30)
gv[apron] = 3; gv[tails] = 7
a = me.attributes.get('garment') or me.attributes.new('garment', 'INT', 'POINT')
a.data.foreach_set('value', gv)
print('GARMENT verts', {g: int((gv == g).sum()) for g in range(8)}, 'apron z', np.round(co[apron][:, 2].min(), 3),
      'tails z', np.round(co[tails][:, 2].min(), 3), np.round(co[tails][:, 2].max(), 3))
json.dump({str(p): int(g) for p, g in FIXED.items()}, open(os.path.join(common.WORK, 'garments.json'), 'w'))
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
cols = [(0.75, 0.6, 0.5), (0.3, 0.4, 0.95), (0.95, 0.75, 0.1), (0.2, 0.8, 0.3), (0.9, 0.2, 0.2), (0.9, 0.3, 0.8),
        (0.1, 0.9, 0.9), (0.2, 0.2, 0.2)]
ca = me.color_attributes.new('gcol', 'FLOAT_COLOR', 'POINT')
for i in range(nv):
    ca.data[i].color = (*cols[gv[i]], 1)
scene = bpy.context.scene; common.workbench_clay(scene); scene.display.shading.color_type = 'VERTEX'
common.render_views(os.path.join(common.REVIEW, 'garments'), 0.92, 1.95, views=('front', 'left', 'back'), resolution=(500, 800), distance=20)
