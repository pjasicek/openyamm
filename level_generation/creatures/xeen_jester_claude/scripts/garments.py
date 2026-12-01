"""Label every vertex of the jester body (piece attribute from step1_clean.py) by garment, for the weight rules:
0 body shell (P00: suit, hands, boots, the cap round the face): Meshy weights + rules
2 head hard surface: rigid head. The bells and clappers (P01..P06), eyes (P07/P08), teeth and tongue (P09..P11), and
  the cap's three points (P00 above the neck: farther than CAP_X from the head axis, or above CAP_TOP, or behind the
  skull), so the side points that hang beside the head never take clavicle or upper-arm weight.
Writes the 'garment' point attribute and work/garments.json (piece -> garment for whole pieces); renders a coloured
check. Args: -- <in blend> <out blend>"""
import bpy, sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
src, out = sys.argv[sys.argv.index('--') + 1:]
CAP_Z, CAP_X, CAP_TOP, CAP_Y, CAP_BACK_Z = 1.29, 0.105, 1.52, 0.06, 1.47
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src))
body = bpy.data.objects['Body']; me = body.data
co = np.array([tuple(body.matrix_world @ v.co) for v in me.vertices]); nv = len(co)
pv = np.zeros(nv, np.int32); me.attributes['piece'].data.foreach_get('value', pv)
FIXED = {0: 0, **{p: 2 for p in range(1, 12)}}
missing = sorted(set(pv.tolist()) - set(FIXED))
if missing:
    raise SystemExit(f'unlabelled pieces {missing}')
gv = np.array([FIXED[p] for p in pv], np.int32)
J = json.load(open(os.path.join(common.WORK, 'joints_final.json')))['joints']
hx, hy = J['Head'][0], J['Head'][1]
cap = (pv == 0) & (co[:, 2] > CAP_Z) & ((np.abs(co[:, 0] - hx) > CAP_X) | (co[:, 2] > CAP_TOP) | ((co[:, 1] - hy > CAP_Y) & (co[:, 2] > CAP_BACK_Z)))
gv[cap] = 2
a = me.attributes.get('garment') or me.attributes.new('garment', 'INT', 'POINT')
a.data.foreach_set('value', gv)
print('GARMENT verts', {g: int((gv == g).sum()) for g in (0, 2)}, 'cap points', int(cap.sum()),
      'cap z', round(float(co[cap][:, 2].min()), 3), round(float(co[cap][:, 2].max()), 3))
json.dump({str(p): int(g) for p, g in FIXED.items()}, open(os.path.join(common.WORK, 'garments.json'), 'w'))
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
cols = [(0.75, 0.6, 0.5), (0.3, 0.4, 0.95), (0.95, 0.75, 0.1)]
ca = me.color_attributes.new('gcol', 'FLOAT_COLOR', 'POINT')
for i in range(nv):
    ca.data[i].color = (*cols[gv[i]], 1)
scene = bpy.context.scene; common.workbench_clay(scene); scene.display.shading.color_type = 'VERTEX'
common.render_views(os.path.join(common.REVIEW, 'garments'), 0.92, 1.95, views=('front', 'left', 'back'), resolution=(500, 800), distance=20)
