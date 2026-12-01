"""Label every loose part of the Evil Archer body (piece attribute from step1_clean.py, Smart Topology v2b) by
garment, for the weight rules (weights_fix.py):
0 skin (P00 torso shell with the bare arms, P01 head and neck, P02 legs, P04/P05 hands, P07/P08 boots: Meshy weights),
1 rigid head (P03 hair, P11/P12 eyes),
4 small fittings (P13 buckle: rigid on the dominant bone under it),
5 quiver and its arrows (P09, P14-P20, P22-P30: rigid on the chest),
6 strap (P10 and its end on the back P21: copies the skin, no arm weight),
7 capelet (P06: the playbook's mantle rule, a skin copy with legs moved to the pelvis and the arm share capped at 0.25).
Writes the 'garment' point attribute and work/garments.json. Args: -- <in blend> <out blend>"""
import bpy, sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
src, out = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src))
body = bpy.data.objects['Body']; me = body.data; nv = len(me.vertices)
pv = np.zeros(nv, np.int32); me.attributes['piece'].data.foreach_get('value', pv)
FIXED = {3: 1, 11: 1, 12: 1, 13: 4, 9: 5, 10: 6, 21: 6, 6: 7}
FIXED.update({p: 5 for p in list(range(14, 21)) + list(range(22, 31))})
lab = {p: FIXED.get(p, 0) for p in sorted(set(pv.tolist()))}
gv = np.array([lab[p] for p in pv], np.int32)
a = me.attributes.get('garment') or me.attributes.new('garment', 'INT', 'POINT')
a.data.foreach_set('value', gv)
print('GARMENT counts', {g: int((gv == g).sum()) for g in range(9)})
json.dump({str(p): int(g) for p, g in lab.items()}, open(os.path.join(common.WORK, 'garments.json'), 'w'))
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
